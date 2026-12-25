#!/usr/bin/env python3
"""Offline tests of what a paper says its enzyme makes (a row's `product` and `product_quote`, prompts/read.md and
verify.md): `add` keeps it in paper_products.jsonl (catlog.append_products), one line per enzyme, organism, variant,
substrate, cosubstrate and product of the paper's accepted values, only when the quote is in the paper's text, under the
stored row's names, never for a value no activity was found for, and the value rows
(catalog.jsonl, bounds.jsonl, rejected.jsonl) are the same with and without it; and of recording a products-only pass
(tools/products_pass.py, `products-record`): python3 tools/test_paper_products.py
Each test runs in its own temporary root (catlog's paths are pointed there); the live folder is never written."""
import contextlib, hashlib, io, json, os, sys, tempfile, time, unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import catlog  # noqa: E402
import products_pass  # noqa: E402

PATHS = ('ROOT', 'PAPERS', 'CATALOG', 'REJECTED', 'BOUNDS', 'LABEL_DROPS', 'LOG', 'TEXTS', 'WORK', 'now')
PROMPTS = catlog.ROOT / 'prompts'
PMID = '90003001'
TEXT = ('LdhA oxidizes L-lactate to pyruvate, and the NADH formed was followed at 340 nm. Table 1. LdhA wild type | '
        'L-lactate | Km 1.5 mM | kcat 12.3 s-1. LdhA H195A | L-lactate | kcat ND. ND, not detected.')
KM = {'enzyme': 'LdhA', 'organism': 'Escherichia coli', 'variant': 'wild type', 'substrate': 'L-lactate',
      'cosubstrate': 'NAD+', 'metric': 'Km', 'raw_value': '1.5', 'raw_unit': 'mM', 'location': 'Table 1',
      'quote': 'LdhA wild type | L-lactate | Km 1.5 mM'}
KCAT = {**KM, 'metric': 'kcat', 'raw_value': '12.3', 'raw_unit': 's-1', 'quote': 'kcat 12.3 s-1'}
ND = {**KM, 'variant': 'H195A', 'metric': 'kcat', 'raw_value': 'ND', 'raw_unit': 's-1', 'censored': 'not_detected',
      'quote': 'LdhA H195A | L-lactate | kcat ND'}
MADE = {'product': 'pyruvate; NADH', 'product_quote': 'LdhA oxidizes L-lactate to pyruvate, and the NADH formed'}
EMPTY = {'product': '', 'product_quote': ''}


class Prompts(unittest.TestCase):
    def test_both_prompts_name_the_fields(self):
        read, verify = ((PROMPTS / f).read_text() for f in ('read.md', 'verify.md'))
        row = json.loads(read.split('## Each row')[1].split('```json')[1].split('```')[0])  # the row a reader copies
        for f in catlog.PRODUCT_FIELDS:
            self.assertEqual(row[f], '')
            self.assertIn(f'`{f}`', read)
            self.assertIn(f'`{f}`', verify)


class Add(unittest.TestCase):
    def setUp(self):
        self.saved = {k: getattr(catlog, k) for k in PATHS}
        self.tmp = tempfile.TemporaryDirectory()
        self.root()

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(catlog, k, v)
        self.tmp.cleanup()

    def root(self):
        """A new CatLog folder holding one paper in `reading`, its text older than any work file."""
        root = catlog.ROOT = Path(tempfile.mkdtemp(dir=self.tmp.name)).resolve()
        for k, name in (('PAPERS', 'papers.tsv'), ('CATALOG', 'catalog.jsonl'), ('REJECTED', 'rejected.jsonl'),
                        ('BOUNDS', 'bounds.jsonl'), ('LABEL_DROPS', 'organism_label_drops.tsv'), ('LOG', 'log.tsv'),
                        ('TEXTS', 'texts'), ('WORK', 'work')):
            setattr(catlog, k, root / name)
        catlog.now = lambda: '2026-12-22 15:00'
        catlog.TEXTS.mkdir(); catlog.WORK.mkdir()
        catlog.PAPERS.write_text('\t'.join(catlog.COLS) + f'\n{PMID}\t10.1/x\tLdhA\treading\t\t\t\t\t\n')
        (catlog.TEXTS / f'{PMID}.txt').write_text(TEXT)
        os.utime(catlog.TEXTS / f'{PMID}.txt', (time.time() - 600,) * 2)

    def add(self, *rows, **verdicts):
        """`add` the paper with these rows: every one confirmed, except row N where rowN=(verdict, fix) says otherwise."""
        said = [verdicts.get(f'row{i}', ('confirm', {})) for i in range(len(rows))]
        read = {'pmid': PMID, 'doi': '10.1/x', 'title': 'LdhA', 'model': catlog.AGENT_MODEL, 'note': '', 'rows': rows}
        ver = {'pmid': PMID, 'model': catlog.AGENT_MODEL, 'missed_count': 0, 'reason_if_empty': '', 'verdicts': [
            {'i': i, 'metric': r['metric'], 'raw_value': r['raw_value'], 'verdict': v, 'reason': 'Table 1', 'fix': fix}
            for i, (r, (v, fix)) in enumerate(zip(rows, said))]}
        for name, d in (('read', read), ('verify', ver)):
            (catlog.WORK / f'{PMID}.{name}.json').write_text(json.dumps(d))
        with contextlib.redirect_stdout(io.StringIO()):
            catlog.cmd_add(PMID)

    def lines(self, name):
        p = catlog.ROOT / name
        return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []

    def products(self):
        return self.lines(catlog.PRODUCTS)

    def unquoted(self):
        return [f[3:] for f in catlog.events() if f[2] == 'product_quote_not_in_paper']

    def test_one_line_however_many_values_share_it(self):
        self.add({**KM, **MADE}, {**KCAT, **MADE})
        self.assertEqual(self.products(), [{
            'pmid': PMID, 'enzyme': 'LdhA', 'organism': 'Escherichia coli', 'variant': 'wild type', 'substrate': 'L-lactate',
            'cosubstrate': 'NAD+', 'product': MADE['product'], 'quote': MADE['product_quote'], 'value_location': 'Table 1',
            'read_by': 'reader',
            'reader_model': catlog.AGENT_MODEL, 'verifier_model': catlog.AGENT_MODEL, 'read_prompt': '',
            'verify_prompt': '', 'task_prompt': '', 'pipeline_commit': '', 'added': '2026-12-22 15:00'}])
        self.assertEqual(self.unquoted(), [])

    def test_another_substrate_or_product_is_another_line(self):
        self.add({**KM, **MADE}, {**KCAT, **MADE, 'product': 'pyruvate'}, {**KCAT, **MADE, 'substrate': 'D-lactate'})
        self.assertEqual([(x['substrate'], x['product']) for x in self.products()],
                         [('L-lactate', 'pyruvate; NADH'), ('L-lactate', 'pyruvate'), ('D-lactate', 'pyruvate; NADH')])

    def test_a_mutant_and_another_organism_are_their_own_lines(self):
        # 17557809: a mutant of the 1,8-cineole synthase makes sabinene and limonene, which the wild type does not
        self.add({**KM, **MADE}, {**KCAT, **MADE, 'variant': 'N338I', 'product': 'pyruvate'},
                 {**KCAT, **MADE, 'organism': 'Homo sapiens'})
        self.assertEqual([(x['variant'], x['organism'], x['product']) for x in self.products()],
                         [('wild type', 'Escherichia coli', 'pyruvate; NADH'), ('N338I', 'Escherichia coli', 'pyruvate'),
                          ('wild type', 'Homo sapiens', 'pyruvate; NADH')])

    def test_a_reworded_copy_brings_its_product_under_the_stored_names(self):
        self.add(KM)
        self.add({**KM, **MADE, 'enzyme': 'lactate dehydrogenase LdhA', 'location': 'Table 1, wild type'})
        self.assertEqual(len(self.lines('catalog.jsonl')), 1)  # a copy of the stored value, worded otherwise
        self.assertEqual([x['enzyme'] for x in self.products()], ['LdhA'])

    def test_a_value_no_activity_was_found_for_brings_none(self):
        self.add({**ND, **MADE})
        self.assertEqual((len(self.lines('bounds.jsonl')), self.products(), self.unquoted()), (1, [], []))

    def test_a_quote_that_is_not_in_the_paper_is_logged_and_not_stored(self):
        for quote in ('LdhA reduces pyruvate to L-lactate', ''):
            with self.subTest(quote=quote):
                self.root()
                self.add({**KM, **MADE, 'product_quote': quote}, {**KCAT, **MADE, 'product_quote': quote})
                self.assertEqual(self.products(), [])
                self.assertEqual(self.unquoted(), [['LdhA', 'L-lactate', MADE['product'], quote]])  # once, not per value
                self.assertEqual(len(self.lines('catalog.jsonl')), 2)  # the values stand
        self.root()
        self.add({**KM, **MADE, 'product_quote': 'as above'}, {**KCAT, **MADE})  # one value's quote is there
        self.assertEqual(([x['quote'] for x in self.products()], self.unquoted()), ([MADE['product_quote']], []))

    def test_a_rejected_value_brings_no_product(self):
        self.add({**KM, **MADE}, {**KCAT, **MADE, 'raw_value': '99'}, row0=('reject', {}))  # its verifier; the code check
        self.assertEqual((len(self.lines('rejected.jsonl')), self.products(), self.unquoted()), (2, [], []))
        self.root()
        self.add(KM)
        self.add({**KM, **MADE, 'raw_unit': 'µM'})  # refused by append_rows: the slot holds another value
        self.assertEqual((len(self.lines('rejected.jsonl')), self.products()), (1, []))

    def test_added_again(self):
        self.add(KM, ND)  # read before the fields existed
        self.assertEqual(self.products(), [])
        self.add({**KM, **MADE}, ND)  # read again: the value is a copy of the accepted one, its product is new
        self.assertEqual(len(self.products()), 1)
        before = (catlog.ROOT / catlog.PRODUCTS).read_text()
        self.add({**KM, **MADE}, ND)
        self.add({**KM, **MADE, 'product': 'Pyruvate;  NADH'}, ND)  # another spelling only
        self.assertEqual((catlog.ROOT / catlog.PRODUCTS).read_text(), before)
        self.assertEqual((len(self.lines('catalog.jsonl')), len(self.lines('bounds.jsonl'))), (1, 1))

    def test_the_value_rows_are_the_same_with_and_without(self):
        bad = {**KCAT, 'raw_value': '99'}  # refused: not in its quote
        files = lambda: [(catlog.ROOT / f'{n}.jsonl').read_text() for n in ('catalog', 'bounds', 'rejected')]
        self.add(KM, KCAT, ND, bad)
        old = files()
        self.assertFalse((catlog.ROOT / catlog.PRODUCTS).exists())  # no product: nothing written, nothing logged
        self.assertEqual(self.unquoted(), [])
        for extra in (EMPTY, MADE):
            with self.subTest(extra=extra):
                self.root()
                self.add(*({**r, **extra} for r in (KM, KCAT, ND, bad)))
                self.assertEqual(files(), old)
                self.assertEqual(len(self.products()), int(extra is MADE))

    def test_the_verifier_empties_a_product_its_quote_does_not_say(self):
        self.add({**KM, **MADE}, row0=('fix', EMPTY))
        self.assertEqual((self.products(), self.unquoted()), ([], []))
        self.assertNotIn('corrected', self.lines('catalog.jsonl')[0])  # nothing of the value was corrected

    def test_a_cut_off_last_line_is_dropped(self):
        self.add({**KM, **MADE})
        with open(catlog.ROOT / catlog.PRODUCTS, 'a') as fh:
            fh.write(json.dumps({'pmid': PMID, 'enzyme': 'LdhA'})[:-5])  # a write killed half-way
        self.add({**KM, **MADE}, {**KCAT, **MADE, 'product': 'pyruvate'})
        self.assertEqual([x['product'] for x in self.products()], ['pyruvate; NADH', 'pyruvate'])


MODEL = 'claude-opus-9-9'  # the pass's own model, not catlog.AGENT_MODEL
QUOTE = MADE['product_quote']


def claim(n, product='pyruvate; NADH', **k):
    """A reader's row of a pass."""
    return {'n': n, 'groups': ['g1'], 'variants': 'all', 'product': product, 'product_full_name': '', 'product_quote': QUOTE,
            'quote_location': 'Results', 'substrate_converted': True, 'why_empty': '', 'note': '', **k}


class Pass(unittest.TestCase):
    """Two groups: g1 LdhA (wild type: rows a1, a2; H195A: a3) and g2 LdhB (b1)."""
    tearDown, root, lines, products = Add.tearDown, Add.root, Add.lines, Add.products

    def setUp(self):
        Add.setUp(self)
        catlog.CATALOG.write_text('')
        self.logs, saved = {}, catlog.agent_model  # work file name -> the model its agent's log shows
        self.addCleanup(setattr, catlog, 'agent_model', saved)
        catlog.agent_model = lambda p: (self.logs.get(p.name, ''), '')
        self.folder = catlog.WORK / 'pass'
        (self.folder / 'maps').mkdir(parents=True)
        for f in ('r.md', 'c.md'):
            (self.folder / f).write_text(f'instructions {f}')
            os.utime(self.folder / f, (time.time() - 60,) * 2)
        self.about(model=MODEL)

    def about(self, **k):
        (self.folder / 'pass.json').write_text(json.dumps({'read': 'r.md', 'check': 'c.md', **k}))

    def paper(self, *rows, pmid=PMID, missed=(), models=(MODEL, MODEL), problem='', **verdicts):
        """A paper of the pass: its catalog rows, its map, and its two files, every row confirmed unless rowN says
        otherwise: (verdict, fixed)."""
        (catlog.TEXTS / f'{pmid}.txt').write_text(TEXT)
        lb = {**KM, 'enzyme': 'LdhB'}
        with open(catlog.CATALOG, 'a') as f:
            for i, r in (('a1', KM), ('a2', KCAT), ('a3', {**KM, 'variant': 'H195A'}), ('b1', lb)):
                f.write(json.dumps({'row_id': i + pmid, 'pmid': pmid, **r}) + '\n')
        (self.folder / 'maps' / f'{pmid}.groups.json').write_text(json.dumps({
            'g1': {'rows': {'wild type': [f'a1{pmid}', f'a2{pmid}'], 'H195A': [f'a3{pmid}']}},
            'g2': {'rows': {'wild type': [f'b1{pmid}']}}}))
        said = [(r, *verdicts.get(f'row{r["n"]}', ('confirm', {}))) for r in rows if r['product']]
        read = {'pmid': pmid, 'model': models[0], 'problem': problem, 'note': '', 'rows': rows}
        check = {'pmid': pmid, 'model': models[1], 'problem': '', 'note': '', 'missed': list(missed), 'verdicts': [
            {'n': r['n'], 'product': r['product'], 'verdict': v, 'fixed': fixed, 'reason': ''} for r, v, fixed in said]}
        for name, d in (('read', read), ('verify', check)):
            (self.folder / f'{pmid}.{name}.json').write_text(json.dumps(d))

    def record(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            products_pass.record(catlog, [str(self.folder), *args])
        return out.getvalue()

    def made(self):
        return [(x['enzyme'], x['variant'], x['product']) for x in self.products()]

    def logged(self):
        return [f[1:] for f in catlog.events()]

    def test_a_confirmed_row_is_recorded_under_the_catalogs_names(self):
        self.paper(claim(1, product_full_name='pyruvate; reduced NAD', variants=['wild type']), claim(2, '', groups=['g2']))
        self.record()
        h = [hashlib.sha256(f'instructions {f}'.encode()).hexdigest()[:12] for f in ('r.md', 'c.md')]
        self.assertEqual(self.products(), [{
            'pmid': PMID, 'enzyme': 'LdhA', 'organism': 'Escherichia coli', 'variant': 'wild type', 'substrate': 'L-lactate',
            'cosubstrate': 'NAD+', 'product': 'pyruvate; NADH', 'quote': QUOTE, 'value_location': 'Table 1',
            'product_full_name': 'pyruvate; reduced NAD', 'quote_location': 'Results',
            'read_by': 'products pass', 'reader_model': MODEL, 'verifier_model': MODEL, 'read_prompt': h[0],
            'verify_prompt': h[1], 'task_prompt': '', 'pipeline_commit': '', 'added': '2026-12-22 15:00'}])
        self.assertEqual((catlog.WORK / 'prompts' / f'{h[0]}.md').read_text(), 'instructions r.md')
        self.assertEqual(self.logged(), [[PMID, 'products_pass', 'pass', 'new=1', 'dup=0', 'quote_lost=0', 'left_out=0',
                                          'rows_gone=0', f'model={MODEL}']])

    def test_the_checkers_verdict_decides(self):
        self.paper(claim(1), claim(2, groups=['g2']), claim(3, 'lactate'), claim(4, 'water'), claim(5, 'acid', groups=['g9']),
                   missed=[claim(0, 'NADPH')], row1=('fix', {'product': 'pyruvate', 'substrate_converted': False}),
                   row2=('empty', {}), row3=('unsure', {}))
        check = json.loads((self.folder / f'{PMID}.verify.json').read_text())
        check['verdicts'][3]['product'] = 'another'  # the verdict is on another row's product
        (self.folder / f'{PMID}.verify.json').write_text(json.dumps(check))
        self.record()
        self.assertEqual(self.made(), [('LdhA', 'wild type', 'pyruvate'), ('LdhA', 'H195A', 'pyruvate')])
        self.assertEqual({x['substrate_converted'] for x in self.products()}, {False})

    def test_a_quote_that_is_not_in_the_paper_is_logged_not_stored(self):
        self.paper(claim(1, product_quote='LdhA reduces pyruvate'), claim(2, product_quote=''))
        self.record()
        self.assertEqual((self.products(), self.logged()[0][3:6]), ([], ['new=0', 'dup=0', 'quote_lost=2']))

    def test_a_value_dropped_since_brings_none(self):
        self.paper(claim(1))
        catlog.CATALOG.write_text(''.join(l + '\n' for l in catlog.CATALOG.read_text().splitlines() if '"a3' not in l))
        self.record()
        self.assertEqual((self.made(), self.logged()[0][7]), ([('LdhA', 'wild type', 'pyruvate; NADH')], 'rows_gone=1'))

    def test_only_the_passes_own_model(self):
        for log, own in ({f'{PMID}.verify.json': f'{MODEL}>claude-opus-5'}, (MODEL, MODEL)), ({}, (MODEL, 'claude-opus-5')), \
                ({}, ('', MODEL)):  # the agent's log says it switched; no log, and the file names another model, or none
            with self.subTest(log=log, own=own):
                catlog.CATALOG.write_text(''); catlog.LOG.unlink(missing_ok=True)
                self.logs = log
                self.paper(claim(1), models=own)
                self.record(); self.record()
                self.assertEqual((self.products(), [x[1] for x in self.logged()]), ([], ['products_model_off']))
        self.logs = {f'{PMID}.{x}.json': MODEL for x in ('read', 'verify')}  # what the log shows stands
        self.record()
        self.assertEqual({(x['reader_model'], x['verifier_model']) for x in self.products()}, {(MODEL, MODEL)})

    def test_a_folder_that_names_no_model_is_refused(self):
        self.paper(claim(1))
        for change in (lambda: self.about(), lambda: (self.folder / 'pass.json').unlink()):
            change()
            with self.assertRaises(SystemExit):
                self.record()
            self.assertEqual((self.products(), self.logged()), ([], []))

    def test_papers_not_ready_or_held_out(self):
        self.paper(claim(1), problem='wrong paper')
        self.paper(claim(1), pmid='90003002')
        (self.folder / '90003002.verify.json').unlink()
        self.paper(claim(1), pmid='90003003')
        (catlog.ROOT / 'sources').mkdir()
        (catlog.ROOT / 'sources' / 'holdout_locked.txt').write_text('90003003\n')
        self.record()
        self.assertEqual((self.products(), self.logged()), ([], []))

    def test_a_second_run_adds_nothing(self):
        self.paper(claim(1)); self.paper(claim(1, ''), pmid='90003002')  # nothing found there: logged all the same
        self.record()
        files = lambda: ((catlog.ROOT / catlog.PRODUCTS).read_bytes(), catlog.LOG.read_bytes())
        before = files()
        self.assertEqual([x[:2] for x in self.logged()], [[PMID, 'products_pass'], ['90003002', 'products_pass']])
        self.record()
        self.assertEqual(files(), before)

    def test_a_dry_run_writes_nothing(self):
        self.paper(claim(1)); self.paper(claim(1), pmid='90003002', models=('', ''))
        files = lambda: {p: p.read_bytes() for p in catlog.ROOT.rglob('*') if p.is_file()}
        before = files()
        self.assertIn('new 2 in 1 papers', self.record('--dry'))
        self.assertEqual(files(), before)

    def test_a_paper_without_a_pmid(self):
        self.paper(claim(1, groups=['g2']), pmid='NP53A1EB2C')
        self.record()
        self.assertEqual([(x['pmid'], x['enzyme']) for x in self.products()], [('NP53A1EB2C', 'LdhB')])

    def test_what_the_audit_found_wrong_is_left_out(self):
        self.paper(claim(1, groups=['g1', 'g2']), claim(2, 'pyruvate'))
        (self.folder / 'left_out.tsv').write_text(
            f'{products_pass.HEADER}\n{PMID}\tg1\tH195A\tpyruvate; NADH\twild type only\n'
            f'{PMID}\tg2\t\tPyruvate; NADH\tanother enzyme\n{PMID}\tg2\t\twater\ta slip\n')
        self.assertIn(f'no row of the pass for {PMID} g2 water', self.record())
        self.assertEqual(self.made(), [('LdhA', 'wild type', 'pyruvate; NADH'), ('LdhA', 'wild type', 'pyruvate'),
                                       ('LdhA', 'H195A', 'pyruvate')])
        self.assertIn('left_out=1', self.logged()[0])

    def test_a_list_of_what_to_leave_out_without_its_header_is_refused(self):
        self.paper(claim(1))
        self.assertIn('no left_out.tsv', self.record('--dry'))
        for text in (f'{PMID}\tg1\t\tpyruvate; NADH\twrong\n', ''):
            (self.folder / 'left_out.tsv').write_text(text)
            with self.assertRaises(SystemExit):
                self.record()
        self.assertEqual((self.products(), self.logged()), ([], []))

    def test_the_audit_says_what_a_product_is_made_from(self):
        rows = [claim(1, 'pyruvate'), claim(2, 'NADH'), claim(3, 'H+'), claim(4, 'water', substrate_converted=False),
                claim(5, 'acid', groups=['g2']), claim(6, 'lactate')]
        self.paper(*rows, row6=('fix', {'groups': ['g2'], 'product': 'CO2'}))
        self.record('--dry')
        (self.folder / 'audit' / 'maps').mkdir(parents=True)
        kinds = {1: 'from_substrate', 2: 'from_cosubstrate', 3: 'unspecific', 6: 'leaving_group'}  # 5: not asked
        (self.folder / 'audit' / 'maps' / f'{PMID}.claims.json').write_text(json.dumps({'claims': {
            str(r['n']): {k: r[k] for k in ('groups', 'variants', 'product')} for r in rows[:4]}
            | {'6': {'groups': ['g2'], 'variants': 'all', 'product': 'CO2'}}}))  # the row as the checker corrected it
        (self.folder / 'audit' / f'{PMID}.audit.json').write_text(json.dumps(
            {'claims': [{'c': c, 'verdict': 'right', 'kind': k} for c, k in kinds.items()]}))
        self.record()
        self.assertEqual({x['product']: x.get('substrate_converted') for x in self.products()}, {
            'pyruvate': True, 'NADH': False, 'H+': None, 'water': False, 'acid': None, 'CO2': True})

    def test_a_readers_remark_on_the_file_is_no_place_in_the_paper(self):
        for n, (written, _) in enumerate(cases := (
                ("Results, legend of Eq. 1 (page 533; text layer reads 'Pl' for P1, extra spaces collapsed)", 'Results, legend of Eq. 1 (page 533)'),
                ('Results, first paragraph (text lines 139-141)', 'Results, first paragraph'),
                ("Introduction (two-column text; sentence reads 'First, it is formed.')", 'Introduction'),
                ('Methods (sentence running from page 558 to 559)',) * 2, ('Results (Figure 4), text after Scheme 2',) * 2)):
            self.paper(claim(1, quote_location=written), pmid=f'9000400{n}')
        self.record()
        self.assertEqual([x['quote_location'] for x in self.products() if x['variant'] == 'H195A'], [kept for _, kept in cases])


if __name__ == '__main__':
    unittest.main()
