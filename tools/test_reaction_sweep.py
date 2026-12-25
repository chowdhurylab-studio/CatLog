"""The reaction sweep's tool: which records it gives to read, what it withholds from the checkers' verdicts, and what
it marks as swept.  python3 tools/test_reaction_sweep.py"""
import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reaction_sweep as S  # noqa: E402

OK = {'verdict': 'wrong', 'model': S.MODEL, 'records': 'all', 'problem': ''}


def record(i, reaction='', written='', rows=None, pm='1', **more):
    return {'measurement_id': i, 'pubmed_id': pm, 'reaction': reaction, 'reaction_as_written': written, 'row_ids': rows or [i + 'r'],
            'evidence': {'kcat': {'location': 'Table 1'}}, 'products_how': 'x' * 900, 'wild_type': False,
            'mutation_signature': 'H1A', **more}


class Sweep(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.wide = self.tmp / 'wide.jsonl'
        for name, value in (('WORK', self.tmp / 'sweep'), ('SWEPT', self.tmp / 'swept.tsv'), ('WIDE', self.wide),
                            ('WITHHELD', self.tmp / 'withheld.tsv'), ('ROOT', self.tmp), ('BUILD', self.tmp / 'build.json'),
                            ('BASE', self.tmp / 'base.json'), ('locked', lambda: {'held'}),
                            ('checker_model', lambda path, verdict: str(verdict.get('model') or ''))):
            p = mock.patch.object(S, name, value)
            p.start()
            self.addCleanup(p.stop)

    def write(self, *records):
        self.wide.write_text(''.join(json.dumps(r) + '\n' for r in records))

    def sweep(self, *records, read=True):
        self.write(*records)
        folder, n, parts = S.prepare(out=self.tmp / 'sweep' / 'run')
        if read:
            for k, (a, b) in enumerate(parts, 1):
                (folder / f'p{k}.read.json').write_text(json.dumps({'read': b - a + 1, 'flags': 0}))
        return folder

    def flag(self, folder, name, ids, verdict=None, kind='partner', **more):
        (folder / 'flags' / f'{name}.json').write_text(json.dumps({'pmid': '1', 'ids': ids, 'kind': kind, 'shown': 'x', 'why': 'no  biotin.', **more}))
        if verdict is not None:
            (folder / 'flags' / f'{name}.judge.json').write_text(json.dumps(verdict) if isinstance(verdict, dict) else verdict)

    def rows(self, folder, **kw):
        return [line.split('\t')[0] for line in S.verdicts(folder, **kw)[1]]

    # ----- what is given to read
    def test_only_a_reaction_not_swept_as_it_is_now_is_read(self):
        a, b, c, d = (record('a', 'A → B'), record('b', 'A + H+ → B', written='A → B'), record('c', 'C → D'), record('d'))
        done = {'a': S.key('A → B'), 'b': S.key('A → B'), 'c': S.key('C → E')}
        got = list(S.to_read([a, b, c, d], done))
        # a filled-in equation is the line its source wrote; a record with no reaction is never read
        self.assertEqual([(r['measurement_id'], r['kind']) for r in got], [('c', 'changed')])
        self.assertEqual([(r['measurement_id'], r['kind']) for r in S.to_read([a, d], {})], [('a', 'new')])
        self.assertEqual((got[0]['variant'], got[0]['locations'], len(got[0]['how']), got[0]['row_ids']), ('H1A', ['Table 1'], 420, ['cr']))

    def test_a_held_out_paper_is_never_read(self):
        folder = self.sweep(record('a', 'A → B'), record('h', 'C → D', pm='held'))
        self.assertEqual(list(S.sweep_records(folder)), ['a'])

    def test_a_part_ends_with_a_papers_last_record(self):
        rows = [{'pubmed_id': str(i // 100)} for i in range(S.PART + 130)]  # papers of 100 records
        parts = S.parts_of(rows)
        self.assertEqual(parts[0], [1, 200])
        self.assertEqual((parts[-1][1], sum(b - a + 1 for a, b in parts)), (len(rows), len(rows)))
        self.assertEqual(S.parts_of(rows[:3]), [[1, 3]])

    def test_prepare_says_when_the_state_is_gone_and_refuses_another_export_than_the_builds(self):
        self.write(record('a', 'A → B'))
        with mock.patch('builtins.print') as said:
            S.prepare(out=self.tmp / 'sweep' / 'run')
        self.assertIn('missing or empty', said.call_args_list[0].args[0])
        S.BUILD.write_text(json.dumps({'catlog_wide_sha256': 'another'}))
        self.assertIn('not the export the staged build was made from', S.export_of_build())
        with self.assertRaises(SystemExit):
            S.prepare(out=self.tmp / 'sweep' / 'two', wide=None)

    def test_a_record_flagged_before_and_not_judged_comes_up_again_and_says_so(self):
        folder = self.sweep(record('a', 'A → B'), record('b', 'C → D'))
        self.flag(folder, 'p1-1', ['a'])  # its checker was stopped
        S.done(folder)
        self.assertEqual(sorted(S.swept()), ['b'])
        again = S.prepare(out=self.tmp / 'sweep' / 'again')[0]
        self.assertEqual({i: r.get('flagged_before') for i, r in S.sweep_records(again).items()}, {'a': 'no  biotin.'})

    # ----- the verdicts
    def test_only_a_group_held_wrong_is_withheld(self):
        folder = self.sweep(record('a', 'A → B', rows=['a1', 'a2']), record('b', 'C → D'), record('c', 'E → F'), record('d', 'G → H'),
                            record('e', 'I → J'))
        self.flag(folder, 'p1-1', ['a'], OK, kind='side_activity')
        self.flag(folder, 'p1-2', ['b'], OK, kind=S.SLIP)                      # the source's own line: for the lists
        self.flag(folder, 'p1-3', ['c'], {**OK, 'verdict': 'incomplete'})      # the right reaction, less a compound
        self.flag(folder, 'p1-4', ['d'], {**OK, 'verdict': 'cannot_tell'})     # the paper does not settle it
        self.flag(folder, 'p1-5', ['e'])                                       # no checker
        found, new = S.verdicts(folder)
        self.assertEqual(len(found), 5)
        self.assertEqual([line.split('\t')[0] for line in new], ['a1', 'a2'])
        self.assertIn('another reaction than the one found: no biotin (the reaction sweep of', new[0])
        self.assertIn('flags/p1-1.judge.json', new[0])
        self.assertIn('p1-2', (folder / 'source_slips.txt').read_text())
        self.assertFalse(S.WITHHELD.exists())  # nothing is added without --apply
        self.assertEqual(self.rows(folder, slips=True), ['a1', 'a2', 'br'])  # a slip no list fits

    def test_apply_keeps_the_list_and_writes_a_row_once(self):
        S.WITHHELD.write_text('row_id\tpmid\tchecked\twhy\nold1\t9\t2026-12-23\tan earlier check\n')
        folder = self.sweep(record('a', 'A → B', rows=['a1', 'a2']))
        self.flag(folder, 'p1-1', ['a'], OK)
        self.flag(folder, 'p1-2', ['a'], OK, kind='direction')  # the same record in a second group
        S.verdicts(folder, apply=True)
        self.assertEqual([line.split('\t')[0] for line in S.WITHHELD.read_text().splitlines()], ['row_id', 'old1', 'a1', 'a2'])
        self.assertEqual(S.verdicts(folder, apply=True)[1], [])  # a second run adds nothing

    def test_a_record_is_withheld_only_while_it_shows_the_line_that_was_read(self):
        folder = self.sweep(record('a', 'A → B'), record('b', 'C → D'), record('c', 'E → F', rows=['c1']))
        for name, i in (('p1-1', 'a'), ('p1-2', 'b'), ('p1-3', 'c')):
            self.flag(folder, name, [i], OK)
        # by the time of `verdicts`: a shows another line, b none, and c has another id (its rows stay)
        self.write(record('a', 'A → Z'), record('b'), record('c2', 'E → F', rows=['c1']))
        self.assertEqual(self.rows(folder), ['c1'])
        self.flag(folder, 'p1-4', ['zz'], OK)  # an id that is no record of this sweep
        self.assertEqual(self.rows(folder), ['c1'])

    def test_what_is_not_a_checkers_verdict_counts_as_not_judged(self):
        folder = self.sweep(record('a', 'A → B'), record('b', 'C → D'), record('c', 'E → F'), record('d', 'G → H'), record('e', 'I → J'),
                            record('f', 'K → L'))
        self.flag(folder, 'p1-1', ['a'], {**OK, 'verdict': 'Wrong: both'})                          # not one of the four words
        self.flag(folder, 'p1-2', ['b'], {**OK, 'problem': 'stopped by the safety filter'})         # a stopped checker
        self.flag(folder, 'p1-3', ['c'], {**OK, 'model': 'claude-fable-5-2'})                       # another model
        self.flag(folder, 'p1-4', ['d'], '{"verdict": "wrong", "quote": "an "unescaped" quote"}')   # not JSON
        self.flag(folder, 'p1-5', ['e'], {**OK, 'pmid': '2'})                                       # another paper's
        self.flag(folder, 'p1-6', ['f'], {**OK, 'verdict': ' WRONG '})                              # this one is
        old = time.time() - 60
        self.flag(folder, 'p1-7', ['f'], OK)
        os.utime(folder / 'flags' / 'p1-7.judge.json', (old, old))                                  # an earlier run's verdict
        self.assertEqual(self.rows(folder), ['fr'])
        self.assertEqual([n for n, _, v in S.flags(folder) if v], ['p1-6'])
        S.done(folder)
        self.assertEqual(S.swept(), {})  # none is marked: five have no verdict, one is held wrong

    def test_a_flag_file_that_cannot_be_read_stops_the_command(self):
        folder = self.sweep(record('a', 'A → B'))
        for bad in ('{"pmid": "1", "ids": ["a"', json.dumps({'pmid': '1', 'records': ['a']}), json.dumps({'pmid': '1', 'ids': [{'id': 'a'}]})):
            (folder / 'flags' / 'p1-1.json').write_text(bad)
            for run in (S.verdicts, S.done):
                with self.assertRaises(SystemExit):
                    run(folder)
        self.assertEqual(S.swept(), {})

    # ----- what is marked as swept
    def test_done_marks_the_line_that_was_read_whatever_the_export_shows_by_then(self):
        S.SWEPT.write_text(f"z\t{S.key('P → Q')}\n")  # another sweep's
        folder = self.sweep(record('a', 'A → B'), record('b', 'C + H+ → D', written='C → D'))
        self.write(record('a', 'A → Z'), record('b', 'C + H+ → D', written='C → D'))  # a rebuild or another chat's export since
        S.done(folder)
        self.assertEqual(S.swept(), {'z': S.key('P → Q'), 'a': S.key('A → B'), 'b': S.key('C → D')})
        self.assertEqual([r['measurement_id'] for r in S.to_read(S.stream(), S.swept())], ['a'])  # the new line comes up

    def test_done_never_marks_a_group_held_wrong(self):
        S.SWEPT.write_text(f"a\t{S.key('old')}\n")
        folder = self.sweep(record('a', 'A → B'), record('b', 'C → D'), record('c', 'E → F'))
        self.flag(folder, 'p1-1', ['a'], OK)              # withheld, or its line listed: it shows that line no more
        self.flag(folder, 'p1-2', ['b'], OK, kind=S.SLIP)  # a slip nobody listed yet still shows the line
        S.done(folder)
        self.assertEqual(sorted(S.swept()), ['c'])
        self.assertEqual([r['measurement_id'] for r in S.to_read(S.stream(), S.swept())], ['a', 'b'])

    def test_a_part_counts_as_read_only_when_its_reader_read_all_of_it(self):
        folder = self.sweep(*[record(f'm{i:03}', f'S{i} → P', pm=str(i // 50)) for i in range(S.PART + 50)], read=False)
        parts = json.loads((folder / 'parts.json').read_text())
        self.assertEqual(parts, [[1, S.PART], [S.PART + 1, S.PART + 50]])
        (folder / 'p1.read.json').write_text(json.dumps({'read': S.PART - 30}))  # stopped short
        S.done(folder)
        self.assertEqual(S.swept(), {})
        (folder / 'p1.read.json').write_text(json.dumps({'read': S.PART}))
        S.done(folder)
        self.assertEqual(len(S.swept()), S.PART)  # the second part's reader never finished
        self.assertEqual(S.prepare(out=self.tmp / 'sweep' / 'again')[1], 50)

    # ----- the earlier version's records
    def test_the_earlier_versions_changed_reactions_are_listed_not_read(self):
        S.BUILD.write_text(json.dumps({'v2_papers': ['7']}))
        S.BASE.write_text(json.dumps({'5\t1.1.1.1\t\tethanol\t': {'reaction': 'ethanol → acetaldehyde', 'products_source': 'brenda'},
                                      '7\t1.1.1.1\t\tethanol\t': {'reaction': 'ethanol → acetaldehyde'},  # a paper of ours: not shown
                                      '6\t1.1.1.1\t\tmethanol\t': {'reaction': ''}}))
        self.write(record('a'))
        folder = S.prepare(out=self.tmp / 'sweep' / 'run', check=False)[0]
        lines = (folder / 'earlier_changed.tsv').read_text().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertIn('5 | 1.1.1.1 |  | ethanol | \tethanol → acetaldehyde\tbrenda', lines[1])
        S.done(folder)
        self.assertEqual(S.earlier(S.swept()), [])
        self.assertEqual(S.prepare(out=self.tmp / 'sweep' / 'again', check=False)[1:], (0, []))

    # ----- the command line
    def test_the_command_line(self):
        self.write(record('a', 'A → B'), record('b'), record('c', 'C → D'))
        for bad in (['baseline'], ['done'], ['done', 'x', 'y'], ['verdicts'], ['prepare', 'x'], []):
            with self.assertRaises(SystemExit):
                S.main(bad)
        self.assertEqual(S.swept(), {})
        S.main(['baseline', '--every-reaction-was-read'])
        self.assertEqual(sorted(S.swept()), ['a', 'c'])
        S.SWEPT.unlink()
        folder = self.sweep(record('a', 'A → B', rows=['a1']))
        self.flag(folder, 'p1-1', ['a'], OK)
        S.main(['verdicts', str(folder)])
        self.assertFalse(S.WITHHELD.exists())
        S.main(['verdicts', str(folder), '--apply'])
        self.assertEqual(S.WITHHELD.read_text().splitlines()[1].split('\t')[0], 'a1')
        S.main(['done', str(folder)])
        self.assertEqual(S.swept(), {})

    def test_the_checkers_model_is_the_catalogs(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        import catlog
        self.assertEqual(S.MODEL, catlog.AGENT_MODEL)


if __name__ == '__main__':
    unittest.main()
