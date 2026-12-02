#!/usr/bin/env python3
"""Supplementary Data 4, people's review and the random audits: builds
writing/<the folder of the paper files>/supplementary/Supplementary_Data_4_review_and_audits.xlsx.

    python3 -I -B writing/supplementary/build_data4_review_audits.py

It reads only, writes only that workbook, and prints each sheet's row count and the totals it reproduces. It stops when
an input is not the one the paper's numbers were made from, when a total does not come out of the rows, or when a cell
breaks a rule below ("Left out on purpose"). Two builds give the same bytes: the package carries no time of the build.

Sheets
  Read me          what the sheets hold, every column in plain words, the totals (counted from the rows written)
  People's review  one row per record people checked against its paper: 7,522 records from 1,669 papers
  Random audits    one row per value the random audits re-checked against its paper: 12,502 values, 69 found wrong

People's review (the paper's numbers: paper/evidence/human_review_freeze_20261116/numbers.json)
  - Records: human_review/decisions.jsonl as frozen in that folder's review_inputs.tar.xz (read in memory, every file's
    sha256 checked against numbers.json). The records counted are those that name a paper (a PMID or a DOI) or come
    from a set of CatLog's own records, as freeze.py counts them. The verdict that counts and its kind of objection
    come from that file (who decided is never written); human_review.disputes_value and OTHER_KINDS
    (tools/human_review.py) split the verdicts as freeze.py does.
  - Paper: the record's PMID; its DOI where it has none or only CatLog's stand-in id (papers.tsv at the freeze tag);
    for the 13 records whose paper the results lost, writing/fig1_v8/ref/review_papers_recovered.tsv (frozen too).
  - Page and values shown: the decision that counts is looked up in the frozen results files (raw exports), which
    name the page and the build of the page it was made on. A set of the review page is named by its place in the
    order the sets were made (first to fourth; the day each was made is used for the order only and never written).
    The values are read from that build's data/records-*.js,
    in any copy of it on disk: human_review/packs/ (folders and zips) or ~/Downloads. Only ~/Downloads holds the set
    of 15 October 2026 as built that day, which every results file of that set names; human_review/packs keeps only
    its rebuild of 30 October, in which 18 records' values differ and 20 records are missing. A value counts as shown
    when the page displayed it (1,198 page records hold a kcat/Km worked out from kcat and Km that the page displayed
    as n/a). The simpler page showed records that had come from enzyme databases: its numbers are left out, only
    which constants it showed (from decisions.jsonl) is given, and its labels lose any bracketed note on assay
    conditions (without_conditions: 237 substrate names such as 'NADPH (at pH 9.0 and 30 degrees Celsius)').
  - The 30 disputed values: what the check against the paper found, per paper, in short words written from the
    table in paper/evidence/human_review_freeze_20261116/FREEZE.md (CHECKED below). The build stops if the disputed
    records' papers or counts differ from numbers.json.

Random audits (the paper's numbers: writing/figures/fig4/v2/evidence/learning/tests.json, "snapshot")
  - log.tsv as at tag paper-catalog-freeze-20261116 (git show; nothing is checked out), its first 124,753 lines
    (sha256 checked): the cut that Fig. 4's evidence and the Results use, at 10,276 papers read. A value counts once,
    by its latest verdict, when a random audit saw it (catlog.audit_targeted: a value that only database checks or
    whole-paper checks re-examined is left out). The build asserts that its counts equal catlog.audit_summary
    (split=True) run on those lines and the counts in tests.json.
  - Rounds: as build_learning.py makes them (bursts of verdicts before the first `sampled` line, a gap of over 20
    minutes starting the next; then the latest sampled line before a value's first random verdict, one pair of samples
    joined), checked round by round against learning.csv. A round is written as its number, 1 to 139 in time order;
    no day of a round or of a verdict is written.
  - Value, unit and record: catalog.jsonl and rejected.jsonl at the freeze tag (git show) and the export of the frozen
    catalogue, work/paper_freeze_20261116/catlog_wide.jsonl.gz (sha256 as in
    paper/evidence/catalog_freeze_20261116/FREEZE.md). catlog.relabelled_drops is run with the frozen catalogue's
    value ids. A value changed by a unit correction after its audit gets a note with the value audited, taken from
    the last commit of catalog.jsonl before the correction.
  - Why a value was wrong: writing/figures/fig4/v2/evidence/learning/drops.csv (columns row_id, outcome, found_by,
    kind_id and plain_group only; never auditor_reason, which quotes the paper), with each kind's words from
    writing/supplementary/out/Supplementary_Table_1_kinds_of_error.tsv.

Left out on purpose
  - People: no name, initials, e-mail or reviewer number. The results files hold names; they are read only for
    verdicts, times and page builds. Every cell written is checked for the names in work/code_export/scrub_names.tsv
    (whole words, case-sensitive, as sync_from_catlog.py reads that file; the build stops if the file is missing)
    and for e-mail addresses.
  - Publisher text: no quoted line, no place in the paper, no note by a reviewer, checker or auditor.
  - Database numbers: no column holds a number from BRENDA, SABIO-RK, OED, SKiD, UniProt or STRENDA DB.
  - Times and the work's own traces: no calendar date or clock time in any cell (a DOI aside), no cell holding a date,
    no column or read-me line about a date or day, no id that is not one of CatLog's value or record ids (a commit id),
    no file path or file name, no name of an AI model, no word about usage, costs or accounts, and no in-house word
    in the read-me, the headers or the columns the build words itself (check_workbook). openpyxl stamps
    docProps/core.xml and every zip member with the time of the run: stable() takes the stamps out and gives every
    member ZIP_TIME, check_package() checks it, and main() builds the workbook twice and stops if the bytes differ.
"""
import bisect
import csv
import gzip
import hashlib
import io
import json
import math
import re
import subprocess
import sys
import tarfile
import zipfile
from collections import Counter, defaultdict
from datetime import date, datetime, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'writing/<the folder of the paper files>/supplementary/Supplementary_Data_4_review_and_audits.xlsx'
REVIEW = ROOT / 'paper/evidence/human_review_freeze_20261116'
TAG = 'paper-catalog-freeze-20261116'
LEARNING = ROOT / 'writing/figures/fig4/v2/evidence/learning'
TABLE1 = HERE / 'out/Supplementary_Table_1_kinds_of_error.tsv'
EXPORT = ROOT / 'work/paper_freeze_20261116/catlog_wide.jsonl.gz'
EXPORT_SHA = 'e544a0d626682dcc20e34937be6148ef9bafb0e0052fc9936e1b131356553acf'
LOG_LINES = 124753
LOG_SHA = '736d1fda4b3876acfd28f8b368db540da4b0a415c8bf0d9b943912a596cbab29'
PAGE_COPIES = (ROOT / 'human_review/packs', ROOT / 'human_review/packs/withdrawn', Path.home() / 'Downloads')
NAMES = ROOT / 'work/code_export/scrub_names.tsv'
MAX_BYTES = 25 * 1024 * 1024
ZIP_TIME = (1980, 1, 1, 0, 0, 0)  # the zip format's earliest time, on every member: the package carries no time of the build
SET_NAMES = ('first', 'second', 'third', 'fourth')  # the review page's sets, in the order they were made
SIMPLER = 'simpler page'

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tools'))
import catlog  # noqa: E402
import human_review  # noqa: E402
import openpyxl  # noqa: E402
from openpyxl.styles import Alignment, Font  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

METRICS = (('kcat', 'kcat', 'kcat_display'), ('Km', 'km', 'km_display'), ('kcat/Km', 'kcat_over_km', 'kcat_over_km_display'))
UNITS = {'s^-1': 's⁻¹', 'mM': 'mM', 'mM^-1 s^-1': 'mM⁻¹ s⁻¹', 'mg/mL': 'mg/mL', 'mL mg^-1 s^-1': 'mL mg⁻¹ s⁻¹'}
# the kinds of objection of the records rejected for something other than a value (human_review.OTHER_KINDS), plainly
OTHER_WORDS = {'organism name': 'organism name', 'DOI': 'DOI', 'substrate name': 'substrate name',
               'duplicate': 'duplicate of another record', 'paper evidence mismatch': 'evidence shown does not match the paper',
               'no reason given': 'no reason given', 'other': 'another reason', 'pH or temperature': 'pH or temperature',
               'variant': 'variant', 'could not find the value': 'value not found in the paper'}
# what the check of each disputed value against its paper found, per paper (FREEZE.md's table, in short words)
CHECKED = {
    '15081891': 'as printed; the reviewer read the column next to it',
    '2156846': 'as printed; the page showed scanned text that had lost the power of ten',
    '40362264': "as printed; the paper's unit is mL mg⁻¹ s⁻¹, as stored",
    '32075249': 'as printed; a figure of the paper also prints a ± the record lacks',
    '34295569': 'as printed in the version CatLog read; another version prints one more digit',
    '33020946': 'as printed; the paper prints it rounded',
    '17350620': "as printed; the reviewer's number is another table's cell",
    '19251889': 'as printed',
    '20427268': "as printed; the reviewer's number is the row above",
    '21048316': "as printed; the reviewer's number is not in the paper",
    '22648563': "as printed; the reviewer's number is another condition's value",
    '28435050': 'as printed; a figure of the paper also prints a ± the record lacks',
    '41748636': "as printed; the reviewer's number is another variant's row",
}
VERDICT = {'kept': 'upheld', 'dropped': 'found wrong: removed', 'unit corrected': 'found wrong: unit corrected',
           'label corrected': 'upheld; organism label corrected'}
FOUND_BY = {"this round's auditor": "the round's auditor", 'a later check of the same paper': 'a later check of the whole paper'}


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def git_show(path):
    """A file at the freeze tag, as bytes (git show: nothing is checked out)."""
    p = subprocess.run(['git', '-C', str(ROOT), 'show', f'{TAG}:{path}'], capture_output=True)
    assert p.returncode == 0, f'git show {TAG}:{path} failed'
    return p.stdout


def git_lines(rev, path):
    """A file at a commit, line by line, streamed."""
    p = subprocess.Popen(['git', '-C', str(ROOT), 'show', f'{rev}:{path}'], stdout=subprocess.PIPE)
    yield from p.stdout
    assert p.wait() == 0, f'git show {rev}:{path} failed'


def doi_of_standins():
    """{stand-in paper id: DOI} from papers.tsv at the freeze tag (a paper without a PMID is named by its DOI)."""
    rows = csv.DictReader(io.StringIO(git_show('papers.tsv').decode('utf-8')), delimiter='\t')
    return {r['pmid']: (r.get('doi') or '').strip() for r in rows if catlog.STANDIN.fullmatch(r['pmid'] or '')}


# ---------------------------------------------------------------------------------------------------------------------
# People's review

def frozen_review():
    nums = json.loads((REVIEW / 'numbers.json').read_text())
    data = (REVIEW / 'review_inputs.tar.xz').read_bytes()
    assert sha256(data) == nums['review_inputs_sha256'], 'review_inputs.tar.xz is not the frozen one'
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:xz') as tf:
        files = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile()}
    for x in nums['inputs']:
        assert sha256(files[x['file']]) == x['sha256'], f"{x['file']} differs from numbers.json"
    return nums, files


def decision_builds(files):
    """(record key, decision time, verdict) -> {(page source, page build time)}, over every frozen results file."""
    out = defaultdict(set)
    for name, b in files.items():
        if not re.fullmatch(r'human_review/raw/export-[^/]+\.json', name):
            continue
        d = json.loads(b)
        meta = d.get('metadata') or {}
        build = (str(meta.get('source_sha256') or '')[:12], str(meta.get('snapshot_generated_at') or ''))
        for x in d.get('decisions') or []:
            if isinstance(x, dict) and x.get('human_review_status') in ('human_approved', 'human_rejected'):
                k = x.get('record_key') or x.get('measurement_key')
                at = x.get('human_reviewed_at') or x.get('updated_at') or ''  # as human_review.ingest times a decision
                out[(k, at, x['human_review_status'][len('human_'):])].add(build)
    return out


def js_object(text):
    i = text.index('{')
    return json.JSONDecoder().raw_decode(text[i:])[0]


def page_builds():
    """{(page source, page build time): {record key: record}} from every copy of a review page on disk."""
    builds = defaultdict(dict)
    same = [f for _, f, d in METRICS] + [d for _, f, d in METRICS] + ['enzyme_display_name', 'organism', 'substrate_name',
                                                                      'variant', 'conditions_short']

    def take(read, names):
        for man in [n for n in names if n.endswith('data/manifest.js')]:
            base = man[:-len('manifest.js')]
            m = js_object(read(man))
            build = (str(m.get('source_sha256') or '')[:12], str(m.get('generated_at') or ''))
            for n in sorted(x for x in names if x.startswith(base + 'records-') and x.endswith('.js')):
                text = read(n)
                for r in json.loads(text[text.index('.push(') + len('.push('):text.rindex(')')]):
                    old = builds[build].get(r['record_key'])
                    assert old is None or all(old.get(f) == r.get(f) for f in same), ('copies differ', build, r['record_key'])
                    builds[build][r['record_key']] = r
    for top in PAGE_COPIES:
        for man in sorted(top.glob('*/data/manifest.js')):
            base = man.parent.parent
            if base.name.startswith(('v2-', 'catlog-v2-human-review-')):
                take(lambda n, b=base: (b / n).read_text(encoding='utf-8'),
                     [str(p.relative_to(base)) for p in (base / 'data').glob('*.js')])
        for z in sorted(top.glob('catlog-v2-human-review-*.zip')):
            try:
                zf = zipfile.ZipFile(z)
            except zipfile.BadZipFile:
                continue
            with zf:
                take(lambda n, zf=zf: zf.read(n).decode('utf-8'), zf.namelist())
    return builds


# a bracketed note on a simpler-page label that gives assay conditions or other notes ('NADPH (at pH 9.0 and 30 degrees
# Celsius)'): those labels had come from enzyme databases, whose notes carry numbers; the note is left out
CONDITION_NOTE = re.compile(r'(?i)\bpH\b|degree|celsius|°\s?C\b|\bpresence\b|\babsence\b|\btested\b|\bassay|\bwith\b|'
                            r'\bat\b|\bin\b|\bmM\b|µM|\buM\b|\bnM\b|\bbuffer|\bisoform|\breaction\b|\bsubstrate\b|'
                            r'\bconcentration')


def without_conditions(label):
    before = None
    while before != label:
        before = label
        label = re.sub(r'\s*\(([^()]*)\)', lambda m: '' if CONDITION_NOTE.search(m.group(1)) else m.group(0), label)
    return label.strip()


def review_rows(standin_doi):
    nums, files = frozen_review()
    N = nums['numbers']
    rows = [json.loads(l) for l in files['human_review/decisions.jsonl'].decode('utf-8').splitlines() if l.strip()]
    assert len(rows) == N['records_in_file']
    has = [r for r in rows if r.get('checkable') or r.get('doi') or r.get('v2_pack')]  # freeze.py's records with a paper
    assert len(has) == N['records_checked'] and len(rows) - len(has) == N['records_no_paper']
    recovered = {}
    for line in files['writing/fig1_v8/ref/review_papers_recovered.tsv'].decode('utf-8').splitlines():
        f = line.split('\t')
        if line and not line.startswith('#') and f[0] != 'key':
            recovered[f[0]] = f[1].strip()
    made = {}  # page source -> the day its set of records was made (the set's index): for the sets' order only
    for name, b in files.items():
        if re.fullmatch(r'human_review/packs/(withdrawn/)?v2-[^/]+\.json', name):
            idx = json.loads(b)
            made[idx['source_sha256'][:12]] = datetime.strptime(idx['created'], '%Y-%m-%d')
    dec = decision_builds(files)
    pages = page_builds()

    def build_of(r):
        builds = dec.get((r['key'], r['decided_at'], r['status']), set())
        assert len(builds) == 1, ('decision not found in exactly one page build', r['key'], sorted(builds))
        return next(iter(builds))
    # each set of the review page that counted decisions were made on, named by its place in the order the sets were made
    used = sorted({build_of(r)[0] for r in has if build_of(r)[0] in made}, key=lambda s: (made[s], s))
    assert len(used) == len(SET_NAMES) and len({made[s] for s in used}) == len(used), \
        ('the review page sets are not four sets made on four different days', len(used))
    set_name = {s: f'review page, {SET_NAMES[k]} set' for k, s in enumerate(used)}

    out, missing_page = [], []
    for r in has:
        src, built = build_of(r)
        own = bool(r.get('v2_pack'))
        assert own == (src in made), ('page kind', r['key'], src)
        if own:
            page_name = set_name[src]
            page = pages.get((src, built), {}).get(r['key'])
            if page is None:
                missing_page.append(r['key'])
                page = {}
        else:
            page_name, page = SIMPLER, None

        pmid = (r.get('pmid') or '').strip() or recovered.get(r['key'], '')
        if catlog.STANDIN.fullmatch(pmid):
            paper = standin_doi.get(pmid) or (page or {}).get('doi') or ''
            assert paper, ('no DOI for a paper without a PMID', pmid)
        else:
            paper = pmid or (r.get('doi') or '').strip()
        assert paper, ('record names no paper', r['key'])

        if own:
            labels = [page.get('enzyme_display_name', ''), page.get('organism', ''), page.get('substrate_name', ''),
                      page.get('variant', ''), page.get('conditions_short', '')]
            shown = {}
            for m, f, disp in METRICS:
                if (page.get(disp) or 'n/a') != 'n/a':
                    assert page.get(f) is not None, ('displayed value without a number', r['key'], m)
                    shown[m] = page[f]
            constants = [m for m, _, _ in METRICS if m in shown]
        else:
            wt = r.get('wild_type')
            variant = 'wild type' if wt is True else (r.get('mutations') or ('variant' if wt is False else ''))
            labels = [without_conditions(r.get('enzyme') or ''), without_conditions(r.get('organism') or ''),
                      without_conditions(r.get('substrate') or ''), variant, '']
            shown = {}  # numbers that had come from enzyme databases: never written
            constants = [m for m, _, _ in METRICS if r.get(m) is not None]

        cat = r.get('category') or ''
        if human_review.disputes_value(r):
            finding = 'value disputed: the unit' if cat == 'unit' else 'value disputed: the number'
        elif r['status'] == 'rejected' and cat == 'missing_value':
            finding = 'a value the paper prints is missing'
        elif r['status'] == 'rejected':
            kind = human_review.OTHER_KINDS.get(cat, cat)
            finding = 'other: ' + OTHER_WORDS[kind]
        else:
            finding = 'no value disputed'
        check = ''
        if finding.startswith('value disputed'):
            check = CHECKED[pmid]
        out.append({'Paper (PMID, or DOI where the paper has none)': paper, 'Record id': r['key'], 'Review page': page_name,
                    'Enzyme': labels[0], 'Organism': labels[1], 'Substrate': labels[2], 'Variant': labels[3],
                    'Conditions': labels[4], 'Constants shown': ', '.join(constants),
                    'kcat shown (s⁻¹)': shown.get('kcat'), 'Km shown (mM)': shown.get('Km'),
                    'kcat/Km shown (mM⁻¹ s⁻¹)': shown.get('kcat/Km'),
                    'Decision': r['status'], 'Finding': finding, 'Disputed value checked against the paper': check,
                    '_pmid': pmid, '_cat': cat, '_kind': human_review.OTHER_KINDS.get(cat, cat), '_own': own})
    assert not missing_page, f'{len(missing_page)} records of a review page not found in any copy of their page build'
    return out, nums


def review_totals(out, nums):
    """The paper's numbers of people's review, counted from the rows written, asserted against numbers.json."""
    N = nums['numbers']
    paper = 'Paper (PMID, or DOI where the paper has none)'
    papers = {r[paper].lower() for r in out}
    disputed = [r for r in out if r['Finding'].startswith('value disputed')]
    missing = [r for r in out if r['Finding'] == 'a value the paper prints is missing']
    other = [r for r in out if r['Finding'].startswith('other: ')]
    t = {'records': len(out), 'papers': len(papers), 'disputed': len(disputed),
         'disputed_papers': len({r['_pmid'] for r in disputed}), 'missing': len(missing), 'other': len(other),
         'other_by_kind': Counter(r['Finding'][len('other: '):] for r in other),
         'approved': sum(r['Decision'] == 'approved' for r in out), 'rejected': sum(r['Decision'] == 'rejected' for r in out),
         'review_page': sum(r['_own'] for r in out), 'simpler_page': sum(not r['_own'] for r in out),
         'disputed_by_kind': Counter(r['Finding'] for r in disputed),
         'figure_pm': sum('figure of the paper also prints' in r['Disputed value checked against the paper'] for r in disputed),
         'sets': Counter(r['Review page'] for r in out),
         'no_constants': sum(not r['Constants shown'] for r in out), 'no_paper': N['records_no_paper']}
    t['per_set'] = [t['sets'][f'review page, {x} set'] for x in SET_NAMES]
    assert t['records'] == N['records_checked'] == 7522
    assert t['papers'] == N['papers'] == 1669, t['papers']
    assert t['disputed'] == N['records_disputed'] == N['disputed_as_printed'] == 30
    assert t['disputed_papers'] == N['disputed_papers'] == 13
    assert Counter(r['_pmid'] for r in disputed) == {p: v['records'] for p, v in nums['disputed_by_paper'].items()}
    assert set(CHECKED) == set(nums['disputed_by_paper'])
    assert t['missing'] == N['records_value_missing'] == 75
    assert t['other'] == N['records_other_disagreement'] == 26
    assert Counter(r['_kind'] for r in other) == Counter(N['other_by_kind'])
    assert t['figure_pm'] == 4  # the Results: 4 of the 30 lack a ± that a figure in the paper prints
    # the page column names a set by its order, never by a day: four sets of the review page and the simpler page
    assert set(t['sets']) == {f'review page, {x} set' for x in SET_NAMES} | {SIMPLER}, sorted(t['sets'])
    assert t['per_set'] == [1904, 2801, 51, 156] and sum(t['per_set']) == t['review_page'] == 4912, t['per_set']
    assert t['sets'][SIMPLER] == t['simpler_page'] == 2610
    return t


# ---------------------------------------------------------------------------------------------------------------------
# Random audits

def rounds_of(first_rand, samples):
    """build_learning.py's rounds: before the first `sampled` line a round is a burst of verdict lines (a gap over 20
    minutes starts the next); from it on, a value belongs to the latest sampled line before its first random verdict,
    a sample whose verdicts fall short of its size joined with the next when that one holds more than its own size."""
    def minute(f):
        return datetime.strptime(f[0][:16], '%Y-%m-%d %H:%M')
    first_sample_line = samples[0][0]
    rounds, cur = [], []
    for i, f, r in sorted((i, f, r) for r, (i, f) in first_rand.items() if i < first_sample_line):
        if cur and (minute(f) - minute(cur[-1][1])).total_seconds() > 20 * 60:
            rounds.append({'rows': cur, 'anchor_line': cur[0][0], 'anchor_time': cur[0][1][0][:16]})
            cur = []
        cur.append((i, f, r))
    if cur:
        rounds.append({'rows': cur, 'anchor_line': cur[0][0], 'anchor_time': cur[0][1][0][:16]})
    sl = [i for i, _ in samples]
    srows = [catlog.kv(f, 'rows') for _, f in samples]
    groups = defaultdict(list)
    for i, f, r in sorted((i, f, r) for r, (i, f) in first_rand.items() if i >= first_sample_line):
        groups[bisect.bisect_right(sl, i) - 1].append((i, f, r))
    taken = set()
    for k in sorted(groups):
        if k in taken:
            continue
        members = [k]
        while True:
            have = sum(len(groups.get(m, [])) for m in members)
            want = sum(srows[m] for m in members)
            nxt = members[-1] + 1
            if nxt in groups and have < want and len(groups[nxt]) > srows[nxt]:
                members.append(nxt)
                taken.add(nxt)
            else:
                break
        rounds.append({'rows': sorted(x for m in members for x in groups[m]), 'anchor_line': samples[k][0],
                       'anchor_time': samples[k][1][0][:16]})
    rounds.sort(key=lambda rd: rd['anchor_line'])
    for n, rd in enumerate(rounds, 1):
        rd['n'] = n
    return rounds


def catalogue_before(t, rids):
    """{value id: (value, unit)} in catalog.jsonl at the last commit before log time t (wall clock, minutes)."""
    log = subprocess.run(['git', '-C', str(ROOT), 'log', '--format=%H %ci', TAG, '--', 'catalog.jsonl'],
                         capture_output=True, text=True, check=True).stdout.split('\n')
    commits = sorted((l.split(' ', 1)[1][:16], l.split(' ', 1)[0]) for l in log if l.strip())
    k = bisect.bisect_left([c[0] for c in commits], t) - 1
    rx = re.compile(rb'"row_id": "([0-9a-f]{16})"')
    out = {}
    for line in git_lines(commits[k][1], 'catalog.jsonl'):
        m = rx.search(line)
        if m and m.group(1).decode() in rids:
            d = json.loads(line)
            out[d['row_id']] = (d['value'], d['unit'])
    return out


def audit_rows(standin_doi):
    # the log as at the freeze tag; its first LOG_LINES lines are the paper's cut
    log = git_show('log.tsv').split(b'\n')
    assert sha256(b''.join(l + b'\n' for l in log[:LOG_LINES])) == LOG_SHA, 'log.tsv does not start with the cut'
    every = [(i, l.decode('utf-8').split('\t')) for i, l in enumerate(log, 1) if l]
    every = [(i, f) for i, f in every if len(f) >= 3]
    SNAP = [f for i, f in every if i <= LOG_LINES]  # the cut, as catlog.events() gives a log
    ev = [(i, f) for i, f in every if i <= LOG_LINES and re.match(r'\d{4}-\d\d-\d\d', f[0])]

    aud = [(i, f) for i, f in ev if f[2] in ('audit_keep', 'audit_drop') and len(f) > 3]
    by_row = defaultdict(list)
    for i, f in aud:
        by_row[f[3]].append((i, f))
    random_rows = {r for r, ls in by_row.items() if any(not catlog.audit_targeted(f) for _, f in ls)}
    first_rand = {r: next((i, f) for i, f in by_row[r] if not catlog.audit_targeted(f)) for r in random_rows}

    # the frozen catalogue: every value id in it, and the audited values' rows
    rx = re.compile(rb'"row_id": "([0-9a-f]{16})"')
    present, rows = set(), {}
    for line in git_lines(TAG, 'catalog.jsonl'):
        m = rx.search(line)
        if m:
            rid = m.group(1).decode()
            present.add(rid)
            if rid in random_rows:
                rows[rid] = json.loads(line)
    rejected = {}  # the latest entry of each audited value in rejected.jsonl (a removed value as it was when removed)
    for line in git_lines(TAG, 'rejected.jsonl'):
        m = rx.search(line)
        if m and m.group(1).decode() in random_rows:
            rejected[m.group(1).decode()] = json.loads(line)
    removed = {k: v for k, v in rejected.items() if k not in rows}
    assert set(rows) | set(removed) == random_rows, sorted(random_rows - set(rows) - set(removed))[:5]
    # the latest `drop` line of each audited value (frozen log): a second copy names the value id the catalogue keeps
    drop_line = {}
    for i, f in every:
        if f[2] == 'drop' and len(f) > 4 and f[3] in random_rows:
            drop_line[f[3]] = (i, f)
    copy_of = re.compile(r're-read (?:copy of accepted row|duplicate of) ([0-9a-f]{16})')

    # label corrections and the audit count, by catlog's own code on the cut, with the frozen catalogue's value ids
    catlog.rows_present = lambda ids: {i for i in ids if i in present}
    labels = catlog.relabelled_drops(SNAP)
    whole = catlog.events
    catlog.events = lambda: SNAP
    try:
        summary = catlog.audit_summary(split=True)
    finally:
        catlog.events = whole
    back = {f[3]: f[4] for f in SNAP if f[2] == 'relabelled' and len(f) >= 5}

    def outcome(ls):
        f = ls[-1][1]
        if f[2] == 'audit_drop':
            return 'label corrected' if f[3] in labels else 'dropped'
        return 'unit corrected' if ' '.join(f[4:]).startswith('unit corrected') else 'kept'

    samples = [(i, f) for i, f in ev if f[2] == 'sampled']
    rounds = rounds_of(first_rand, samples)
    round_of = {r: rd for rd in rounds for _, _, r in rd['rows']}
    assert set(round_of) == random_rows

    # the record holding each value in the frozen catalogue's export
    h = hashlib.sha256()
    record_of = {}
    with gzip.open(EXPORT, 'rb') as fh:
        for line in fh:
            h.update(line)
            d = json.loads(line)
            for rid in d.get('row_ids') or []:
                if rid in random_rows:
                    record_of[rid] = d['measurement_id']
    assert h.hexdigest() == EXPORT_SHA, 'the export is not the one frozen with the catalogue'

    # why each wrong value was wrong (drops.csv: never its auditor_reason column)
    kinds = {}
    with open(LEARNING / 'drops.csv', newline='') as fh:
        for r in csv.DictReader(fh):
            kinds[r['row_id']] = {'outcome': r['outcome'], 'found_by': r['found_by'], 'kind_id': r['kind_id'],
                                  'plain_group': r['plain_group']}
    with open(TABLE1, newline='') as fh:
        kind_words = {r['ID']: r['Kind of error'] for r in csv.DictReader(fh, delimiter='\t')}

    # unit or cell corrections of an audited value after its audit and before the freeze (not the audit's own)
    later = defaultdict(list)
    for i, f in every:
        if f[2] in ('unitfix', 'cellfix') and len(f) > 3:
            for rid in [x for x in f[3:] if x in random_rows]:
                own = any(' '.join(g[4:]).startswith('unit corrected') and g[0][:16] == f[0][:16] for _, g in by_row[rid])
                if i > first_rand[rid][0] and not own:
                    later[rid].append((f[0][:16], f[2]))
    audited_as = {}
    for t in sorted({ts for v in later.values() for ts, _ in v}):
        audited_as.update({k: v for k, v in catalogue_before(t, {r for r, x in later.items() if any(ts == t for ts, _ in x)}).items()
                           if k not in audited_as})

    out = []
    for rd in rounds:
        for i, f, rid in rd['rows']:
            ls = by_row[rid]
            o = outcome(ls)
            row = rows.get(rid) or removed[rid]
            assert row['row_id'] == rid and row['metric'] in ('kcat', 'Km', 'kcat/Km')
            value, unit = row['value'], row['unit']
            assert isinstance(value, (int, float)) and math.isfinite(value) and unit in UNITS, (rid, value, unit)
            pmid = f[1]
            paper = (standin_doi.get(pmid) or row.get('doi') or '') if catlog.STANDIN.fullmatch(pmid) else pmid
            assert paper, ('no paper', rid)
            k = kinds.get(rid)
            wrong = o in ('dropped', 'unit corrected')
            assert bool(k) == wrong and (not k or k['outcome'] == o), ('drops.csv disagrees', rid, o)
            last = ls[-1][1]
            notes, note_kinds = [], []

            def note(kind, text):
                notes.append(text)
                note_kinds.append(kind)
            if o == 'kept' and ' '.join(last[4:]).lower().startswith('unverified'):
                note('unchecked', 'kept, but the auditor could not check it against the paper')
            if o == 'kept' and any(g[2] == 'audit_drop' for _, g in ls):
                note('restored', 'removed by its auditor, then restored on review')
            if o == 'label corrected':
                assert back.get(rid) in present, rid
                note('label', f'the value is back in the catalogue as value id {back[rid]}, with the corrected label')
            if o == 'dropped' and rid in present:  # brought back after its removal (an audit could once only remove)
                was = rejected[rid]
                how = ('with its unit corrected' if was.get('unit_for_conversion') != row.get('unit_for_conversion')
                       else 'with another value') if (was['value'], was['unit']) != (value, unit) else ''
                note('back', f'brought back later {how}; audited as {was["value"]:.6g} {UNITS[was["unit"]]}' if how
                     else 'brought back later')
            if rid in later:
                was = audited_as.get(rid)
                if was is None:
                    note('changed', 'unit corrected after this audit')
                elif abs(was[0] - value) > 1e-9 * max(abs(value), 1e-300) or was[1] != unit:
                    note('changed', f'value changed after this audit by a unit correction; audited as {was[0]:.6g} '
                                    f'{UNITS[was[1]]}')
            if o in ('kept', 'unit corrected') and rid not in present:
                i_drop, fd = drop_line.get(rid, (0, None))
                assert fd is not None and i_drop > ls[-1][0], ('not in the frozen catalogue and no later removal', rid)
                m = copy_of.search(' '.join(fd[4:]))
                if m and m.group(1) in present:
                    note('copy', f'removed later as a second copy of value id {m.group(1)}, which the catalogue keeps')
                else:
                    note('removed later', 'removed by a later check')
            out.append({'Paper (PMID, or DOI where the paper has none)': paper, 'Value id': rid,
                        'Record id': record_of.get(rid, ''), 'Constant': row['metric'], 'Value': value,
                        'Unit': UNITS[unit], 'Verdict': VERDICT[o],
                        'Why it was wrong': k['plain_group'] if k else '',
                        'Kind of error (Supplementary Table 1 ID)': k['kind_id'] if k else '',
                        'Kind of error': kind_words[k['kind_id']] if k else '',
                        'Found by': FOUND_BY[k['found_by']] if k else '',
                        'Audit round': rd['n'],
                        'In the catalogue frozen for this paper': 'yes' if rid in present else 'no',
                        'Note': '; '.join(notes), '_outcome': o, '_pmid': pmid, '_notes': note_kinds})
    return out, summary, rounds, present


def audit_totals(out, summary, rounds):
    """The paper's audit numbers, counted from the rows written, asserted against catlog.audit_summary on the cut,
    tests.json and learning.csv."""
    tests = json.loads((LEARNING / 'tests.json').read_text())['snapshot']
    c = Counter(r['_outcome'] for r in out)
    t = {'values': len(out), 'removed': c['dropped'], 'unit_corrected': c['unit corrected'],
         'wrong': c['dropped'] + c['unit corrected'], 'labels': c['label corrected'], 'upheld': c['kept'],
         'rounds': len(rounds), 'papers': len({r['_pmid'] for r in out}),
         'papers_wrong': len({r['_pmid'] for r in out if r['_outcome'] in ('dropped', 'unit corrected')}),
         'later_found': sum(r['Found by'] == 'a later check of the whole paper' for r in out),
         'not_in_frozen': sum(r['In the catalogue frozen for this paper'] == 'no' for r in out),
         'upheld_not_in_frozen': sum(r['In the catalogue frozen for this paper'] == 'no' and r['_outcome'] == 'kept' for r in out),
         'notes': Counter(k for r in out for k in r['_notes']),
         'why': Counter(r['Why it was wrong'] for r in out if r['Why it was wrong'])}
    assert (t['values'], t['removed'], t['unit_corrected'], t['labels']) == tuple(summary) == tuple(tests['audit_summary_catlog_py'])
    assert (t['values'], t['wrong'], t['rounds']) == (tests['values_audited'], tests['wrong'], tests['rounds']) == (12502, 69, 139)
    assert t['later_found'] == 3
    # a round is its number only: 1 to 139, every one used, rows in time order
    order = [r['Audit round'] for r in out]
    assert order == sorted(order) and set(order) == set(range(1, t['rounds'] + 1)), 'audit rounds are not 1 to N in order'
    assert [rd['n'] for rd in rounds] == list(range(1, t['rounds'] + 1))
    assert [rd['anchor_line'] for rd in rounds] == sorted(rd['anchor_line'] for rd in rounds), 'rounds not in time order'
    per_round = Counter(r['Audit round'] for r in out)
    per_out = Counter((r['Audit round'], r['_outcome']) for r in out)
    with open(LEARNING / 'learning.csv', newline='') as fh:
        for x in csv.DictReader(fh):
            n = int(x['round'])
            assert per_round[n] == int(x['values_audited']), ('round', n)
            assert per_out[(n, 'dropped')] == int(x['values_dropped']), ('round dropped', n)
            assert per_out[(n, 'unit corrected')] == int(x['values_unit_corrected']), ('round unit', n)
            assert per_out[(n, 'label corrected')] == int(x['values_label_corrected']), ('round label', n)
    return t


# ---------------------------------------------------------------------------------------------------------------------
# The read-me

def n(x):
    return f'{x:,}'


def read_me(rt, at):
    """The Read me sheet: (text, style) lines; every count comes from the rows written (review_totals, audit_totals)."""
    def listed(counter):
        return ', '.join(f'{k} ({v})' for k, v in counter.most_common())
    per_set = ', '.join(n(x) for x in rt['per_set'][:-1]) + ' and ' + n(rt['per_set'][-1])
    nt = at['notes']
    return [
        ("Supplementary Data 4. People's review and the random audits", 'title'), ('', ''),
        ("Two checks of CatLog's values against the papers they come from. In people's review, reviewers checked "
         f"{n(rt['records'])} records against the {n(rt['papers'])} papers they came from and approved or rejected each. "
         f"In the random audits, agents tried to refute {n(at['values'])} values drawn at random, each against its "
         "paper alone. The sheet People's review has one row per record checked, and the sheet Random audits one row "
         'per value audited. Every count given here is counted from those rows.', ''),
        ('No reviewer is named or numbered. No line quoted from a paper and no note written by a reviewer or an auditor '
         'is included. No number from an enzyme database is included: the simpler page (below) showed records that '
         'had come from enzyme databases (BRENDA, SABIO-RK, OED, SKiD and UniProt), so its numbers, and the assay '
         'conditions some of its substrate names carried, are left out.', ''),
        ('', ''),
        ("People's review", 'section'),
        (f"{n(rt['records'])} records from {n(rt['papers'])} papers, counted by paper (PubMed ID, or DOI where the paper "
         'has none), from every decision reviewers had sent when the review was frozen for this paper. '
         f"Reviewers approved {n(rt['approved'])} records and rejected {n(rt['rejected'])}; where reviewers disagreed "
         'on a record, the rejection counts.', ''),
        (f"{n(rt['review_page'])} records were checked on the review page, in four sets of records, called first to "
         f"fourth in the order they were made ({per_set} records); it showed the stored value beside its printed cell, "
         f"its place in the paper and the quoted line. {n(rt['simpler_page'])} records were checked on a simpler page, "
         "which showed a record's values without units and the verdict stored with it, and no link to its paper.", ''),
        (f"A value was disputed on {rt['disputed']} records in {rt['disputed_papers']} papers: the reviewer rejected the "
         'record for a number or its unit, or approved it with a note that a value is wrong. Each disputed value was '
         "taken back to its paper (by two separate agents, or from the reviewer's own number), and all "
         f"{rt['disputed']} are printed in the paper as CatLog stored them. On {rt['figure_pm']} of them a figure of the "
         'paper also prints a ± that the record lacks.', ''),
        (f"{rt['missing']} records were rejected because the paper prints a value the record lacks, and {rt['other']} "
         f"for another reason: {listed(rt['other_by_kind'])}.", ''),
        (f"{n(rt['no_paper'])} more records that reviewers looked at name no paper (no PubMed ID or DOI); they are not "
         'counted and not listed here.', ''),
        ('', ''),
        ('Columns', 'sub'),
        ('Paper (PMID, or DOI where the paper has none): the paper the record comes from.', ''),
        ("Record id: the record's identifier in the review's results; for the review page, CatLog's identifier of the "
         'record when its set was made.', ''),
        ('Review page: the page the decision was made on: the review page, with its set of records (first, second, '
         'third or fourth set), or the simpler page.', ''),
        ('Enzyme, Organism, Substrate, Variant: as the page showed them. On the review page a substrate may name, in '
         'brackets, a second substrate held fixed; on the simpler page, notes on assay conditions are left out of the '
         'names.', ''),
        ('Conditions: pH and temperature as the review page showed them; empty for the simpler page.', ''),
        ('Constants shown: which of kcat, Km and kcat/Km the page showed'
         + (f" (none listed for {rt['no_constants']} record{'s' if rt['no_constants'] != 1 else ''} of the simpler "
            'page).' if rt['no_constants'] else '.'), ''),
        ('kcat shown (s⁻¹), Km shown (mM) and kcat/Km shown (mM⁻¹ s⁻¹): the values the review page showed, in these '
         'units; empty where it showed none, and for the simpler page.', ''),
        ('Decision: approved or rejected, the verdict that counts.', ''),
        ('Finding: "no value disputed", "value disputed: the number", "value disputed: the unit", "a value the paper '
         'prints is missing", or "other:" with the reason.', ''),
        (f"Disputed value checked against the paper: for the {rt['disputed']} records with a disputed value, what the "
         'check against the paper found.', ''),
        ('', ''),
        ('Random audits', 'section'),
        (f"{n(at['values'])} values from {n(at['papers'])} papers, in {at['rounds']} rounds. Each round drew values at "
         'random, most of them from those added since the round before (the first rounds drew from the whole '
         'catalogue), and an agent tried to refute each value from its paper alone. A value counts once, by its latest '
         'verdict. Values that only a database check or a check of a whole paper re-examined are not counted. As in the '
         'paper, the count stops at 10,276 papers read, a little before the catalogue was frozen for this paper.', ''),
        (f"{at['wrong']} of the {n(at['values'])} values were found wrong, in {at['papers_wrong']} papers: "
         f"{at['removed']} were removed and {at['unit_corrected']} kept with their unit corrected. {at['later_found']} of "
         f"the {at['wrong']} had been upheld by their round's auditor and were found wrong later, when the rest of their "
         f"paper was checked. Kinds of error: {listed(at['why'])}. {at['labels']} more values were removed for a wrong "
         'organism label and came back under the corrected label: the values are right and are not counted as wrong. '
         f"The other {n(at['upheld'])} values were upheld.", ''),
        ('', ''),
        ('Columns', 'sub'),
        ('Paper (PMID, or DOI where the paper has none): the paper the value comes from.', ''),
        ("Value id: CatLog's identifier of the value.", ''),
        ('Record id: the record that holds the value in the catalogue frozen for this paper; empty when the value is '
         'not in it.', ''),
        ('Constant: kcat, Km or kcat/Km.', ''),
        ('Value and Unit: the value as stored in the catalogue frozen for this paper or, for a value removed before '
         f"then, as it was when removed; for the {at['unit_corrected']} values whose unit an audit corrected, the "
         'corrected value. A Km printed over a mass concentration is in mg/mL and its kcat/Km in mL mg⁻¹ s⁻¹.', ''),
        ('Verdict: "upheld", "found wrong: removed", "found wrong: unit corrected" or "upheld; organism label '
         'corrected".', ''),
        ('Why it was wrong: for the values found wrong, the kind of error in short words. Kind of error (Supplementary '
         'Table 1 ID) and Kind of error: that kind as Supplementary Table 1 lists it.', ''),
        ("Found by: the round's auditor, or a later check of the whole paper.", ''),
        (f"Audit round: 1 to {at['rounds']}, in time order.", ''),
        ('In the catalogue frozen for this paper: yes or no. Besides the values the audits removed, '
         f"{nt['removed later']} values are not in it because a later check removed them, and {nt['copy']} because they "
         f"were removed as a second copy of a value the catalogue keeps; {nt['back']} value an audit removed came back "
         'later with its unit corrected and is in it.', ''),
        (f"Note: kept, but the auditor could not check it against the paper ({nt['unchecked']}); removed by its auditor, "
         f"then restored on review ({nt['restored']}); value changed after this audit by a unit correction, with the "
         f"value audited ({nt['changed']}); brought back later with its unit corrected, with the value audited "
         f"({nt['back']}); removed by a later check ({nt['removed later']}); removed later as a second copy of another "
         f"value id, which the catalogue keeps ({nt['copy']}); for an organism label corrected, the value id under which "
         f"the value came back ({nt['label']}).", '')]


# ---------------------------------------------------------------------------------------------------------------------
# The workbook, and the checks of what it holds

WIDTHS = {'Paper (PMID, or DOI where the paper has none)': 20, 'Record id': 18, 'Value id': 18, 'Review page': 24,
          'Enzyme': 34, 'Organism': 28, 'Substrate': 30, 'Variant': 18, 'Conditions': 18, 'Constants shown': 18,
          'Decision': 11, 'Finding': 36, 'Disputed value checked against the paper': 52,
          'Constant': 10, 'Value': 12, 'Unit': 13, 'Verdict': 30, 'Why it was wrong': 24,
          'Kind of error (Supplementary Table 1 ID)': 14, 'Kind of error': 46, 'Found by': 28, 'Audit round': 8,
          'In the catalogue frozen for this paper': 14, 'Note': 60}


LABEL_COLUMNS = ('Enzyme', 'Organism', 'Substrate', 'Variant', 'Conditions')  # short labels: long chemical names allowed


def sheet(wb, title, rows):
    ws = wb.create_sheet(title)
    cols = [c for c in rows[0] if not c.startswith('_')]
    ws.append(cols)
    for r in rows:
        ws.append([r[c] if r[c] is not None else None for c in cols])
    for j, c in enumerate(cols, 1):
        ws.cell(1, j).font = Font(bold=True)
        ws.cell(1, j).alignment = Alignment(wrap_text=True, vertical='top')
        ws.column_dimensions[get_column_letter(j)].width = WIDTHS.get(c, 14)
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions
    return cols


def names_to_avoid():
    assert NAMES.exists(), f'{NAMES} is needed to check the workbook for people\'s names'
    out = []
    for line in NAMES.read_text(encoding='utf-8').splitlines():
        if line.strip() and not line.startswith('#'):
            out.append(line.split('\t')[0].strip())
    return [x for x in out if x]


ID_COLUMNS = ('Paper (PMID, or DOI where the paper has none)', 'Value id', 'Record id')
MONTH = (r'January|February|March|April|May|June|July|August|September|October|November|December|'
         r'Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec')
DOI = re.compile(r'\b10\.\d{4,9}/\S+')  # a paper's DOI may hold a year or hex-like digits: set aside before the checks
DATE = re.compile(r'\b(?:19|20)\d\d[-/.](?:0?[1-9]|1[0-2])[-/.](?:0?[1-9]|[12]\d|3[01])\b'  # 2026-10-15
                  rf'|\b(?:{MONTH})\.?\s+(?:[0-3]?\d|(?:19|20)\d\d)\b'  # October 15, Oct 2026
                  rf'|\b[0-3]?\d\s+(?:{MONTH})\b'  # 15 October
                  r'|\b(?:[01]\d|2[0-3]):[0-5]\d\b')  # 11:11, a clock time
MONTH_WORD = re.compile(r'\b(?:January|February|March|April|June|July|August|September|October|November|December)\b')
DAY_WORD = re.compile(r'(?i)\b(?:dates?|dated|days?|today|yesterday|weeks?|weekly)\b')
TIME_HEADER = re.compile(r'(?i)\b(?:dates?|days?|times?|when|hours?)\b')
HEX = re.compile(r'\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b')  # a commit id, or one of CatLog's 16-digit ids
NAMED_ID = re.compile(r'\bvalue id ([0-9a-f]{16})\b')
PATH = re.compile(r'(?:^|[\s("\'])(?:/Users/|/private/|/tmp/|/home/|/work/|/ptmp/|~/)'
                  r'|\b(?:papers|texts|work|sources|human_review|writing|paper|tools|enrich|site_build|cloudflare)/[\w.-]'
                  r'|\b[\w-]+\.(?:py|jsonl?|tsv|csv|md|txt|xml|pdf|js|gz|zip|xlsx|xz|sh)\b', re.I)
MODEL = re.compile(r'(?i)\b(?:claude|opus|sonnet|fable|haiku|gpt|chatgpt|gemini|codex|anthropic|openai|llm)\b')
USAGE = re.compile(r'(?i)\b(?:usage|quota|costs?|billing|accounts?|logins?|log-in|sign-in|tokens?|subscription)\b')
INHOUSE = re.compile(r'(?i)\b(v1|v2|pack|packs|row_id|row id|measurements?|entries|entry|catlog_wide|dbcheck|dbdiff|'
                     r'targeted|sampled|unitfix|cellfix|pipeline|jsonl|log\.tsv|stand-in|old catalog\w*|'
                     r'earlier (catalogue|version)|first pass|freeze|sweeps?|recheck|worklist|reread|holdout)\b')


def check_workbook(path, known_ids):
    """Every cell: no listed name (whole word, case-sensitive), no e-mail address, no calendar date or clock time (a
    DOI set aside) and no cell holding a date, no id but CatLog's value and record ids (a commit id would show here;
    a value id named in a note must be one of the frozen catalogue's, known_ids), no file path or file name, no AI
    model's name, no word about usage, costs or accounts, no long text that could be a quotation outside the label
    columns. The read-me, the headers and the columns the build words itself: no in-house word and no month named;
    the read-me and the headers: no word about a date or day; the headers: none about a time either."""
    names = names_to_avoid()
    name_rx = re.compile(r'(?<![\w])(' + '|'.join(re.escape(x) for x in sorted(names, key=len, reverse=True)) + r')(?![\w])')
    email = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
    wb = openpyxl.load_workbook(path, read_only=True)
    problems = []
    header = {ws.title: next(ws.iter_rows(max_row=1, values_only=True)) for ws in wb.worksheets}
    for ws in wb.worksheets:
        readme = ws.title == 'Read me'
        for i, row in enumerate(ws.iter_rows(values_only=True), 1):
            for j, v in enumerate(row, 1):
                found = []
                col = None if readme else header[ws.title][j - 1]
                if isinstance(v, (datetime, date, time)):
                    found.append('a cell holding a date or time')
                if isinstance(v, str):
                    worded = readme or i == 1 or (col not in LABEL_COLUMNS and col not in ID_COLUMNS)
                    bare = DOI.sub(' ', v)
                    if name_rx.search(v):
                        found.append('a listed name')
                    if email.search(v):
                        found.append('an e-mail address')
                    if DATE.search(bare):
                        found.append(f'a date or clock time: {DATE.search(bare).group(0)}')
                    for m in HEX.finditer(bare):
                        whole_id = col in ('Value id', 'Record id') and i > 1 and v == m.group(0) and len(v) == 16
                        named = any(x.span(1) == m.span() and x.group(1) in known_ids for x in NAMED_ID.finditer(bare))
                        if not (whole_id or named):
                            found.append(f'an id that is not a value or record id (a commit id?): {m.group(0)}')
                    if PATH.search(bare):
                        found.append(f'a file path or file name: {PATH.search(bare).group(0).strip()}')
                    if MODEL.search(v):
                        found.append(f"an AI model's name: {MODEL.search(v).group(0)}")
                    if USAGE.search(v):
                        found.append(f'a word about usage, costs or accounts: {USAGE.search(v).group(0)}')
                    if not readme and len(v) > 120 and col not in LABEL_COLUMNS:
                        found.append(f'long text ({len(v)} characters)')
                    if worded and INHOUSE.search(v):
                        found.append(f'in-house word: {INHOUSE.search(v).group(0)}')
                    if worded and MONTH_WORD.search(v):
                        found.append(f'a month named: {MONTH_WORD.search(v).group(0)}')
                    if (readme or i == 1) and DAY_WORD.search(v):
                        found.append(f'a word about a date or day: {DAY_WORD.search(v).group(0)}')
                    if i == 1 and not readme and TIME_HEADER.search(v):
                        found.append(f'a column about a time: {v}')
                problems += [(ws.title, i, j, what) for what in found]
    wb.close()
    return problems


RUN_STAMP = re.compile(rb'<dcterms:(created|modified)\b[^>]*>[^<]*</dcterms:\1>')
TIME_STAMP = re.compile(rb'(?:19|20)\d\d-\d\d-\d\dT\d\d:\d\d')


def stable(data):
    """The saved workbook with no time of the build in it: openpyxl stamps docProps/core.xml with the times the
    workbook was made and saved, and every zip member with the local time. The stamps are taken out and every member
    gets ZIP_TIME, in its own place and compression, so two builds give the same bytes."""
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as src, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            b = src.read(info.filename)
            if info.filename == 'docProps/core.xml':
                b = RUN_STAMP.sub(b'', b)
            z = zipfile.ZipInfo(info.filename, date_time=ZIP_TIME)
            z.compress_type = zipfile.ZIP_DEFLATED
            z.external_attr = 0o600 << 16
            dst.writestr(z, b)
    return out.getvalue()


def check_package(data):
    """No time of the build in the package: every member at ZIP_TIME and no time stamp in any member."""
    problems = []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        assert z.testzip() is None, 'a damaged member in the workbook'
        for info in z.infolist():
            if info.date_time != ZIP_TIME:
                problems.append(('package', 0, 0, f'{info.filename} carries the time {info.date_time}'))
            if TIME_STAMP.search(z.read(info.filename)):
                problems.append(('package', 0, 0, f'{info.filename} holds a time stamp'))
    return problems


def workbook_bytes(review, audits, readme):
    """The workbook as bytes, with no time of the build in it (stable)."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Read me'
    ws.column_dimensions['A'].width = 120
    for text, kind in readme:
        ws.append([text])
        c = ws.cell(ws.max_row, 1)
        c.alignment = Alignment(wrap_text=True, vertical='top')
        if kind == 'title':
            c.font = Font(bold=True, size=13)
        elif kind == 'section':
            c.font = Font(bold=True, size=12)
        elif kind == 'sub':
            c.font = Font(bold=True)
    sheet(wb, "People's review", review)
    sheet(wb, 'Random audits', audits)
    buf = io.BytesIO()
    wb.save(buf)
    return stable(buf.getvalue())


def main():
    standin_doi = doi_of_standins()
    review, nums = review_rows(standin_doi)
    rt = review_totals(review, nums)
    audits, summary, rounds, present = audit_rows(standin_doi)
    at = audit_totals(audits, summary, rounds)
    readme = read_me(rt, at)

    data = workbook_bytes(review, audits, readme)
    assert workbook_bytes(review, audits, readme) == data, 'two builds of the workbook give different bytes'
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_name(OUT.stem + '.tmp.xlsx')
    tmp.write_bytes(data)
    problems = check_package(data) + check_workbook(tmp, present)
    if problems:
        tmp.unlink()
        sys.exit(f'not written, {len(problems)} problem(s): ' + '; '.join(f'{s} row {i} col {j}: {w}' for s, i, j, w in problems[:20]))
    size = len(data)
    assert size < MAX_BYTES, f'{size} bytes, over 25 MB'
    tmp.replace(OUT)

    print(f'wrote {OUT.relative_to(ROOT)} ({size:,} bytes, sha256 {sha256(data)})')
    print(f"  Read me: {len(readme)} rows")
    print(f"  People's review: {len(review):,} rows; Random audits: {len(audits):,} rows")
    print(f"People's review: {rt['records']:,} records from {rt['papers']:,} papers; approved {rt['approved']:,}, rejected "
          f"{rt['rejected']:,}; value disputed on {rt['disputed']} records in {rt['disputed_papers']} papers "
          f"({dict(rt['disputed_by_kind'])}), all as printed, {rt['figure_pm']} with a ± only a figure prints; value missing "
          f"{rt['missing']}; other {rt['other']} {dict(rt['other_by_kind'])}; review page {rt['review_page']:,} "
          f"{dict(rt['sets'])}; "
          f"records with no constant named {rt['no_constants']}")
    print(f"Random audits: {at['values']:,} values from {at['papers']:,} papers in {at['rounds']} rounds "
          f"(numbered 1 to {at['rounds']} in time order); found wrong {at['wrong']} in {at['papers_wrong']} papers "
          f"(removed {at['removed']}, unit corrected {at['unit_corrected']}; {at['later_found']} found by a later check of "
          f"the whole paper); organism labels corrected {at['labels']}; upheld {at['upheld']:,}; not in the frozen "
          f"catalogue {at['not_in_frozen']} (upheld {at['upheld_not_in_frozen']}); why {dict(at['why'])}; "
          f"notes {dict(at['notes'])}")
    print('checks: names, e-mail addresses, dates and clock times, cells holding dates, date or time columns, ids other '
          "than CatLog's (commit ids), file paths, AI model names, usage and account words, long text, in-house words "
          'and month names: none found')
    print("checks: two builds give the same bytes; no time of the build in the package (every member at the zip "
          "format's earliest time, no time stamp in docProps/core.xml or any other member)")


if __name__ == '__main__':
    main()
