"""Extended Data Table 1: EnzyExtract's nine runs against the curation (a table in two blocks).

Built on 16 November 2026 as Extended Data 9 from the registered scoring. Rebuilt on 20 November 2026 from the scoring
corrected after the result, and renamed (the consistency read of that day, findings N2, R2, S2 and S3,
writing/research/final_consistency_20261120/CONFIRMED.md): Extended Data is numbered by first citation, tables counted
apart, so this table is Extended Data Table 1; and its papers are "unread", never "held-out" (BRIEF.md's Words).

The second stage of the test on unread papers (paper/evidence/locked_test_20261109/STAGE2.md, committed 41d125f before
any run was scored on these papers) scored every source against the EnzyExtract group's manual curation of 79 of the
83 papers. An independent audit then found that the registered units reading misread some cells or left them unread
(writing/research/comparison_audit_20261118/enzyextract.md, F1), and stage2/score_corrected.py scored the stage again
with every cell read as written: stage2/corrected/table.json and counts.json, their blocks "written". Table 1d and the
legend give those numbers, and so does this table. Table 1d gives one of EnzyExtract's runs, RGF, which the plan takes
as the complete tool, and its footnote says this table gives all nine. The rows of CatLog's stored values and of the
plain reading sit above the runs, scored in the same way:
- block a, the stage's first endpoint: for each source the papers where it has a value, its values, those matched to the
  curation, and recall and precision with their 95% intervals;
- block b, STAGE2.md's endpoints 3 and 5: recall and precision for each constant (kcat, Km, kcat/Km), and recall and
  precision with their 95% intervals without the two papers whose unit header CatLog changed (the two STAGE2.md names).
  The corrected scoring gives that view for CatLog, the plain reading and RGF only (score_corrected.py, table_for), so
  the other eight runs print a dash there (the registered table gave it for every run).
The stage's rows for EnzyExtract's released database and for BRENDA are not runs and are left out. Rows: CatLog, the
plain reading, RGF, then the other runs by name, case aside.

Run from anywhere (seconds; writes ED_Table1_enzyextract_runs.png, .tsv and .md beside this script, and its .pdf only
with --pdf: the table is a PNG until the owner's word on the art):
    python3 -I -B writing/figures/extended_data/enzyextract_runs/build.py
    python3 -I -B writing/figures/extended_data/enzyextract_runs/build.py --report    (every number and its source)

Every number is read from corrected/table.json and counts.json; none is typed. The build stops (lean.same) unless:
- table.json's "registered" block reproduces stage2/results.json for every source, and results.json was made by the
  stage's script as it stands (the sha256 of score_stage2.py is the one results.json records), after the script's check
  before use passed, under the plan commit that stage2/RESULTS.md names;
- counts.json's "written" block agrees with table.json's (the curation's values scored, not scored, per constant and
  without the two papers; the cells not scored per run), and corrected/RESULTS.md prints the same shares in its column
  "Every cell as written" and the same best run;
- the runs scored are the nine the plan names (STAGE2.md), each read from its rumble_<run>_dev1.tsv, and the plan's
  primary comparator is one of them and the highest of the nine on recall and on precision (the README says so);
- in every row, recall and precision are the matched count over the curation's scored values and over the source's
  values, recall counts every paper and precision the source's papers with values, the counts add up over kcat, Km and
  kcat/Km, and each estimate lies inside its interval; the same for each constant and for the view without the two
  papers, which are the two papers STAGE2.md's endpoint 5 names;
- the three rows Table 1d holds (writing/manuscript/results/T1_tests.md, read only) print as Table 1 prints them, with
  Table 1's row labels and column heads; Table 1's footnote names the same run, counts the same runs and cites this
  table, as Extended Data Table 1 (or as Extended Data 9, until the text's renumbering is merged);
- the legend (writing/manuscript/legends.md, read only) carries this table's title under the same name and every number
  it gives of the table: the papers, the curation's values scored, not scored and in all, the cells not scored per run,
  the matching tolerance, the bootstrap's draws, the values per constant, and the papers and values without the two;
- the page is 180 mm wide (a two-column table), every text lies inside it, no two texts overlap, no text touches a
  rule and none says "held-out";
- the PDF, made in memory on every build and written only with --pdf, is made as a person would set the table (the
  owner, 16 Nov 2026: never hundreds or thousands of small pieces, but built the way a person makes it): one text object
  per cell or label, text kept as text, each rule one line, no clipping, no images, and fewer than MAX_OBJECTS objects.
Style: Nature's Extended Data tables (research-figure-guide.nature.com/figures/extended-data-formatting-guidelines/,
read 16 Nov; writing/research/stocktake_20261111/5_nature_methods_rules.md): 7-pt Arial throughout (the title and the
block letters too), a rule above and below the column heads and at the foot of each block, space rather than a rule
between the blocks, ink only (lean.INK), no grid. ../../lean.py is imported, not edited. Counts and three-decimal shares
are right-aligned among themselves and centred as a block under their head; estimates with intervals start at their
head's left edge; the width left over goes to the gaps between columns. The PDF keeps its text as text (pdf.fonttype 42,
TrueType embedded) and carries no date. The PNG (300 dpi, RGB) is drawn at 1,200 dpi and reduced, so that every cell of
a row sits on one baseline. Neither PNG nor PDF is a file the journal takes for Extended Data (JPEG, TIFF or EPS): both
are working copies until the owner calls the art final (README, open items).
"""
import ast
import csv
import hashlib
import io
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True               # lean.py lives outside this folder: leave no __pycache__ beside it
HERE = Path(__file__).resolve().parent        # writing/figures/extended_data/enzyextract_runs
FIGS = HERE.parents[1]                        # writing/figures
ROOT = HERE.parents[3]                        # the CatLog folder
TEST = ROOT / 'paper' / 'evidence' / 'locked_test_20261109'
STAGE2 = TEST / 'stage2'
CORR = STAGE2 / 'corrected'                   # the stage scored again after the result, every cell read as written
TABLE1 = ROOT / 'writing' / 'manuscript' / 'results' / 'T1_tests.md'
LEGENDS = ROOT / 'writing' / 'manuscript' / 'legends.md'
sys.path.insert(0, str(FIGS))
import lean  # noqa: E402
from lean import same, INK  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from PIL import Image  # noqa: E402
import fitz  # noqa: E402  (PyMuPDF: reads the PDF back to count what it is made of)

NAME = 'ED_Table1_enzyextract_runs'
ED = 'Extended Data Table 1'                  # numbered by first citation, tables counted apart (20 Nov 2026)
ED_BEFORE = 'Extended Data 9'                 # its name until then, which the text cites until the renumbering is merged
DASH = '–'                                    # a cell the corrected scoring does not give
SUPER = 4     # the PNG is drawn at 4 x 300 dpi and reduced: at 300 dpi Agg rounds each text to whole pixels by its own
               # descent, which set a cell holding a comma or a bracket a pixel off its row
METRICS = ('kcat', 'Km', 'kcat/Km')
SHARES = ('recall', 'precision')
WORDS = dict(enumerate('zero one two three four five six seven eight nine ten eleven twelve'.split()))
MAX_OBJECTS = 400                             # the PDF's text objects and drawn paths together (199 now)
RULE_CLEAR = 0.25                             # mm: the least room between a text's box and a rule
REPORT = []                                   # every number and its source, for --report


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rel(path):
    return str(Path(path).relative_to(ROOT))


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def find(pattern, text, where):
    m = re.search(pattern, text)
    if not m:
        raise SystemExit(f'{where}: {pattern!r} not found')
    return m


def share(b, sep):
    """An estimate and its 95% interval: RESULTS.md writes 'lo-hi' (sep '-'), Table 1 'lo to hi' (sep ' to ')."""
    return f"{b['est']:.3f} ({b['lo']:.3f}{sep}{b['hi']:.3f})"


# ===================================================================================================== data
RES = json.loads((STAGE2 / 'results.json').read_text())      # the registered scoring: provenance, papers, bootstrap
RES_MD = (STAGE2 / 'RESULTS.md').read_text()
TBL = json.loads((CORR / 'table.json').read_text())
CNT = json.loads((CORR / 'counts.json').read_text())['written']
CORR_MD = (CORR / 'RESULTS.md').read_text()
PLAN = (TEST / 'STAGE2.md').read_text()
T1 = TABLE1.read_text()
LEG = LEGENDS.read_text()
WR = TBL['written']                                            # every cell read as written: Table 1d's numbers
SRC = WR['sources']
PAPERS = RES['papers']
CURATED = WR['curation_values']['scored']
UNSCORED = WR['curation_values']['unscored']
GOLD = {m: SRC['catlog'][m]['gold_n'] for m in METRICS}        # the curation's values per constant
WO = WR['without_misprint_papers']
WO_CURATED = WO['sources']['catlog']['gold_n']


def printed_rows(text, first, where):
    """The Markdown table of `text` whose head line starts with `first`: {its first cell: the cells after it}."""
    lines = text.splitlines()
    top = next((i for i, line in enumerate(lines) if line.startswith(first)), None)
    if top is None:
        raise SystemExit(f'{where}: no table starts {first!r}')
    rows = {}
    for line in lines[top + 2:]:
        if not line.startswith('|'):
            break
        c = cells(line)
        rows[c[0]] = c[1:]
    return rows


# Provenance: the registered scoring (results.json) was made by the stage's own script, under the plan RESULTS.md names,
# after its check passed; the corrected scoring's "registered" block reproduces it for every source, cell for cell.
same('plan commit: results.json against RESULTS.md', RES['plan_commit'],
     find(r'STAGE2\.md \(commit (\w+),', RES_MD, 'RESULTS.md').group(1))
same('the check before use passed (results.json)', RES['check_passed'], True)
same('score_stage2.py is the script results.json records', sha256(STAGE2 / 'score_stage2.py'),
     RES['inputs_sha256']['score_stage2.py'])
same('papers: results.json against RESULTS.md', PAPERS, int(find(r'on (\d+) held-out papers', RES_MD, 'RESULTS.md').group(1)))
same('papers: results.json papers_list', len(RES['papers_list']), PAPERS)
same("table.json's registered block: the curation's values, as results.json", TBL['registered']['curation_values'],
     RES['curation_values'])
same("table.json's registered block: the sources, as results.json's", sorted(TBL['registered']['sources']),
     sorted(RES['sources']))
for key, s in RES['sources'].items():
    r = TBL['registered']['sources'][key]
    same(f"table.json's registered block reproduces results.json: {key}", (r['papers_with_values'], r['all']),
         (s['papers_with_values'], s['all']))
BOOT = find(r'B (\d+), seed (\d+)', RES_MD, 'RESULTS.md')
same('bootstrap: results.json against RESULTS.md', (RES['bootstrap']['B'], RES['bootstrap']['seed']),
     (int(BOOT.group(1)), int(BOOT.group(2))))
TOLERANCE = find(r'within ([\d.]+)%', RES_MD, 'RESULTS.md').group(1)          # the matching tolerance, for the legend

# The runs: the nine the plan names, each read from its file of the EnzyExtract paper's supplementary data.
RUN_KEYS = [k for k in SRC if k.startswith('run_')]
for k in RUN_KEYS:
    if f'rumble_{k[4:]}_dev1.tsv' not in RES['inputs_sha256']:
        raise SystemExit(f'{k}: no rumble_{k[4:]}_dev1.tsv among the files results.json hashed')
PLAN_RUNS = find(r'extracted them: ([^|]+?) \|', PLAN, 'STAGE2.md').group(1).split(', ')
same('runs: the plan (STAGE2.md) against table.json', sorted(PLAN_RUNS), sorted(k[4:] for k in RUN_KEYS))
PRIMARY = find(r'\*\*Primary comparator: ([^.*]+)\.\*\*', PLAN, 'STAGE2.md').group(1)
same("the plan's primary comparator is a scored run", 'run_' + PRIMARY in RUN_KEYS, True)
for what in SHARES:
    top = max(RUN_KEYS, key=lambda k: SRC[k]['all'][what]['est'])
    same(f'the highest run on {what}: recomputed against table.json best_run', top, WR['best_run'][what])
    same(f"the highest run on {what} is the plan's primary comparator (the README says so)", top, 'run_' + PRIMARY)

# The corrected scoring's own files agree: counts.json and corrected/RESULTS.md against table.json's "written" block.
same("counts.json: the curation's values scored and not, as table.json", (CNT['curation_scored'], CNT['curation_unscored']),
     (CURATED, UNSCORED))
same("counts.json: the curation's cells in all", CNT['curation_cells'], CURATED + UNSCORED)
same("counts.json: the curation's values per constant, as table.json", CNT['by_metric'], GOLD)
same("counts.json: the curation's values without the two papers, as table.json",
     CNT['curation_scored_without_misprint_papers'], WO_CURATED)
UNREAD = CNT['unread_per_run']                                 # cells not scored, per run
same('counts.json: cells not scored, for each of the nine runs', sorted(UNREAD), sorted(k[4:] for k in RUN_KEYS))
same('counts.json: the range of cells not scored per run', CNT['unread_range'], [min(UNREAD.values()), max(UNREAD.values())])
AGAINST = printed_rows(CORR_MD, '| Source | Registered | Misreads fixed | Every cell as written |', 'corrected/RESULTS.md')
same('corrected/RESULTS.md prints CatLog, the plain reading and RGF', all(k in AGAINST for k in ('catlog', 'plain',
     'run_' + PRIMARY)), True)
for key, row in AGAINST.items():
    for col, block in ((0, 'registered'), (2, 'written')):
        a = TBL[block]['sources'][key]['all']
        same(f'corrected/RESULTS.md prints {key} as table.json does ({block})', row[col],
             f"{a['recall']['est']:.3f} / {a['precision']['est']:.3f}")
BEST = find(r'Best run: registered .*?; written (\{[^}]*\})', CORR_MD, 'corrected/RESULTS.md').group(1)
same("corrected/RESULTS.md's best run, every cell as written, as table.json's", ast.literal_eval(BEST), WR['best_run'])
same("corrected/RESULTS.md's papers without the two, as table.json's",
     int(find(r'without misprint papers \((\d+)\)', CORR_MD, 'corrected/RESULTS.md').group(1)), WO['papers'])

# Block a: CatLog, the plain reading, the primary run, then the other runs by name, case aside.
ORDER = ['catlog', 'plain', 'run_' + PRIMARY] + sorted((k for k in RUN_KEYS if k != 'run_' + PRIMARY), key=str.lower)
same("the rows: every source of table.json but the two databases", sorted(ORDER),
     sorted(k for k in SRC if k not in ('enzyextract_db', 'brenda')))
for key in ORDER:
    s, a = SRC[key], SRC[key]['all']
    rec, pre = a['recall'], a['precision']
    same(f'{key}: recall counts the matched values', rec['num'], a['matched'])
    same(f'{key}: precision counts the matched values', pre['num'], a['matched'])
    same(f"{key}: recall is over the curation's scored values", (rec['den'], a['gold_n']), (CURATED, CURATED))
    same(f'{key}: precision is over its values', pre['den'], a['sys_n'])
    same(f'{key}: recall = matched / curation', round(rec['est'], 12), round(a['matched'] / CURATED, 12))
    same(f'{key}: precision = matched / values', round(pre['est'], 12), round(a['matched'] / a['sys_n'], 12))
    same(f'{key}: recall counts every paper (a paper with no value counts as missed)', rec['papers'], PAPERS)
    same(f'{key}: precision counts its papers with values', pre['papers'], s['papers_with_values'])
    for what, b in (('recall', rec), ('precision', pre)):
        same(f'{key}: {what} lies inside its interval', b['lo'] <= b['est'] <= b['hi'], True)
    for n in ('matched', 'gold_n', 'sys_n'):
        same(f'{key}: {n} adds up over kcat, Km and kcat/Km', sum(s[m][n] for m in METRICS), a[n])
    same(f'{key}: papers with values, of {PAPERS}', 0 < s['papers_with_values'] <= PAPERS, True)

# Block b, by constant (endpoint 3's view, per source).
for key in ORDER:
    s = SRC[key]
    for m in METRICS:
        b = s[m]
        same(f'{key}, {m}: the curation holds the same values for every source', b['gold_n'], GOLD[m])
        same(f'{key}, {m}: it has values', b['sys_n'] > 0, True)
        same(f'{key}, {m}: recall = matched / curation', round(b['recall']['est'], 12), round(b['matched'] / b['gold_n'], 12))
        same(f'{key}, {m}: precision = matched / values', round(b['precision']['est'], 12),
             round(b['matched'] / b['sys_n'], 12))

# Block b, without the two papers (endpoint 5): the papers STAGE2.md registered, which RESULTS.md's section head names.
WO_HEAD = find(r'(?m)^## Without (\d+) and (\d+) \((\d+) papers\)$', RES_MD, 'RESULTS.md')
LEFT_OUT = (WO_HEAD.group(1), WO_HEAD.group(2))
same('without the two: papers, table.json against RESULTS.md', WO['papers'], int(WO_HEAD.group(3)))
same('without the two: the stage\'s papers less the two', WO['papers'], PAPERS - 2)
same('without the two: both are papers of the stage', all(p in RES['papers_list'] for p in LEFT_OUT), True)
same("without the two: the papers of STAGE2.md's endpoint 5", f'Sensitivity without {LEFT_OUT[0]} and {LEFT_OUT[1]}' in PLAN,
     True)
same("without the two: fewer of the curation's values than on all the papers", 0 < WO_CURATED < CURATED, True)
WO_KEYS = [k for k in ORDER if k in WO['sources']]             # the rows the corrected scoring gives this view for
same("without the two: given for CatLog, the plain reading and RGF, Table 1d's three", WO_KEYS[:3],
     ['catlog', 'plain', 'run_' + PRIMARY])
for key in WO_KEYS:
    w = WO['sources'][key]
    rec, pre = w['recall'], w['precision']
    same(f'{key} without the two: recall counts the matched over the curation', (rec['num'], rec['den'], w['gold_n']),
         (w['matched'], WO_CURATED, WO_CURATED))
    same(f'{key} without the two: precision counts the matched over its values', (pre['num'], pre['den']),
         (w['matched'], w['sys_n']))
    same(f'{key} without the two: recall = matched / curation', round(rec['est'], 12), round(w['matched'] / WO_CURATED, 12))
    same(f'{key} without the two: precision = matched / values', round(pre['est'], 12), round(w['matched'] / w['sys_n'], 12))
    same(f'{key} without the two: recall counts every paper left', rec['papers'], WO['papers'])
    for what, b in (('recall', rec), ('precision', pre)):
        same(f'{key} without the two: {what} lies inside its interval', b['lo'] <= b['est'] <= b['hi'], True)

# Table 1 as written (read only): the block on the curation, its head, columns, three rows and footnote.
T1_LINES = T1.splitlines()
T1_AT = next(i for i, line in enumerate(T1_LINES) if line.startswith('**') and 'manual curation' in line)
T1_END = next(i for i in range(T1_AT + 1, len(T1_LINES)) if T1_LINES[i].startswith('**'))
T1_BLOCK_HEAD = T1_LINES[T1_AT]
BL = 'Table 1' + find(r'^\*\*([a-z]),', T1_BLOCK_HEAD, 'Table 1').group(1)    # 'Table 1d'
same(f'{BL}: papers', int(find(r'on (\d+) of the \d+ papers', T1_BLOCK_HEAD, BL).group(1)), PAPERS)
same(f'{BL}: the test on unread papers', 'test on unread papers' in T1_BLOCK_HEAD, True)
GROUP = find(r"(the EnzyExtract group's manual curation)", T1_BLOCK_HEAD, BL).group(1)
BLOCK = [cells(line) for line in T1_LINES[T1_AT + 1:T1_END] if line.startswith('|') and not line.startswith('|---')]
T1_HEAD, T1_ROWS = BLOCK[0], BLOCK[1:]
same(f"{BL}'s columns", [h.split(' ')[0] for h in T1_HEAD], ['Source', 'Values', 'Recall', 'Precision'])


def t1_row(pattern):
    hits = [r for r in T1_ROWS if re.fullmatch(pattern, r[0])]
    same(f'{BL}: rows labelled {pattern!r}', len(hits), 1)
    return hits[0]


T1_KEYS = {'catlog': t1_row(r'CatLog\b.*'), 'plain': t1_row(r'Plain reading'), 'run_' + PRIMARY: t1_row(r'EnzyExtract\^\d+')}
NOTE = find(r'\^(\d+)$', T1_KEYS['run_' + PRIMARY][0], BL).group(1)
TOOL = T1_KEYS['run_' + PRIMARY][0][:-len('^' + NOTE)]                         # 'EnzyExtract'
NOTE_TEXT = next(line for line in T1_LINES if line.startswith(f'^{NOTE} '))
same(f"Table 1's footnote {NOTE}: the run it names", find(r'[Ii]ts run (\S+?),', NOTE_TEXT, 'Table 1').group(1), PRIMARY)
CITED = find(r'(Extended Data (?:Table )?\d+) gives all (\w+) runs|All (\w+) runs are (?:reported )?in '
             r'(Extended Data (?:Table )?\d+)', NOTE_TEXT, 'Table 1')
CITED_AS, CITED_RUNS = (CITED.group(1), CITED.group(2)) if CITED.group(1) else (CITED.group(4), CITED.group(3))
same(f"Table 1's footnote {NOTE}: the runs it counts", CITED_RUNS, WORDS[len(RUN_KEYS)])
same(f"Table 1's footnote {NOTE}: it cites this table ({ED}, or {ED_BEFORE} until the renumbering is merged)",
     CITED_AS in (ED, ED_BEFORE), True)
for key, row in T1_KEYS.items():
    a = SRC[key]['all']
    same(f'{BL} prints {row[0]!r} as this table does', row[1:4],
         [f"{a['sys_n']:,}", share(a['recall'], ' to '), share(a['precision'], ' to ')])
LABEL = {'catlog': T1_KEYS['catlog'][0], 'plain': T1_KEYS['plain'][0]}       # Table 1's row labels

# ===================================================================================================== the table
HEAD = {'papers': 'Papers with values', 'values': T1_HEAD[1], 'matched': 'Matched', 'recall': T1_HEAD[2],
        'precision': T1_HEAD[3]}
COLS = (('papers', 'right'), ('values', 'right'), ('matched', 'right'), ('recall', 'left'), ('precision', 'left'))
SUB = {what: HEAD[what].split(' (')[0] for what in SHARES}                    # 'Recall', 'Precision'
MATH = {'kcat': r'$k_\mathrm{cat}$', 'Km': lean.KM_T, 'kcat/Km': r'$k_\mathrm{cat}/K_\mathrm{m}$'}
WITHOUT = 'Without two papers'
B_COLS = [(f'{m}|{what}', SUB[what], 'right') for m in METRICS for what in SHARES] + \
         [(f'wo|{what}', HEAD[what], 'left') for what in SHARES]
SPANS = [MATH[m] for m in METRICS] + [WITHOUT]                                 # over block b's columns, two each
ROWS = []
for key in ORDER:
    s, a, w = SRC[key], SRC[key]['all'], WO['sources'].get(key)
    row = {'key': key, 'source': LABEL.get(key, TOOL), 'run': key[4:] if key in RUN_KEYS else '',
           'stub': LABEL.get(key, TOOL if key == ORDER[2] else ''),             # the tool's name once, on its first run
           'papers': str(s['papers_with_values']), 'values': f"{a['sys_n']:,}", 'matched': f"{a['matched']:,}",
           'recall': share(a['recall'], ' to '), 'precision': share(a['precision'], ' to ')}
    row.update({f'{m}|{what}': f"{s[m][what]['est']:.3f}" for m in METRICS for what in SHARES})
    row.update({f'wo|{what}': share(w[what], ' to ') if w else DASH for what in SHARES})
    ROWS.append(row)
TITLE_BOLD = f'{TOOL}’s {WORDS[len(RUN_KEYS)]} runs against the curation'
TITLE_PLAIN = f"({GROUP.replace(chr(39), chr(0x2019))}: {CURATED:,} values in {PAPERS} of the unread papers)"

# The legend as written (read only): this table's heading, under the same name, and every number it gives of the table.
LEG_LINES = LEG.splitlines()
LEG_HEADS = [(i, m) for i, line in enumerate(LEG_LINES)
             for m in [re.fullmatch(r'\*\*(Extended Data (?:Table )?\d+) \| (.+?)\.\*\*', line)] if m]
MINE = [(i, m) for i, m in LEG_HEADS if m.group(2) == TITLE_BOLD.replace('’', "'")]
same("the legends: one heading carries this table's title", len(MINE), 1)
LEG_AT, LEG_HEAD = MINE[0]
LEG_NAME = LEG_HEAD.group(1)
same(f'the legend names this table ({ED}, or {ED_BEFORE} until the renumbering is merged)', LEG_NAME in (ED, ED_BEFORE), True)
LEG_TEXT = re.sub(r'<!--.*?-->', '', LEG_LINES[LEG_AT + 1])
LO, HI = CNT['unread_range']
LEG_NUMBERS = (('the papers and the values scored', f'of {PAPERS} of them, {CURATED:,} values'),
               ('the matching tolerance', f'within {TOLERANCE}%'),
               ('the papers with values', f'those of the {PAPERS} where'),
               ('the cells not scored', f"{UNSCORED} of the curation's {CURATED + UNSCORED:,} and {LO} to {HI} per run"),
               ("recall's denominator", f'over {CURATED:,} and precision'),
               ("the bootstrap's draws", f"({RES['bootstrap']['B']:,} draws)"),
               ('the values per constant', f"({GOLD['kcat']} *k*cat, {GOLD['Km']} *K*m and {GOLD['kcat/Km']} "
                                           f"*k*cat/*K*m values of the curation)"),
               ('the view without the two papers', f"({WO['papers']} papers, {WO_CURATED:,} values)"))
for what, text in LEG_NUMBERS:
    same(f'the legend gives {what}: {text!r}', text in LEG_TEXT, True)

# ===================================================================================================== layout, mm
SIZE = 7.0                                    # pt, every text: Nature's Extended Data tables ask for 7-pt text
W = lean.W                                    # 180 mm: Nature sets a table at one column (89 mm) or two (180 mm)
ML = MR = 2.0                                 # the other Extended Data items start their title 2 mm in
GAP_MIN, GAP_IN, STUB_GAP, NAME_GAP = 3.0, 3.5, 1.6, 0.9   # least gap; under one spanner; tool name to runs; title parts
PITCH, GROUP_GAP = 3.2, 1.0                   # baseline to baseline; added above the tool's runs
Y_TITLE = 4.85                                # the title's baseline (its ink starts 3.1 mm down, as in ED 3 and 7)
ABOVE = 2.3                                   # a baseline to the rule under it, where that rule tops a block
DROP = 3.2                                    # a rule to the baseline of the heads under it
BELOW = 1.3                                   # a baseline to the rule under it (the heads, the last row)
SPAN_BELOW = 1.7                              # a spanner's baseline to its rule: room for the subscripts of kcat and Km
FIRST = 3.1                                   # the rule under the heads to the first row's baseline
BLOCK_GAP = 4.0                               # block a's foot rule to block b's top rule: space, not a rule
FOOT = 1.8                                    # block b's foot rule to the page's foot

_measure = plt.figure(dpi=lean.DPI)
_renderer = _measure.canvas.get_renderer()


def width(text, size=SIZE, weight='normal'):
    prop = FontProperties(family='Arial', size=size, weight=weight)
    return _renderer.get_text_width_height_descent(text, prop, ismath='$' in text)[0] / lean.DPI * 25.4


def rows_from(y):
    """The rows' baselines, the first at y; the tool's runs a little apart from the rows above them."""
    out = []
    for i in range(len(ROWS)):
        y += GROUP_GAP if i == 2 else 0
        out.append(y)
        y += PITCH
    return out


RUN_X = ML + width(TOOL) + STUB_GAP
STUB_RIGHT = max([ML + width(t) for t in LABEL.values()] + [RUN_X + width(r['run']) for r in ROWS if r['run']])
TABLE_RIGHT = W - MR

# Block a: five columns from the stub to the table's right edge, the room left over shared out as gaps.
A_W = {c: max(width(HEAD[c]), max(width(r[c]) for r in ROWS)) for c, _ in COLS}
A_GAP = (TABLE_RIGHT - STUB_RIGHT - sum(A_W.values())) / len(COLS)
same(f'block a: its columns fit at {W:g} mm with gaps of {GAP_MIN} mm or more', A_GAP >= GAP_MIN, True)
COLX, x = {}, STUB_RIGHT                      # per column: (x, ha) of its head and of its cells
for c, align in COLS:
    x += A_GAP
    w = A_W[c]
    if align == 'right':                      # counts: right-aligned among themselves, the block centred under its head
        COLX[c] = ((x + w / 2, 'center'), (x + (w + max(width(r[c]) for r in ROWS)) / 2, 'right'))
    else:                                     # estimates with intervals: head and cells from the same left edge
        COLX[c] = ((x, 'left'), (x, 'left'))
    x += w
same('block a: its last column ends at the right margin', round(x, 6), round(TABLE_RIGHT, 6))

# Block b: four spanners of two columns each; the two under a spanner GAP_IN apart, the room left over between spanners.
B_W = [max(width(head), max(width(r[k]) for r in ROWS)) for k, head, _ in B_COLS]
B_GAP = (TABLE_RIGHT - STUB_RIGHT - sum(B_W) - len(SPANS) * GAP_IN) / len(SPANS)
same(f'block b: its columns fit at {W:g} mm with gaps of {GAP_MIN} mm or more', B_GAP >= GAP_MIN, True)
B_COLX, SPANX, x = {}, [], STUB_RIGHT
for i, (k, head, align) in enumerate(B_COLS):
    x += B_GAP if i % 2 == 0 else GAP_IN
    w = B_W[i]
    if align == 'right':
        B_COLX[k] = ((x + w / 2, 'center'), (x + (w + max(width(r[k]) for r in ROWS)) / 2, 'right'), x, x + w)
    else:
        B_COLX[k] = ((x, 'left'), (x, 'left'), x, x + w)
    x += w
same('block b: its last column ends at the right margin', round(x, 6), round(TABLE_RIGHT, 6))
for j, text in enumerate(SPANS):                # each spanner centred over its two columns, its rule under both
    x0, x1 = B_COLX[B_COLS[2 * j][0]][2], B_COLX[B_COLS[2 * j + 1][0]][3]
    same(f'block b: spanner {text!r} is narrower than its two columns', width(text) < x1 - x0, True)
    SPANX.append((text, (x0 + x1) / 2, x0, x1))

PLAIN_X = ML + width(TITLE_BOLD, weight='bold') + NAME_GAP
TITLE_RIGHT = PLAIN_X + width(TITLE_PLAIN)
same('the title fits on one line', TITLE_RIGHT <= TABLE_RIGHT, True)
plt.close(_measure)

A_TOP = Y_TITLE + ABOVE                       # block a: the rule above its heads, its heads (and the letter a), the rule
A_HEAD = A_TOP + DROP                         # under them, its rows and the rule at its foot
A_RULE = A_HEAD + BELOW
A_YS = rows_from(A_RULE + FIRST)
A_FOOT = A_YS[-1] + BELOW
B_TOP = A_FOOT + BLOCK_GAP                    # block b: the same, with a line of spanners (and the letter b) above its
B_SPAN = B_TOP + DROP                         # heads and a short rule under each spanner
B_SPAN_RULE = B_SPAN + SPAN_BELOW
B_HEAD = B_SPAN_RULE + DROP
B_RULE = B_HEAD + BELOW
B_YS = rows_from(B_RULE + FIRST)
B_FOOT = B_YS[-1] + BELOW
H = math.ceil((B_FOOT + FOOT) * 2) / 2
RULES = [(y, ML, TABLE_RIGHT) for y in (A_TOP, A_RULE, A_FOOT, B_TOP, B_RULE, B_FOOT)] + \
        [(B_SPAN_RULE, x0, x1) for _, _, x0, x1 in SPANX]


def draw():
    fig = plt.figure(figsize=(W / 25.4, H / 25.4), dpi=lean.DPI)

    def put(x, y, text, ha='left', weight='normal'):
        fig.text(x / W, 1 - y / H, text, fontsize=SIZE, fontweight=weight, ha=ha, va='baseline', color=INK)

    put(ML, Y_TITLE, TITLE_BOLD, weight='bold')
    put(PLAIN_X, Y_TITLE, TITLE_PLAIN)
    for y, x0, x1 in RULES:
        fig.add_artist(Line2D([x0 / W, x1 / W], [1 - y / H] * 2, transform=fig.transFigure, color=INK, linewidth=0.5,
                              solid_capstyle='butt'))
    put(ML, A_HEAD, 'a', weight='bold')
    for c, ((hx, ha), _) in COLX.items():
        put(hx, A_HEAD, HEAD[c], ha=ha)
    put(ML, B_SPAN, 'b', weight='bold')
    for text, cx, _, _ in SPANX:
        put(cx, B_SPAN, text, ha='center')
    for k, head, _ in B_COLS:
        (hx, ha), _, _, _ = B_COLX[k]
        put(hx, B_HEAD, head, ha=ha)
    for ys, cols in ((A_YS, [(c, COLX[c][1]) for c, _ in COLS]), (B_YS, [(k, B_COLX[k][1]) for k, _, _ in B_COLS])):
        for r, y in zip(ROWS, ys):
            if r['stub']:
                put(ML, y, r['stub'])
            if r['run']:
                put(RUN_X, y, r['run'])
            for c, (cx, ha) in cols:
                put(cx, y, r[c], ha=ha)
    # every text inside the page, no two overlapping, none touching a rule; the closest pairs, for the README
    fig.canvas.draw()
    px = lean.DPI / 25.4
    boxes = [(t.get_text(), t.get_window_extent()) for t in fig.texts]
    for text, b in boxes:
        if b.x0 < 0 or b.y0 < 0 or b.x1 > fig.bbox.x1 or b.y1 > fig.bbox.y1:
            raise SystemExit(f'text leaves the page: {text!r}')
    across, down, ruled = [], [], []
    for i, (ta, a) in enumerate(boxes):
        for tb, b in boxes[i + 1:]:
            if a.x0 < b.x1 and b.x0 < a.x1 and a.y0 < b.y1 and b.y0 < a.y1:
                raise SystemExit(f'texts overlap: {ta!r} and {tb!r}')
            if a.y0 < b.y1 and b.y0 < a.y1:
                across.append((max(b.x0 - a.x1, a.x0 - b.x1) / px, ta, tb))
            elif a.x0 < b.x1 and b.x0 < a.x1:
                down.append((max(b.y0 - a.y1, a.y0 - b.y1) / px, ta, tb))
        for y, x0, x1 in RULES:                 # the rule's own half width (0.25 pt) counts against the room
            ry = (H - y) * px
            if a.x0 < x1 * px and x0 * px < a.x1:
                ruled.append((max(a.y0 - ry, ry - a.y1) / px - 0.25 / 72 * 25.4, ta, y))
    if min(ruled)[0] < RULE_CLEAR:
        raise SystemExit(f'a text touches a rule: {min(ruled)}')
    same('no text on the art says "held-out" (BRIEF.md\'s Words: "unread")',
         [text for text, _ in boxes if 'held' in text.lower()], [])
    left = min(b.x0 for _, b in boxes) / px
    right = max(b.x1 for _, b in boxes) / px
    return fig, min(across), min(down), min(ruled), (left, right)


# ===================================================================================================== outputs
def make_up(data):
    """What the PDF is made of, read back with PyMuPDF: text objects (BT ... ET), drawn paths, clips, images, forms."""
    doc = fitz.open(stream=data, filetype='pdf')
    page = doc[0]
    raw = b''.join(doc.xref_stream(x) or b'' for x in page.get_contents()).decode('latin-1')
    raw = re.sub(r'\((?:\\.|[^\\)])*\)|<[0-9A-Fa-f\s]*>', ' ', raw)          # strings set aside: count operators only
    out = {'text objects': len(re.findall(r'(?<![A-Za-z])BT(?![A-Za-z])', raw)),
           'paths': len(page.get_drawings()),
           'clips': len(re.findall(r'(?<![A-Za-z])W\*?\s+n(?![A-Za-z])', raw)),
           'images': len(page.get_images(full=True)),
           'forms': len(page.get_xobjects()),
           'text': ' '.join(page.get_text().split())}
    doc.close()
    return out


def check_pdf(data, fig):
    """The PDF as a person would make the table: one text object per cell or label, text kept as text, each rule one
    line (and the white page), no clipping, images or nested forms, and fewer than MAX_OBJECTS objects in all."""
    got = make_up(data)
    texts = [t.get_text() for t in fig.texts]
    same('PDF: one text object per cell or label', got['text objects'], len(texts))
    same('PDF: the rules as single lines, and the page', got['paths'], len(RULES) + 1)
    same('PDF: no clipping (nothing opens as a clip group)', got['clips'], 0)
    same('PDF: no images, no nested forms', (got['images'], got['forms']), (0, 0))
    same(f'PDF: fewer than {MAX_OBJECTS} objects', got['text objects'] + got['paths'] < MAX_OBJECTS, True)
    lost = [t for t in texts if '$' not in t and ' '.join(t.split()) not in got['text']]
    same('PDF: every text kept as text, each in one piece', lost, [])
    return got


def write_tsv():
    """One row per source; the view without the two papers is left blank where the corrected scoring does not give it."""
    buf = io.StringIO()
    out = csv.writer(buf, delimiter='\t', lineterminator='\n')
    by = [f"{m.replace('/', '_over_')}_{what}" for m in METRICS for what in SHARES]
    out.writerow(['source', 'run', 'papers', 'papers_with_values', 'values', 'matched', 'curation_values', 'recall',
                  'recall_lo', 'recall_hi', 'precision', 'precision_lo', 'precision_hi', *by,
                  'without_two_papers', 'without_two_curation_values', 'without_two_recall', 'without_two_recall_lo',
                  'without_two_recall_hi', 'without_two_precision', 'without_two_precision_lo',
                  'without_two_precision_hi', 'table_json_key'])
    for r in ROWS:
        s, a, w = SRC[r['key']], SRC[r['key']]['all'], WO['sources'].get(r['key'])
        out.writerow([r['source'], r['run'], PAPERS, s['papers_with_values'], a['sys_n'], a['matched'], CURATED,
                      *(f'{a[what][k]:.3f}' for what in SHARES for k in ('est', 'lo', 'hi')),
                      *(f"{s[m][what]['est']:.3f}" for m in METRICS for what in SHARES),
                      *((WO['papers'], WO_CURATED) if w else ('', '')),
                      *((f'{w[what][k]:.3f}' if w else '') for what in SHARES for k in ('est', 'lo', 'hi')),
                      r['key']])
    (HERE / f'{NAME}.tsv').write_text(buf.getvalue())


def write_md():
    plain = TITLE_PLAIN[1:-1].replace('’', "'")
    md_math = {'kcat': '*k*cat', 'Km': '*K*m', 'kcat/Km': '*k*cat/*K*m'}
    head_a = ['Source', 'Run'] + [HEAD[c] for c, _ in COLS]
    head_b = ['Source', 'Run'] + [f'{md_math[m]}: {SUB[what].lower()}' for m in METRICS for what in SHARES] + \
             [f'{WITHOUT}: {HEAD[what][0].lower() + HEAD[what][1:]}' for what in SHARES]
    short = {'catlog': 'CatLog', 'plain': 'the plain reading'}                 # names that read in a sentence
    given = ', '.join(short.get(k, k[4:]) for k in WO_KEYS[:-1]) + f" and {short.get(WO_KEYS[-1], WO_KEYS[-1][4:])}"
    md = [f"# {ED} | {TITLE_BOLD.replace(chr(0x2019), chr(39))}", '', plain[0].upper() + plain[1:] + '.', '',
          '**a**', '', '| ' + ' | '.join(head_a) + ' |',
          '|' + '|'.join(['---', '---'] + ['---:' if a == 'right' else '---' for _, a in COLS]) + '|']
    for r in ROWS:
        md.append('| ' + ' | '.join([r['stub'], r['run']] + [r[c] for c, _ in COLS]) + ' |')
    md += ['', f"**b** By constant ({', '.join(f'{md_math[m]} {GOLD[m]:,}' for m in METRICS)} of the curation's values), "
               f"and {WITHOUT.lower()}: {LEFT_OUT[0]} and {LEFT_OUT[1]}, whose unit header CatLog changed "
               f"({WO['papers']} papers, {WO_CURATED:,} of the curation's values; scored again for {given} only, "
               f"so the other runs print {DASH}).", '',
           '| ' + ' | '.join(head_b) + ' |',
           '|' + '|'.join(['---', '---'] + ['---:' if a == 'right' else '---' for _, _, a in B_COLS]) + '|']
    for r in ROWS:
        md.append('| ' + ' | '.join([r['stub'], r['run']] + [r[k] for k, _, _ in B_COLS]) + ' |')
    md += ['', f"<!-- src: {rel(CORR / 'table.json')}#written (sources.<key>.papers_with_values, .all.sys_n, .all.matched, "
               f".all.recall, .all.precision ; sources.<key>.<constant>.recall.est and .precision.est ; "
               f"without_misprint_papers.papers and .sources.<key>.recall, .precision, for {given} ; best_run), "
               f"#registered (equal to {rel(STAGE2 / 'results.json')} for every source) ; {rel(CORR / 'counts.json')}#written "
               f"(curation_scored {CURATED:,}, curation_unscored {UNSCORED}, curation_cells {CURATED + UNSCORED:,}, by_metric, "
               f"curation_scored_without_misprint_papers {WO_CURATED:,}, unread_range {LO} to {HI}) ; "
               f"{rel(CORR / 'RESULTS.md')}#Against the curation, column \"Every cell as written\" (its rows checked equal) ; "
               f"{rel(STAGE2 / 'results.json')} (papers {PAPERS} ; bootstrap B {RES['bootstrap']['B']:,}) ; "
               f"{rel(STAGE2 / 'RESULTS.md')}#Without {LEFT_OUT[0]} and {LEFT_OUT[1]} (the two papers) ; "
               f"{rel(TEST / 'STAGE2.md')} (commit {RES['plan_commit']}: the {WORDS[len(RUN_KEYS)]} runs, {PRIMARY} the "
               f"primary comparator, endpoints 1, 3 and 5) ; {rel(TABLE1)} block {BL[-1]} (its three rows checked equal) ; "
               f"{rel(LEGENDS)} ({LEG_NAME}: its numbers checked) ; built by {rel(HERE / 'build.py')} ; "
               "as of 2026-11-18 ; corrected after the result ; refresh: no -->", '']
    (HERE / f'{NAME}.md').write_text('\n'.join(md))


def words_on_art():
    """Tokens with a letter in them, as drawn: the title, the heads and spanners (a constant's symbol is one word), the
    row labels in both blocks; numbers, the run names and the block letters are not counted."""
    def n(text):
        return 1 if '$' in text else sum(1 for t in text.split() if re.search('[A-Za-z]', t))
    heads = [HEAD[c] for c, _ in COLS] + SPANS + [head for _, head, _ in B_COLS]
    labels = [r['stub'] for r in ROWS if r['stub']] * 2
    return {'title': n(TITLE_BOLD) + n(TITLE_PLAIN), 'heads': sum(n(t) for t in heads),
            'row labels': sum(n(t) for t in labels)}


def report(across, down, ruled, span, pdf):
    k, c = 'table.json#written', 'counts.json#written'
    REPORT.extend([
        f"inputs: {rel(CORR / 'table.json')} sha256 {sha256(CORR / 'table.json')}",
        f"        {rel(CORR / 'counts.json')} sha256 {sha256(CORR / 'counts.json')}",
        f"        {rel(CORR / 'RESULTS.md')} sha256 {sha256(CORR / 'RESULTS.md')}",
        f"        {rel(STAGE2 / 'results.json')} sha256 {sha256(STAGE2 / 'results.json')} (= table.json#registered)",
        f"        {rel(STAGE2 / 'RESULTS.md')} sha256 {sha256(STAGE2 / 'RESULTS.md')}",
        f"        {rel(STAGE2 / 'score_stage2.py')} sha256 {sha256(STAGE2 / 'score_stage2.py')} (= results.json inputs_sha256)",
        f"        {rel(TEST / 'STAGE2.md')} sha256 {sha256(TEST / 'STAGE2.md')}",
        f"        {rel(TABLE1)} sha256 {sha256(TABLE1)}; {rel(LEGENDS)} sha256 {sha256(LEGENDS)}",
        f"name: {ED}; Table 1's footnote {NOTE} cites it as {CITED_AS!r}, the legend heads it {LEG_NAME!r}",
        f"title: {WORDS[len(RUN_KEYS)]} runs = the {len(RUN_KEYS)} run_* sources of {k} (= STAGE2.md's list; Table 1's "
        f"footnote {NOTE}, all {CITED_RUNS} runs)",
        f"title: {CURATED:,} values = {k} curation_values.scored (= {c} curation_scored; recall's denominator in every row "
        f"of a; the legend); {PAPERS} of the unread papers = results.json papers (= {BL}'s head, 'on {PAPERS} of the')",
        f"curation values not scored: {UNSCORED} ({k} curation_values.unscored = {c} curation_unscored), so "
        f"{CURATED + UNSCORED:,} in all ({c} curation_cells; the legend)",
        f"primary comparator: {PRIMARY} (STAGE2.md); highest of the runs on recall and on precision ({k} best_run = "
        f"corrected/RESULTS.md's best run, as written)",
        f"matching within {TOLERANCE}% (RESULTS.md; the legend); bootstrap B {RES['bootstrap']['B']}, seed "
        f"{RES['bootstrap']['seed']} (results.json = RESULTS.md; the legend's draws; table.json#registered reproduces "
        f"results.json's intervals exactly)",
        f"b, the curation's values per constant: " + ', '.join(f'{m} {GOLD[m]}' for m in METRICS) +
        f" ({k} sources.<key>.<constant>.gold_n, the same for every source = {c} by_metric; sum {sum(GOLD.values()):,})",
        f"b, without the two: {LEFT_OUT[0]} and {LEFT_OUT[1]} (RESULTS.md's section head; STAGE2.md endpoint 5): "
        f"{WO['papers']} papers, {WO_CURATED:,} curation values ({k} without_misprint_papers = {c} "
        f"curation_scored_without_misprint_papers); given for " + ', '.join(WO_KEYS) + f", so {DASH} for the other "
        f"{WORDS[len(ORDER) - len(WO_KEYS)]} rows"])
    for r in ROWS:
        q = f"{k} sources.{r['key']}"
        also = (' = corrected/RESULTS.md' if r['key'] in AGAINST else '') + (f'; = {BL}' if r['key'] in T1_KEYS else '')
        REPORT.append(f"a, {r['source']}{' ' + r['run'] if r['run'] else ''}: papers with values {r['papers']} "
                      f"({q}.papers_with_values); values {r['values']} (.all.sys_n); matched {r['matched']} (.all.matched); "
                      f"recall {r['recall']} (.all.recall); precision {r['precision']} (.all.precision){also}")
    for r in ROWS:
        REPORT.append(f"b, {r['source']}{' ' + r['run'] if r['run'] else ''}: " +
                      '; '.join(f"{m} {r[f'{m}|recall']}, {r[f'{m}|precision']}" for m in METRICS) +
                      f" ({k} sources.{r['key']}.<constant>.recall.est, .precision.est); "
                      f"without the two: recall {r['wo|recall']}, precision {r['wo|precision']} " +
                      (f"({k} without_misprint_papers.sources.{r['key']})" if r['key'] in WO_KEYS else
                       '(not given by the corrected scoring)'))
    others = [kk for kk in RUN_KEYS if kk != 'run_' + PRIMARY]
    for what in SHARES:
        lo_k = min(others, key=lambda kk: SRC[kk]['all'][what]['est'])
        hi_k = max(others, key=lambda kk: SRC[kk]['all'][what]['est'])
        REPORT.append(f"the other {WORDS[len(others)]} runs, {what}: {SRC[lo_k]['all'][what]['est']:.3f} ({lo_k[4:]}) to "
                      f"{SRC[hi_k]['all'][what]['est']:.3f} ({hi_k[4:]})")
    REPORT.append('cells not scored per run (a bound, a number with no unit, or a cell the units code cannot read; '
                  f"{c} unread_per_run): " +
                  ', '.join(f'{kk} {v}' for kk, v in sorted(UNREAD.items(), key=lambda kv: kv[1])) +
                  f" (from {LO} to {HI}, {c} unread_range; the legend)")
    wd = words_on_art()
    REPORT.append(f"words on the art: {sum(wd.values())} (" + ', '.join(f'{kk} {v}' for kk, v in wd.items()) +
                  f"; numbers, the {len(RUN_KEYS)} run names and the block letters not counted)")
    REPORT.extend([
        f"render: {W:g} x {H:g} mm, {int(W / 25.4 * lean.DPI)} x {int(H / 25.4 * lean.DPI)} px at {lean.DPI} dpi; 7 pt; "
        f"block a's gaps {A_GAP:.2f} mm, block b's {B_GAP:.2f} mm ({GAP_IN} mm under a spanner); text from {span[0]:.1f} "
        f"to {span[1]:.1f} mm across; closest texts side by side {across[0]:.2f} mm ({across[1]!r}, {across[2]!r}); "
        f"closest texts one above the other {down[0]:.2f} mm ({down[1]!r}, {down[2]!r}); closest text to a rule "
        f"{ruled[0]:.2f} mm ({ruled[1]!r}, the rule at {ruled[2]:.2f} mm)",
        f"PDF (made in memory; written with --pdf only) made of: {pdf['text objects']} text objects, {pdf['paths']} paths "
        f"({len(RULES)} rules and the page), {pdf['clips']} clips, {pdf['images']} images, {pdf['forms']} nested forms: "
        f"{pdf['text objects'] + pdf['paths']} objects (the build stops at {MAX_OBJECTS})"])


if __name__ == '__main__':
    fig, across, down, ruled, span = draw()
    plt.rcParams['pdf.fonttype'] = 42             # TrueType embedded: the PDF's text stays text
    vector = io.BytesIO()
    fig.savefig(vector, format='pdf', facecolor='white', metadata={'CreationDate': None})
    pdf = check_pdf(vector.getvalue(), fig)       # checked in memory: nothing is written unless every check passes
    big = io.BytesIO()
    fig.savefig(big, format='png', dpi=lean.DPI * SUPER, facecolor='white')
    plt.close(fig)
    size = (int(W / 25.4 * lean.DPI), int(H / 25.4 * lean.DPI))
    Image.open(big).convert('RGB').resize(size, Image.LANCZOS).save(HERE / f'{NAME}.png', dpi=(lean.DPI, lean.DPI))
    write_tsv()
    write_md()
    suffixes = ['png', 'tsv', 'md']
    if '--pdf' in sys.argv:                       # on the owner's word on the art only: a PNG until then
        (HERE / f'{NAME}.pdf').write_bytes(vector.getvalue())
        suffixes.append('pdf')
    for suffix in suffixes:
        print('wrote', rel(HERE / f'{NAME}.{suffix}'))
    if '--report' in sys.argv:
        report(across, down, ruled, span, pdf)
        print('\n'.join(REPORT))
