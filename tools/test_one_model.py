#!/usr/bin/env python3
"""Offline tests: CatLog reads, checks and audits on one model (catlog.AGENT_MODEL; the owner, 2026-12-08, after 297 of
789 agents of 2026-12-07 had switched partway from Opus 5.5 to Opus 5). Work files an agent wrote on another model, or
after a switch, are never used (off_model: add, audit-record, dbcheck-record), and a paper or check the model refused is
set aside instead of being claimed again or read on another model (refusal, refused, refuse_open, cmd_censored,
dbcheck.refused_tasks): python3 tools/test_one_model.py
Each test runs in its own temporary root (catlog's paths are pointed there); the live folder is never written."""
import contextlib, io, json, os, re, sys, tempfile, time, unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import catlog  # noqa: E402
import dbcheck  # noqa: E402
import dbcompare  # noqa: E402
import provenance_backfill as pb  # noqa: E402

PATHS = ('ROOT', 'WORK', 'TEXTS', 'PAPERS', 'LOG', 'CATALOG', 'REJECTED', 'BOUNDS')
PATCHED = ('agent_model', 'judge', 'finish', 'row_stamp', 'stale', 'paper_text', 'cmd_audited')
OK, SWITCHED, SONNET = catlog.AGENT_MODEL, catlog.AGENT_MODEL + '>claude-opus-5', 'claude-sonnet-5-5'
P1, P2, P3 = '90001001', '90001002', '90001003'
ROW_ID = 'aaaaaaaaaaaaaaaa'


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*a, **k)


def transcript(path, end, prompt=None):
    """An agent transcript whose last assistant record is `end`: 'refusal' (Claude Code's closing refusal error),
    'limit' (the usage limit's API error) or 'done' (a normal answer); prompt: its task text, as the first user message."""
    recs = [{'type': 'user', 'message': {'role': 'user', 'content': prompt}}] if prompt else []
    recs += [{'type': 'assistant', 'message': {'role': 'assistant', 'model': OK, 'stop_reason': 'tool_use', 'content': []}}]
    if end == 'refusal':
        recs += [{'type': 'assistant', 'message': {'role': 'assistant', 'model': OK, 'stop_reason': 'refusal',
                                                   'stop_details': {'type': 'refusal', 'category': 'bio'}, 'content': []}},
                 {'type': 'user', 'message': {'role': 'user', 'content': 'Your response above was stopped'}},
                 {'type': 'assistant', 'isApiErrorMessage': True, 'error': 'invalid_request',
                  'message': {'role': 'assistant', 'model': '<synthetic>', 'stop_reason': 'refusal',
                              'stop_details': {'type': 'refusal', 'category': 'bio'},
                              'content': [{'type': 'text', 'text': "API Error: Opus 5.5's safeguards flagged this session"}]}}]
    elif end == 'limit':
        recs += [{'type': 'assistant', 'isApiErrorMessage': True,
                  'message': {'role': 'assistant', 'model': '<synthetic>', 'stop_reason': 'stop_sequence',
                              'content': [{'type': 'text', 'text': "You've hit your weekly limit"}]}}]
    elif end in ('reported', 'withheld', 'hyphen', 'recovered'):  # refused mid-run, then ended by itself: saying so, or not
        recs += [{'type': 'assistant', 'message': {'role': 'assistant', 'model': OK, 'stop_reason': 'refusal',
                                                   'stop_details': {'type': 'refusal', 'category': 'bio'}, 'content': []}},
                 {'type': 'assistant', 'message': {'role': 'assistant', 'model': OK, 'stop_reason': 'tool_use', 'content': [
                     {'type': 'tool_use', 'name': 'StructuredOutput', 'input': {
                         'rows': 0, 'problem': {'reported': 'Not read: a safety classifier stopped this agent',
                                                'withheld': 'Not read: a safety check withheld the paper text (texts/1.txt)',
                                                'hyphen': 'Safety-filter stop: the reader was halted partway (16616524)'
                                                }.get(end, 'the PDF is missing')}}]}}]
    elif end == 'noted':  # refused, the reply missing from the transcript: only Claude Code's note and the cut results
        recs += [{'type': 'user', 'refusedMessageId': 'msg_x', 'refusalRetry': True,
                  'message': {'role': 'user', 'content': 'Your response above was stopped by a safety classifier'}},
                 {'type': 'attachment', 'attachment': {'type': 'tool_results_cut', 'cause': 'after_refusal'}},
                 {'type': 'assistant', 'message': {'role': 'assistant', 'model': OK, 'stop_reason': 'tool_use', 'content': [
                     {'type': 'tool_use', 'name': 'StructuredOutput', 'input': {
                         'rows': 0, 'problem': 'A safety check withheld the paper text (texts/1.txt)'}}]}}]
    else:
        recs += [{'type': 'assistant', 'message': {'role': 'assistant', 'model': OK, 'stop_reason': 'end_turn', 'content': []}}]
    recs.append({'type': 'attachment', 'attachment': {'type': 'structured_output'}})
    path.write_text(''.join(json.dumps(r) + '\n' for r in recs))


class Base(unittest.TestCase):
    """A temporary CatLog root and helpers; the tests are in the classes below."""

    @classmethod
    def setUpClass(cls):
        cls.saved = {k: getattr(catlog, k) for k in PATHS + PATCHED}
        cls.saved_projects, cls.saved_dbrows = pb.PROJECTS, dbcompare.database_rows

    @classmethod
    def tearDownClass(cls):
        for k, v in cls.saved.items():
            setattr(catlog, k, v)
        pb.PROJECTS, dbcompare.database_rows = cls.saved_projects, cls.saved_dbrows

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name).resolve() / 'catlog'
        catlog.ROOT, catlog.WORK, catlog.TEXTS = root, root / 'work', root / 'texts'
        for k, name in (('PAPERS', 'papers.tsv'), ('LOG', 'log.tsv'), ('CATALOG', 'catalog.jsonl'),
                        ('REJECTED', 'rejected.jsonl'), ('BOUNDS', 'bounds.jsonl')):
            setattr(catlog, k, root / name)
        for d in (catlog.WORK, catlog.TEXTS, root / 'sources'):
            d.mkdir(parents=True)
        for p in (catlog.LOG, catlog.CATALOG, catlog.REJECTED):
            p.write_text('')
        self.papers({P1: 'reading', P2: 'reading'})
        old = time.time() - 600  # texts older than the work files (keep_read)
        for p in (P1, P2, P3):
            (catlog.TEXTS / f'{p}.txt').write_text('paper text')
            os.utime(catlog.TEXTS / f'{p}.txt', (old, old))
        self.models = {}  # work file name -> the model its agent's transcript shows ('' = no transcript)
        catlog.agent_model = lambda path: (self.models.get(Path(path).name, ''), 'agent-x')
        self.judged = []
        catlog.stale = lambda *a: ''
        catlog.paper_text = lambda pmid: 'paper text'
        catlog.row_stamp = lambda *a, **k: {}
        catlog.judge = lambda pmid, rd, vd, text, stamp: (self.judged.append(pmid) or ([], []))
        catlog.finish = lambda *a, **k: None
        pb.PROJECTS = Path(self.tmp.name).resolve() / 'projects'
        catlog._agent_log_files.clear(); catlog._agent_logs.clear()
        dbcompare.database_rows = lambda root, wanted: {}

    def tearDown(self):
        catlog._agent_log_files.clear(); catlog._agent_logs.clear()
        self.tmp.cleanup()

    def papers(self, status):
        with open(catlog.PAPERS, 'w') as fh:
            fh.write('\t'.join(catlog.COLS) + '\n')
            for p, s in status.items():
                fh.write('\t'.join([p, '', '', s, '', '', '', '', '']) + '\n')

    def status(self, p):
        with catlog.Queue(write=False) as q:
            return q.rows[p]['status'], q.rows[p]['note']

    def work(self, name, model=OK, own='', rows=()):
        """A work file, its agent's model (transcript) and the model the agent wrote in it."""
        (catlog.WORK / name).write_text(json.dumps({'rows': list(rows), 'verdicts': [], **({'model': own} if own else {})}))
        self.models[name] = model

    def folder(self):
        return pb.PROJECTS / re.sub(r'[^A-Za-z0-9]', '-', str(catlog.ROOT)) / 'session' / 'subagents'

    def agent(self, label, end, age=0, workflow=True, prompt=None):
        """An agent transcript of this folder's chats with its label (the meta file's description); workflow=False: one
        the Agent tool started (subagents/, not subagents/workflows/)."""
        d = self.folder() / 'workflows' / 'wf_1' if workflow else self.folder()
        d.mkdir(parents=True, exist_ok=True)
        n = len(list(d.glob('agent-*.jsonl')))
        log_p = d / f'agent-a{n}.jsonl'
        transcript(log_p, end, prompt)
        (d / f'agent-a{n}.meta.json').write_text(json.dumps({'description': label}))
        t = time.time() - age
        os.utime(log_p, (t, t))
        return log_p

    def claim(self, p, age=0):
        """The claim record `next` writes (claim_prompts), `age` seconds ago."""
        f = catlog.WORK / f'{p}.prompts.json'
        f.write_text(json.dumps({'claimed': 'x'}))
        t = time.time() - age
        os.utime(f, (t, t))

    def logged(self, event):
        return [f for f in catlog.events() if f[2] == event]

    def add_line(self, p, status):
        with open(catlog.LOG, 'a') as fh:
            fh.write(f'2026-11-01 10:00\t{p}\tadd\tkept=0\tdup=0\trejected=0\tstatus={status}\n')


class OneModel(Base):
    # ---------------------------------------------------------------- off_model
    def test_off_model(self):
        for name, model, own, off in (('a.json', OK, '', False), ('b.json', SWITCHED, '', True), ('c.json', SONNET, '', True),
                                      ('d.json', '', OK, False), ('e.json', '', 'claude-opus-5', True), ('f.json', '', '', False)):
            self.work(name, model, own)
            got = catlog.off_model([catlog.WORK / name])
            self.assertEqual(bool(got), off, name)
            if off:
                self.assertEqual(got[0][1], model or own)

    # ---------------------------------------------------------------- add
    def test_add_reader_switched_reads_again(self):
        self.work(f'{P1}.read.json', SWITCHED)
        self.work(f'{P1}.verify.json')
        quiet(catlog.cmd_add, P1)
        self.assertEqual(self.judged, [])
        self.assertEqual(self.status(P1)[0], 'todo')
        self.assertFalse((catlog.WORK / f'{P1}.read.json').exists())
        self.assertFalse((catlog.WORK / f'{P1}.verify.json').exists())
        self.assertEqual(len(list((catlog.WORK / 'old').glob(f'{P1}.*.json'))), 2)
        off = self.logged('model_off')
        self.assertEqual(len(off), 1)
        self.assertIn(f'{P1}.read.json={SWITCHED}', off[0])
        rr = self.logged('reread')
        self.assertEqual(len(rr), 1)
        self.assertNotIn('no_reader_output', rr[0])  # not counted as a failure

    def test_add_checker_switched_keeps_the_read(self):
        self.work(f'{P1}.read.json')
        self.work(f'{P1}.verify.json', SWITCHED)
        quiet(catlog.cmd_add, P1)
        self.assertEqual(self.judged, [])
        st, note = self.status(P1)
        self.assertEqual(st, 'todo')
        self.assertIn('verify only', note)
        self.assertTrue((catlog.WORK / f'{P1}.read.json').exists())
        self.assertFalse((catlog.WORK / f'{P1}.verify.json').exists())
        self.assertIn('read_kept', self.logged('reread')[0])

    def test_add_sonnet_missed_check_is_off(self):
        self.work(f'{P1}.read.json')
        self.work(f'{P1}.verify.json')
        self.work(f'{P1}.missed.read.json')
        self.work(f'{P1}.missed.verify.json', SONNET)
        quiet(catlog.cmd_add, P1)
        self.assertEqual(self.judged, [])
        self.assertEqual(self.status(P1)[0], 'todo')
        self.assertTrue((catlog.WORK / f'{P1}.read.json').exists())
        for name in ('verify', 'missed.read', 'missed.verify'):
            self.assertFalse((catlog.WORK / f'{P1}.{name}.json').exists(), name)

    def test_add_on_model_is_added(self):
        self.work(f'{P1}.read.json')
        self.work(f'{P1}.verify.json')
        quiet(catlog.cmd_add, P1)
        self.assertEqual(self.judged, [P1])
        self.assertEqual(self.logged('model_off'), [])

    def test_add_own_model_when_no_transcript(self):
        self.work(f'{P1}.read.json', '', 'claude-opus-5')
        self.work(f'{P1}.verify.json', '', OK)
        quiet(catlog.cmd_add, P1)
        self.assertEqual(self.judged, [])
        self.assertEqual(self.status(P1)[0], 'todo')

    def test_censored_pass_off_model_reader_goes_back_to_done(self):
        (catlog.WORK / f'{P1}.prompts.json').write_text(json.dumps({'censored_only': True}))
        self.work(f'{P1}.read.json', SWITCHED)
        self.work(f'{P1}.verify.json')
        quiet(catlog.cmd_add, P1)
        self.assertEqual(self.judged, [])
        self.assertEqual(self.status(P1)[0], 'done')  # the pass is claimed again later, the paper stays done
        self.assertFalse((catlog.WORK / f'{P1}.read.json').exists())

    def test_refused_missed_check_adds_the_checked_read(self):
        self.claim(P1, age=60)
        self.work(f'{P1}.read.json')
        self.work(f'{P1}.verify.json')
        self.work(f'{P1}.missed.read.json', rows=[{'metric': 'kcat'}])
        self.agent(f'verify.missed:{P1}', 'refusal')
        quiet(catlog.cmd_add, P1)
        self.assertEqual(self.judged, [P1])
        self.assertFalse((catlog.WORK / f'{P1}.missed.read.json').exists())
        self.assertEqual(len(self.logged('missed_refused')), 1)

    def test_unverified_missed_values_still_keep_the_paper_open(self):
        self.claim(P1, age=60)
        self.work(f'{P1}.read.json')
        self.work(f'{P1}.verify.json')
        self.work(f'{P1}.missed.read.json', rows=[{'metric': 'kcat'}])
        self.agent(f'verify.missed:{P1}', 'limit')  # stopped by the usage limit: not a refusal
        quiet(catlog.cmd_add, P1)
        self.assertEqual(self.judged, [])
        self.assertTrue((catlog.WORK / f'{P1}.missed.read.json').exists())
        self.assertEqual(len(self.logged('missed_unverified')), 1)

    # ---------------------------------------------------------------- refusals
    def test_refusal_endings(self):
        d = Path(self.tmp.name)
        for end, want in (('refusal', 'bio'), ('reported', 'bio'), ('withheld', 'bio'), ('hyphen', 'bio'), ('noted', ''),
                          ('recovered', None), ('limit', None), ('done', None)):
            p = d / f'{end}.jsonl'
            transcript(p, end)
            self.assertEqual(catlog.refusal(p), want, end)
        self.assertIsNone(catlog.refusal(d / 'missing.jsonl'))

    def test_refused_latest_agent_decides(self):
        self.agent(f'read:{P1}', 'refusal', age=600)
        self.agent(f'read:{P1}', 'limit', age=60)       # a later usage-limit stop: no refusal
        self.agent(f'verify:{P2}', 'refusal', age=60)
        self.agent(f'read:{P2}', 'done', age=600)
        self.agent('read:90009999', 'refusal')          # another paper
        self.agent(f'dbcheck:{P1}', 'refusal')          # another role
        self.assertEqual(catlog.refused([P1, P2]), {P2: 'bio'})
        self.assertEqual(catlog.refused([P1], roles=('dbcheck',)), {P1: 'bio'})
        self.agent(f'verify.missed:{P1}', 'refusal')
        self.assertEqual(catlog.refused([P1]), {P1: 'bio'})

    def test_old_refusal_is_ignored(self):
        self.agent(f'read:{P1}', 'refusal', age=(catlog.REFUSAL_HOURS + 1) * 3600)
        self.assertEqual(catlog.refused([P1]), {})

    def test_refusal_before_the_claim_is_ignored(self):
        self.agent(f'read:{P1}', 'refusal', age=600)  # an earlier claim's reader
        self.claim(P1, age=60)                         # claimed again since (mark todo, then next)
        self.assertEqual(quiet(catlog.refuse_open, [P1]), set())
        self.assertEqual(self.status(P1)[0], 'reading')

    def test_agent_tool_fallback_found_by_its_task(self):
        self.agent(f'Read paper {P1}', 'refusal', workflow=False,
                   prompt=f'Scientific data curation ... Follow /x/catlog-v2/prompts/read.md for PMID {P1}. The paper text is ...')
        self.agent(f'Completeness check {P2}', 'refusal', workflow=False, prompt=f'A completeness audit. One paper: PMID {P2}.')
        self.agent(f'Check paper {P3}', 'refusal', workflow=False, prompt=f'Follow /x/prompts/dbcheck.md for PMID {P3}.')
        self.assertEqual(catlog.refused([P1, P2, P3]), {P1: 'bio'})
        self.assertEqual(catlog.refused([P3], roles=('dbcheck',)), {P3: 'bio'})

    def test_add_all_sets_refused_papers_aside(self):
        self.papers({P1: 'reading', P2: 'reading', P3: 'reading', '90001004': 'reading'})
        for p in (P1, P2, P3):
            self.agent(f'read:{p}', 'refusal')
        self.add_line(P2, 'done')              # read and added before (a re-read): it keeps its values
        self.add_line(P3, 'needs_supplement')  # waiting for its supplement: this was its first real read
        quiet(catlog.cmd_add_all, [P1, P2, P3, '90001004'])
        self.assertEqual(self.status(P1)[0], 'refused')
        self.assertEqual(self.status(P2)[0], 'done')
        self.assertIn('values stay', self.status(P2)[1])
        self.assertEqual(self.status(P3)[0], 'refused')
        # the other one stopped without a refusal: fewer than 3, so it is left for `reread` as before
        self.assertEqual(self.status('90001004')[0], 'reading')
        self.assertEqual(sorted(f[1] for f in self.logged('refused')), [P1, P2, P3])

    def test_add_all_usage_limit_still_requeues(self):
        pm = [P1, P2, P3, '90001004']
        self.papers({p: 'reading' for p in pm})
        self.agent(f'read:{P1}', 'refusal')
        for p in pm[1:]:
            self.agent(f'read:{p}', 'limit')
        quiet(catlog.cmd_add_all, pm)
        self.assertEqual(self.status(P1)[0], 'refused')
        for p in pm[1:]:  # 3 stopped by the usage limit: back to todo, not counted as failures
            self.assertEqual(self.status(p)[0], 'todo', p)
        self.assertEqual([f for f in self.logged('reread') if 'no_reader_output' in f], [])

    def test_censored_pass_refused_is_not_claimed_again(self):
        self.papers({P1: 'done', P2: 'done'})
        (catlog.ROOT / 'sources' / 'censored_reread.txt').write_text(f'{P1}\n{P2}\n')
        self.assertEqual(quiet(catlog.cmd_censored, 1) or self.status(P1)[0], 'reading')
        self.agent(f'read:{P1}', 'refusal', age=-2)  # after the claim
        quiet(catlog.cmd_add_all, [P1])
        self.assertEqual(self.status(P1)[0], 'done')
        quiet(catlog.cmd_censored, 1)
        self.assertEqual(self.status(P1)[0], 'done')     # not claimed again
        self.assertEqual(self.status(P2)[0], 'reading')  # the next one is

    def test_censored_retry_claims_only_papers_refused_before_today(self):
        self.papers({P1: 'done', P2: 'done', P3: 'done'})
        (catlog.ROOT / 'sources' / 'censored_reread.txt').write_text(f'{P1}\n{P2}\n{P3}\n')
        today = catlog.now()  # P1 never tried, P2 refused on an earlier day, P3 refused today
        catlog.LOG.write_text(f'2026-12-12 16:00\t{P2}\tcensored_claim\n2026-12-12 17:00\t{P2}\trefused\tbio\tback_to_done\n'
                              f'{today}\t{P3}\tcensored_claim\n{today}\t{P3}\trefused\tbio\tback_to_done\n')
        quiet(catlog.cmd_censored, 5, True)
        self.assertEqual([self.status(p)[0] for p in (P1, P2, P3)], ['done', 'reading', 'done'])
        self.agent(f'read:{P2}', 'refusal', age=-2)  # refused again: back to done, and not a third time the same day
        quiet(catlog.cmd_add_all, [P2])
        self.assertEqual(self.status(P2)[0], 'done')
        quiet(catlog.cmd_censored, 5, True)
        self.assertEqual([self.status(p)[0] for p in (P1, P2, P3)], ['done', 'done', 'done'])
        quiet(catlog.cmd_censored, 5)  # the ordinary claim still takes only the paper never tried
        self.assertEqual([self.status(p)[0] for p in (P1, P2, P3)], ['reading', 'done', 'done'])

    def test_censored_retry_that_gets_through_is_passed(self):
        self.papers({P1: 'done'})
        (catlog.ROOT / 'sources' / 'censored_reread.txt').write_text(f'{P1}\n')
        catlog.LOG.write_text(f'2026-12-12 16:00\t{P1}\tcensored_claim\n2026-12-12 17:00\t{P1}\trefused\tbio\tback_to_done\n')
        quiet(catlog.cmd_censored, 5, True)
        self.assertEqual(self.status(P1)[0], 'reading')
        catlog.log(P1, 'add', 'kept=0', 'bounds=2', 'status=done')
        self.papers({P1: 'done'})
        for retry in (True, False):
            quiet(catlog.cmd_censored, 5, retry)
            self.assertEqual(self.status(P1)[0], 'done')

    # ---------------------------------------------------------------- the catalog read in pieces (add, catalog_lock)
    def test_catalog_read_in_pieces(self):
        rows = [{'row_id': f'{i:016x}', 'pmid': str(90001001 + i % 3), 'enzyme': 'β-γ ' * (i % 5), 'verify_note': f'see {P1}'}
                for i in range(60)]
        text = ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows).encode()
        catlog.CATALOG.write_bytes(text)
        for size in (1, 7, 100, 4096, len(text), len(text) + 1):  # borders inside a line, a character, at a line's end
            parts = list(catlog.pieces(catlog.CATALOG, size))
            self.assertEqual(b''.join(parts), text)
            self.assertTrue(all(p.endswith(b'\n') for p in parts))
        self.assertEqual(catlog.row_ids(catlog.CATALOG), [r['row_id'] for r in rows])
        for p in (P1, P2, '9000100'):  # another paper's row can hold the same digits
            self.assertEqual(list(catlog.paper_rows(catlog.CATALOG, p)), [r for r in rows if r['pmid'] == p])

    def test_lock_cuts_off_half_a_line_and_nothing_else(self):
        whole = '{"row_id": "aaaaaaaaaaaaaaaa", "pmid": "1"}\n{"row_id": "bbbbbbbbbbbbbbbb", "pmid": "2"}\n'
        for rest in ('', '{"row_id": "cccc', 'x'):
            catlog.CATALOG.write_text(whole + rest); catlog.LOG.write_text('')
            with catlog.catalog_lock() as ids:
                self.assertEqual(ids, {'a' * 16, 'b' * 16})
            self.assertEqual(catlog.CATALOG.read_text(), whole)
            self.assertEqual(len(self.logged('repaired')), 1 if rest else 0)
        catlog.CATALOG.write_text('{"row_id": "cut in the first li')  # not one whole line
        with catlog.catalog_lock() as ids:
            self.assertEqual(ids, set())
        self.assertEqual(catlog.CATALOG.read_text(), '')

    # ---------------------------------------------------------------- audit-record
    def test_audit_record_skips_off_model_auditor(self):
        calls = []
        catlog.cmd_audited = lambda rid, verdict, why, targeted=False: calls.append((rid, verdict))
        good, bad = catlog.WORK / 'audit_aaaa.json', catlog.WORK / 'audit_bbbb.json'
        for p in (good, bad):
            p.write_text(json.dumps({'verdicts': [{'row_id': p.stem[6:], 'verdict': 'keep', 'reason': 'ok'}]}))
        self.models = {good.name: OK, bad.name: SWITCHED}
        quiet(catlog.cmd_audit_record, str(good), str(bad))
        self.assertEqual(calls, [('aaaa', 'keep')])
        self.assertFalse(bad.exists())
        self.assertEqual(len(list((catlog.WORK / 'old').glob('audit_bbbb.off_model.*.json'))), 1)
        self.assertEqual(len(self.logged('off_model_audit')), 1)
        self.assertEqual([f for f in catlog.events() if f[2].startswith('audit_')], [])  # never read as a verdict

    # ---------------------------------------------------------------- dbcheck
    def test_dbcheck_record_skips_off_model_agent(self):
        v = catlog.WORK / f'dbcheck_{P1}.json'
        v.write_text(json.dumps({'pmid': P1, 'verdicts': []}))
        (catlog.WORK / f'dbcheck_{P1}.task.json').write_text('{}')
        self.models = {v.name: SWITCHED}
        quiet(dbcheck.record, catlog, [str(v)])
        self.assertFalse(v.exists())
        self.assertTrue((catlog.WORK / f'dbcheck_{P1}.task.json').exists())  # asked again
        self.assertEqual(len(self.logged('dbcheck_off_model')), 1)
        self.assertEqual(self.logged('dbcheck'), [])

    def test_refused_check_is_set_aside_and_not_asked_again(self):
        for p in (P1, P2):
            (catlog.WORK / f'dbcheck_{p}.task.json').write_text('{}')
            (catlog.WORK / f'dbcheck_{p}.claim').write_text('2026-12-08 10:00\t1\n')
            t = time.time() - 60
            os.utime(catlog.WORK / f'dbcheck_{p}.claim', (t, t))
        self.agent(f'dbcheck:{P1}', 'refusal')
        self.agent(f'dbcheck:{P2}', 'limit')
        quiet(dbcheck.record, catlog, [])
        self.assertFalse((catlog.WORK / f'dbcheck_{P1}.task.json').exists())
        self.assertFalse((catlog.WORK / f'dbcheck_{P1}.claim').exists())
        self.assertTrue((catlog.WORK / f'dbcheck_{P2}.task.json').exists())  # a usage-limit stop: asked again later
        self.assertEqual([f[1] for f in self.logged('dbcheck_refused')], [P1])
        out = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(out):
            self.assertEqual(dbcheck.dbdiff(catlog, [P1]), [])
        self.assertIn('refused', out.getvalue())

    def test_earlier_refused_check_does_not_count_for_a_new_claim(self):
        (catlog.WORK / f'dbcheck_{P1}.task.json').write_text('{}')
        self.agent(f'dbcheck:{P1}', 'refusal', age=600)
        (catlog.WORK / f'dbcheck_{P1}.claim').write_text('2026-12-08 10:00\t1\n')  # claimed since
        quiet(dbcheck.record, catlog, [])
        self.assertTrue((catlog.WORK / f'dbcheck_{P1}.task.json').exists())
        self.assertEqual(self.logged('dbcheck_refused'), [])


class RealTranscripts(Base):
    """The verdict files of auditors and database checks, matched to their agents by the real transcript scan
    (catlog.agent_model, provenance_backfill), not a stub: a switched agent's file is refused."""

    def setUp(self):
        super().setUp()
        catlog.agent_model = self.saved['agent_model']

    def written(self, name, models):
        """work/<name> written at t by an agent whose calls ran on `models` in turn (the last call the Write)."""
        t = time.time() - 300
        path = catlog.WORK / name
        path.write_text(json.dumps({'pmid': P1, 'verdicts': [{'row_id': ROW_ID, 'verdict': 'keep', 'reason': 'ok'}]}))
        os.utime(path, (t, t))
        d = self.folder()
        d.mkdir(parents=True, exist_ok=True)
        iso = lambda x: time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(x)) + '.000Z'
        lines = [{'type': 'user', 'timestamp': iso(t - 60), 'agentId': 'w1', 'message': {'role': 'user', 'content': f'Write {path}'}}]
        for k, m in enumerate(models):
            last = k == len(models) - 1
            at = t - 1 if last else t - 50 + k
            call = {'type': 'tool_use', 'id': f'toolu_w1{k}', 'name': 'Write' if last else 'Read',
                    'input': {'file_path': str(path), 'content': '{}'} if last else {'file_path': str(catlog.TEXTS / 'x.txt')}}
            lines += [{'type': 'assistant', 'timestamp': iso(at), 'message': {'model': m, 'content': [call]}},
                      {'type': 'user', 'timestamp': iso(at + 2), 'message': {'content': [
                          {'type': 'tool_result', 'tool_use_id': call['id'], 'content': 'ok'}]}}]
        log_p = d / f'agent-w{len(list(d.glob("agent-*.jsonl")))}.jsonl'
        log_p.write_text('\n'.join(json.dumps(x) for x in lines) + '\n')
        os.utime(log_p, (t + 5, t + 5))
        return path

    def test_switched_auditor_found_and_refused(self):
        calls = []
        catlog.cmd_audited = lambda rid, verdict, why, targeted=False: calls.append(rid)
        f = self.written(f'audit_{ROW_ID}.json', [OK, 'claude-opus-5'])
        self.assertEqual(catlog.agent_model(f)[0], SWITCHED)
        quiet(catlog.cmd_audit_record, str(f))
        self.assertEqual(calls, [])
        self.assertEqual(len(self.logged('off_model_audit')), 1)

    def test_auditor_on_the_model_is_recorded(self):
        calls = []
        catlog.cmd_audited = lambda rid, verdict, why, targeted=False: calls.append(rid)
        f = self.written(f'audit_{ROW_ID}.json', [OK, OK])
        quiet(catlog.cmd_audit_record, str(f))
        self.assertEqual(calls, [ROW_ID])

    def test_switched_database_check_found_and_refused(self):
        (catlog.WORK / f'dbcheck_{P1}.task.json').write_text('{}')
        f = self.written(f'dbcheck_{P1}.json', [OK, 'claude-opus-5'])
        self.assertEqual(catlog.agent_model(f)[0], SWITCHED)
        quiet(dbcheck.record, catlog, [str(f)])
        self.assertFalse(f.exists())
        self.assertEqual(len(self.logged('dbcheck_off_model')), 1)


if __name__ == '__main__':
    unittest.main(verbosity=1)
