"""Supplementary Tables 1 and 2 of the CatLog paper, as a referee reads them.

Supplementary Table 1, all 87 kinds of error. Its source table comes from CatLog's records, and 29 of its cells gave
counts of CatLog's earlier catalogue or called a part of CatLog old, used words the paper does not use for values and
records, named internal fields, commands, scripts or processes, gave dates, used a word ruled out of the paper's visible
text, or named a test that left the paper. Those cells are replaced by short plain cells (plain_words.tsv), each written
from its original; its `how` says by whom and how it was checked. PR5's and PR6's were reworded at the rebuild around
the test on the papers people reviewed (29 Nov 2026) and checked in a second reading by that rebuild's editor. At the
submission's final word check (1 Dec 2026) PR3's, PR5's and PR9's were reworded again and PR14's and PR16's kinds were
written, and at its final fixes (2 Dec 2026) PR11's kind was reworded; BANNED keeps the words that check rules out of
visible text, and the in-house names those cells had, out of every cell and column meaning of Table 1. The table gets
readable column heads and a second sheet saying what each column means (guides.tsv), a paper without a PMID is named by
its DOI, not by CatLog's stand-in id, and the column of commit ids of the authors' working repository, which is not
public, is left out (LEFT_OUT). Every other cell is copied.
Supplementary Table 2, twelve agent cases, is copied from its Markdown table, source comments dropped, its lead
paragraph on a second sheet.

Until that rebuild these were Supplementary Tables 4 and 5, and this build also wrote Tables 1-3 of the earlier tests,
which left the paper: out/earlier_tests/ keeps them as last built, and the code that built them is in git before the
rebuild. The internal keys S4 and S5 stay, so the item column of plain_words.tsv and guides.tsv is unchanged. Their
S1-S3 lines are the earlier tables' records and are skipped by name (RETIRED), so a plain cell or guide line of any
other item still stops the build.

The sources stay as they are (their full notes are the evidence):
  Supplementary Table 1 (S4)  writing/figures/extended_data/rules_reach/rules_table.tsv (built by that folder's build.py)
  Supplementary Table 2 (S5)  writing/manuscript/supp_table_agent_cases.md (built by
                              paper/evidence/agent_highlights_20261028/case_data/build.py; its number from
                              writing/manuscript/supp_numbers.json)
Each plain cell records the sha256 (first 12 characters) of the original it was written from; the build stops if a
source cell changed since, or if a plain cell is extra, over its length cap, or carries anything internal or banned.

Writes out/Supplementary_Table_1_kinds_of_error and out/Supplementary_Table_2_agent_cases, each as .tsv and .xlsx.
Usage: python3 -I -B writing/supplementary/build_supplementary.py
"""
import csv
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / 'out'
csv.field_size_limit(10 ** 9)

SOURCES = {   # internal key (the table's number until 29 Nov 2026): (source, written as, rows)
    'S4': (ROOT / 'writing/figures/extended_data/rules_reach/rules_table.tsv', 'Supplementary_Table_1_kinds_of_error', 87),
}
AGENT_CASES = (ROOT / 'writing/manuscript/supp_table_agent_cases.md', 'Supplementary_Table_2_agent_cases', 12)   # S5
RETIRED = {'S1', 'S2', 'S3'}   # the earlier tests' tables, which left the paper: their plain cells and guide lines stay
                               # in plain_words.tsv and guides.tsv as records and are skipped here by name
REWRITTEN = {'S4': {'kind of error': 12, "example (from CatLog's records)": 30}}   # word caps; only the listed rows
KEY = {'S4': 'id'}
INTERNAL = re.compile(r'\.jsonl?\b|\.tsv\b|\.md\b|log\.tsv|rejected\.jsonl|work/|paper/evidence|/Users/|\bXML\b|\bp\d{4}\b|'
                      r'\bce:|\bi=\d+|\b[0-9a-f]{16}\b|\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}:\d{2}\b|\bdbdiff\b|catlog-[a-z]+|'
                      r'\bverify\.md\b|\bread\.md\b|error_ledger|human[- ]review pack|\brow_id\b|\braw_unit\b|build\.py|'
                      r'\bgrep\b|\bregex\b|\btranscript\b')
NAMED = re.compile(r'\breviewer [A-Z][A-Za-z]')
WORDS = re.compile(r'\bmeasurements?\b|(?<!protein )(?<!UniProt )(?<!database )(?<!PDB )\bentr(?:y|ies)\b|'
                   r'\bdata points?\b|\bpipeline\b', re.I)   # a protein's or database's entry is its own word
EARLIER_TESTS = re.compile(r'\b(?:unread|random) papers\b|\bheld[- ]out\b|\blocked test\b|\bfrozen run\b|\btest[- ]set\b|'
                           r'\bplain reading\b|\bknown traps?\b|\bthe test on\b', re.I)   # the earlier tests' names
# Words the submission's final word check (1 Dec 2026) rules out of visible text (F1, set aside, credited, the judging
# model's name), then the in-house names the plain cells of PR3, PR9, PR14, PR16 and PR11 replaced (the recover command,
# the censored-value scan, stamps and the code-commit stamp, the blindness check and its 'exposed', and 'the loop',
# CatLog's name for its reading cycle, which PR11's plain cell kept until the final fixes of 2 Dec 2026)
BANNED = re.compile(r'\bF1\b|(?i:\bset[- ]aside\b|\bcredited\b|\bFable\b|'
                    r'\brecover\b|\bcensored\b|\bstamp(?:s|ed|ing)?\b|\bcode-commit\b|\bblindness\b|'
                    r'\bexpos(?:ed|ure)\b|\bthe\s+loop\b)')
LEFT_OUT = {'S4': ('rule commit',)}   # commit ids of a repository that is not public: kept in the source, not shown
STANDIN = re.compile(r'\bNP[0-9A-F]{8}\b')
MONTH = (r'(?:January|February|March|April|May|June|July|August|September|October|November|December|'
         r'Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)')
DATED = re.compile(r'\b\d{1,2} ' + MONTH + r'\b|\b' + MONTH + r' \d{1,2}\b|\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}:\d{2}\b|'
                   r'\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*[0-9])[0-9a-f]{7,40}\b|\b[\w-]+\.(?:txt|py|tsv|jsonl?|md|csv|'
                   r'xlsx|pdf|png|sh|js)\b')   # a calendar date, a clock time, a commit id or a file name


def same(what, got, want):
    if got != want:
        sys.exit(f'STOP {what}: got {got!r}, expected {want!r}')


def sha12(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:12]


def title(name):   # 'Supplementary_Table_1_kinds_of_error' -> 'Supplementary Table 1'
    return ' '.join(name.split('_')[:3])


def read_tsv(path):
    with open(path, encoding='utf-8', newline='') as f:
        r = csv.DictReader(f, delimiter='\t')
        return r.fieldnames, list(r)


plain, retired = {}, 0
_, prow = read_tsv(HERE / 'plain_words.tsv')
for r in prow:
    if r['item'] in RETIRED:
        retired += 1
        continue
    k = (r['item'], r['key'], r['column'])
    same(f'one plain cell per {k}', k in plain, False)
    plain[k] = r

tables, used = {}, set()
for item, (path, name, n) in SOURCES.items():
    cols, rows = read_tsv(path)
    same(f'{title(name)} ({item}): rows in {path.name}', len(rows), n)
    same(f'{title(name)} ({item}): keys unique', len({r[KEY[item]] for r in rows}), n)
    for r in rows:
        for col, cap in REWRITTEN[item].items():
            orig = r[col]
            k = (item, r[KEY[item]], col)
            p = plain.get(k)
            if p is None:
                continue                        # only the listed cells are rewritten; the others are copied
            same(f'{k}: written from this original', p['original_sha12'], sha12(orig))
            words = len(p['plain'].split())
            if words > cap:
                sys.exit(f'STOP {k}: {words} words, cap {cap}')
            if INTERNAL.search(p['plain']) or NAMED.search(p['plain']) or WORDS.search(p['plain']) or \
                    BANNED.search(p['plain']):
                sys.exit(f'STOP {k}: carries something internal, a name or a banned word: {p["plain"]!r}')
            r[col] = p['plain']
            used.add(k)
    tables[item] = (cols, rows, name)
same('every plain cell used (a line of an item neither built nor retired is extra too)', sorted(set(plain) - used), [])
for item, gone in LEFT_OUT.items():
    cols, rows, name = tables[item]
    same(f'{title(name)} ({item}): the columns left out are in the source', [c for c in gone if c in cols], list(gone))
    tables[item] = ([c for c in cols if c not in gone], rows, name)

# A paper without a PMID is named by its DOI (papers.tsv), never by CatLog's stand-in id
_, papers = read_tsv(ROOT / 'papers.tsv')
DOI = {p['pmid']: p['doi'] for p in papers if STANDIN.fullmatch(p['pmid'] or '')}


def doi_of(m):
    d = DOI.get(m.group(0), '')
    if not d:
        sys.exit(f'STOP no DOI on file for {m.group(0)}')
    return f'doi:{d}'


for item, (cols, rows, _) in tables.items():
    for r in rows:
        for c in cols:
            r[c] = STANDIN.sub(doi_of, r[c])

# Readable heads and what each column means; the earlier tests' guide lines are records, skipped by name
_, guides = read_tsv(HERE / 'guides.tsv')
same('every guide line belongs to a table built here or to a retired one',
     sorted({g['item'] for g in guides} - set(SOURCES) - RETIRED), [])
retired_guides = sum(g['item'] in RETIRED for g in guides)
GUIDE = {item: [(g['column'], g['header'], g['meaning']) for g in guides if g['item'] == item] for item in SOURCES}
for item, (cols, _, name) in tables.items():
    same(f'{title(name)} ({item}): a head and meaning for every column, in order', [g[0] for g in GUIDE[item]], cols)

# Every cell, rewritten or copied: nothing internal, no reviewer named, one CatLog (the paper never speaks of an earlier
# and a newer CatLog, BRIEF.md) and none of the earlier tests, which left the paper
WHOLE = re.compile(r'\.jsonl?\b|\.tsv\b|log\.tsv|rejected\.jsonl|work/|paper/evidence|/Users/|\bi=\d+|\b[0-9a-f]{16}\b|'
                   r'\bdbdiff\b|catlog-[a-z]+|error_ledger|human[- ]review pack')
ONE_CATLOG = re.compile(r"earlier version|old(?:er)? (?:system|catalogue|catalog|version|converter)|"
                        r"earlier (?:system|catalogue|catalog)|previous version|first pass|realkcat|CatLog's earlier|"
                        r"old certified", re.I)
bad = [(item, c, r[c][:80]) for item, (cols, rows, _) in tables.items() for r in rows for c in cols
       if WHOLE.search(r[c]) or NAMED.search(r[c]) or ONE_CATLOG.search(r[c]) or STANDIN.search(r[c]) or
       EARLIER_TESTS.search(r[c])]
same('cells with something internal, a name, a stand-in id, an earlier CatLog or an earlier test', bad, [])
bad = [(item, c, r[c][:80]) for item, (cols, rows, _) in tables.items() for r in rows for c in cols if WORDS.search(r[c])]
same('cells with measurement(s), entries, data points or pipeline', bad, [])
bad = [(item, c, r[c][:80]) for item, (cols, rows, _) in tables.items() for r in rows for c in cols if DATED.search(r[c])]
same('cells with a calendar date, a clock time, a commit id or a file name', bad, [])
bad = [(item, c, r[c][:80]) for item, (cols, rows, _) in tables.items() for r in rows for c in cols if BANNED.search(r[c])]
same("cells with a word the submission's final word check rules out, or an in-house name it replaced", bad, [])
for item, gl in GUIDE.items():   # the cut is given as papers read, so no date or clock time either
    for col, head, meaning in gl:
        if len(head.split()) > 7 or len(meaning.split()) > 45 or WHOLE.search(meaning) or WORDS.search(meaning) or \
                EARLIER_TESTS.search(head) or EARLIER_TESTS.search(meaning) or DATED.search(head) or DATED.search(meaning) \
                or BANNED.search(head) or BANNED.search(meaning):
            sys.exit(f'STOP {item} head {col}: {head!r} / {meaning!r}')


def write(name, head, rows, guide=None, note=None):
    with open(OUT / f'{name}.tsv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(head)
        w.writerows(rows)
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    wb = Workbook()
    ws = wb.active
    ws.title = 'table'
    ws.append(head)
    for r in rows:
        ws.append(r)
    for c in ws[1]:
        c.font = Font(bold=True)
    for col in ws.columns:
        longest = max(len(str(c.value or '')) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(60, max(10, longest * 0.9 if longest < 30 else 60))
        for c in col[1:]:
            c.alignment = Alignment(wrap_text=True, vertical='top')
    ws.freeze_panes = 'A2'
    if guide:
        m = wb.create_sheet('columns')
        m.append(['column', 'meaning'])
        for head_, meaning in guide:
            m.append([head_, meaning])
        for c in m[1]:
            c.font = Font(bold=True)
        m.column_dimensions['A'].width, m.column_dimensions['B'].width = 34, 100
        for row in m.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical='top')
    if note:
        m = wb.create_sheet('note')
        m.append([note])
        m.column_dimensions['A'].width = 120
        m['A1'].alignment = Alignment(wrap_text=True, vertical='top')
    wb.save(OUT / f'{name}.xlsx')
    print(f'wrote {OUT / name}.tsv and .xlsx ({len(rows)} rows)')


OUT.mkdir(exist_ok=True)
for item, (cols, rows, name) in tables.items():
    gl = GUIDE[item]
    write(name, [g[1] for g in gl], [[r[c] for c in cols] for r in rows], guide=[(g[1], g[2]) for g in gl])

# Supplementary Table 2, copied (kept as Markdown by the agent-case build, headed with the number supp_numbers.json
# gives; its source comments are dropped, its lead paragraph goes to a second sheet)
path, name, n = AGENT_CASES
md = re.sub(r'<!--.*?-->', '', path.read_text(encoding='utf-8'), flags=re.S)
lines = [ln.strip() for ln in md.splitlines()]
heading = [ln for ln in lines if ln.startswith('#')]
same(f'{title(name)} (S5): its source is headed with this number', bool(heading) and heading[0].startswith(
    f'# {title(name)}. '), True)
table = [ln for ln in lines if ln.startswith('|')]
lead = ' '.join(ln for ln in lines if ln and not ln.startswith('|') and not ln.startswith('#')).strip()
cells = [[c.strip() for c in ln.strip('|').split('|')] for ln in table]
head, rows = cells[0], cells[2:]
same(f'{title(name)} (S5): separator row under the head', set(''.join(cells[1])) <= set('-: '), True)
same(f'{title(name)} (S5): twelve cases, each as wide as the head', (len(rows), {len(r) for r in rows}), (n, {len(head)}))
bad = [v[:80] for r in [head, [lead]] + rows for v in r if WHOLE.search(v) or NAMED.search(v) or ONE_CATLOG.search(v)
       or EARLIER_TESTS.search(v) or DATED.search(v)]
same(f'{title(name)} (S5): cells with something internal, a name, an earlier CatLog or test, a date, a commit id or a '
     f'file name', bad, [])
write(name, head, rows, note=lead)

how = {}
for k in sorted(used):
    how[plain[k]['how']] = how.get(plain[k]['how'], 0) + 1
print('plain cells by path:', how)
print(f'skipped as records of the earlier tests: {retired} plain cells and {retired_guides} guide lines '
      f'({", ".join(sorted(RETIRED))})')
