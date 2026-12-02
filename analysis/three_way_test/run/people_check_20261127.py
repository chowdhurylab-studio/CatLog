"""Draw the people's check of the judges' wrong-number calls, as PLAN.md registers it (27 November 2026, "People's
check of the judges' wrong-number calls"). Writes people_check/sample.json (what the reviewers may see: papers and
numbers, no source or verdict), people_check/key_owner_only.json (which source holds each number and its verdict;
never in a package) and one check sheet per person (people_check/check_sheet_<person>.csv).
  python3 -I -B run/people_check_20261127.py <test folder>"""
import csv, importlib.util, json, random, re, subprocess, sys
from pathlib import Path

HERE = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(HERE))
import build_basic as BB  # noqa: E402
T = BB.T
OUT = HERE / 'people_check'
MAIN = Path('<the CatLog folder>')
spec = importlib.util.spec_from_file_location('bp14', MAIN / 'paper/evidence/accuracy_check_20261114/<the hand check folder>/build_package.py')
BP = importlib.util.module_from_spec(spec)
spec.loader.exec_module(BP)
BP.INCOMING, BP.PDF_DIR = OUT / 'incoming', OUT / 'papers'
RIGHT, WRONG = 'measured_here_at_this_scale', set(T.WRONG_NUMBER)
canon = lambda s: re.sub(r'[^a-z0-9]', '', str(s or '').lower())  # noqa: E731
census = BB.census()
allv, papers_tsv = T.values(), {}
with open(MAIN / 'papers.tsv', encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        papers_tsv[r['pmid']] = r
library = {}
with open(MAIN / 'library.tsv', encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        library.setdefault(r['pmid'], []).append(r['path'])


def verdicts_main(p, K):
    """The main test: readings and the judges' verdicts on flagged values, as build.py score reads them."""
    k = K[p]
    R, _ = T.readings(p, allv, HERE / 'run')
    V = T.read_checks(HERE / 'run' / 'judged' / p, k['parts']) if k['parts'] else {}
    J = {s: {} for s in R}
    for i, (s, kk) in k['index'].items():
        if kk in set(k['flags'][s]):
            J[s][kk] = ((V or {}).get(i) or {}).get('verdict', 'cannot_decide')
    return R, J


def verdicts_basic(p, K):
    """The basic arm: the basic reading's values with their decided or Opus verdicts, and how each was decided."""
    k = K[p]
    R = T.readings(p, allv, HERE / 'run_basic')[0]
    V = T.read_checks(HERE / 'run_basic' / 'judged' / p, k['parts']) if k['parts'] else {}
    J, how = {'catlog': {}, 'plain': {}}, {'catlog': {}, 'plain': {}}
    for i, (s, kk) in k['index'].items():
        if kk in set(k['flags'][s]):
            d = k['decided'].get(f'{s}:{kk}')
            J[s][kk], how[s][kk] = (d[0], d[1]) if d else (((V or {}).get(i) or {}).get('verdict', 'cannot_decide'), 'Opus judge')
    return R, J, how


K1 = json.loads((HERE / 'run' / 'key.json').read_text())
KB = json.loads((HERE / 'run_basic' / 'key_basic.json').read_text())
M = {p: verdicts_main(p, K1) for p in census if p in K1}
Bv = {p: verdicts_basic(p, KB) for p in census if p in KB}
SOURCES = [('catlog', 'CatLog'), ('rules', 'Opus 5.5 with CatLog rules'), ('basic', 'Opus 5.5'), ('enzyextract', 'EnzyExtract')]


def wrong_of(source, p):
    """(reading, values, verdicts, index list) of the source's judged wrong numbers in paper p."""
    if source == 'basic':
        if p not in Bv:
            return []
        R, J, how = Bv[p]
        return [('basic', k) for k, v in J['plain'].items() if v in WRONG]
    if p not in M:
        return []
    R, J = M[p]
    s = {'catlog': 'catlog', 'rules': 'plain', 'enzyextract': 'enzyextract'}[source]
    if s == 'enzyextract' and not K1[p]['covered']:
        return []
    return [(source, k) for k, v in J[s].items() if v in WRONG]


def value_of(tag, p):
    src, k = tag
    if src == 'basic':
        return Bv[p][0]['plain'][k]
    return M[p][0][{'catlog': 'catlog', 'rules': 'plain', 'enzyextract': 'enzyextract'}[src]][k]


def verdict_of(tag, p):
    src, k = tag
    if src == 'basic':
        R, J, how = Bv[p]
        return J['plain'].get(k, 'agreed (not judged)'), how['plain'].get(k, 'agreement')
    s = {'catlog': 'catlog', 'rules': 'plain', 'enzyextract': 'enzyextract'}[src]
    return M[p][1][s].get(k, 'agreed (not judged)'), 'judge (main test)' if k in M[p][1][s] else 'agreement'


def has_pdf(p):
    row = papers_tsv.get(p, {'pmid': p, 'text_source': ''})
    how, path = BP.find_pdf({**row, 'pmid': p}, library)
    return path


ctrl = []
drawn, strata = [], {}
for source, _ in SOURCES:
    cands = [p for p in census if wrong_of(source, p) and p not in drawn and (source == 'catlog' or has_pdf(p))]
    if source == 'basic':     # among papers with a wrong number the Opus judges called
        cands = [p for p in cands if any(Bv[p][2]['plain'].get(k) == 'Opus judge' for _, k in wrong_of('basic', p))]
    pick = cands if source == 'catlog' else random.Random(f'people_check:{source}').sample(cands, 6)
    for p in pick:
        drawn.append(p)
        strata[p] = source
    print(source, 'candidates', len(cands), 'drawn', len(pick))
first22 = list(drawn)
for source, _ in SOURCES[1:]:                     # amended the same day: 4 more from each other source
    cands = [p for p in census if wrong_of(source, p) and p not in drawn and has_pdf(p)]
    if source == 'basic':
        cands = [p for p in cands if any(Bv[p][2]['plain'].get(k) == 'Opus judge' for _, k in wrong_of('basic', p))]
    for p in random.Random(f'people_check:{source}:more').sample(cands, 4):
        drawn.append(p)
        strata[p] = source
    print(source, 'more: candidates', len(cands), 'drawn 4')

numbers, key = [], {}


def close(a, b):
    return a['metric'] == b['metric'] and abs(a['value'] - b['value']) <= 0.015 * max(abs(a['value']), abs(b['value']))


for p in drawn:
    source = strata[p]
    wrong = sorted(wrong_of(source, p), key=lambda t: t[1])
    if len(wrong) > 8 and source != 'catlog':      # every one of CatLog's (amended)
        wrong = sorted(random.Random(f'people_check:{p}').sample(wrong, 8), key=lambda t: t[1])
    tags, conf = list(wrong), []
    if source != 'catlog':                       # CatLog's value where it gives another number for the same thing
        cat = M[p][0]['catlog'] if p in M else []
        for t in wrong:
            v = value_of(t, p)
            c = [('catlog', i) for i, x in enumerate(cat) if x['metric'] == v['metric'] and canon(x['substrate']) == canon(v['substrate'])
                 and not close(x, v)]
            if c:
                conf.append(min(c, key=lambda t2: abs(value_of(t2, p)['value'] - v['value'])))
    tags += [t for t in dict.fromkeys(conf) if t not in tags]
    right = [('catlog', k) for k, v in (M[p][1]['catlog'].items() if p in M else []) if v == RIGHT]
    right += [('rules', k) for k, v in (M[p][1]['plain'].items() if p in M else []) if v == RIGHT]
    right += [('enzyextract', k) for k, v in (M[p][1]['enzyextract'].items() if p in M else []) if v == RIGHT]
    right += [('basic', k) for k, v in (Bv[p][1]['plain'].items() if p in Bv else []) if v == RIGHT]
    right = [t for t in sorted(set(right)) if t not in tags]
    ctrl = random.Random(f'people_check:right:{p}').sample(right, min(2, len(right)))
    tags += ctrl
    asked = []                                   # a number held by two sources is asked once
    for t in tags:
        v = value_of(t, p)
        hit = next((a for a in asked if close(a['v'], v)), None)
        if hit:
            hit['holders'].append(t)
        else:
            asked.append({'v': v, 'holders': [t]})
    for a in asked:
        nid = f'N{len(numbers) + 1:03d}'
        v = a['v']
        numbers.append({'id': nid, 'pmid': p, 'metric': v['metric'], 'value': v['value'], 'unit': BB.ASKED[v['metric']],
                        'enzyme': v.get('enzyme', ''), 'organism': v.get('organism', ''), 'variant': v.get('variant', ''),
                        'substrate': v.get('substrate', ''), 'pH': v.get('pH'), 'temperature': v.get('temp'),
                        'location': next((value_of(t, p).get('where') or '' for t in a['holders'] if value_of(t, p).get('where')), '')})
        key[nid] = [{'source': dict(SOURCES)[t[0]], 'index': t[1], 'verdict': verdict_of(t, p)[0], 'decided_by': verdict_of(t, p)[1],
                     'role': 'judged wrong (drawn)' if t in wrong else ('control: judged right' if t in ctrl else 'CatLog value for the same thing')}
                    for t in a['holders']]


def pages(p):
    out = subprocess.run(['pdfinfo', str(has_pdf(p))], capture_output=True, text=True).stdout
    m = re.search(r'^Pages:\s+(\d+)', out, re.M)
    return int(m.group(1)) if m else 0


pg = {p: pages(p) for p in drawn}
shared = sorted(random.Random('people_check:shared').sample(sorted(first22), 2))
shared += random.Random('people_check:shared:more').sample(sorted(p for p in drawn if p not in first22), 1)
per = {p: sum(1 for n in numbers if n['pmid'] == p) for p in drawn}
total, given = len(numbers), sum(per[p] for p in shared)
person = {p: 'both' for p in shared}
for p in sorted((p for p in drawn if p not in shared), key=lambda p: (-pg[p], p)):   # Reviewer C while at or under 40% of all
    if given + per[p] <= 0.4 * total:
        person[p], given = 'Reviewer C', given + per[p]
    else:
        person[p] = 'Reviewer A'
OUT.mkdir(exist_ok=True)
papers_out = [{'pmid': p, 'pages': pg[p], 'person': person[p], 'doi': papers_tsv.get(p, {}).get('doi', ''), 'pdf': str(has_pdf(p))} for p in drawn]
(OUT / 'sample.json').write_text(json.dumps({'registered': 'PLAN.md, 27 November 2026', 'papers': papers_out, 'numbers': numbers}, indent=1, default=str) + '\n')
(OUT / 'key_owner_only.json').write_text(json.dumps({'strata': strata, 'key': key}, indent=1, default=str) + '\n')
for who in ('Reviewer C', 'Reviewer A'):
    rows = [n for n in numbers if person[n['pmid']] in (who, 'both')]
    with open(OUT / f'check_sheet_{who}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['case', 'pmid', 'DOI', 'location', 'metric', 'value', 'unit', 'enzyme', 'organism', 'variant',
                                          'substrate', 'pH', 'temperature'])
        w.writeheader()
        for n in rows:
            w.writerow({'case': n['id'], 'pmid': n['pmid'], 'DOI': papers_tsv.get(n['pmid'], {}).get('doi', ''), 'location': n['location'],
                        'metric': n['metric'], 'value': repr(n['value']), 'unit': n['unit'], 'enzyme': n['enzyme'], 'organism': n['organism'],
                        'variant': n['variant'], 'substrate': n['substrate'], 'pH': '' if n['pH'] is None else n['pH'],
                        'temperature': '' if n['temperature'] is None else n['temperature']})
    print(who, 'papers', sum(1 for p in drawn if person[p] in (who, 'both')), 'numbers', len(rows), 'pages', sum(pg[p] for p in drawn if person[p] in (who, 'both')))
print('papers', len(drawn), 'numbers', len(numbers), 'shared', shared)
