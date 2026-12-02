#!/usr/bin/env python3
"""Supplementary Data 3 of the CatLog paper: the test on the papers people reviewed.

Writes writing/<the folder of the paper files>/supplementary/Supplementary_Data_3_test.xlsx with seven sheets:
  Read me          what the file holds, every column in plain words, and the registered totals recounted from it
  Papers           the 1,257 papers, which comparisons each is in, and why any is left out
  Values           one row per value of each source in each comparison: the value, how it was decided, its verdict
  People's check   each number two people looked up in its paper, their answers and the agents' verdicts
  People's check by source
                   the numbers the agents had called a wrong number, by source and by the kind the agents called: found
                   wrong by people / looked up; the controls; one line for each of the 34 papers
  Plan             the plan's 59 versions, numbered in order: the stage each falls in and what it changed in what is
                   measured or how it is scored (no version identifier, date or time; not each version's full text)
  Instructions     the full text of the two reading instructions and the two judge instructions
If the Values sheet would pass Excel's row limit, or the workbook 25 MB, the build writes instead
Supplementary_Data_3_test.zip holding the workbook (Values replaced by a pointer) and the values as a CSV.

Inputs, read only. No paper text is opened: nothing under texts/ or papers/.
  writing/research/three_way_test_20261118/
      build.py              loaded as the test's own scorers load it, for its value lists (readings(), the plain
                            readings' conversion), people's verdicts (people(), person_of()) and verdict checks
      arms.json, run/key.json, run/judged/, run/plain/, run/sample.json, run/jobs.json, run/results_set.json,
      run/fig3_numbers_20261130.json, run_basic/key_basic.json, run_basic/judged/, run_basic/plain/,
      run_basic/results_basic.json, run_basic/text_only_try.json, run_basic_left_out/plain_raw/,
      people_check/sample.json, key_owner_only.json, result.json, result_by_kind.json,
      plain_prompt.txt, basic_prompt.txt, judge_prompt.md, judge_prompt_two.md, and PLAN.md's git history
  work/three_way_test_20261118/values.json.gz     CatLog's and EnzyExtract's values (build.py values)
  work/enzyextract_broad_20261118/thedata.tsv     EnzyExtract's database in its file order: only to name each of its
                                                  values by its row (checked cell by cell against the values)
  work/people_check_20261127/returned/*.answers.tsv   the two people's answers as read from their returned workbooks
  human_review/decisions.jsonl                    through build.py people(), which checks its sha256
  papers.tsv at the freeze tag                    DOIs (a paper without a PMID is named by its DOI)
  work/code_export/scrub_names.tsv                people's names, used only to check that no output names one

What is left out on purpose:
  - publisher text: quoted lines, the printed line text, the judges' evidence notes and the people's notes (both quote
    the papers). The printed cell, short labels (enzyme, variant, substrate, a place such as "Table 2") and numbers stay.
  - database numbers: EnzyExtract's database is released under CC BY-NC 4.0, so, as the paper's Data availability
    says, each of its values is named by its 0-based row in its released file TheData.parquet (sha256 903023a9...), and
    its numbers, cells and labels are not copied. The simpler review page showed records taken from five databases:
    a value matched to a confirmation there is marked, without the database's number.
  - names: the two people who looked up numbers are "person 1" (more numbers) and "person 2"; this script holds no
    name, and it maps them from the input files without writing a name.
  - the models that judged: every judge is "a judge" (the paper names the judging models once, in its Methods); the two
    readings are named as the paper names them, "Opus 5.5 with CatLog's rules" and "Opus 5.5 given a two-line request".
  - how the sessions were run (session counts, pauses, logins, disk space, the session checks): a plan version that
    changed only that says so in one line.

Checks (the build stops on any):
  - the inputs are the test's (decisions sha256 in build.people(), the EnzyExtract table's sha256 and row count, every
    EnzyExtract value's cell equal to its named row's cell, the instructions' sha256 as registered);
  - every registered total is recounted from the rows written to the Values sheet, by this script's own counting
    (no scorer function): for all three comparisons, all four registered scoring rules and kcat, Km, kcat/Km apart and
    together, the papers, the papers holding a wrong number and the sign test, the totals behind recall and
    precision, and the bootstrap intervals (the registered generator, seed and draws); the judges' verdict counts, how
    each value of the third comparison was decided, the judge quiz, the second judge's agreement, the judges'
    agreement with people's confirmations, Fig. 3's classes and F1; and from the People's check sheet, the people's
    check by source, its controls, papers and the two people's agreement, and its count by kind;
  - every cell of the sheet People's check by source is recounted from the People's check sheet's rows and equals both
    people's-check files: each source and kind against result_by_kind.json and against result.json's own rows, each
    source's total and the controls against result.json's registered score, each kind's total against
    result_by_kind.json; the totals are the ones the paper gives (CatLog 4 of 5, Opus 5.5 given a two-line request 57 of
    79, EnzyExtract's database 41 of 51, Opus 5.5 with CatLog's rules 5 of 29; by kind 56 of 56, 33 of 41, 18 of 67;
    controls 36 of 47); its 34 paper lines (25 papers for person 1, 12 for person 2, 3 shared) add up to the table, the
    controls, the 240 numbers asked and the answers the rule could not read;
  - the Read me claims what the data hold: the recounted results name Fig. 3a as the count made for the figure after
    the results, and every other label naming Fig. 3a says so; the people's check among the recounted results holds only
    the registered score; for a number of EnzyExtract's the People's check sheet leaves only the value empty; the
    placeholders the Read me names are in the instructions;
  - every PLAN.md commit has one plain line here, and no line is extra; the versions are numbered 1 to 59 in commit
    order, and the milestones (registered, amended, last before the first result, the two-line reading registered,
    after the results) sit at the versions the plan's own record puts them;
  - no cell of any sheet, and not this script, names a person (the private names file) or holds an e-mail address;
    no header, Read me line, Plan cell, Papers reason, instruction's 'Used by' line or word of this file's own
    vocabulary holds an in-house word, a calendar date, clock time or version identifier, an author citation, a stand-in
    paper id, or a word about how the sessions were run (usage, pauses, costs, accounts, logins, disk, the session
    launcher or its checks); no Plan cell holds a percentage;
  - none of those words, nor any text of the sheet People's check by source, holds one ruled out of the visible text: F1
    (or another name for that score), "set aside" or "set apart", "credit", or "first comparisons" (the comparisons the
    two-line reading drew on are "the other two comparisons"); the judges' verdict codes stay verbatim in the
    Instructions sheet and are in the Read me only in the one line, under the columns of Instructions, that maps each
    code, as both judge instructions list them, to the plain verdict the Values sheet gives; no Plan cell names a figure;
  - no cell of any sheet names a judging model: no Claude, Fable, Sonnet, Haiku or model ID, and Opus only in the two
    readings' names or in a clause that says nothing of judging;
  - no cell is a formula or an error value: a text that starts with '=' (or reads like an error code) is written as
    text, and the written sheets are scanned for formula and error cells;
  - the workbook is the same bytes on every run: no time stamp in its properties, one fixed time on every zip member;
  - no output file is over 25 MB.

Usage: python3 -I -B writing/supplementary/build_supp_data_3.py
"""
import csv
import gzip
import hashlib
import importlib.util
import io
import json
import math
import re
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent                  # writing/supplementary
ROOT = HERE.parents[1]                                  # the CatLog folder
TEST = ROOT / 'writing/research/three_way_test_20261118'
WORK_VALUES = ROOT / 'work/three_way_test_20261118/values.json.gz'
THEDATA = ROOT / 'work/enzyextract_broad_20261118/thedata.tsv'
ANSWERS = ROOT / 'work/people_check_20261127/returned'
NAMES_FILE = ROOT / 'work/code_export/scrub_names.tsv'
OUT = ROOT / 'writing/<the folder of the paper files>/supplementary'
NAME = 'Supplementary_Data_3_test'
MAX_BYTES = 25 * 1000 * 1000                            # "no file over 25 MB", taken in decimal megabytes (stricter)
EXCEL_ROWS = 1048576
BASIC_PROMPT_SHA = '0dea74f294789ade3ca8116bc49a0b51397d9f33ceeb9ed213457f174630cadb'   # build_basic.PROMPT_SHA
SI_SHA = '903023a9ec5366a4a560c1e11b5f6dca9ef5a27a6686ef633e7297866126290b'          # TheData.parquet
PARQUET_PYTHON = '/opt/miniconda3/envs/bioinfo-tools/bin/python'   # has pyarrow (python3 -I has none); only counts rows
csv.field_size_limit(10 ** 9)


def stop(what):
    sys.exit(f'STOP {what}')


def same(what, got, want):
    if got != want:
        stop(f'{what}: got {got!r}, expected {want!r}')


def sha_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


T = load('tw_build_supp3', TEST / 'build.py')

# =============================================================================================== words of this file
CATLOG, RULES_SRC, TWO_SRC, EE_SRC = 'CatLog', "Opus 5.5 with CatLog's rules", 'Opus 5.5 given a two-line request', "EnzyExtract's database"
COMP_NAME = {'A': RULES_SRC, 'B': EE_SRC, 'C': TWO_SRC}     # the column "CatLog compared with"
LETTER = {v: k for k, v in COMP_NAME.items()}
PREFIX = {CATLOG: 'C', RULES_SRC: 'R', TWO_SRC: 'T', EE_SRC: 'E'}
VERDICT = {                                                 # the judges' nine verdicts, and agreement, in plain words
    'agreed': 'right',
    'measured_here_at_this_scale': 'right',
    'as_printed_but_misprint': 'misprint kept as printed',
    'corrected_misprint': 'misprint corrected',
    'measured_here_other_scale': 'wrong number: another scale',
    'not_this_metric': 'wrong number: another kind of value',
    'not_found_in_paper': 'wrong number: not in the paper',
    'credited_to_earlier_work': 'reprinted from another paper',
    'repeat_of_one_printed_value': 'listed twice',
    'cannot_decide': 'undecided',
    'limit': 'a limit',
}
BACK = {w: k for k, w in VERDICT.items() if k not in ('agreed', 'limit')}   # plain word -> the judge's verdict
WRONG_W = {VERDICT['measured_here_other_scale'], VERDICT['not_this_metric'], VERDICT['not_found_in_paper']}
AGREED = 'same number from every source compared'
JUDGE = 'a judge'                                          # every judge; the paper's Methods names the models once
PERSON = "a person's confirmation"
HOW_BASIC = {                                               # build_basic.py's steps, in plain words
    'person': PERSON,
    'carried: its own verdict in the first run': 'carried from the other comparisons: its own verdict there',
    'carried: agreed with the first plain reading': f'carried from the other comparisons: same number as {RULES_SRC}',
    'carried: a value judged in the first run': 'carried from the other comparisons: the verdict of an equal value',
    'a limit (< or >): left out': 'left out: the reading gave it as a limit (< or >)',
}
HOW_BASIC_BACK = {w: k for k, w in HOW_BASIC.items()}
OUT_OF_SCOPE_HOW = 'not decided: outside this comparison'
SCOPE_NO_KCAT = 'no: its record holds no kcat'
SCOPE_EE_POOL = 'no: same number as a CatLog value on a record without a kcat'
CONFIRMED = {'present': 'confirmed on the review page', 'older': 'confirmed on the simpler page'}
MARK = {'named': 'worked out', 'flagged': 'worked out', 'said': 'worked out', 'bound': 'a limit (< or >)'}
RULE_WORDS = {                                              # the four registered scoring rules
    'printed_here (primary)': 'the registered primary rule',
    'measured_here': 'measured in the paper only',
    'printed_here, misprint corrected': 'the primary rule with misprints corrected',
    'measured_here, misprint corrected': 'measured in the paper only, misprints corrected',
}
RULE_SETS = {                                               # (counts as right, counts neither way), in plain words
    'printed_here (primary)': ({'right', 'misprint kept as printed', 'reprinted from another paper'}, {'listed twice'}),
    'measured_here': ({'right', 'misprint kept as printed'}, set()),
    'printed_here, misprint corrected': ({'right', 'misprint corrected', 'reprinted from another paper'}, {'listed twice'}),
    'measured_here, misprint corrected': ({'right', 'misprint corrected'}, set()),
}
ALWAYS_OUT = {'undecided', 'a limit'}
for _rule, (_right, _neutral) in T.RULES.items():           # the plain sets are the registered sets, word for word
    same(f'rule {_rule}: right', {VERDICT[v] for v in _right}, RULE_SETS[_rule][0])
    same(f'rule {_rule}: neither', {VERDICT[v] for v in _neutral}, RULE_SETS[_rule][1])
same('wrong numbers', {VERDICT[v] for v in T.WRONG_NUMBER}, WRONG_W)
ROLE = {'judged wrong (drawn)': 'drawn: the agents had called it a wrong number',
        'CatLog value for the same thing': "CatLog's value for the same constant and substrate",
        'control: judged right': 'control: the agents had called it right'}
KEY_SOURCE = {'CatLog': CATLOG, 'Opus 5.5 with CatLog rules': RULES_SRC, 'Opus 5.5': TWO_SRC, 'EnzyExtract': EE_SRC}
KEY_HOW = {'judge (main test)': JUDGE, 'agreement': AGREED, 'Opus judge': JUDGE, **HOW_BASIC}


def place(where):
    """Only the place a reading named ('Table 2', 'Fig. 3B legend', 'Results'): the words after it can be a section
    heading or a row label copied from the paper."""
    return re.split(r'[,(;]', str(where or ''), maxsplit=1)[0].strip()[:30]


def why_plain(why):
    """The people's check scorer's reason for 'cannot tell', in plain words (the copied label and unit have columns)."""
    if why.startswith('unit not known'):
        return 'the copied unit could not be read'
    if why.startswith('label not readable'):
        return 'the copied label could not be read'
    if why == 'no number or unit copied':
        return 'no readable number, or no unit, was copied'
    if why == 'no Yes or No':
        return 'neither Yes nor No was given'
    stop(f'a reason for cannot tell with no plain words: {why!r}')


# ======================================================================================================== inputs
def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, text=True, check=True).stdout


with gzip.open(WORK_VALUES, 'rt') as fh:
    _vals = json.load(fh)
ALLV, VMETA = _vals['papers'], _vals['meta']
same('values: the export of the freeze', VMETA['export_sha256'], T.B.EXPORT_SHA)
ARMS, SET = T.ARMS, T.SET
PAPERS = list(SET['papers'])
same('papers in the test', len(PAPERS), 1257)
PAGE, THREE_WAY = SET['page'], set(SET['three_way'])
SAMPLE = json.loads((TEST / 'run/sample.json').read_text())
CENSUS = [p for p in PAPERS if p in set(SAMPLE['analysed'])]
same('papers analysed', len(CENSUS), 1155)
KEY = json.loads((TEST / 'run/key.json').read_text())
KB = json.loads((TEST / 'run_basic/key_basic.json').read_text())
BASIC = [p for p in PAPERS if p in KB]
same('papers read by the two-line request', len(BASIC), 1151)
RES = json.loads((TEST / 'run/results_set.json').read_text())
RESB = json.loads((TEST / 'run_basic/results_basic.json').read_text())
FIG3 = json.loads((TEST / 'run/fig3_numbers_20261130.json').read_text())
SECOND = set(json.loads((TEST / 'run/jobs.json').read_text())['second_agent'])
TEXT_ONLY = {x['pmid'] for rec in json.loads((TEST / 'run_basic/text_only_try.json').read_text()) for x in rec['papers']}
LEFT_OUT_READ = {f.stem for f in (TEST / 'run_basic_left_out/plain_raw').glob('*.json')}

# DOIs at the freeze tag (a paper without a PMID is named by its DOI)
_ptsv = list(csv.DictReader(T.B.git_show('papers.tsv').splitlines(), delimiter='\t'))
ST = {r['pmid']: r for r in _ptsv}
DOI_OF = {r['pmid']: (r.get('doi') or '').strip() for r in _ptsv}
DOI_MAP = {}
for r in _ptsv:
    d = (r.get('doi') or '').strip().lower()
    if d:
        DOI_MAP[d] = r['pmid']
        DOI_MAP[d.replace('/', '_')] = r['pmid']
STANDIN = re.compile(r'^NP[0-9A-F]{8}$')


def paper_id(p):
    if STANDIN.match(p):
        if not DOI_OF.get(p):
            stop(f'a stand-in paper id with no DOI at the tag: {p}')
        return DOI_OF[p]
    if not p.isdigit():
        stop(f'a paper id that is neither a PMID nor a stand-in: {p}')
    return p


# EnzyExtract's rows: build.py values grouped the rows of thedata.tsv (written from TheData.parquet in order) by paper
same('thedata.tsv: the copy the values were made from', sha_file(THEDATA), VMETA['thedata_tsv_sha256'])
same("TheData.parquet: EnzyExtract's released file", sha_file(T.B.SI), SI_SHA)
EE_ROWS, EE_CELLS = defaultdict(list), []
with open(THEDATA, encoding='utf-8', newline='') as fh:
    for i, r in enumerate(csv.DictReader(fh, delimiter='\t')):
        EE_CELLS.append({'kcat': (r['kcat'] or '').strip(), 'Km': (r['km'] or '').strip(), 'kcat/Km': (r['kcat_km'] or '').strip()})
        k = r['pmid'].strip()
        p = k if k in ST else DOI_MAP.get(k.lower())
        if p:
            EE_ROWS[p].append(i)
_count = subprocess.run([PARQUET_PYTHON, '-I', '-c', 'import sys, pyarrow.parquet as pq; '
                         'print(pq.ParquetFile(sys.argv[1]).metadata.num_rows)', str(T.B.SI)],
                        capture_output=True, text=True, check=True).stdout   # the interpreter build.py extract names
same('TheData.parquet rows, as many as in its table copy', int(_count), len(EE_CELLS))


def ee_row(p, v):
    """The 0-based row of TheData.parquet that holds EnzyExtract value v, checked against the row's own cell."""
    m = re.fullmatch(r'e(\d+):(kcat|Km|kcat/Km)', v['id'])
    if not m or int(m.group(1)) >= len(EE_ROWS.get(p, [])):
        stop(f'{p}: an EnzyExtract value id that names no row: {v["id"]}')
    row = EE_ROWS[p][int(m.group(1))]
    same(f'{p} {v["id"]}: the named row holds this cell', EE_CELLS[row][m.group(2)], v['raw'])
    return row


# ================================================================================================ the comparisons
def cell(v):
    """The cell as the source wrote it: the printed cell and unit (CatLog, Opus 5.5 with CatLog's rules), or the number
    and unit the two-line reading wrote; cut at 100 characters."""
    c = f"{v.get('raw')} {v.get('raw_unit') or ''}".strip()
    return c if len(c) <= 100 else c[:99] + '…'


def labels(v):
    s = T.shown(v, 'catlog')                                 # the labels as the judges saw them (cut at 120, 120, 80)
    return s['enzyme'], s['variant'], s['substrate']


DECIDED, _ = T.people(CENSUS, ALLV)
VCOLS = ['CatLog compared with', 'PubMed ID or DOI', 'Source', 'Value ID', 'Constant',
         'Value in catalogue units (kcat s⁻¹, Km mM, kcat/Km mM⁻¹ s⁻¹)', 'As the source wrote it',
         "Row in EnzyExtract's released file", 'Enzyme', 'Variant', 'Substrate', 'Counted in this comparison',
         'Same number as', 'How it was decided', 'Verdict', "People's review", "Second judge's verdict",
         'Marked by the reading itself', 'Put to the judge with a known answer', "That judge's verdict on it"]
C_COMP, C_PAPER, C_SRC, C_VID, C_METRIC, C_VALUE, C_CELL, C_EEROW, C_ENZ, C_VAR, C_SUB, C_SCOPE, C_PAIR, C_HOW, \
    C_VERDICT, C_PEOPLE, C_SECOND, C_MARK, C_QUIZ, C_QUIZV = range(len(VCOLS))
VROWS = []
PER_PAPER = {}                                              # per paper: value counts for the Papers sheet


def vrow(comp, p, src, k, v, scope, pair, how, verdict, people='', second='', mark='', quiz='', quizv=''):
    is_ee = src == EE_SRC
    enz, var, sub = ('', '', '') if is_ee else labels(v)
    VROWS.append([COMP_NAME[comp], paper_id(p), src, f'{PREFIX[src]}{k}', v['metric'],
                  None if is_ee else float(v['value']), '' if is_ee else cell(v), ee_row(p, v) if is_ee else None,
                  enz, var, sub, scope, '' if pair is None else pair, how, verdict, people, second, mark, quiz, quizv])


def main_paper(p):
    """Comparisons A (CatLog against Opus 5.5 with CatLog's rules) and B (against EnzyExtract's database), as
    build.py score reads one paper: its readings, the key's pairs, scope and flags, the first and second judges."""
    R, _ = T.readings(p, ALLV, TEST / 'run')
    k1 = KEY[p]
    flag = {s: set(k1['flags'][s]) for s in k1['flags']}
    V = T.read_checks(TEST / 'run/judged' / p, k1['parts']) if k1['parts'] else {}
    if V is None:
        stop(f'{p}: a verdict file is missing')
    V2 = T.read_checks(TEST / 'run/judged' / p, k1['parts'], 2) if k1['parts'] else None
    same(f'{p}: a second judge exactly on the seeded papers', V2 is not None, p in SECOND)
    J, J2 = {s: {} for s in R}, {s: {} for s in R}
    for i, (s, k) in k1['index'].items():
        if k in flag[s]:
            J[s][k] = (V.get(i) or {}).get('verdict', 'cannot_decide')
    for i in (V2 or {}):                                     # build.py score counts every id both judges gave
        if i in V:
            s, k = k1['index'][i]
            J2[s][k] = V2[i]['verdict']
    PV = T.person_of(p, R, DECIDED)
    people = {sk: CONFIRMED[page] for sk, (verdict, page) in PV.items() if verdict == 'confirmed'}
    if any(verdict != 'confirmed' for verdict, _ in PV.values()):
        stop(f'{p}: a person rejected a value (the plan found none)')
    cp = {a: b for a, b in k1['pairs_cp']}
    pc = {b: a for a, b in k1['pairs_cp']}
    ce = {a: b for a, b in k1['pairs_ce']}
    ec = {b: a for a, b in k1['pairs_ce']}
    out_e = set(k1['out_e'])

    def how_verdict(s, k):
        if k in flag[s]:
            return JUDGE, VERDICT[J[s][k]]
        return AGREED, VERDICT['agreed']
    for k, v in enumerate(R['catlog']):
        how, verdict = how_verdict('catlog', k)
        sec = VERDICT[J2['catlog'][k]] if k in J2['catlog'] else ''
        vrow('A', p, CATLOG, k, v, 'yes', f'R{cp[k]}' if k in cp else None, how, verdict, people.get(('catlog', k), ''), sec)
    for k, v in enumerate(R['plain']):
        how, verdict = how_verdict('plain', k)
        sec = VERDICT[J2['plain'][k]] if k in J2['plain'] else ''
        vrow('A', p, RULES_SRC, k, v, 'yes', f'C{pc[k]}' if k in pc else None, how, verdict, people.get(('plain', k), ''), sec)
    if k1['covered']:
        for k, v in enumerate(R['catlog']):
            how, verdict = how_verdict('catlog', k)
            sec = VERDICT[J2['catlog'][k]] if k in J2['catlog'] else ''
            vrow('B', p, CATLOG, k, v, 'yes' if v['kcat_record'] else SCOPE_NO_KCAT, f'E{ce[k]}' if k in ce else None,
                 how, verdict, people.get(('catlog', k), ''), sec)
        for k, v in enumerate(R['enzyextract']):
            if k in flag['enzyextract']:
                how, verdict = JUDGE, VERDICT[J['enzyextract'][k]]
            elif k in out_e:
                how, verdict = OUT_OF_SCOPE_HOW, ''
            else:
                how, verdict = AGREED, VERDICT['agreed']
            sec = VERDICT[J2['enzyextract'][k]] if k in J2['enzyextract'] else ''
            vrow('B', p, EE_SRC, k, v, SCOPE_EE_POOL if k in out_e else 'yes', f'C{ec[k]}' if k in ec else None,
                 how, verdict, people.get(('enzyextract', k), ''), sec)
    PER_PAPER.setdefault(p, {})['rules_values'] = len(R['plain'])
    return R


def basic_paper(p, R1):
    """Comparison C (CatLog against Opus 5.5 given a two-line request), as build_basic.py score reads one paper: how
    each flagged value was decided (key_basic.json), its judges' verdicts, the quiz, the reading's own marks."""
    kk = KB[p]
    plain = T.readings(p, ALLV, TEST / 'run_basic')[0]['plain']
    R2 = {'catlog': R1['catlog'], 'plain': plain, 'enzyextract': R1['enzyextract']}
    rows = json.loads((TEST / 'run_basic/plain' / f'{p}.json').read_text())['rows']
    flag = {s: set(kk['flags'][s]) for s in kk['flags']}
    V = T.read_checks(TEST / 'run_basic/judged' / p, kk['parts']) if kk['parts'] else {}
    if V is None:
        stop(f'{p}: a verdict file of the third comparison\'s judges is missing')
    inv = {(s, k): i for i, (s, k) in kk['index'].items()}
    quiz = {**{sk: 'known right' for sk in kk['known_right']}, **{sk: 'known wrong' for sk in kk['known_wrong']}}
    PV = T.person_of(p, R2, DECIDED)
    people = {sk: CONFIRMED[page] for sk, (verdict, page) in PV.items() if verdict == 'confirmed'}
    cp = {a: b for a, b in kk['pairs_cp']}
    pc = {b: a for a, b in kk['pairs_cp']}

    def how_verdict(s, k):
        if k not in flag[s]:
            return AGREED, VERDICT['agreed']
        d = kk['decided'].get(f'{s}:{k}')
        if d:
            verdict, how = d
            if how == 'a limit (< or >): left out':
                same(f'{p} {s}:{k}: a limit is decided cannot_decide', verdict, 'cannot_decide')
                return HOW_BASIC[how], VERDICT['limit']
            if how == 'person':
                same(f'{p} {s}:{k}: a person decided it: confirmed there', people.get((s, k), '') != '', True)
            return HOW_BASIC[how], VERDICT[verdict]
        return JUDGE, VERDICT[(V.get(inv[(s, k)]) or {}).get('verdict', 'cannot_decide')]

    def quiz_of(s, k):
        q = quiz.get(f'{s}:{k}', '')
        return (q, VERDICT[(V.get(inv[(s, k)]) or {}).get('verdict', 'cannot_decide')]) if q else ('', '')
    for k, v in enumerate(R2['catlog']):
        how, verdict = how_verdict('catlog', k)
        q, qv = quiz_of('catlog', k)
        vrow('C', p, CATLOG, k, v, 'yes', f'T{cp[k]}' if k in cp else None, how, verdict, people.get(('catlog', k), ''),
             quiz=q, quizv=qv)
    for k, v in enumerate(plain):
        how, verdict = how_verdict('plain', k)
        q, qv = quiz_of('plain', k)
        mk = rows[int(v['id'][1:])].get('self_marked') or ''
        vrow('C', p, TWO_SRC, k, v, 'yes', f'C{pc[k]}' if k in pc else None, how, verdict, people.get(('plain', k), ''),
             mark=MARK[mk] if mk else '', quiz=q, quizv=qv)
    PER_PAPER.setdefault(p, {})['two_values'] = len(plain)


for p in CENSUS:
    R1 = main_paper(p)
    if p in KB:
        basic_paper(p, R1)
print('Values rows:', len(VROWS), dict(Counter((r[C_COMP], r[C_SRC]) for r in VROWS)))

# ===================================================================================== recount from the Values rows
COMP_PAPERS = {'A': CENSUS, 'B': [p for p in CENSUS if KEY[p]['covered']], 'C': BASIC}
OTHER = {'A': RULES_SRC, 'B': EE_SRC, 'C': TWO_SRC}
BY = defaultdict(list)                                      # (comparison, paper) -> its Values rows
for r in VROWS:
    BY[(LETTER[r[C_COMP]], r[C_PAPER])].append(r)


def sign_p(a, b):
    n, k = a + b, min(a, b)
    return 1.0 if n == 0 else float(min(Fraction(1), 2 * Fraction(sum(comb(n, i) for i in range(k + 1)), 2 ** n)))


def paper_counts(rows, other, rule, metric):
    """One paper's counts from its Values rows alone: the reference, each side's values counted and held, and its
    wrong numbers (the plan's "Scoring a comparison")."""
    right, neutral = RULE_SETS[rule]
    side = {CATLOG: 'x', other: 'y'}
    inm = [r for r in rows if r[C_SCOPE] == 'yes' and (metric == 'all' or r[C_METRIC] == metric)]
    ids = {(r[C_SRC], r[C_VID]): r for r in inm}
    c = {'ref': 0, 'x_held': 0, 'x_n': 0, 'y_held': 0, 'y_n': 0, 'x_wrong_numbers': 0, 'y_wrong_numbers': 0}
    ok = set()
    for r in inm:
        s = side[r[C_SRC]]
        if r[C_VERDICT] in WRONG_W:
            c[f'{s}_wrong_numbers'] += 1
        if r[C_VERDICT] in neutral or r[C_VERDICT] in ALWAYS_OUT:
            continue
        c[f'{s}_n'] += 1
        if r[C_VERDICT] in right:
            c[f'{s}_held'] += 1
            ok.add((r[C_SRC], r[C_VID]))
    for r in inm:
        if r[C_SRC] != CATLOG:
            continue
        partner = (other, r[C_PAIR]) if r[C_PAIR] else None
        if partner in ids:
            c['ref'] += ((CATLOG, r[C_VID]) in ok) or (partner in ok)
    paired = {(r[C_SRC], r[C_VID]) for r in inm if r[C_PAIR] and ((CATLOG if r[C_SRC] != CATLOG else other), r[C_PAIR]) in ids}
    c['ref'] += sum(1 for x in ok if x not in paired)
    return c


def boot(rs, n_draws=10000, seed=20261031):
    """The registered paired paper bootstrap: the same generator, seed and draws, ratios of sums per draw."""
    a = {k: np.array([r[k] for r in rs], float) for k in ('ref', 'x_held', 'x_n', 'y_held', 'y_n')}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(rs), (n_draws, len(rs)))
    out = {}
    for name, (nx, dx, ny, dy) in {'recall': ('x_held', 'ref', 'y_held', 'ref'), 'precision': ('x_held', 'x_n', 'y_held', 'y_n')}.items():
        ex, ey = a[nx].sum() / max(a[dx].sum(), 1), a[ny].sum() / max(a[dy].sum(), 1)
        d = a[nx][idx].sum(1) / np.maximum(a[dx][idx].sum(1), 1) - a[ny][idx].sum(1) / np.maximum(a[dy][idx].sum(1), 1)
        lo, hi = np.percentile(d, [2.5, 97.5])
        out[name] = {'x': float(ex), 'y': float(ey), 'diff': float(ex - ey), 'lo': float(lo), 'hi': float(hi)}
    f = lambda h, n, ref: 2 * h / np.maximum(n + ref, 1)  # noqa: E731
    fx = float(f(a['x_held'].sum(), a['x_n'].sum(), a['ref'].sum()))
    fy = float(f(a['y_held'].sum(), a['y_n'].sum(), a['ref'].sum()))
    d = f(a['x_held'][idx].sum(1), a['x_n'][idx].sum(1), a['ref'][idx].sum(1)) - f(a['y_held'][idx].sum(1), a['y_n'][idx].sum(1), a['ref'][idx].sum(1))
    lo, hi = np.percentile(d, [2.5, 97.5])
    out['f1'] = {'x': fx, 'y': fy, 'diff': fx - fy, 'lo': float(lo), 'hi': float(hi)}
    return out


def recount(comp, rule, metric):
    other = OTHER[comp]
    rs = []
    for p in COMP_PAPERS[comp]:
        c = paper_counts(BY[(comp, paper_id(p))], other, rule, metric)
        rs.append({'pmid': p, **c})
    t = {k: sum(r[k] for r in rs) for k in ('ref', 'x_held', 'x_n', 'y_held', 'y_n', 'x_wrong_numbers', 'y_wrong_numbers')}
    ox = sum(r['x_wrong_numbers'] > 0 and not r['y_wrong_numbers'] for r in rs)
    oy = sum(r['y_wrong_numbers'] > 0 and not r['x_wrong_numbers'] for r in rs)
    return {'papers': len(rs), 'catlog_papers_wrong': sum(r['x_wrong_numbers'] > 0 for r in rs),
            'other_papers_wrong': sum(r['y_wrong_numbers'] > 0 for r in rs), 'only_catlog': ox, 'only_other': oy,
            'sign_test_p': sign_p(ox, oy), 'totals': t, **boot(rs), 'per_paper': rs}


def registered(comp, rule):
    if comp == 'C':
        return RESB['rules'][rule]
    return RES['rules'][rule]['catlog_vs_plain' if comp == 'A' else 'catlog_vs_enzyextract']


CHECKS = []                                                 # (what, recounted, registered) for the report


def check(what, got, want, tol=0.0):
    ok = (abs(got - want) <= tol) if isinstance(got, float) or isinstance(want, float) else got == want
    if not ok:
        stop(f'recount differs from the registered result: {what}: recounted {got!r}, registered {want!r}')
    CHECKS.append((what, got, want))


SKEY = {'A': 'plain', 'B': 'enzyextract', 'C': 'plain'}
RECOUNT = {}
for comp in 'ABC':
    for rule in T.RULES:
        reg_all = registered(comp, rule)
        for metric in ('all', 'kcat', 'Km', 'kcat/Km'):
            e, reg = recount(comp, rule, metric), reg_all[metric]
            RECOUNT[(comp, rule, metric)] = e
            tag = f'{COMP_NAME[comp]} | {rule} | {metric}'
            check(f'{tag}: papers', e['papers'], reg['papers'])
            w = reg['papers_with_a_wrong_number']
            check(f'{tag}: papers holding a wrong number, CatLog', e['catlog_papers_wrong'], w['catlog'])
            check(f'{tag}: papers holding a wrong number, other', e['other_papers_wrong'], w[SKEY[comp]])
            check(f'{tag}: only CatLog', e['only_catlog'], w['only_catlog'])
            check(f'{tag}: only the other', e['only_other'], w[f'only_{SKEY[comp]}'])
            check(f'{tag}: sign test P', e['sign_test_p'], w['sign_test_p'], 1e-300)
            for k, v in reg['totals'].items():
                check(f'{tag}: {k}', e['totals'][k], v)
            for m in ('recall', 'precision'):
                for q in ('x', 'y', 'diff', 'lo', 'hi'):
                    check(f'{tag}: {m} {q}', e[m][q], reg[m][q], 1e-12)
        same(f'{COMP_NAME[comp]} {rule}: papers in the scorer\'s order',
             [r['pmid'] for r in RECOUNT[(comp, rule, 'all')]['per_paper']], [r['pmid'] for r in reg_all['all']['per_paper']])
        for r, q in zip(RECOUNT[(comp, rule, 'all')]['per_paper'], reg_all['all']['per_paper']):
            if r != q:
                stop(f'{COMP_NAME[comp]} {rule} {r["pmid"]}: per-paper counts differ: {r} against {q}')
        fname = {'A': 'opus_with_rules', 'B': 'enzyextract', 'C': 'opus'}[comp]
        for q in ('x', 'y', 'diff', 'lo', 'hi'):
            check(f'{COMP_NAME[comp]} | {rule}: F1 {q}', RECOUNT[(comp, rule, 'all')]['f1'][q], FIG3['f1'][rule][fname][q], 1e-12)

# the judges' verdicts per source (build.py score's tally): each judged value once
tally = {'catlog': Counter(), 'plain': Counter(), 'enzyextract': Counter()}
for r in VROWS:
    if r[C_HOW] != JUDGE or LETTER[r[C_COMP]] == 'C':      # the judges of the first two comparisons
        continue
    if LETTER[r[C_COMP]] == 'A':
        tally['catlog' if r[C_SRC] == CATLOG else 'plain'][BACK[r[C_VERDICT]]] += 1
    elif r[C_SRC] == EE_SRC:
        tally['enzyextract'][BACK[r[C_VERDICT]]] += 1
for s in tally:
    check(f'verdicts of the first two comparisons\' judges on {s}', dict(tally[s]), RES['verdicts'][s])

# how each value of the comparison with the two-line request was decided, and its judges' verdicts
howc, opus_v = Counter(), Counter()
for r in VROWS:
    if LETTER[r[C_COMP]] != 'C' or r[C_HOW] == AGREED:
        continue
    if r[C_HOW] == JUDGE:                                    # in this comparison, its own judges
        howc['Opus judge'] += 1
        if r[C_SRC] == TWO_SRC:
            opus_v[f'plain: {BACK[r[C_VERDICT]]}'] += 1
    else:
        howc[HOW_BASIC_BACK[r[C_HOW]]] += 1
check('how each flagged value of the third comparison was decided', dict(howc), RESB['how_decided'])
check("the third comparison's judges' verdicts on the two-line reading", dict(opus_v), RESB['opus_verdicts'])
check('pairs both readings agree on', sum(1 for r in VROWS if LETTER[r[C_COMP]] == 'C' and r[C_SRC] == CATLOG and r[C_HOW] == AGREED), 48725)
quiz = Counter()
for r in VROWS:
    if r[C_QUIZ]:
        n = r[C_QUIZ].replace(' ', '_')
        quiz[n] += 1
        quiz[n + '_no_verdict'] += r[C_QUIZV] in ('listed twice', 'undecided')
        quiz[n + '_opus_agrees'] += r[C_QUIZV] in (RULE_SETS['printed_here (primary)'][0] if n == 'known_right' else WRONG_W)
for n in ('known_right', 'known_wrong'):
    for k in ('values', 'no_verdict', 'opus_agrees'):
        check(f'judge quiz {n} {k}', quiz[n if k == 'values' else f'{n}_{k}'], RESB['B4_judge_quiz'][n][k])

# the second judge: each value both judges gave a verdict on, once
sec = {}
for r in VROWS:
    if r[C_SECOND] and (LETTER[r[C_COMP]] == 'A' or r[C_SRC] == EE_SRC):
        sec[(r[C_PAPER], r[C_SRC], r[C_VID])] = (r[C_VERDICT], r[C_SECOND])
check('second judge: values', len(sec), RES['second_agent']['values'])
check('second judge: same verdict', sum(a == b for a, b in sec.values()), RES['second_agent']['same_verdict'])
check('second judge: same call on wrong number or not', sum((a in WRONG_W) == (b in WRONG_W) for a, b in sec.values()),
      RES['second_agent']['same_wrong_number_or_not'])

# the judges against people's confirmations (each judged value once)
jp = defaultdict(Counter)
for r in VROWS:
    if r[C_HOW] != JUDGE or not r[C_PEOPLE] or not (LETTER[r[C_COMP]] == 'A' or r[C_SRC] == EE_SRC):
        continue
    page = 'present' if r[C_PEOPLE] == CONFIRMED['present'] else 'older'
    for pg in (page, 'both'):
        if r[C_VERDICT] in ('listed twice', 'undecided'):
            jp[pg]['left_out'] += 1
            continue
        jp[pg]['of'] += 1
        jp[pg]['agree'] += r[C_VERDICT] in RULE_SETS['printed_here (primary)'][0]
        jp[pg]['wrong'] += r[C_VERDICT] in WRONG_W
for pg in ('present', 'older', 'both'):
    reg = RES['judge_and_person'][pg]
    check(f'judge and person, {pg}: agree', jp[pg]['agree'], reg['agree'])
    check(f'judge and person, {pg}: of', jp[pg]['of'], reg['of'])
    check(f'judge and person, {pg}: left out', jp[pg]['left_out'], reg['left_out'])
    check(f'judge and person, {pg}: confirmed value called not right', jp[pg]['of'] - jp[pg]['agree'],
          reg['judge_calls_a_confirmed_value_not_right']['values'])
    check(f'judge and person, {pg}: confirmed value called a wrong number', jp[pg]['wrong'],
          reg['judge_calls_a_confirmed_value_a_wrong_number']['values'])

# Fig. 3's classes: every in-scope value of each comparison by how it was decided and its verdict
for comp, fname in (('A', 'opus_with_rules'), ('B', 'enzyextract'), ('C', 'opus')):
    cls = {'catlog': Counter(), 'other': Counter()}
    for r in VROWS:
        if LETTER[r[C_COMP]] != comp or r[C_SCOPE] != 'yes':
            continue
        w = 'agreed' if r[C_HOW] == AGREED else ('cannot_decide' if r[C_VERDICT] == 'a limit' else BACK[r[C_VERDICT]])
        cls['catlog' if r[C_SRC] == CATLOG else 'other'][w] += 1
    for s in cls:
        check(f'Fig. 3 classes, {COMP_NAME[comp]}, {s}', dict(cls[s]), FIG3['classes'][fname][s])

# ================================================================================================= People's check
PS = json.loads((TEST / 'people_check/sample.json').read_text())
PK = json.loads((TEST / 'people_check/key_owner_only.json').read_text())
PRES = json.loads((TEST / 'people_check/result.json').read_text())
PKIND = json.loads((TEST / 'people_check/result_by_kind.json').read_text())
same('result.json: the file the count by kind was made from', sha_file(TEST / 'people_check/result.json'), PKIND['input']['sha256'])
NUMS = {n['id']: n for n in PS['numbers']}
same('numbers looked up', len(NUMS), 240)
same('papers looked up', len(PS['papers']), 34)
_who = {pp['pmid']: pp['person'] for pp in PS['papers']}
_people = sorted({w for w in _who.values() if w != 'both'})
same('two people', len(_people), 2)
_asked = {w: {n['id'] for n in PS['numbers'] if _who[n['pmid']] in (w, 'both')} for w in _people}
_order = sorted(_people, key=lambda w: (-len(_asked[w]), _people.index(w)))
PERSON_NO = {w: f'person {i + 1}' for i, w in enumerate(_order)}   # never written: only the neutral labels are
ANS = {}
for f in sorted(ANSWERS.glob('*.answers.tsv')):
    with open(f, encoding='utf-8', newline='') as fh:
        rows = {r['id']: r for r in csv.DictReader(fh, delimiter='\t')}
    whose = [w for w in _people if set(rows) == _asked[w]]
    same(f'one person whose numbers an answers file holds (file {len(ANS) + 1})', len(whose), 1)
    if whose[0] in ANS:
        stop('two answers files for one person')
    ANS[whose[0]] = rows
same('answers files', len(ANS), 2)
for w in _people:
    same(f'{PERSON_NO[w]}: numbers answered, as the score read them', sum(1 for a in ANS[w].values() if (a.get('found') or '').strip()),
         PRES['people'][w]['answered'])
CLS = {}
for r in PRES['rows']:
    CLS.setdefault((r['id'], r['person']), set()).add(r['person_class'])
for (nid, w), cs in CLS.items():
    same(f'{nid} {PERSON_NO[w]}: one class for an answer', len(cs), 1)
CLS = {k: next(iter(v)) for k, v in CLS.items()}
CANNOT = {(c['id'], c['person']): c['why'] for c in PRES['cannot_tell']}
QCOLS = ['Number', 'PubMed ID or DOI', 'Constant', 'Value asked (catalogue units)', 'Unit asked', 'Enzyme', 'Variant',
         'Substrate', 'Where a reading placed it', 'Person', 'Found in the paper', 'Number as printed (copied)',
         'Label (copied)', 'Unit (copied)', 'Citation beside it', 'Class by the registered rule', 'Counted',
         'Source holding the number', 'Why it was asked', "The agents' verdict", 'How the agents decided it',
         'Comparison in the Values sheet', 'Value ID in the Values sheet']
Q_NUM, Q_PAPER, Q_METRIC, Q_VALUE, Q_UNIT, Q_ENZ, Q_VAR, Q_SUB, Q_WHERE, Q_PERSON, Q_FOUND, Q_PRINTED, Q_LABEL, Q_QUNIT, \
    Q_CIT, Q_CLASS, Q_COUNTED, Q_SRC, Q_ROLE, Q_AGENTS, Q_HOW, Q_COMP, Q_VID = range(len(QCOLS))
VID_COMP = {CATLOG: 'A', RULES_SRC: 'A', EE_SRC: 'B', TWO_SRC: 'C'}
VINDEX = {(LETTER[r[C_COMP]], r[C_PAPER], r[C_VID]): r for r in VROWS}
QROWS = []
FIRST_EE = {}                                               # number -> the value asked is one of EnzyExtract's
for nid in sorted(NUMS):
    n = NUMS[nid]
    holders = PK['key'][nid]
    first_ee = FIRST_EE[nid] = KEY_SOURCE[holders[0]['source']] == EE_SRC   # the asked value and labels are EnzyExtract's
    for w in _order:
        a = ANS[w].get(nid)
        if a is None or not (a.get('found') or '').strip():
            continue
        if (nid, w) in CLS:
            klass, counted = VERDICT[CLS[(nid, w)]], 'yes'
            if (nid, w) in CANNOT:
                stop(f'{nid}: an answer both classed and cannot tell')
        elif (nid, w) in CANNOT:
            klass, counted = 'cannot tell', f'no: {why_plain(CANNOT[(nid, w)])}'
        else:
            stop(f'{nid} {PERSON_NO[w]}: an answer the score neither classed nor listed')
        found = a['found'].strip()
        if found.lower() == 'no' and counted == 'yes':
            same(f'{nid} {PERSON_NO[w]}: No is not in the paper', klass, VERDICT['not_found_in_paper'])
        for h in holders:
            src = KEY_SOURCE[h['source']]
            comp = VID_COMP[src]
            vid = f'{PREFIX[src]}{h["index"]}'
            vr = VINDEX.get((comp, paper_id(n['pmid']), vid))
            if vr is None:
                stop(f'{nid}: its holder {vid} is not in the Values sheet')
            agents = VERDICT['agreed'] if h['verdict'].startswith('agreed') else VERDICT[h['verdict']]
            same(f'{nid} {vid}: the agents\' verdict as in the Values sheet', agents, vr[C_VERDICT])
            if src != EE_SRC:
                ok = abs(vr[C_VALUE] - n['value']) <= 0.015 * max(abs(vr[C_VALUE]), abs(n['value']))
                same(f'{nid} {vid}: the value asked is this value (within 1.5%)', ok, True)
            copied = [(a.get(k) or '').strip() for k in ('printed_as', 'label', 'unit')]
            if any(len(x) > 40 for x in copied):
                stop(f'{nid} {PERSON_NO[w]}: a copied number, label or unit of more than 40 characters')
            cit = (a.get('citation') or '').strip()
            if cit.lower() not in ('yes', 'no', ''):
                cit = 'not Yes or No: text copied from the paper, left out'   # the rule reads it as not Yes
            QROWS.append([nid, paper_id(n['pmid']), n['metric'], None if first_ee else float(n['value']), n['unit'],
                          '' if first_ee else str(n.get('enzyme') or '')[:120], '' if first_ee else str(n.get('variant') or '')[:80],
                          '' if first_ee else str(n.get('substrate') or '')[:120], place(n.get('location')),
                          PERSON_NO[w], found, *copied, cit, klass, counted, src,
                          ROLE[h['role']], agents, KEY_HOW[h['decided_by']], COMP_NAME[comp], vid])
print("People's check rows:", len(QROWS))

# recount the people's check from its rows
RIGHT_P = RULE_SETS['printed_here (primary)'][0]
bysrc, ctrl, conf, pap = defaultdict(Counter), Counter(), Counter(), defaultdict(dict)
for q in QROWS:
    if q[Q_COUNTED] != 'yes':
        continue
    if q[Q_ROLE] == ROLE['judged wrong (drawn)']:
        b = bysrc[q[Q_SRC]]
        b['checked'] += 1
        b['person_says_wrong'] += q[Q_CLASS] in WRONG_W
        b['same_class'] += q[Q_CLASS] == q[Q_AGENTS]
        d = pap[(q[Q_PAPER], q[Q_SRC])]
        d[q[Q_PERSON]] = d.get(q[Q_PERSON], False) or q[Q_CLASS] in WRONG_W
    elif q[Q_ROLE] == ROLE['control: judged right']:
        ctrl['checked'] += 1
        ctrl['person_says_right'] += q[Q_CLASS] in RIGHT_P
    else:
        conf['checked'] += 1
        conf['person_says_right'] += q[Q_CLASS] in RIGHT_P
SRC_BACK = {v: k for k, v in KEY_SOURCE.items()}
for s, b in bysrc.items():
    reg = PRES['by_source'][SRC_BACK[s]]
    for k in ('checked', 'person_says_wrong', 'same_class'):
        check(f"people's check, {s}: {k}", b[k], reg[k])
check("people's check: sources", set(SRC_BACK[s] for s in bysrc), set(PRES['by_source']))
for k in ('checked', 'person_says_right'):
    check(f"people's check, controls: {k}", ctrl[k], PRES['controls'][k])
    check(f"people's check, CatLog's values for the same thing: {k}", conf[k], PRES['catlog_values_for_the_same_thing'][k])
papc = defaultdict(Counter)
for (p, s), d in pap.items():
    papc[s]['drawn_and_answered'] += 1
    papc[s]['hold_a_wrong_number_by_the_answers'] += any(d.values())
for s, c in papc.items():
    check(f"people's check, papers, {s}", dict(c), PRES['papers'][SRC_BACK[s]])
per_num = defaultdict(dict)
for q in QROWS:
    per_num[q[Q_NUM]][q[Q_PERSON]] = q[Q_CLASS]
both = [nid for nid, d in per_num.items() if len(d) == 2]
check("people's check: numbers both people answered", len(both), PRES['agreement_on_shared_papers']['numbers_both_answered'])
check("people's check: same class", sum(len(set(per_num[n].values())) == 1 for n in both), PRES['agreement_on_shared_papers']['same_class'])
check("people's check: same call on wrong number or not",
      sum(len({c in WRONG_W for c in per_num[n].values()}) == 1 for n in both), PRES['agreement_on_shared_papers']['same_wrong_or_not'])
for kind, d in PKIND['kinds'].items():
    rs = [q for q in QROWS if q[Q_COUNTED] == 'yes' and q[Q_ROLE] == ROLE['judged wrong (drawn)'] and q[Q_AGENTS] == VERDICT[kind]]
    check(f"people's check by kind, {kind}: rows", len(rs), d['rows'])
    check(f"people's check by kind, {kind}: found wrong", sum(q[Q_CLASS] in WRONG_W for q in rs), d['found_wrong'])
same("the People's check sheet's counted rows are result.json's rows, one for one",
     Counter((q[Q_NUM], q[Q_PERSON], SRC_BACK[q[Q_SRC]], q[Q_ROLE]) for q in QROWS if q[Q_COUNTED] == 'yes'),
     Counter((r['id'], PERSON_NO[r['person']], r['source'], ROLE[r['role']]) for r in PRES['rows']))
# what the Read me says of the columns Constant, Value asked and Unit asked, and of the labels, holds for every row
same("People's check: every number asked has its constant and its catalogue unit",
     all(q[Q_METRIC] in ('kcat', 'Km', 'kcat/Km') and q[Q_UNIT] in ('s^-1', 'mM', 'mM^-1 s^-1') for q in QROWS), True)
same("People's check: the value asked is empty exactly for EnzyExtract's numbers",
     all((q[Q_VALUE] is None) == FIRST_EE[q[Q_NUM]] for q in QROWS) and any(FIRST_EE.values()), True)
same("People's check: with EnzyExtract's numbers, the labels and the place are empty",
     all(not any((q[Q_ENZ], q[Q_VAR], q[Q_SUB], q[Q_WHERE])) for q in QROWS if FIRST_EE[q[Q_NUM]]), True)

# ======================================================================================== People's check by source
# One table of the numbers the agents had called a wrong number: a row per source, a column per kind of wrong number the
# agents called and a total, each cell "found wrong by people / looked up" (values, once per person who looked each up;
# answers the rule could not read are not counted). Counted from the People's check sheet's rows; every written cell is
# then checked against both files: result_by_kind.json (result.json's rows grouped by kind after the results) and
# result.json (its own rows, and the registered score's totals per source and controls). Below it, the controls and one
# line for each paper looked up.
BS_NAME = "People's check by source"
BS_KINDS = [('not_found_in_paper', 'Not in the paper'), ('not_this_metric', 'Another kind of value'),
            ('measured_here_other_scale', 'Another scale')]
BS_SOURCES = [CATLOG, TWO_SRC, EE_SRC, RULES_SRC]
BS_WANT = {CATLOG: (4, 5), TWO_SRC: (57, 79), EE_SRC: (41, 51), RULES_SRC: (5, 29)}   # (found wrong, looked up), as
BS_WANT_KIND = {'not_found_in_paper': (56, 56), 'measured_here_other_scale': (33, 41), 'not_this_metric': (18, 67)}
BS_WANT_CTRL = (36, 47)                                     # (found right, looked up)        the paper gives them
BS_WANT_PAPERS = {CATLOG: 4, TWO_SRC: 10, EE_SRC: 10, RULES_SRC: 10}   # the papers drawn for each source (the plan)
DRAWN, CONTROL = ROLE['judged wrong (drawn)'], ROLE['control: judged right']
WRONG_CODES, RIGHT_CODES = set(T.WRONG_NUMBER), set(T.RULES['printed_here (primary)'][0])
same('the three kinds are the wrong numbers', {VERDICT[k] for k, _ in BS_KINDS}, WRONG_W)
same('result_by_kind.json: its kinds are the three columns', set(PKIND['kinds']), {k for k, _ in BS_KINDS})
for k, words in BS_KINDS:
    same(f'result_by_kind.json, {k}: its own words for the kind', PKIND['kinds'][k]['words'], words)
    same(f'result_by_kind.json, {k}: every source a row of the table',
         set(PKIND['kinds'][k]['by_source']) <= {SRC_BACK[s] for s in BS_SOURCES}, True)
same('result_by_kind.json: found wrong is a wrong number of any kind',
     set(re.findall(r'[a-z_]{6,}', PKIND['rule']['found_wrong'].split(' in ', 1)[1])), WRONG_CODES)
same("the people's check: its sources are the table's rows", {KEY_SOURCE[s] for s in PRES['by_source']}, set(BS_SOURCES))


def fw(a, b):
    """A cell of the sheet: found wrong (or right) by people / looked up."""
    return f'{a} / {b}'


BS_CELL = defaultdict(lambda: [0, 0])                       # (source, kind) -> [found wrong, looked up], from the sheet
for q in QROWS:
    if q[Q_COUNTED] == 'yes' and q[Q_ROLE] == DRAWN:
        c = BS_CELL[(q[Q_SRC], BACK[q[Q_AGENTS]])]
        c[0] += q[Q_CLASS] in WRONG_W
        c[1] += 1
same('the agents called every drawn number a wrong number of one of the three kinds',
     {k for _, k in BS_CELL} <= {k for k, _ in BS_KINDS}, True)
RJ_CELL = defaultdict(lambda: [0, 0])                       # the same, from result.json's own rows
for r in PRES['rows']:
    if r['role'] == 'judged wrong (drawn)':
        c = RJ_CELL[(KEY_SOURCE[r['source']], r['judge'])]
        c[0] += r['person_class'] in WRONG_CODES
        c[1] += 1
BS_TABLE = {}                                               # (row, column) -> (found, looked up)
for s in BS_SOURCES:
    for k, _ in BS_KINDS:
        BS_TABLE[(s, k)] = tuple(BS_CELL.get((s, k), (0, 0)))
    BS_TABLE[(s, 'Total')] = tuple(sum(BS_TABLE[(s, k)][i] for k, _ in BS_KINDS) for i in (0, 1))
for k in [k for k, _ in BS_KINDS] + ['Total']:
    BS_TABLE[('Total', k)] = tuple(sum(BS_TABLE[(s, k)][i] for s in BS_SOURCES) for i in (0, 1))
BS_CTRL = (sum(q[Q_CLASS] in RIGHT_P for q in QROWS if q[Q_COUNTED] == 'yes' and q[Q_ROLE] == CONTROL),
           sum(1 for q in QROWS if q[Q_COUNTED] == 'yes' and q[Q_ROLE] == CONTROL))

# one line for each paper looked up: the source it was drawn for, who looked it up and its counts
STRATUM = {'catlog': CATLOG, 'rules': RULES_SRC, 'basic': TWO_SRC, 'enzyextract': EE_SRC}
_strata = dict(PK['strata'])
same('a source drawn for every paper looked up, and none extra', set(_strata), set(_who))
_nums_of = defaultdict(list)
for nid in sorted(NUMS):
    _nums_of[NUMS[nid]['pmid']].append(nid)
BOTH_LABEL = 'person 1 and person 2'
BS_PAPERS = []
for p in sorted(_who, key=lambda x: (BS_SOURCES.index(STRATUM[_strata[x]]), int(x))):
    src = STRATUM[_strata[p]]
    same(f"{p}: drawn for {src}, so the numbers drawn as wrong are that source's",
         {KEY_SOURCE[h['source']] for nid in _nums_of[p] for h in PK['key'][nid] if h['role'] == 'judged wrong (drawn)'}, {src})
    _pp = [w for w in _order if _who[p] in (w, 'both')]
    for w in _pp:
        same(f'{p}: {PERSON_NO[w]} answered at least one of its numbers',
             any((ANS[w].get(nid) or {}).get('found', '').strip() for nid in _nums_of[p]), True)
    rs = [q for q in QROWS if q[Q_PAPER] == paper_id(p) and q[Q_COUNTED] == 'yes']
    drawn = (sum(q[Q_CLASS] in WRONG_W for q in rs if q[Q_ROLE] == DRAWN), sum(1 for q in rs if q[Q_ROLE] == DRAWN))
    ctl = (sum(q[Q_CLASS] in RIGHT_P for q in rs if q[Q_ROLE] == CONTROL), sum(1 for q in rs if q[Q_ROLE] == CONTROL))
    unread = sum(1 for nid in _nums_of[p] for w in _pp if (nid, w) in CANNOT)
    BS_PAPERS.append([paper_id(p), src, BOTH_LABEL if len(_pp) == 2 else PERSON_NO[_pp[0]], len(_nums_of[p]),
                      drawn, ctl, unread])
N_P1, N_P2, N_BOTH = (sum('person 1' in x[2] for x in BS_PAPERS), sum('person 2' in x[2] for x in BS_PAPERS),
                      sum(x[2] == BOTH_LABEL for x in BS_PAPERS))
same(f'{BS_NAME}: papers', len(BS_PAPERS), len(PS['papers']))
same(f'{BS_NAME}: papers for person 1, for person 2 and shared, as the paper gives them', (N_P1, N_P2, N_BOTH), (25, 12, 3))
same(f'{BS_NAME}: papers per person as the people\'s papers list them',
     (N_P1, N_P2, N_BOTH), tuple(sum(1 for p in _who if _who[p] in ok) for ok in ((_order[0], 'both'), (_order[1], 'both'), ('both',))))
same(f'{BS_NAME}: papers drawn for each source, as the plan draws them', dict(Counter(x[1] for x in BS_PAPERS)), BS_WANT_PAPERS)
for s in BS_SOURCES:
    same(f'{BS_NAME}: the lines of the papers drawn for {s} add up to its total',
         tuple(sum(x[4][i] for x in BS_PAPERS if x[1] == s) for i in (0, 1)), BS_TABLE[(s, 'Total')])
same(f'{BS_NAME}: the paper lines add up to the controls', tuple(sum(x[5][i] for x in BS_PAPERS) for i in (0, 1)), BS_CTRL)
same(f'{BS_NAME}: the paper lines add up to the numbers asked', sum(x[3] for x in BS_PAPERS), len(NUMS))
same(f'{BS_NAME}: the paper lines add up to the answers the rule could not read', sum(x[6] for x in BS_PAPERS),
     len(PRES['cannot_tell']))

# the sheet
BS_ROWS, BS_KIND = [], []                                   # its rows, and each row's kind (title, head, row, note, blank)


def bs(kind, *cells):
    BS_ROWS.append(list(cells))
    BS_KIND.append(kind)


bs('title', 'Numbers the agents had called a wrong number: found wrong by people / looked up')
bs('head', 'Source', *(w for _, w in BS_KINDS), 'Total')
for s in BS_SOURCES + ['Total']:
    bs('row', s, *(fw(*BS_TABLE[(s, k)]) for k, _ in BS_KINDS), fw(*BS_TABLE[(s, 'Total')]))
bs('note', 'The totals per source are the registered result; the split by kind was counted after the results.')
bs('blank', '')
bs('head', 'Controls', 'Found right by people / looked up')
bs('row', 'Numbers the agents had called right', fw(*BS_CTRL))
bs('blank', '')
bs('head', 'PubMed ID or DOI', 'Drawn for', 'Looked up by', 'Numbers asked',
   'Called wrong by the agents: found wrong by people / looked up', 'Controls: found right by people / looked up',
   'Answers the rule could not read')
for pid, src, who, nasked, drawn, ctl, unread in BS_PAPERS:
    bs('row', pid, src, who, nasked, fw(*drawn), fw(*ctl), unread)

# every cell of the table and the controls, as written, against each file on its own
_bsrow = {r[0]: r for r, k in zip(BS_ROWS, BS_KIND) if k == 'row'}
same(f'{BS_NAME}: the table header', BS_ROWS[1], ['Source', 'Not in the paper', 'Another kind of value', 'Another scale', 'Total'])
same(f'{BS_NAME}: the table rows, in order', [r[0] for r, k in zip(BS_ROWS, BS_KIND) if k == 'row'][:5], BS_SOURCES + ['Total'])
for s in BS_SOURCES:
    reg = PRES['by_source'][SRC_BACK[s]]
    for j, (k, _) in enumerate(BS_KINDS, 1):
        byk = PKIND['kinds'][k]['by_source'].get(SRC_BACK[s], {'found_wrong': 0, 'rows': 0})
        same(f'{BS_NAME}, {s} | {k}: the cell against result_by_kind.json', _bsrow[s][j], fw(byk['found_wrong'], byk['rows']))
        same(f'{BS_NAME}, {s} | {k}: the cell against result.json\'s rows', _bsrow[s][j], fw(*RJ_CELL.get((s, k), (0, 0))))
    check(f"{BS_NAME}, {s}: total against result.json's registered score", BS_TABLE[(s, 'Total')],
          (reg['person_says_wrong'], reg['checked']))
    same(f'{BS_NAME}, {s} | Total: the cell against result.json', _bsrow[s][4], fw(reg['person_says_wrong'], reg['checked']))
    same(f'{BS_NAME}, {s} | Total: the cell against result_by_kind.json', _bsrow[s][4],
         fw(*(sum(PKIND['kinds'][k]['by_source'].get(SRC_BACK[s], {'found_wrong': 0, 'rows': 0})[f] for k, _ in BS_KINDS)
              for f in ('found_wrong', 'rows'))))
    same(f'{BS_NAME}, {s}: the total the paper gives', BS_TABLE[(s, 'Total')], BS_WANT[s])
for j, (k, _) in enumerate(BS_KINDS, 1):
    d = PKIND['kinds'][k]
    same(f'{BS_NAME}, Total | {k}: the cell against result_by_kind.json', _bsrow['Total'][j], fw(d['found_wrong'], d['rows']))
    same(f'{BS_NAME}, Total | {k}: the cell against result.json\'s rows', _bsrow['Total'][j],
         fw(*(sum(RJ_CELL.get((s, k), (0, 0))[i] for s in BS_SOURCES) for i in (0, 1))))
    same(f'{BS_NAME}, {k}: the total the paper gives', BS_TABLE[('Total', k)], BS_WANT_KIND[k])
same(f'{BS_NAME}, Total | Total: the cell against result_by_kind.json', _bsrow['Total'][4],
     fw(PKIND['all_kinds']['found_wrong'], PKIND['all_kinds']['rows']))
same(f'{BS_NAME}, Total | Total: the cell against result.json', _bsrow['Total'][4],
     fw(sum(v['person_says_wrong'] for v in PRES['by_source'].values()), sum(v['checked'] for v in PRES['by_source'].values())))
_ctl_rj = (sum(r['person_class'] in RIGHT_CODES for r in PRES['rows'] if r['role'] == 'control: judged right'),
           sum(1 for r in PRES['rows'] if r['role'] == 'control: judged right'))
check(f"{BS_NAME}, controls: against result.json's registered score", BS_CTRL,
      (PRES['controls']['person_says_right'], PRES['controls']['checked']))
same(f'{BS_NAME}, controls: the cell against result.json', _bsrow['Numbers the agents had called right'][1],
     fw(PRES['controls']['person_says_right'], PRES['controls']['checked']))
same(f'{BS_NAME}, controls: the cell against result.json\'s rows', _bsrow['Numbers the agents had called right'][1], fw(*_ctl_rj))
same(f'{BS_NAME}, controls: as the paper gives them', BS_CTRL, BS_WANT_CTRL)
print(f'{BS_NAME}: every cell equal to result_by_kind.json and result.json; {len(BS_PAPERS)} paper lines '
      f'({N_P1} for person 1, {N_P2} for person 2, {N_BOTH} shared)')

# ========================================================================================================= Papers
WRONG_BY = defaultdict(dict)
for comp in 'ABC':
    for r in RECOUNT[(comp, 'printed_here (primary)', 'all')]['per_paper']:
        WRONG_BY[r['pmid']][comp] = (r['x_wrong_numbers'], r['y_wrong_numbers'])
PCOLS = ['PubMed ID or DOI', 'DOI', 'Review page', "In EnzyExtract's database", f'Compared with {RULES_SRC}',
         f'Compared with {EE_SRC}', f'Compared with {TWO_SRC}', 'Why it is left out',
         f'{TWO_SRC}: read from the text alone', f'Extra try by {TWO_SRC} (not scored)', 'Judged a second time',
         'CatLog values', f'{RULES_SRC}: values', f'{TWO_SRC}: values', f'{EE_SRC}: values',
         f'{EE_SRC}: cells that could not be read', f'Wrong numbers, CatLog against {RULES_SRC}', f'Wrong numbers, {RULES_SRC}',
         f'Wrong numbers, CatLog against {EE_SRC}', f'Wrong numbers, {EE_SRC}', f'Wrong numbers, CatLog against {TWO_SRC}',
         f'Wrong numbers, {TWO_SRC}']
REFUSED_TWICE = f"In no comparison: the model's safety filter refused both tries of {RULES_SRC} that the plan allows"
REFUSED_ALWAYS = f"In no comparison: the model's safety filter refused every session of {RULES_SRC}"
NO_TWO = f"Not compared with {TWO_SRC}: the model's safety filter refused every session"
NO_TWO_AUDIT = f'Not compared with {TWO_SRC}: every session refused but one, which used files outside its folder'
basic_progress = list(csv.DictReader(open(TEST / 'run_basic/progress_basic.tsv', encoding='utf-8', newline=''), delimiter='\t'))
PROWS = []
for p in PAPERS:
    why = ''
    if p not in CENSUS:
        reason = SAMPLE['plain_failed'][p]
        why = REFUSED_TWICE if reason.startswith('no valid plain reading after two tries') else REFUSED_ALWAYS
        if not reason.startswith(('no valid plain reading after two tries', 'refused by the safeguard on every session')):
            stop(f'{p}: a reason for leaving it out with no plain words')
    elif p not in KB:
        st = Counter(r['status'] for r in basic_progress if r['label'] == f'basic:{p}')
        if not st or set(st) - {'refused', 'refused_deferred', 'audit', 'usage_limit_wait', 'transient_wait', 'stopped_by_pause'}:
            stop(f'{p}: the sessions of the two-line request are not all refusals or audit findings: {dict(st)}')
        why = NO_TWO_AUDIT if st.get('audit') else NO_TWO
    covered = bool(ALLV[p]['covered'])
    same(f'{p}: in EnzyExtract\'s database as the test lists it', covered, p in THREE_WAY)
    w = WRONG_BY.get(p, {})
    PROWS.append([paper_id(p), DOI_OF.get(p, ''), 'review page' if PAGE[p] == 'present' else 'simpler page',
                  'yes' if covered else 'no', 'yes' if p in CENSUS else 'no', 'yes' if (p in CENSUS and covered) else 'no',
                  'yes' if p in KB else 'no', why, 'yes' if p in TEXT_ONLY and p in KB else '',
                  ('read' if p in LEFT_OUT_READ else 'refused') if p not in CENSUS else '', 'yes' if p in SECOND else '',
                  len(ALLV[p]['catlog']), PER_PAPER.get(p, {}).get('rules_values'), PER_PAPER.get(p, {}).get('two_values'),
                  len(ALLV[p]['enzyextract']) if covered else None, sum(ALLV[p]['ee_unread'].values()) if covered else None,
                  *(w['A'] if 'A' in w else (None, None)), *(w['B'] if 'B' in w else (None, None)),
                  *(w['C'] if 'C' in w else (None, None))])
check('papers read from the text alone', sum(1 for r in PROWS if r[8] == 'yes'), RESB['text_only_papers'])
check('papers left out with no reading by Opus 5.5 with CatLog\'s rules', sum(1 for r in PROWS if r[4] == 'no'), 102)
check('of them, read in the extra try (not scored)', sum(1 for r in PROWS if r[9] == 'read'), 52)
check('papers judged a second time', sum(1 for r in PROWS if r[10] == 'yes'), 54)
print('Papers rows:', len(PROWS))

# =========================================================================================================== Plan
# Every version of PLAN.md, oldest first, keyed by its commit. The key is used only to check that each version has one
# line and none is extra: no identifier, date or time is written. Each line gives the stage the version falls in and, in
# plain words, what it changed in what is measured or how it is scored; a version that changed only how the sessions
# were run says that in one sentence (how many ran at once, pauses, logins, disk space and the session checks are left
# out on purpose).
RUN_R = 'How the readings were run; nothing measured or scored changed.'
RUN_J = 'How the judges were run; nothing measured or scored changed.'
RUN_RJ = 'How the readings and the judges were run; nothing measured or scored changed.'
ST_REG = 'Registered before any paper was read'
ST_AMEND = 'The amendment before any reading'
ST_BEFORE = 'Before any reading'
ST_BEGIN = 'As the readings began'
ST_READING = 'During the readings, before the first result'
ST_JUDGING = 'During the readings and judging, before the first result'
ST_LAST = 'The last version before the first result'
ST_FIRST = 'Records the first result'
ST_TWO_REG = 'Registers the two-line reading before it began; after the first result'
ST_TWO_RUN = "Before the two-line reading's result; after the first result"
ST_TWO_RES = "Records the two-line reading's result"
ST_AFTER = 'After the results'
STAGES = [ST_REG, ST_AMEND, ST_BEFORE, ST_BEGIN, ST_READING, ST_JUDGING, ST_LAST, ST_FIRST, ST_TWO_REG, ST_TWO_RUN,
          ST_TWO_RES, ST_AFTER]                         # in time order
PLAN = {
    '06c8c026': (ST_REG, f'The test as first registered: CatLog, {RULES_SRC} and {EE_SRC} compared on 700 papers drawn '
                         'at random and on 123 papers whose values people had checked, with how values are paired and '
                         'judged, the verdicts and scoring rules, the outcomes and a simulation of the test\'s power.'),
    'd1f2ac92': (ST_AMEND, 'The papers became every paper people had reviewed (1,257 papers, 642 of them in '
                           f'{EE_SRC}) and the random papers were dropped, so that people\'s verdicts check the judges; a '
                           'fault in the power simulation\'s sums fixed.'),
    'c9f9b8d3': (ST_BEFORE, 'The test\'s code written to the amended plan. Found while writing it: no person\'s rejection '
                            'decides a number in these papers, so people\'s verdicts can only confirm values and show how '
                            'often the judges agree with a confirmation.'),
    '6a4db224': (ST_BEFORE, 'A trial on 5 papers outside the test. The judges\' agreement with people is to be reported as '
                            'how often a judge calls a value people confirmed not right under the primary rule, and how '
                            'often it calls one a wrong number.'),
    '02e195b9': (ST_BEFORE, RUN_R),
    'c448dde7': (ST_BEFORE, RUN_R),
    '5f406c09': (ST_BEGIN, RUN_R),
    '803a4899': (ST_READING, RUN_R),
    '700e1aba': (ST_READING, RUN_R),
    '961f0cb6': (ST_READING, RUN_R),
    '56bd5aa9': (ST_READING, RUN_R),
    'b70f8389': (ST_READING, RUN_R),
    'c5da6989': (ST_READING, RUN_R),
    '52925460': (ST_READING, RUN_R),
    '6899c5d5': (ST_READING, 'Readings whose sessions the model\'s safety filter stopped after a valid output was written '
                             'are kept, and every result is to be checked without them too; three readings whose sessions '
                             'had opened another paper\'s reading are read again, as the plan requires.'),
    '42940baf': (ST_READING, RUN_R),
    '77bc0f9c': (ST_READING, RUN_R),
    '478f8fb4': (ST_READING, RUN_R),
    '677da1c3': (ST_READING, RUN_R),
    'a5c10be7': (ST_READING, RUN_R),
    '8ac7c5b6': (ST_JUDGING, RUN_J),
    'fbbcdd24': (ST_JUDGING, 'The judges\' effort setting raised from the registered high to maximum, and the few verdicts '
                             'already made at high not used, so that no paper is judged at two settings (undone in '
                             'version 28).'),
    '4fb88355': (ST_JUDGING, RUN_RJ),
    'f0a4578d': (ST_JUDGING, RUN_R),
    '0a145227': (ST_JUDGING, RUN_RJ),
    'f541c2c7': (ST_JUDGING, RUN_RJ),
    'ec45d084': (ST_JUDGING, RUN_RJ),
    '6ff65d01': (ST_JUDGING, 'The judges back at the registered high effort setting: every verdict made at maximum effort '
                             'not used, so every scored verdict comes from a judge at the registered setting and no paper '
                             'is scored at two settings.'),
    'e4c3b4db': (ST_JUDGING, RUN_J),
    'eaad8f2e': (ST_JUDGING, RUN_J),
    '3eba71fb': (ST_JUDGING, RUN_R),
    '89e1df43': (ST_JUDGING, 'The 84 papers the model\'s safety filter had refused in every session left out after one more '
                             'try, as the plan does with a paper without a valid reading: 1,139 papers had a reading by '
                             f'{RULES_SRC} (undone in version 33).'),
    '6a32d1d7': (ST_JUDGING, 'The leaving out of those 84 papers undone, so that each had one more try first.'),
    'a182463b': (ST_LAST, '16 of the 84 papers read in that try, and the 68 refused in every session left out: 1,155 '
                          'papers analysed. The 102 left out are these 68 and 34 papers refused in both of the plan\'s '
                          'tries.'),
    '4f54610b': (ST_FIRST, 'Every value judged at the registered setting and the 1,155 papers scored: the result of the '
                           f'comparisons with {RULES_SRC} and with {EE_SRC}. Two independent recounts followed, each '
                           'written from the plan and the inputs before the scoring code or its results were read.'),
    '66dd0fca': (ST_TWO_REG, f'The comparison with {TWO_SRC} added, on the 1,155 papers analysed: the same model at the same '
                             'setting, only the instruction changed. Each value decided in turn by the same number from '
                             'both sources, a person\'s confirmation, the outcome the other two comparisons had reached '
                             'for it, and otherwise a judge; papers holding a wrong number, recall, precision and each '
                             'source\'s share of the values people confirmed to be scored, and the judge to be checked '
                             'against people on 300 values.'),
    'e179c860': (ST_TWO_RUN, RUN_R),
    'd688e146': (ST_TWO_RUN, 'Before any value was decided: the code that turns the reading\'s rows into values skips '
                             'error, note and unit columns, and reads units written into column names.'),
    'de7d0270': (ST_TWO_RUN, RUN_R),
    '2ef19af9': (ST_TWO_RUN, 'Before any value was decided: a person to check, without seeing the sources, the values only '
                             'a judge decided, the person\'s verdict outranking the judge\'s (withdrawn in version 41).'),
    '0b0571e1': (ST_TWO_RUN, 'Before any value was decided: the person\'s check of version 40 withdrawn; people\'s existing '
                             'verdicts still decide first, and the judge is checked against them.'),
    '1a12c7a9': (ST_TWO_RUN, 'With 201 papers read and before any judge ran: one error column left out of the values. '
                             'Recorded, nothing decided: open choices in the code that reads the rows; that the registered '
                             'check of the judge could not run as written; that disputed CatLog values carry the other two '
                             'comparisons\' verdicts while this reading\'s go to the new judges; and an interim count of '
                             'the first 80 papers, made without a judge.'),
    '7cd8b36f': (ST_TWO_RUN, RUN_R),
    '04a97491': (ST_TWO_RUN, 'With 202 papers read and their output seen, before any judge ran: numbers the reading itself '
                             'marks as calculated, estimated or relative count, as registered, with the score without them '
                             'given beside it; the registered check of the judge replaced by 300 values of known answer '
                             'hidden among those it judges (150 CatLog values people confirmed, 150 of this reading\'s '
                             'numbers judged wrong in the other comparisons), which decide nothing.'),
    'f86bd886': (ST_TWO_RUN, 'Before any judge ran: numbers the reading marks as a limit (< or >) left out of the main '
                             'score, since there it gives a limit rather than a value; one that agrees with CatLog\'s value '
                             'still counts.'),
    'a305eb35': (ST_TWO_RUN, RUN_R),
    '5ab1e5d5': (ST_TWO_RUN, RUN_R),
    'af89c6f6': (ST_TWO_RUN, 'The 102 papers left out of the analysis each to get one reading after the score, reported '
                             'apart and in no result.'),
    '7c5b007c': (ST_TWO_RUN, 'Papers still refused after every try get one more from their text alone, without the page '
                             'images; these readings count, and the score is also given without them.'),
    '40932762': (ST_TWO_RUN, RUN_R),
    '34453aeb': (ST_TWO_RUN, 'After the last reading and before any value was decided: the code that reads the rows also '
                             'takes a constant\'s name after leading words (two column names it had missed, 31 values); '
                             '4 papers refused after every try left out, so 1,151 papers have this reading.'),
    '31d4abcb': (ST_TWO_RUN, 'The plan\'s notes put in time order; nothing measured or scored changed.'),
    '2c64b02d': (ST_TWO_RES, f'The comparison with {TWO_SRC} scored: its result, with every reading, verdict and session '
                             'record.'),
    '38860765': (ST_AFTER, 'A rule not registered before, reported as added after the results: values measured in the '
                           'paper count, and values reprinted from other papers or listed twice count neither way for '
                           'either side; computed for all three comparisons (no longer used in the paper, version 59).'),
    '596aa3c0': (ST_AFTER, 'People\'s check of the judges\' wrong-number calls, registered before any number was drawn: '
                           'every paper where the judges found a wrong number in CatLog\'s values and 6 such papers from '
                           'each other source, with those wrong numbers, CatLog\'s value for the same constant and '
                           'substrate, and two controls the judges called right, each number looked up in its paper by a '
                           'person shown no source or verdict and classed by a rule fixed beforehand; reported beside the '
                           'results, which it does not change.'),
    '704d0a69': (ST_AFTER, 'People\'s check amended before any sheet was sent: more papers (10 from each other source), '
                           'all of CatLog\'s judged wrong numbers, a third paper for both people, and the numbers asked '
                           'split about 60 to 40 between the two people.'),
    '51fefee8': (ST_AFTER, 'People\'s check: the two people\'s sheets, the draw and the scoring, after a trial on two '
                           'papers that changed the instructions and the layout but not the numbers or the rule.'),
    '9aa16b28': (ST_AFTER, f'{RULES_SRC} against {EE_SRC} defined before it was computed: on the 586 papers in both, with '
                           'the same measures, each side\'s values counted where its own record holds a kcat, and no new '
                           'judging.'),
    '0f912ea9': (ST_AFTER, 'A score combining precision and recall added after the results, with the registered bootstrap, '
                           'for every registered rule, per constant and per source; under the registered rule of values '
                           'measured in the paper with misprints corrected, CatLog\'s misses counted against the values its '
                           'own checks had removed; the rule of version 54 no longer used.'),
}
PLAN_MD = 'writing/research/three_way_test_20261118/PLAN.md'
commits = [h[:8] for h in git('log', '--format=%H', '--', PLAN_MD).split()][::-1]
same('one plain line per version of PLAN.md, none extra', sorted(commits), sorted(PLAN))
same('plan versions', len(commits), 59)
PLANROWS = [[i + 1, *PLAN[h]] for i, h in enumerate(commits)]
same('Plan: versions numbered 1 to 59 in order', [r[0] for r in PLANROWS], list(range(1, 60)))
same('Plan: every stage one of the listed stages, in time order',
     [STAGES.index(r[1]) for r in PLANROWS], sorted(STAGES.index(r[1]) for r in PLANROWS))
for st in (ST_REG, ST_AMEND, ST_LAST, ST_FIRST, ST_TWO_REG, ST_TWO_RES):
    same(f'Plan: one version marked {st!r}', sum(r[1] == st for r in PLANROWS), 1)


def _plan_at(h):
    return git('show', f'{h}:{PLAN_MD}')


_texts = [_plan_at(h) for h in commits]


def _first(pattern):
    """The first version whose PLAN.md holds the pattern (1-based)."""
    return next(i + 1 for i, t in enumerate(_texts) if re.search(pattern, t, re.M))


# the milestones sit where the plan's own text puts them
same('Plan: version 1 is the registration', ('egistered** before any paper' in _texts[0], PLANROWS[0][1]), (True, ST_REG))
same('Plan: version 2 is the amendment', ('Amended before any reading' in _texts[1], PLANROWS[1][1]), (True, ST_AMEND))
_v_first = _first(r'results_set\.json')                    # the first two comparisons scored
same('Plan: the version that first records the first result', PLANROWS[_v_first - 1][1], ST_FIRST)
same('Plan: the version before it is the last before the first result', PLANROWS[_v_first - 2][1], ST_LAST)
_v_two = _first(r'^## The basic-prompt arm')                 # the two-line reading registered
same('Plan: the version that registers the two-line reading', PLANROWS[_v_two - 1][1], ST_TWO_REG)
same('Plan: no reading of the two-line request is recorded before it is registered',
     any(re.search(r'run_basic/', t) for t in _texts[:_v_two - 1]), False)
_v_two_res = _first(r'^\*\*Result')                         # the two-line reading's result
same("Plan: the version that records the two-line reading's result", PLANROWS[_v_two_res - 1][1], ST_TWO_RES)
same('Plan: every later version is after the results', {r[1] for r in PLANROWS[_v_two_res:]}, {ST_AFTER})
same('Plan: the first version added after the result is after the results',
     PLANROWS[_first(r'\*\*Added after the result') - 1][1], ST_AFTER)
for r in PLANROWS:                                          # back-references name the right version
    for m in re.finditer(r'version (\d+)', r[2]):
        if not 1 <= int(m.group(1)) <= 59 or int(m.group(1)) == r[0]:
            stop(f'Plan, version {r[0]}: it refers to version {m.group(1)}')
print('Plan rows:', len(PLANROWS))

# =================================================================================================== Instructions
INSTR = [
    ('plain_prompt.txt', T.PROMPT_SHA['plain_prompt.txt'], f'Reading instruction: {RULES_SRC}',
     f'{RULES_SRC}: one session per paper. {{PMID}} is the paper, {{DIR}} its folder, {{OUT}} the output file, {{RUN}} '
     'an opaque code for its temporary files and {{VALIDATE}} a format checker.'),
    ('basic_prompt.txt', BASIC_PROMPT_SHA, f'Reading instruction: {TWO_SRC}',
     f'{TWO_SRC}: one session per paper, started in the paper\'s folder. {{OUT}} is the output file.'),
    ('judge_prompt.md', T.PROMPT_SHA['judge_prompt.md'], 'Judge instruction: three readings',
     f'The judges on papers in {EE_SRC}: CatLog, {RULES_SRC} and {EE_SRC} as readings A, B and C in a seeded order. '
     '{P} is the paper and {D} the judges\' folder.'),
    ('judge_prompt_two.md', T.PROMPT_SHA['judge_prompt_two.md'], 'Judge instruction: two readings',
     f'The judges on the other papers (CatLog and {RULES_SRC} as readings A and B in a seeded order), and the judges of '
     f'the comparison with {TWO_SRC} (CatLog and that reading). {{P}} is the paper and {{D}} the judges\' folder.'),
]
ICOLS = ['Instruction', 'Line', 'Text']
IROWS = []
for fname, want_sha, title, used in INSTR:
    path = TEST / fname
    same(f'{fname}: the registered text', sha_file(path), want_sha)
    text = path.read_text(encoding='utf-8')
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines = lines[:-1]
    same(f'{fname}: its lines give the text back', '\n'.join(lines) + '\n', text)
    IROWS.append([title, None, f'Used by: {used.replace("{{", "{").replace("}}", "}")}'])
    IROWS += [[title, i + 1, ln] for i, ln in enumerate(lines)]
    IROWS.append(['', None, ''])
print('Instructions rows:', len(IROWS))

# The judges' verdict codes stay verbatim in the instructions (registered text). One Read me line, under the columns of
# Instructions, maps each code, in the order both judge instructions list them, to the plain verdict the Values sheet gives.
JUDGE_CODES = {t: [m.group(1) for r in IROWS if r[0] == t and r[1] is not None
                   for m in [re.match(r'- ([a-z_]+): ', r[2])] if m]
               for t in ('Judge instruction: three readings', 'Judge instruction: two readings')}
same('both judge instructions list the same verdict codes in the same order', *JUDGE_CODES.values())
CODES = JUDGE_CODES['Judge instruction: two readings']
same('the judge instructions list the nine verdicts this file gives in plain words', sorted(CODES), sorted(BACK.values()))
CODE_LINE = ('The judge instructions name the nine verdicts by code; the Values sheet gives each in plain words: '
             + '; '.join(f'{c} → {VERDICT[c]}' for c in CODES) + '.')

# ======================================================================================================= Read me
SUP = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻')


def n(x):
    return f'{x:,}'


def pval(p):
    if p >= 0.001:
        return f'{p:.2g}'
    m, e = f'{p:.1e}'.split('e')
    return f'{m} × 10{str(int(e)).translate(SUP)}'


def sg(x):
    return f'{x:+.3f}'.replace('-', '−')


def f3(x):
    """Three decimals, or four where three would round a share below 1 up to 1.000."""
    return f'{x:.4f}' if x < 1 and f'{x:.3f}' == '1.000' else f'{x:.3f}'


def wilson(k, m, z=1.959964):
    if m == 0:
        return None
    ph = k / m
    d = 1 + z * z / m
    c = (ph + z * z / (2 * m)) / d
    h = z * math.sqrt(ph * (1 - ph) / m + z * z / (4 * m * m)) / d
    return c - h, c + h


def share(k, m):
    lo, hi = wilson(k, m)
    return f'{n(k)} of {n(m)} ({100 * k / m:.1f}%, 95% interval {100 * lo:.1f} to {100 * hi:.1f})'


H, P, G, ROW = 'heading', 'text', 'guide', 'row'
RM = [('title', 'Supplementary Data 3', 'The test on the papers people reviewed'), (None, '', '')]


def add(kind, a, b=''):
    RM.append((kind, a, b))


add(H, 'What this file holds',
    'CatLog was compared with three other sources on papers CatLog had finished reading and people had reviewed. '
    f'{RULES_SRC} is Opus 5.5 given a 278-word instruction that carries CatLog\'s main reading rules. '
    f'{TWO_SRC} is the same model asked in two lines for every kcat, Km and kcat/Km. {EE_SRC} is the released database '
    'of EnzyExtract, the tool cited in the paper. Each comparison sets CatLog against one source on the papers '
    f'both cover. Of the 1,257 papers, {n(len(CENSUS))} were compared with {RULES_SRC}, {n(len(COMP_PAPERS["B"]))} of '
    f'them with {EE_SRC}, and {n(len(BASIC))} with {TWO_SRC} (Methods).')
add(P, 'Sheets', 'Papers: the 1,257 papers, which comparisons each is in, and why any is left out.')
add(P, '', 'Values: every value of each source in each comparison, how it was decided and its verdict.')
add(P, '', "People's check: each number two people looked up in its paper, their answers and the agents' verdicts.")
add(P, '', f"{BS_NAME}: of the numbers the agents had called a wrong number, how many the people found wrong, by source "
    f'and by the kind the agents called; the controls; and one line for each of the {len(BS_PAPERS)} papers.')
add(P, '', "Plan: the 59 versions of the test's plan in order, each with what it changed in what is measured or how "
    "it is scored.")
add(P, '', 'Instructions: the full text of the two reading instructions and the two judge instructions.')
add(None, '', '')
add(H, 'How the values were compared',
    'Values are in catalogue units: kcat in s⁻¹, Km in mM and kcat/Km in mM⁻¹ s⁻¹. A Km printed over a mass '
    'concentration, and its kcat/Km, is left out for every source. Exact repeats within a source (same paper, '
    'constant, value, enzyme, substrate and variant) were dropped before comparing.')
add(P, '', 'Two sources\' values are paired per paper and constant, one to one, when they lie within 1.5% of each other '
    '(the column "Same number as").')
add(P, '', f'{EE_SRC} is compared on records holding a kcat: CatLog\'s values on its records with a kcat, and '
    'EnzyExtract\'s values except those equal (within 1.5%) to a CatLog value on a record without one.')
add(H, 'How each value was decided',
    f'In the comparisons with {RULES_SRC} and with {EE_SRC}, a value counts as right without judging when every source '
    'compared on its paper gives the same number: on a paper in EnzyExtract\'s database, CatLog, '
    f'{RULES_SRC} and, for values in its scope, {EE_SRC}. Every other value, and the values paired with it, went to a '
    'judge: an agent at high effort, of a model that made none of the values. It read the paper\'s text, '
    'page images or publisher XML, saw every source\'s full list for the paper in a seeded random order with no source '
    'named, and gave each value one of nine verdicts.')
add(P, '', f'In the comparison with {TWO_SRC}, a value was decided in turn by: the same number from both sources; a '
    'person\'s confirmation; the outcome the other two comparisons had reached for it (CatLog\'s own verdict there, '
    f'CatLog\'s agreement with {RULES_SRC} there, or the verdict of an equal value judged there); and otherwise a judge '
    'at high effort, with the judge instruction for two readings (Instructions sheet). Numbers the reading gave as a '
    'limit (< or >) are left out. These steps settled every CatLog value, so these judges decided only values of the '
    'two-line reading.')
add(P, '', 'People\'s confirmations decide values only where the column "How it was decided" says so. Every person\'s '
    'rejection in these papers had been checked against its paper and found not to hold, or was for a reason that '
    'decides no number, so people\'s verdicts here only confirm.')
add(None, '', '')
add(H, 'The verdicts', '')
for w, meaning in (
        ('right', 'Measured in this paper and printed for this constant, at the scale the cell and its header print; '
                  'or the same number from every source compared; or confirmed by a person.'),
        ('misprint kept as printed', 'The value is what the cell and header print, but the paper\'s own numbers show the '
                                     'printed scale is a misprint.'),
        ('misprint corrected', 'The value follows the scale the paper\'s own numbers support, not the printed one.'),
        ('wrong number: another scale', 'The paper prints this cell, but the value has the wrong scale (a lost or inverted '
                                        'exponent, a header multiplier applied the wrong way, a wrong unit prefix).'),
        ('wrong number: another kind of value', 'The printed quantity is not this constant: a Vmax or specific activity, a '
                                                 'Hill-type constant, a Ki, Kd or IC50, a relative value, the rate constant '
                                                 'of one step, one product\'s share of a constant, or a limit or not-detected '
                                                 'entry.'),
        ('wrong number: not in the paper', 'The paper prints no such number for this constant (worked out by the source, '
                                           'read off a figure, or absent).'),
        ('reprinted from another paper', 'The paper prints the value but attributes it to other work.'),
        ('listed twice', 'The paper prints the value once and the source lists it again.'),
        ('undecided', 'The judge could not decide it; left out of every count.'),
        ('a limit', f'{TWO_SRC} gave the number as < or >; left out of every count.')):
    add(G, w, meaning)
add(None, '', '')
add(H, 'How a verdict counts', 'Each registered scoring rule counts a verdict as right, as not right, or neither way. '
    'Wrong numbers are never right, and "undecided" and "a limit" are left out under every rule.')
add(G, 'the registered primary rule', 'right: right, misprint kept as printed, reprinted from another paper; neither way: '
    'listed twice; not right: misprint corrected.')
add(G, 'measured in the paper only', 'right: right, misprint kept as printed; not right: misprint corrected, reprinted '
    'from another paper, listed twice.')
add(G, 'the primary rule with misprints corrected', 'right: right, misprint corrected, reprinted from another paper; '
    'neither way: listed twice; not right: misprint kept as printed.')
add(G, 'measured in the paper only, misprints corrected', 'right: right, misprint corrected; not right: misprint kept as '
    'printed, reprinted from another paper, listed twice.')
FIG3A_LABEL = 'Fig. 3a (counted after the results)'           # not a registered rule: the count made for the figure
add(G, FIG3A_LABEL, 'right: right, misprint corrected; misprint kept as printed; wrong number; left out for both sides: '
    'reprinted from another paper, listed twice, undecided, a limit.')
add(None, '', '')
add(H, 'Recounting the results', 'Take the rows of one comparison marked yes in "Counted in this comparison" and, for '
    'one rule, leave out the verdicts it counts neither way. Then, per paper: each source\'s values counted are its '
    'remaining rows; it holds those counted right; the right values either side gives (the reference) are each pair of '
    'values with the same number once, if either member is right, plus each right value with no pair; and a source '
    'holds a wrong number when one of its rows is a wrong number.')
add(P, '', 'Summed over the papers, recall is the values held over the reference, and precision the values held over '
    'the values counted. Papers holding a wrong number are compared by an exact two-sided sign test on the papers where '
    'only one side holds one (an exact two-sided binomial test with p = 1/2). The 95% intervals come from 10,000 draws '
    'of the comparison\'s papers at random, paired between the two sides: with the papers in the order of this file\'s '
    'Papers sheet, numpy default_rng(20261031) draws rng.integers(0, n, (10000, n)) at once, each draw\'s recall or '
    'precision is a ratio of sums, and the interval is the 2.5th to 97.5th percentile of the differences. Counted this way, '
    'the Values sheet gives the test\'s registered results exactly, for every rule and for kcat, Km and kcat/Km apart '
    'and together; the main ones are at the end of this sheet.')
add(None, '', '')
def _vs(stage):
    """The Plan versions in a stage, as words: '34', or '54 to 59' for a run of versions."""
    v = [r[0] for r in PLANROWS if r[1] == stage]
    if v != list(range(v[0], v[-1] + 1)):
        stop(f'Plan: the versions of stage {stage!r} are not one run: {v}')
    return str(v[0]) if len(v) == 1 else f'{v[0]} to {v[-1]}'


GUIDES = {
    'Papers': [
        ('PubMed ID or DOI', 'The paper: its PubMed ID, or its DOI where it has none.'),
        ('DOI', 'The paper\'s DOI, where known.'),
        ('Review page', 'Where people reviewed the paper: the review page showed CatLog\'s own records; the simpler page '
                        'showed records taken from five databases.'),
        ("In EnzyExtract's database", 'yes for the 642 papers it holds, matched by PubMed ID or DOI.'),
        ('Compared with ...', 'yes or no, one column for each comparison.'),
        ('Why it is left out', 'Why a paper is in no comparison, or not in the comparison with the two-line request.'),
        (f'{TWO_SRC}: read from the text alone', 'yes for the papers it read from a folder without the PDF, after its '
                                                 'sessions with the page images had been refused.'),
        (f'Extra try by {TWO_SRC} (not scored)', 'For the 102 papers left out of every comparison: read or refused in one '
                                                 'more try; these readings are not scored.'),
        ('Judged a second time', 'yes for the papers a second judge also read (a seeded tenth), used only to measure '
                                 'agreement between judges.'),
        ('CatLog values, and each source\'s values', 'How many values each source gives for the paper, after exact repeats '
                                                    'are dropped.'),
        (f'{EE_SRC}: cells that could not be read', 'Cells of its database that code could not read as a number with a '
                                                   'unit: counted, not scored.'),
        ('Wrong numbers, ...', 'In each comparison, each side\'s values judged a wrong number and counted in that '
                               'comparison. Empty where the paper is not in the comparison.')],
    'Values': [
        ('CatLog compared with', f'The comparison: {RULES_SRC} ({n(len(CENSUS))} papers), {EE_SRC} '
                                 f'({n(len(COMP_PAPERS["B"]))} papers) or {TWO_SRC} ({n(len(BASIC))} papers). Each lists '
                                 'CatLog\'s values and the other source\'s values on its papers.'),
        ('PubMed ID or DOI', 'The paper: its PubMed ID, or its DOI where it has none.'),
        ('Source', f'CatLog, {RULES_SRC}, {TWO_SRC} or {EE_SRC}.'),
        ('Value ID', f'The value within its paper: C for CatLog, R for {RULES_SRC}, T for {TWO_SRC} or E for {EE_SRC}, and '
                     'its place in that source\'s list for the paper, counted from 0. A CatLog value has the same ID in '
                     'every comparison.'),
        ('Constant', 'kcat, Km or kcat/Km.'),
        ('Value in catalogue units', f'kcat in s⁻¹, Km in mM, kcat/Km in mM⁻¹ s⁻¹. CatLog\'s code converted each printed '
                                     f'cell; {RULES_SRC} converted each value itself; for {TWO_SRC}, code converted a '
                                     'unit the reading stated where it knew the unit, else took the number as written. '
                                     f'Empty for {EE_SRC}.'),
        ('As the source wrote it', f'For CatLog and {RULES_SRC}: the printed cell and unit as each copied them from the '
                                   'paper, with a reader\'s remark where it added one (for example, a unit it took as '
                                   f'implied). For {TWO_SRC}: the number and unit it wrote, since it was asked for values '
                                   f'in catalogue units, not printed cells. Cut at 100 characters. Empty for {EE_SRC}.'),
        ("Row in EnzyExtract's released file", f'For {EE_SRC} only: the 0-based row of its file TheData.parquet (folder '
                                              'dataset_crude_database of its supplementary file SI.zip; sha256 '
                                              f'{SI_SHA}), as pandas reads it. The constant names the column: kcat, km '
                                              'or kcat_km.'),
        ('Enzyme, Variant, Substrate', f'The source\'s own labels, as the judges saw them (cut at 120, 80 and 120 '
                                       f'characters). Empty for {EE_SRC}.'),
        ('Counted in this comparison', f'yes, or why the value is outside it (in the comparison with {EE_SRC} only).'),
        ('Same number as', 'The other source\'s value paired with this one: same paper and constant, one to one, within '
                           '1.5%.'),
        ('How it was decided', f'{AGREED}; {JUDGE}; {PERSON}; carried from the other comparisons; left out as a limit; '
                               'or not decided, outside this comparison.'),
        ('Verdict', 'One of the verdicts listed above. Empty for a value outside the comparison that no judge saw.'),
        ("People's review", 'Whether a person confirmed this value. A confirmation on the review page, which showed '
                            'CatLog\'s records, goes to CatLog\'s own value and, by number, to the other sources\' values; '
                            'one on the simpler page, whose records came from five databases, goes by number to every '
                            'source. By number means the same paper and constant, one to one, within 1.5%. The '
                            'databases\' numbers are not given.'),
        ("Second judge's verdict", 'On the papers judged a second time: the second judge\'s verdict, used only to measure '
                                   'agreement.'),
        ('Marked by the reading itself', f'{TWO_SRC} only: "worked out" where its own row calls the number calculated, '
                                         'derived, estimated, relative, a ratio or not reported (these count), and "a '
                                         'limit (< or >)" where it gives a bound (these are left out).'),
        ('Put to the judge with a known answer', 'The 300 values hidden among those the judges of the comparison with '
                                                 f'{TWO_SRC} saw: 150 CatLog values people confirmed (known right) and '
                                                 f'150 numbers of {TWO_SRC} judged wrong in the other comparisons (known '
                                                 'wrong).'),
        ("That judge's verdict on it", 'What the judge called each of the 300. It decides nothing.')],
    "People's check": [
        ('Number', 'The number\'s label in the check.'),
        ('PubMed ID or DOI', 'The paper.'),
        ('Constant, Value asked, Unit asked', 'The number the people were asked to look up, in catalogue units (the sheet '
                                               'also listed it in the units papers print most). For a number of '
                                               'EnzyExtract\'s only the value is empty: the constant and the catalogue '
                                               'unit are given, and its row in the Values sheet names the value.'),
        ('Enzyme, Variant, Substrate, Where a reading placed it', 'What the sheet showed with the number (no source was '
                                                                   'named); empty with EnzyExtract\'s numbers.'),
        ('Person', 'person 1 or person 2. Each had their own papers, and 3 papers went to both. Neither was told the '
                   'sources or the agents\' verdicts.'),
        ('Found in the paper', 'Yes or No.'),
        ('Number as printed, Label, Unit (copied)', 'What the person copied from the paper with the number.'),
        ('Citation beside it', 'Yes when a citation sits beside the number (same sentence, row, heading, title or '
                               'footnote).'),
        ('Class by the registered rule', 'Not printed in any of the listed forms: wrong number: not in the paper. Printed '
                                         'with another label (Ki, Kd, K0.5 or S0.5 with a Hill fit, Vmax, a specific '
                                         'activity): wrong number: another kind of value. Printed with a unit that makes '
                                         'it another number: wrong number: another scale. Printed with a citation beside '
                                         'it: reprinted from another paper. Otherwise: right. The rule was fixed before '
                                         'any answer came back.'),
        ('Counted', 'yes, or no where the rule could not read the answer (such answers are listed, never guessed).'),
        ('Source holding the number', 'Each source whose value it is: a number two sources hold was asked once and has a '
                                      'row for each.'),
        ('Why it was asked', 'Drawn as a number the agents had called a wrong number; CatLog\'s value for the same '
                             'constant and substrate; or a control the agents had called right.'),
        ("The agents' verdict, How the agents decided it", 'As in the Values sheet.'),
        ('Comparison and Value ID in the Values sheet', 'Where that value is in the Values sheet.')],
    BS_NAME: [
        ('Table', 'For each source, the numbers the agents had called a wrong number, under the kind of wrong number they '
                  'called, with the total: how many the people\'s answers make a wrong number of any kind, over how many '
                  'were looked up. Each value counts once per person who looked it up, and an answer the rule could not '
                  'read is not counted. The totals per source are the registered result; the split by kind was counted '
                  'after the results.'),
        ('Controls', 'Numbers the agents had called right: how many the people\'s answers make right under the '
                     'registered primary rule (right, or reprinted from another paper), over how many were looked up.'),
        ('Papers', f'One line for each of the {len(BS_PAPERS)} papers: the source it was drawn for (the agents had found a '
                   f'wrong number among that source\'s values in it); who looked it up (person 1 had {N_P1} papers and '
                   f'person 2 had {N_P2}, {N_BOTH} of them shared); the numbers asked (a number two sources hold was '
                   'asked once); its counts as in the table and the controls; and its answers the rule could not read.'),
        ('What the people were told', 'Neither the source of a number nor the agents\' verdict on it.'),
        ('What they answered', 'Whether the paper prints the number and, if it does, the label and unit printed with it '
                               'and any citation beside it, copied as printed. A rule fixed before any answer came back '
                               'classed each answer.'),
        ('What a look-up cannot show', 'A look-up shows whether the paper prints a number, under which label and at '
                                       'what scale. It cannot reveal another kind of value printed under a Km or kcat '
                                       'heading, such as a Hill-type constant, whose clue is in a footnote or the text.'),
        ('Reading slips', 'The counts are as scored: two reading slips remain in them, which the Methods describe.')],
    'Plan': [
        ('Version', 'The 59 versions of the test\'s plan, numbered in the order they were made.'),
        ('Stage', f'Where the version falls: registered before any paper was read (version {_vs(ST_REG)}), the '
                  f'amendment before any reading ({_vs(ST_AMEND)}), the last version before the first result '
                  f'({_vs(ST_LAST)}), the first result ({_vs(ST_FIRST)}), the version that registers the two-line reading '
                  f'before it began ({_vs(ST_TWO_REG)}), its result ({_vs(ST_TWO_RES)}), and the versions after the results '
                  f'({_vs(ST_AFTER)}).'),
        ('What changed', 'What the version changed in what is measured or how it is scored. A version that changed only '
                         'how the sessions were run says so. The sheet gives what each version changed, not its full '
                         'text.')],
    'Instructions': [
        ('Instruction', 'Which instruction; its first line says who used it.'),
        ('Line', 'The line number in the instruction.'),
        ('Text', 'The text, verbatim. Words in braces were filled in for each paper.'),
        ('As registered', 'Each instruction is given exactly as registered, placeholders included: words in braces such '
                          'as {DIR} and {D}/{P}, and the scratch paths under /tmp/ built from them, stand for each '
                          'session\'s own folder and files, and the field names are those the reading or the judge '
                          'writes.'),
        ('Verdicts in the judge instructions', CODE_LINE)],
}
for sheet, guide in GUIDES.items():
    add(H, f'The sheet {sheet}' if sheet == BS_NAME else f'Columns of {sheet}', '')
    for col, meaning in guide:
        add(G, col, meaning)
    add(None, '', '')
add(H, 'What this file leaves out', 'Text copied from the papers: quoted lines, the judges\' evidence notes and the '
    'people\'s notes, which quote the papers. The printed cell, short labels and numbers stay.')
add(P, '', 'The numbers, cells and labels of EnzyExtract\'s database: its data are released under the CC BY-NC 4.0 '
    'licence, so each of its values is named by its row in its released file instead.')
add(P, '', 'The databases\' numbers behind the simpler page\'s records, and the share of those confirmed values each '
    'source holds, which needs them.')
add(P, '', 'People\'s names. The test\'s session records are kept by the authors.')
add(None, '', '')

# the registered results, recounted from the Values and People's check sheets (the build stops if any differs); the Fig. 3a
# block is the count made for the figure after the results, and the heading says so
FIG3A_AFTER = 'or, for Fig. 3a, the count made for the figure after the results'
RESULTS_HEAD = 'Results recounted from this file'
add(H, RESULTS_HEAD, 'Each number below is recounted from the Values or People\'s check sheet and equals the test\'s '
    f'registered result {FIG3A_AFTER} (the build stops otherwise). Under the registered primary rule:')
for comp in 'ABC':
    e = RECOUNT[(comp, 'printed_here (primary)', 'all')]
    o, t = COMP_NAME[comp], e['totals']
    add(H, f'CatLog against {o}', f'{n(e["papers"])} papers')
    add(G, 'Papers holding a wrong number', f'CatLog {e["catlog_papers_wrong"]}, {o} {e["other_papers_wrong"]}: '
        f'{e["only_other"]} papers on that side only and {e["only_catlog"]} on CatLog\'s; exact sign test '
        f'P = {pval(e["sign_test_p"])}')
    add(G, 'Values counted', f'CatLog {n(t["x_n"])}, {o} {n(t["y_n"])}')
    add(G, 'Counted right', f'CatLog {n(t["x_held"])}, {o} {n(t["y_held"])}')
    add(G, 'Wrong numbers', f'CatLog {n(t["x_wrong_numbers"])}, {o} {n(t["y_wrong_numbers"])}')
    add(G, 'Right values either side gives', n(t['ref']))
    for m in ('recall', 'precision'):
        add(G, m.capitalize(), f'CatLog {f3(e[m]["x"])}, {o} {f3(e[m]["y"])}; CatLog minus {o} {sg(e[m]["diff"])} (95% '
            f'interval {sg(e[m]["lo"])} to {sg(e[m]["hi"])})')
    fm = RECOUNT[(comp, 'measured_here, misprint corrected', 'all')]
    add(G, 'Measured in the paper only, misprints corrected', '; '.join(   # registered measures only: no score added later
        f'{m} CatLog {f3(fm[m]["x"])}, {o} {f3(fm[m]["y"])}, {sg(fm[m]["diff"])} ({sg(fm[m]["lo"])} to {sg(fm[m]["hi"])})'
        for m in ('precision', 'recall')))
add(None, '', '')
add(H, "Each source's values (Fig. 3a)", 'Values counted in each comparison, by class: right; misprint kept as printed; '
    'wrong number; left out for both sides (reprinted from another paper, listed twice, undecided or a limit).')
KINDS = (VERDICT['measured_here_other_scale'], VERDICT['not_this_metric'], VERDICT['not_found_in_paper'])
for comp in 'ABC':
    for src in (CATLOG, OTHER[comp]):
        c = Counter(r[C_VERDICT] for r in VROWS if LETTER[r[C_COMP]] == comp and r[C_SRC] == src and r[C_SCOPE] == 'yes')
        right = c['right'] + c['misprint corrected']
        out = c['reprinted from another paper'] + c['listed twice'] + c['undecided'] + c['a limit']
        add(G, f'{src}, against {COMP_NAME[comp] if src == CATLOG else "CatLog"}',
            f'right {n(right)}; misprint kept as printed {n(c["misprint kept as printed"])}; wrong number '
            f'{n(sum(c[k] for k in KINDS))} (another scale {n(c[KINDS[0]])}, another kind of value {n(c[KINDS[1]])}, '
            f'not in the paper {n(c[KINDS[2]])}); left out {n(out)} (reprinted {n(c["reprinted from another paper"])}, '
            f'listed twice {n(c["listed twice"])}, undecided {n(c["undecided"])}, a limit {n(c["a limit"])})')
add(None, '', '')
add(H, 'The judges', '')
add(G, 'Second judge', f'Same verdict on {n(sum(a == b for a, b in sec.values()))} of {n(len(sec))} values; the same call '
    f'on wrong number or not on {n(sum((a in WRONG_W) == (b in WRONG_W) for a, b in sec.values()))}.')
add(G, 'Judges and people\'s confirmations', f'The judge counts a value people confirmed as right under the primary rule '
    f'for {share(jp["both"]["agree"], jp["both"]["of"])}: {share(jp["present"]["agree"], jp["present"]["of"])} on the '
    f'review page and {share(jp["older"]["agree"], jp["older"]["of"])} on the simpler page. It calls '
    f'{jp["both"]["wrong"]} of them a wrong number; {jp["both"]["left_out"]} are left out (listed twice or undecided).')
kr_wrong = sum(1 for r in VROWS if r[C_QUIZ] == 'known right' and r[C_QUIZV] in WRONG_W)
add(G, 'Values of known answer', f'Put to the judges of the comparison with {TWO_SRC}. Known right: '
    f'{quiz["known_right_opus_agrees"]} of '
    f'{quiz["known_right"]} called right, {kr_wrong} a wrong number. Known wrong: {quiz["known_wrong_opus_agrees"]} of '
    f'{quiz["known_wrong"]} called a wrong number.')
add(None, '', '')
add(H, "People's check", 'Of the numbers drawn because the agents had called them wrong, how many the people\'s '
    'answers make a wrong number (each person\'s answer on each value counts once):')
for s in (CATLOG, RULES_SRC, TWO_SRC, EE_SRC):
    b = bysrc[s]
    add(G, s, share(b['person_says_wrong'], b['checked']))
# the split by kind was counted after the results: it is in the sheet People's check by source, not here
add(G, 'Controls the agents called right', f'{share(ctrl["person_says_right"], ctrl["checked"])} right by the answers')
add(G, "CatLog's values for the same thing", f'{conf["person_says_right"]} of {conf["checked"]} right by the answers')
add(G, 'The two people on their shared papers', f'Same class for {sum(len(set(per_num[x].values())) == 1 for x in both)} '
    f'of {len(both)} numbers; the same call on wrong number or not for '
    f'{sum(len({c in WRONG_W for c in per_num[x].values()}) == 1 for x in both)}.')
RMROWS = [[a, b] for _, a, b in RM]
RMKIND = [k for k, _, _ in RM]

# ========================================================================================= checks on every cell
PLANCOLS = ['Version', 'Stage', 'What changed']
SHEETS = [('Read me', None, RMROWS), ('Papers', PCOLS, PROWS), ('Values', VCOLS, VROWS), ("People's check", QCOLS, QROWS),
          (BS_NAME, None, BS_ROWS), ('Plan', PLANCOLS, PLANROWS), ('Instructions', ICOLS, IROWS)]
same('the sheet People\'s check by source right after People\'s check',
     [s for s, _, _ in SHEETS].index(BS_NAME), [s for s, _, _ in SHEETS].index("People's check") + 1)
for _, cols, rows in SHEETS:
    for r in rows:
        if cols is not None and len(r) != len(cols):
            stop(f'a row of {len(r)} cells under {len(cols)} columns')

INHOUSE = re.compile(r'\bplain (?:reading|arm|prompt)\b|\bbasic (?:arm|reading|prompt)\b|\bcensus\b|\brunner\b|\bmain chat\b|'
                     r'\bthe owner\b|\bbatch\b|\bthree-way\b|\b(?:present|older) page\b|\bendpoints?\b|\bbroad test\b|\bkit\b|'
                     r'\bv2\b|\bmeasurements?\b|\bentries\b|\bpipeline\b|\bdata points?\b|\brow_ids?\b|\bflag(?:s|ged)?\b|'
                     r'\bcatlog_vs|\bprinted_here\b|\bmeasured_here|\b(?:as_printed_but_misprint|corrected_misprint|'
                     r'not_this_metric|not_found_in_paper|credited_to_earlier_work|repeat_of_one_printed_value|'
                     r'cannot_decide)\b|\bscorer\b|\bstrat(?:um|a)\b|\.jsonl?\b|\.tsv\b|\.py\b|/Users/|\bwork/|'
                     r'\bstand-in\b|\bfreeze tag\b|\bHUMAN_REVIEW\b|\bcommit|\bgit\b', re.I)
MONTH = (r'(?:January|February|March|April|May|June|July|August|September|October|November|December|'
         r'Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)')
DATED = re.compile(r'\b\d{1,2} ' + MONTH + r'\b|\b' + MONTH + r' \d{1,2}\b|\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}:\d{2}\b|'
                   r'\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*[0-9])[0-9a-f]{7,40}\b')
# how the sessions were run is left out (usage and its percentages, pauses, costs, accounts and logins, disk space, how
# many ran at once, the session launcher and its transcript checks), and so are author citations
LOGISTICS = re.compile(r'\busage\b|\bpaus(?:e|ed|es|ing)\b|\bcosts?\b|\$|\baccounts?\b|\blog-?ins?\b|\blogged\b|\bdisk\b|'
                       r'\b\d+ ?GB\b|\blaunch\w*|\btranscripts?\b|\bweekly\b|\bquota\b|\bsessions? at a time\b', re.I)
CITATION = re.compile(r'\bet al\b')
PERCENT = re.compile(r'%|\bper ?cent\b', re.I)              # in the Plan sheet, no percentage at all
# words ruled out of the visible text: F1 (a score added after the results; also under its other names), "set aside" and
# "set apart", "credit" (the judges' code word; the plain verdict is "reprinted from another paper"), and "first
# comparisons" (the two comparisons the two-line reading drew on are "the other two comparisons", as the Read me says).
# Checked on every word this file writes itself; a paper's own label (a substrate named 'F1.2', say) is the paper's.
BANNED = re.compile(r'\bF1\b|\bF[- ]?scores?\b|\bF-measure\b|\bharmonic mean\b|\bset[- ](?:aside|apart)\b|\bcredit|'
                    r'\bfirst (?:two )?comparisons?\b', re.I)
FIGURE = re.compile(r'\bFig(?:ure)?s?\.? ?\d', re.I)       # in the Plan sheet: no figure named (the figures changed later)
MODEL_ANY = re.compile(r'\b(?:Claude|Fable|Sonnet|Haiku)\b|\b(?:claude|fable|opus|sonnet|haiku)-\d', re.I)
MODEL_HINT = re.compile(r'claude|fable|sonnet|haiku|opus', re.I)
ALLOWED = {SI_SHA}                                          # EnzyExtract's file fingerprint, which a reader needs
STANDIN_ANY = re.compile(r'\bNP[0-9A-F]{8}\b')
EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')


def plain_words(what, s, plan=False):
    if not isinstance(s, str) or not s:
        return
    t = s
    for a in ALLOWED:
        t = t.replace(a, '')
    tests = [(INHOUSE, 'an in-house word'), (DATED, 'a date, clock time or version identifier'),
             (LOGISTICS, 'a word about how the sessions were run'), (CITATION, 'an author citation'),
             (BANNED, 'a word ruled out of the visible text')]
    if plan:
        tests += [(PERCENT, 'a percentage'), (FIGURE, 'a figure named')]
    for rx, kind in tests:
        m = rx.search(t)
        if m:
            stop(f'{what}: {kind} ({m.group(0)!r}) in {s[:120]!r}')


def no_model(where, s):
    """No judging model is named: no Claude, Fable, Sonnet, Haiku or model ID anywhere, and Opus only in the two
    readings' names or in a clause that says nothing of judging."""
    if not isinstance(s, str) or not MODEL_HINT.search(s):
        return
    t = s.replace(RULES_SRC, ' ').replace(TWO_SRC, ' ')
    m = MODEL_ANY.search(t)
    if m:
        stop(f'{where} names a model ({m.group(0)!r}): {s[:120]!r}')
    for clause in re.split(r'[.;:]', t):
        if re.search(r'\bOpus\b', clause, re.I) and re.search(r'\bjudg', clause, re.I):
            stop(f'{where} names the model of a judge: {s[:120]!r}')


for _, cols, _ in SHEETS:
    for c in cols or []:
        plain_words('a column head', c)
for kind, a, b in RM:                                       # the codes only in the line that maps them, the rest checked
    plain_words('the Read me', a)
    plain_words('the Read me', re.sub('|'.join(CODES), '', b) if b == CODE_LINE else b)
_at = [i for i, (_, _, b) in enumerate(RM) if b == CODE_LINE]
same('one Read me line maps the verdict codes', len(_at), 1)
same('the line mapping the verdict codes sits under the columns of Instructions',
     [a for k, a, _ in RM[:_at[0]] if k == H][-1], 'Columns of Instructions')
same('the Read me points to an instruction the Instructions sheet holds',
     'Judge instruction: two readings' in {r[0] for r in IROWS}, True)
for r in PLANROWS:
    for x in r[1:]:
        plain_words(f'Plan, version {r[0]}', x, plan=True)
for vocab in (VERDICT, HOW_BASIC, ROLE, CONFIRMED, MARK, RULE_WORDS, KEY_HOW, COMP_NAME):
    for v in vocab.values():
        plain_words('a word of this file', v)
for v in (AGREED, JUDGE, PERSON, OUT_OF_SCOPE_HOW, SCOPE_NO_KCAT, SCOPE_EE_POOL, REFUSED_TWICE, REFUSED_ALWAYS, NO_TWO,
          NO_TWO_AUDIT, RUN_R, RUN_J, RUN_RJ, *STAGES):
    plain_words('a word of this file', v)
for r in PROWS:
    plain_words(f'Papers, {r[0]}: why it is left out', r[7])
for r in IROWS:
    if r[1] is None and r[2]:
        plain_words('Instructions, who used it', r[2])
for i, r in enumerate(BS_ROWS):                             # every text of the sheet People's check by source
    for x in r:
        plain_words(f'{BS_NAME}, row {i + 1}', x)

# the Read me claims what the data hold
_res = [i for i, (k, a, _) in enumerate(RM) if k == H and a == RESULTS_HEAD]
same('one heading for the recounted results', len(_res), 1)
_res = _res[0]
same('the recounted results name Fig. 3a as the count made for the figure after the results',
     "equals the test's registered result or, for Fig. 3a, the count made for the figure after the results" in RM[_res][2],
     True)
_fig3a = [(i, a) for i, (_, a, b) in enumerate(RM) if 'Fig. 3a' in a + b and i != _res]
same('before the recounted results, Fig. 3a is named once, as a label that says it was counted after the results',
     [a.startswith('Fig. 3a') and a.endswith(' (counted after the results)') for i, a in _fig3a if i < _res], [True])
same('among the recounted results, Fig. 3a is named only by its block, which the results heading names',
     [a for i, a in _fig3a if i > _res], ["Each source's values (Fig. 3a)"])
_pc = [i for i, (k, a, _) in enumerate(RM) if k == H and a == "People's check" and i > _res]
same("one people's check block among the recounted results", len(_pc), 1)
_lab = []
for k, a, _ in RM[_pc[0] + 1:]:
    if k == H:
        break
    if k == G:
        _lab.append(a)
same("the people's check among the recounted results holds only the registered score (no split by kind)", _lab,
     [CATLOG, RULES_SRC, TWO_SRC, EE_SRC, 'Controls the agents called right', "CatLog's values for the same thing",
      'The two people on their shared papers'])
for h, v in (('66dd0fca', 36), ('1a12c7a9', 42)):
    same(f'Plan: version {v} is that commit', commits.index(h) + 1, v)
    same(f'Plan, version {v}: "the other two comparisons", as the Read me says', 'the other two comparisons' in PLAN[h][1], True)
same('the Read me says "the other two comparisons"', any('the other two comparisons' in b for _, _, b in RM), True)
_cva = dict(GUIDES["People's check"])['Constant, Value asked, Unit asked']
same("Read me: for EnzyExtract's numbers only the value asked is said to be empty",
     ('only the value is empty' in _cva, 'Empty where' in _cva), (True, False))
_asreg = dict(GUIDES['Instructions'])['As registered']
_itext = '\n'.join(r[2] for r in IROWS if r[1] is not None)
_named = re.findall(r'\{[A-Z]+\}', _asreg) + ['/tmp/']
same('Read me: the placeholders it names are in the instructions', [ph in _asreg and ph in _itext for ph in _named],
     [True] * len(_named))
same('Read me: the line on the instructions as registered sits under the columns of Instructions',
     [a for k, a, _ in RM[:[i for i, (_, a, _) in enumerate(RM) if a == 'As registered'][0]] if k == H][-1],
     'Columns of Instructions')
same(f'Read me: the lines on the sheet {BS_NAME}', [a for a, _ in GUIDES[BS_NAME]],
     ['Table', 'Controls', 'Papers', 'What the people were told', 'What they answered', 'What a look-up cannot show',
      'Reading slips'])


def name_patterns():
    """People's names from the private names file: whole words, as written and (4 letters or more) in any case. Only the
    file's neutral label for a name is ever printed."""
    if not NAMES_FILE.exists():
        print('note: the private names file is not on this computer; the name check is skipped')
        return None
    names = []
    for ln in NAMES_FILE.read_text(encoding='utf-8').splitlines():
        if ln.strip() and not ln.startswith('#'):
            parts = ln.split('\t')
            names.append((parts[0].strip(), parts[1].strip() if len(parts) > 1 else 'a name'))
    exact = re.compile('|'.join(rf'(?<![\w]){re.escape(x)}(?![\w])' for x, _ in names))
    loose = re.compile('|'.join(rf'(?<![\w]){re.escape(x)}(?![\w])' for x, _ in names if len(x) >= 4), re.I)
    label = {x.lower(): lab for x, lab in names}
    return exact, loose, label


NP_ = name_patterns()


def no_name(where, s):
    if NP_ and isinstance(s, str) and s:
        for pat in NP_[:2]:
            m = pat.search(s)
            if m:
                stop(f'{where} names a person ({NP_[2].get(m.group(0).lower(), "a name")})')
    if isinstance(s, str) and EMAIL.search(s):
        stop(f'{where} holds an e-mail address')
    if isinstance(s, str) and STANDIN_ANY.search(s):
        stop(f'{where} holds a stand-in paper id')


for sheet, cols, rows in SHEETS:
    for c in cols or []:
        no_name(f'{sheet}: a column head', c)
        no_model(f'{sheet}: a column head', c)
    for i, r in enumerate(rows):
        for j, x in enumerate(r):
            no_name(f'{sheet}: row {i + 2}, column {j + 1}', x)
            no_model(f'{sheet}: row {i + 2}, column {j + 1}', x)
            if sheet in ('Values', "People's check", 'Papers') and isinstance(x, str) and len(x) > 130:
                stop(f'{sheet}: row {i + 2}, column {j + 1}: a cell of {len(x)} characters (a quote?)')
no_name('this script', Path(__file__).read_text(encoding='utf-8'))
print('cell checks: no name, e-mail, stand-in id or judging model in any cell; no in-house word, date, clock time, '
      'version identifier, session logistics, author citation, F1, "set aside" or "set apart", "credit" or "first '
      'comparisons" in any header, Read me line, Plan cell, Papers reason, instruction\'s Used by line or text of the sheet '
      f'{BS_NAME}; the judges\' verdict codes in the Read me only in the one line, under the columns of Instructions, that '
      'maps them; no percentage and no figure named in the Plan sheet; the Read me\'s claims on Fig. 3a, the people\'s '
      'check, EnzyExtract\'s numbers asked and the instructions\' placeholders hold')

# ========================================================================================================== write
from openpyxl import Workbook  # noqa: E402
from openpyxl.cell import WriteOnlyCell  # noqa: E402
from openpyxl.cell.cell import ERROR_CODES  # noqa: E402
from openpyxl.styles import Alignment, Font  # noqa: E402

BOLD, WRAP, TOP = Font(bold=True), Alignment(wrap_text=True, vertical='top'), Alignment(vertical='top')
WIDTHS = {
    'Read me': [44, 130],
    'Papers': [16, 30, 13, 12, 14, 14, 14, 60, 14, 14, 10, 9, 11, 11, 11, 11, 12, 12, 12, 12, 12, 12],
    'Values': [30, 16, 30, 8, 8, 14, 24, 12, 30, 18, 30, 16, 9, 34, 30, 26, 22, 16, 14, 22],
    "People's check": [8, 12, 8, 12, 10, 26, 14, 22, 14, 9, 9, 16, 10, 16, 9, 30, 30, 30, 34, 30, 30, 30, 9],
    BS_NAME: [34, 30, 22, 16, 30, 30, 18],
    'Plan': [8, 44, 150],
    'Instructions': [36, 6, 160],
}
FIXED_TIME = (1980, 1, 1, 0, 0, 0)                          # every zip member's time, so each build is the same bytes
STAMP = re.compile(rb'<dcterms:(created|modified)\b[^>]*>[^<]*</dcterms:\1>')
FORCED = set()                                              # (sheet, row, column) of texts written as text on purpose


def text_safe(ws, sheet, i, j, x):
    """openpyxl writes a text starting with '=' as a formula and one equal to an error code ('#N/A') as an error: such a
    text is written as text."""
    if isinstance(x, str) and ((len(x) > 1 and x[0] == '=') or x in ERROR_CODES):
        c = WriteOnlyCell(ws, value=x)
        c.data_type = 's'
        FORCED.add((sheet, i, j))
        return c
    return x


def head_cell(ws, x, font=None, align=None):
    c = WriteOnlyCell(ws, value=x)
    if c.data_type in ('f', 'e'):
        c.data_type = 's'
    if font is not None:
        c.font = font
    if align is not None:
        c.alignment = align
    return c


def build(values_in_workbook=True, pointer=None):
    wb = Workbook(write_only=True)
    for sheet, cols, rows in SHEETS:
        ws = wb.create_sheet(sheet)
        for i, w in enumerate(WIDTHS[sheet]):
            ws.column_dimensions[chr(65 + i) if i < 26 else 'A' + chr(65 + i - 26)].width = w
        if sheet == 'Read me':
            for kind, (a, b) in zip(RMKIND, rows):
                bold = kind in ('title', H)
                ws.append([head_cell(ws, a or None, BOLD if bold else None, TOP),
                           head_cell(ws, b or None, BOLD if kind == 'title' else None, WRAP)])
            continue
        if sheet == BS_NAME:                                 # blocks: the table, the controls, the papers
            for kind, r in zip(BS_KIND, rows):
                font = BOLD if kind in ('title', 'head') else None
                align = TOP if kind in ('title', 'note') else WRAP       # a title or note runs on into the empty cells
                ws.append([head_cell(ws, x if x != '' else None, font, align) for x in r])
            continue
        ws.freeze_panes = 'A2'
        ws.append([head_cell(ws, c, BOLD, WRAP) for c in cols])
        if sheet == 'Values' and not values_in_workbook:
            ws.append([pointer] + [None] * (len(cols) - 1))
            continue
        for i, r in enumerate(rows):
            if any(isinstance(x, str) and x[:1] in ('=', '#') for x in r):
                r = [text_safe(ws, sheet, i, j, x) for j, x in enumerate(r)]
            ws.append(r)
    buf = io.BytesIO()
    wb.save(buf)
    return fixed_zip(buf.getvalue())


def fixed_zip(data):
    """The same package with one fixed time on every member and no time stamp in its properties."""
    zin = zipfile.ZipFile(io.BytesIO(data))
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', compression=zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            zi = zipfile.ZipInfo(info.filename, date_time=FIXED_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o600 << 16
            if info.filename == 'docProps/core.xml':
                zout.writestr(zi, STAMP.sub(b'', zin.read(info)))
                continue
            with zin.open(info) as src, zout.open(zi, 'w') as dst:
                for chunk in iter(lambda: src.read(1 << 24), b''):
                    dst.write(chunk)
    return out.getvalue()


def scan_sheet(fh, patterns, overlap=256):
    """Counts of each pattern in a sheet's XML, read in pieces (a match is far shorter than the overlap)."""
    counts, carry = Counter(), b''
    while True:
        chunk = fh.read(1 << 24)
        buf = carry + chunk
        limit = len(buf) if not chunk else max(len(buf) - overlap, 0)
        for key, rx in patterns.items():
            counts[key] += sum(1 for m in rx.finditer(buf) if m.start() < limit)
        if not chunk:
            return counts
        carry = buf[limit:]


def check_written(data, values_in_workbook=True):
    """The written package: no formula or error cell in any sheet, every text starting with '=' kept as text, one fixed
    time on every member and no time stamp in its properties."""
    z = zipfile.ZipFile(io.BytesIO(data))
    for info in z.infolist():
        same(f'{info.filename}: the fixed time', info.date_time, FIXED_TIME)
    core = z.read('docProps/core.xml')
    same('the properties carry no time stamp', bool(re.search(rb'<dcterms:(?:created|modified)', core)), False)
    pats = {'formula': re.compile(rb'<f[ >/]'), 'error': re.compile(rb'<c [^>]*\bt="e"'),
            'starts with =': re.compile(rb'<t(?: [^>]*)?>=')}
    got = Counter()
    for name in z.namelist():
        if name.startswith('xl/worksheets/') and name.endswith('.xml'):
            with z.open(name) as fh:
                got += scan_sheet(fh, pats)
    same('formula cells in the written sheets', got['formula'], 0)
    same('error cells in the written sheets', got['error'], 0)
    want = sum(1 for sheet, cols, rows in SHEETS if values_in_workbook or sheet != 'Values'
               for r in rows for x in (r if cols is not None else r) if isinstance(x, str) and x.startswith('='))
    want += sum(1 for _, cols, _ in SHEETS for c in cols or [] if c.startswith('='))
    same("texts starting with '=' written as text", got['starts with ='], want)
    return got, want


OUT.mkdir(parents=True, exist_ok=True)
xlsx = OUT / f'{NAME}.xlsx'
zpath = OUT / f'{NAME}.zip'
data = build()
too_many = len(VROWS) + 1 > EXCEL_ROWS
print(f'workbook with the Values sheet: {len(data):,} bytes')
if not too_many and len(data) <= MAX_BYTES:
    _got, _want = check_written(data)
    xlsx.write_bytes(data)
    if zpath.exists():
        zpath.unlink()                                       # an earlier build's package of this file (regenerable)
    written = [xlsx]
else:
    csv_name = f'{NAME}_values.csv'
    data = build(values_in_workbook=False, pointer=f'The values are in {csv_name}, beside this workbook in the package: '
                                                   'the columns are those of this sheet.')
    _got, _want = check_written(data, values_in_workbook=False)
    sio = io.StringIO()
    w = csv.writer(sio, lineterminator='\n')
    w.writerow(VCOLS)
    for r in VROWS:
        w.writerow(['' if x is None else (repr(x) if isinstance(x, float) else x) for x in r])
    with zipfile.ZipFile(zpath, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for member, body in ((f'{NAME}.xlsx', data), (csv_name, sio.getvalue().encode('utf-8-sig'))):
            zi = zipfile.ZipInfo(member, date_time=FIXED_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o600 << 16
            z.writestr(zi, body, compresslevel=9)
    if xlsx.exists():
        xlsx.unlink()                                        # the package holds the workbook
    written = [zpath]
print(f"written cells: no formula and no error cell; {_got['starts with =']} text(s) starting with '=' kept as text "
      f"({len(FORCED)} written as text on purpose); every zip member at one fixed time; no time stamp in the properties")
for f in written:
    size = f.stat().st_size
    if size > MAX_BYTES:
        stop(f'{f.name} is {size:,} bytes, over 25 MB')
    print(f'wrote {f} ({size:,} bytes, sha256 {sha_file(f)})')

# ========================================================================================================= report
print('\nRows per sheet:')
for sheet, cols, rows in SHEETS:
    print(f'  {sheet}: {len(rows):,} rows' + ('' if cols is None else f' + 1 head row, {len(cols)} columns'))
print('  Values by comparison and source:')
for (c, s), k in sorted(Counter((r[C_COMP], r[C_SRC]) for r in VROWS).items()):
    print(f'    CatLog against {c} | {s}: {k:,}')
print(f'\n{len(CHECKS):,} recounted numbers equal the registered results. Primary rule:')
for comp in 'ABC':
    e = RECOUNT[(comp, 'printed_here (primary)', 'all')]
    t = e['totals']
    print(f'  CatLog against {COMP_NAME[comp]}: {e["papers"]} papers; wrong-number papers {e["catlog_papers_wrong"]} vs '
          f'{e["other_papers_wrong"]} (only {e["only_catlog"]} vs {e["only_other"]}, P {e["sign_test_p"]:.2g}); '
          f'reference {t["ref"]}, held {t["x_held"]}/{t["x_n"]} vs {t["y_held"]}/{t["y_n"]}, wrong numbers '
          f'{t["x_wrong_numbers"]} vs {t["y_wrong_numbers"]}; recall {e["recall"]["x"]:.3f} vs {e["recall"]["y"]:.3f} '
          f'({sg(e["recall"]["diff"])}, {sg(e["recall"]["lo"])} to {sg(e["recall"]["hi"])}); precision '
          f'{e["precision"]["x"]:.3f} vs {e["precision"]["y"]:.3f} ({sg(e["precision"]["diff"])}, '
          f'{sg(e["precision"]["lo"])} to {sg(e["precision"]["hi"])})')
