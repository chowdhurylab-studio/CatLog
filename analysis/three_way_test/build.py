#!/usr/bin/env python3
"""Three-way test (PLAN.md as amended at d1f2ac92): the values, the plain sessions' folders and jobs, the judges' tasks
and jobs, people's verdicts and the score. Written after the registration, to it.

  python3 -I -B build.py values                       CatLog's and EnzyExtract's values of every paper of the set and
                                                      the pilot -> work/three_way_test_20261118/values.json.gz (not in git)
  python3 -I -B build.py plain ROOT KEYDIR P...        plain folders ROOT/papers/<P>/ and ROOT/out/<code>/; the jobs in
                                                      KEYDIR/plain_jobs.json (never under ROOT)
  python3 -I -B build.py tasks OUTDIR KEYDIR P...      the judges' folders OUTDIR/<P>/ (paper, task files); the key and
                                                      the jobs in KEYDIR; plain readings from KEYDIR/plain/<P>.json
  python3 -I -B build.py score OUTDIR KEYDIR NAME P... verdicts of OUTDIR/<P>/ -> KEYDIR/results_<NAME>.json, .md

Reused unchanged: the broad test's conversion of EnzyExtract's cells, its matcher (the head-to-head's), its exact-repeat
rule, its lay-down of a paper's files and its F2 scope (with the corrected broad scorer's pool); the corrected broad
scorer's F5 re-reading; the person-anchored comparison's reference rule, label-free holding and bootstrap."""
import csv, gzip, hashlib, importlib.util, json, math, random, re, shutil, subprocess, sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
MAIN = Path('<the CatLog folder>')
WORK = MAIN / 'work' / 'three_way_test_20261118'
KIT = Path.home() / 'Documents' / 'kinetics-reading'
VALIDATOR = KIT / 'papers' / 'check_rows.py'
VALIDATOR_SHA = '6f12b589aa8c90cb076f5a11eb2560ce2d531ee8ae7abfa530acdcde068bff31'
PROMPT_SHA = {'plain_prompt.txt': '21d9f2741e9151b79e3c76c2829495f462e95922ab1a1d9660ce047832c0d0e7',
              'judge_prompt.md': 'e3e88bb82e4892badc8196967f13c36a9fe1b2ca2e8630c49a206b3c90e9c1f6',
              'judge_prompt_two.md': 'c6247c778a30f45204780d6cc0eb05040492c85adc901f6bdabae2215bdb1048'}
CHUNK, SECOND_SHARE = 150, 0.10
RUN = hashlib.sha256(b'three_way_test_20261118:plain').hexdigest()[:6]   # the prompt's {RUN}: opaque, as the kit's codes
METRICS = ('kcat', 'Km', 'kcat/Km')


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


BR = REPO / 'writing/research/enzyextract_broad_20261118'
B = load('tw_broad_build', BR / 'build.py')
SC = load('tw_broad_corrected', BR / 'score_corrected.py')
C = SC.C
PA = load('tw_people_v2', REPO / 'writing/research/people_anchored_20261118/build_v2.py')
RIGHT, WRONG_NUMBER, VERDICTS = B.RIGHT, B.WRONG_NUMBER, B.VERDICTS
RULES = B.RULES
PRIMARY = 'printed_here (primary)'
ARMS = json.loads((HERE / 'arms.json').read_text())
SET = ARMS['people_reviewed']
LOCKED = set((MAIN / 'sources' / 'holdout_locked.txt').read_text().split())
DECISIONS = Path(SET['decisions'])


def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()


def no_locked(pmids):
    bad = sorted(set(pmids) & LOCKED)
    if bad:
        sys.exit(f'held-out locked papers listed: {bad}')


def candidates():
    ps = SET['papers'] + ARMS['pilot']['papers']
    no_locked(ps)
    return list(dict.fromkeys(ps))


def strip_glyph(text):
    """The kit's common_w1.strip_glyph: the production text without its leading GLYPH WARNING paragraph."""
    if not re.match(r'^GLYPH WARNING', text):
        return text
    return re.sub(r'^GLYPH WARNING[^\n]*\n+', '', text, count=1)


# ----------------------------------------------------------------------------------------------------------- values
def cmd_values():
    ps = candidates()
    want = set(ps)
    papers = list(csv.DictReader(B.git_show('papers.tsv').splitlines(), delimiter='\t'))
    st = {r['pmid']: r for r in papers}
    doi = {}
    for r in papers:
        d = (r.get('doi') or '').strip().lower()
        if d:
            doi[d] = r['pmid']
            doi[d.replace('/', '_')] = r['pmid']
    ee = defaultdict(list)
    with open(B.WORK / 'thedata.tsv') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            k = r['pmid'].strip()
            p = k if k in st else doi.get(k.lower())
            if p in want:
                ee[p].append(r)
    rec, h = {}, hashlib.sha256()                   # CatLog row -> (record, does the record hold a kcat)
    with gzip.open(B.EXPORT, 'rb') as f:
        for line in f:
            h.update(line)
            m = re.search(rb'"pubmed_id": "([^"]+)"', line[:400])
            if m and m.group(1).decode() in want:
                r = json.loads(line)
                for rid in r.get('row_ids') or []:
                    rec[rid] = (r['measurement_id'], C.num(r.get('kcat')) is not None)
    if h.hexdigest() != B.EXPORT_SHA:
        sys.exit(f'{B.EXPORT}: not the export of the freeze')
    cat = defaultdict(list)
    proc = subprocess.Popen(['git', '-C', str(MAIN), 'show', f'{B.TAG}:catalog.jsonl'], stdout=subprocess.PIPE, text=True)
    for line in proc.stdout:
        m = re.match(r'\{"pmid": "([^"]+)"', line)
        if m and m.group(1) not in want:
            continue
        r = json.loads(line)
        if r['pmid'] in want:
            cat[r['pmid']].append(r)
    proc.wait()
    pools = SC.out_of_scope_values(ps)              # F2's pool, exactly the corrected broad scorer's (from the export)
    out, f5 = {}, Counter()
    for p in ps:
        allrows = C.catalog_values(cat.get(p, []))  # every stored value, before repeats are dropped (people's rows)
        cv = B.no_repeats([dict(v) for v in allrows])
        for v in cv:
            v['record'], v['kcat_record'] = rec.get(v['id'], (None, False))
        covered = bool(ee.get(p))
        ev, unread = B.ee_values(C, ee.get(p, []), p) if covered else ([], Counter())
        ev = B.no_repeats(ev)
        for v in ev:                                 # F5, as the corrected broad scorer re-reads (score_corrected.prepare)
            m = SC.PM_EXP.match(v['raw']) if v['how'] == 'catlog_units' else None
            if m:
                x = C.parse_value_unit(v['metric'], f'{m.group(1)} {m.group(2)}')
                if x is not None and abs(x - v['value']) > 0.015 * max(x, v['value']):
                    v['value'], v['f5'] = float(f'{x:.6g}'), True
                    f5[p] += 1
        out[p] = {'covered': covered, 'catlog': cv, 'enzyextract': ev, 'f2_pool': pools[p] if covered else [],
                  'catlog_rows': {v['id']: [v['metric'], v['value']] for v in allrows},
                  'ee_unread': dict(unread), 'ee_rows': len(ee.get(p, []))}
    WORK.mkdir(parents=True, exist_ok=True)
    meta = {'papers': len(ps), 'covered_by_enzyextract': sum(1 for p in ps if out[p]['covered']), 'export_sha256': h.hexdigest(),
            'thedata_tsv_sha256': sha(B.WORK / 'thedata.tsv'), 'f5_values_read_again': sum(f5.values())}
    assert sorted(p for p in SET['papers'] if out[p]['covered']) == sorted(SET['three_way']), 'the three-way papers moved'
    with gzip.open(WORK / 'values.json.gz', 'wt') as f:
        json.dump({'meta': meta, 'papers': out}, f)
    print(json.dumps(meta, indent=1))


def values():
    with gzip.open(WORK / 'values.json.gz', 'rt') as f:
        return json.load(f)['papers']


def plain_values(f, p):
    """The plain reading's rows as values; a row printed over a mass concentration is left out, as on CatLog's side."""
    sys.path.insert(0, str(REPO / 'tools'))
    import units
    d = json.loads(Path(f).read_text())
    out, left = [], Counter()
    for k, r in enumerate(d.get('rows') or []):
        m, v = r.get('metric'), r.get('value')
        if m not in METRICS or isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            left['no usable value'] += 1
            continue
        try:
            _, u, _ = units.normalize(m, str(r.get('raw_value') or ''), str(r.get('raw_unit') or ''))
        except Exception:  # noqa: BLE001  (an unreadable printed unit leaves the row as the reading converted it)
            u = None
        if u in units.MASS_UNIT.values():
            left['printed over a mass concentration'] += 1
            continue
        out.append({'src': 'plain', 'pmid': p, 'metric': m, 'value': float(v), 'raw': str(r.get('raw_value') or ''),
                    'raw_unit': str(r.get('raw_unit') or ''), 'id': f'p{k}', 'enzyme': str(r.get('enzyme') or ''),
                    'organism': str(r.get('organism') or ''), 'substrate': str(r.get('substrate') or ''),
                    'variant': str(r.get('variant') or ''), 'temp': '' if r.get('temperature_C') is None else str(r.get('temperature_C')),
                    'pH': '' if r.get('pH') is None else str(r.get('pH')), 'cosub': str(r.get('cosubstrate') or ''),
                    'where': str(r.get('location') or ''), 'quote': '', 'conditions': str(r.get('conditions') or '')})
    return B.no_repeats(out), dict(left)


def original(p, lib):
    """The broad test's original() (a PDF if there is one, else the publisher XML in papers/), and else the publisher XML
    that library.tsv names (93 papers of the set: Elsevier XML in the realkcat library, which the broad test's lookup
    did not take; found at the first launch, before any session ran)."""
    pdf, xml = B.original(p, lib)
    if not pdf and not xml and p in lib and lib[p].endswith('.xml') and Path(lib[p]).exists():
        xml = Path(lib[p])
    return pdf, xml


def lay_down(d, p, lib, plain):
    d.mkdir(parents=True, exist_ok=True)
    text = (MAIN / 'texts' / f'{p}.txt').read_text(encoding='utf-8', errors='surrogateescape')
    (d / 'paper.txt').write_text(strip_glyph(text) if plain else text, encoding='utf-8', errors='surrogateescape')
    if (MAIN / 'texts' / f'{p}.supp.txt').exists():
        shutil.copyfile(MAIN / 'texts' / f'{p}.supp.txt', d / 'paper.supp.txt')
    pdf, xml = original(p, lib)
    if pdf:
        shutil.copyfile(pdf, d / 'source.pdf')
    if xml:
        shutil.copyfile(xml, d / 'source.xml')
    if not pdf and not xml:
        sys.exit(f'{p}: no original file on disk')


def library():
    with open(MAIN / 'library.tsv') as f:
        return {r['pmid']: r['path'] for r in csv.DictReader(f, delimiter='\t')}


def check_prompts():
    for f, h in PROMPT_SHA.items():
        assert sha(HERE / f) == h, f'{f}: not the registered prompt'
    assert sha(VALIDATOR) == VALIDATOR_SHA, 'the validator changed'


# ------------------------------------------------------------------------------------------------------ plain folders
def cmd_plain(root, keydir, pmids):
    no_locked(pmids)
    check_prompts()
    root, keydir = Path(root), Path(keydir)
    if keydir.resolve().is_relative_to(root.resolve()):
        sys.exit('the jobs must not sit under the sessions\' folder')
    (root / 'papers').mkdir(parents=True, exist_ok=True)
    out = root / 'out' / RUN
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(VALIDATOR, root / 'papers' / 'check_rows.py')
    lib, prompt = library(), (HERE / 'plain_prompt.txt').read_text()
    jf = keydir / 'plain_jobs.json'
    jobs = json.loads(jf.read_text())['jobs'] if jf.exists() else []
    have = {j['pmid'] for j in jobs}
    for p in pmids:
        d = root / 'papers' / p
        lay_down(d, p, lib, plain=True)
        if p in have:
            continue
        o = out / f'{p}.json'
        fill = {'{PMID}': p, '{DIR}': str(d), '{RUN}': RUN, '{OUT}': str(o), '{VALIDATE}': str(root / 'papers' / 'check_rows.py')}
        text = prompt
        for k, v in fill.items():
            text = text.replace(k, v)
        assert not any(k in text for k in fill), 'a placeholder left unfilled'
        jobs.append({'pmid': p, 'label': f'plain:{p}', 'cwd': str(d), 'out': str(o), 'run': RUN, 'prompt': text})
    keydir.mkdir(parents=True, exist_ok=True)
    jf.write_text(json.dumps({'root': str(root), 'run': RUN, 'jobs': jobs}, indent=1, ensure_ascii=False))
    print(len(jobs), 'plain jobs in', jf)


# ---------------------------------------------------------------------------------------------------- what is judged
def compare(cv, pv, ev, pool, covered):
    """Pairs, the scope fix and the values to judge (PLAN.md "Matching and scopes", "Values to judge"). `pool`: CatLog's
    values on records without a kcat, as the corrected broad scorer takes them (score_corrected.out_of_scope_values)."""
    pairs_cp = [(a, b) for a, b, _ in C.match(cv, pv)[0]]
    pairs_ce, out_e = [], set()
    if covered:
        ck = [i for i, v in enumerate(cv) if v['kcat_record']]
        m, _, eu = C.match([cv[i] for i in ck], ev)
        pairs_ce = [(ck[a], b) for a, b, _ in m]
        if eu and pool:                              # F2: on both sides, as the corrected broad test
            mm, _, _ = C.match(pool, [ev[k] for k in eu])
            out_e = {eu[j] for _, j, _ in mm}
    cp, pc = dict(pairs_cp), {b: a for a, b in pairs_cp}
    ce, ec = dict(pairs_ce), {b: a for a, b in pairs_ce}
    fc, fp, fe = set(), set(), set()
    for i, v in enumerate(cv):
        if i in cp and (not (covered and v['kcat_record']) or i in ce):
            continue
        fc.add(i)
        if i in cp:
            fp.add(cp[i])
        if i in ce:
            fe.add(ce[i])
    fp |= {j for j in range(len(pv)) if j not in pc}
    fe |= {k for k in range(len(ev)) if k not in ec and k not in out_e}
    return {'covered': covered, 'pairs_cp': pairs_cp, 'pairs_ce': pairs_ce, 'out_e': sorted(out_e),
            'flags': {'catlog': sorted(fc), 'plain': sorted(fp), 'enzyextract': sorted(fe)}}


def shown(v, src):
    cell = f"{v.get('raw')} {v.get('raw_unit') or ''}".strip() if src in ('catlog', 'plain') else v.get('raw')
    return {'metric': v['metric'], 'value_in_catalog_units': v['value'], 'cell_as_this_reading_wrote_it': cell,
            'enzyme': str(v.get('enzyme') or '').strip()[:120], 'substrate': str(v.get('substrate') or '').strip()[:120],
            'variant': str(v.get('variant') or '').strip()[:80]}


def readings(p, allv, keydir):
    d = allv[p]
    pv, left = plain_values(Path(keydir) / 'plain' / f'{p}.json', p)
    return {'catlog': d['catlog'], 'plain': pv, 'enzyextract': d['enzyextract']}, left


def cmd_tasks(outdir, keydir, pmids, jobs_name='jobs.json', second=True):
    no_locked(pmids)
    check_prompts()
    allv, lib = values(), library()
    outdir, keydir = Path(outdir), Path(keydir)
    keyf = keydir / 'key.json'
    key = json.loads(keyf.read_text()) if keyf.exists() else {}
    prompts = {3: (HERE / 'judge_prompt.md').read_text(), 2: (HERE / 'judge_prompt_two.md').read_text()}
    jobs = []
    for p in pmids:
        R, left = readings(p, allv, keydir)
        covered = allv[p]['covered']
        x = compare(R['catlog'], R['plain'], R['enzyextract'], allv[p]['f2_pool'], covered)
        flags = {s: set(x['flags'][s]) for s in R}
        srcs = ['catlog', 'plain', 'enzyextract'] if covered else ['catlog', 'plain']
        random.Random(f'three_way:{p}').shuffle(srcs)
        letters = 'ABC'[:len(srcs)]
        lists, index = {}, {}
        for letter, s in zip(letters, srcs):
            lists[letter] = [{'id': f'{letter}{k}', 'judge': k in flags[s], **shown(v, s)} for k, v in enumerate(R[s])]
            index.update({f'{letter}{k}': [s, k] for k in range(len(R[s]))})
        to_judge = [y['id'] for L in letters for y in lists[L] if y['judge']]
        parts = [to_judge[i:i + CHUNK] for i in range(0, len(to_judge), CHUNK)]
        names = [('task.json', 'check1.json')] if len(parts) <= 1 else [(f'task_{k}.json', f'check1_{k}.json') for k in range(1, len(parts) + 1)]
        key[p] = {'order': dict(zip(letters, srcs)), 'index': index, **x, 'plain_left_out': left,
                  'to_judge': {s: len(flags[s]) for s in srcs}, 'parts': [list(n) for n in names] if to_judge else []}
        dd = outdir / p
        lay_down(dd, p, lib, plain=False)
        prompt = prompts[len(srcs)]
        for (tname, cname), part in zip(names, parts or [[]]):
            want = set(part)
            task = {'pmid': p, 'units': 'kcat s^-1, Km mM, kcat/Km mM^-1 s^-1',
                    **{f'reading_{L}': [{**y, 'judge': y['id'] in want} for y in lists[L]] for L in letters}}
            (dd / tname).write_text(json.dumps(task, indent=1, ensure_ascii=False))
            if part:
                jobs.append({'pmid': p, 'label': f'check:{p}' + (f'#{tname[5:-5]}' if tname != 'task.json' else ''), 'check': cname,
                             'prompt': prompt.replace('{D}', str(outdir)).replace('{P}', p).replace('task.json', tname).replace('check1.json', cname)})
        print(p, 'readings', len(srcs), 'to judge', key[p]['to_judge'], 'parts', len(parts))
    judged = sorted({j['pmid'] for j in jobs}, key=B.pkey)
    sec = sorted(random.Random('three_way:second').sample(judged, max(1, round(SECOND_SHARE * len(judged)))) if (judged and second) else [], key=B.pkey)
    for j in list(jobs):
        if j['pmid'] in sec:
            c2 = j['check'].replace('check1', 'check2')
            jobs.append({**j, 'label': j['label'].replace('check:', 'second:'), 'check': c2, 'prompt': j['prompt'].replace(j['check'], c2)})
    keydir.mkdir(parents=True, exist_ok=True)
    keyf.write_text(json.dumps(key, indent=1))
    (keydir / jobs_name).write_text(json.dumps({'outdir': str(outdir), 'second_agent': sec, 'jobs': jobs}, indent=1, ensure_ascii=False))
    print(len(jobs), 'agents;', len(judged), 'papers to judge; second agent on', len(sec))


# -------------------------------------------------------------------------------------------------- people's verdicts
def people(pmids, allv):
    """PLAN.md "People's verdicts": per paper, the values a person decided, as (metric, value, verdict, page, key)."""
    assert sha(DECISIONS) == SET['decisions_sha256'], 'decisions.jsonl changed'
    want, out = set(pmids), defaultdict(list)
    has_kcat, rows_of = {}, defaultdict(set)
    for ln in open(DECISIONS):
        if not ln.strip():
            continue
        d = json.loads(ln)
        p = str(d.get('pmid') or '')
        if p not in want:
            continue
        if d['status'] == 'approved' and not d.get('disagree'):
            verdict = 'confirmed'
        elif d['status'] == 'rejected' and d.get('category') in ('no_literature', 'value') and p not in PA.HR.CLEARED:
            verdict = 'not found or wrong'
        else:
            continue
        if d.get('v2_pack'):
            ids = d['row_ids'] if isinstance(d['row_ids'], list) else json.loads(str(d['row_ids']).replace("'", '"'))
            rows = allv[p]['catlog_rows']
            for rid in ids:
                if rid in rows:                       # a row no longer stored at the tag decides nothing there
                    out[p].append((rows[rid][0], float(rows[rid][1]), verdict, 'present', rid))
                    rows_of[p].add(rid)
        else:
            for m in METRICS:
                v = d.get(m)
                if PA.pos(v) and not (m == 'kcat/Km' and d.get('kcat/Km_derived')):
                    out[p].append((m, float(v), verdict, 'older', d['key']))
            has_kcat[d['key']] = PA.pos(d.get('kcat'))
    return out, has_kcat


def held_pairs(ref, src):
    """PA.held, returning the pairs (reference index, source index): closest first, one to one, per metric."""
    out = []
    for m in METRICS:
        Rr = [(i, r[1]) for i, r in enumerate(ref) if r[0] == m]
        S = [(j, s[1]) for j, s in enumerate(src) if s[0] == m]
        cand = sorted((abs(s - rv) / rv, i, j) for i, rv in Rr for j, s in S if abs(s - rv) <= PA.TOL * rv)
        ur, us = set(), set()
        for _, i, j in cand:
            if i not in ur and j not in us:
                ur.add(i)
                us.add(j)
                out.append((i, j))
    return out


def person_of(p, R, decided):
    """{(source, index): (verdict, page)}: CatLog's present-page rows by row id, everything else label-free."""
    pv = {}
    dec = decided.get(p, [])
    srcs = [s for s in ('catlog', 'plain', 'enzyextract') if R.get(s) is not None]
    for s in srcs:
        free = list(range(len(dec)))
        if s == 'catlog':
            ids = {v['id']: k for k, v in enumerate(R['catlog'])}
            for i, x in enumerate(dec):
                if x[3] == 'present' and x[4] in ids:
                    pv[(s, ids[x[4]])] = (x[2], x[3])
            free = [i for i, x in enumerate(dec) if not (x[3] == 'present' and x[4] in ids)]
        taken = {k for (s2, k) in pv if s2 == s}
        rest = [(k, (v['metric'], v['value'])) for k, v in enumerate(R[s]) if k not in taken]
        for i, j in held_pairs([dec[i] for i in free], [x for _, x in rest]):
            pv[(s, rest[j][0])] = (dec[free[i]][2], dec[free[i]][3])
    return pv


# ------------------------------------------------------------------------------------------------------------- score
def read_checks(dd, parts, n=1):
    v = {}
    for _, cname in parts:
        f = dd / cname.replace('check1', f'check{n}')
        if not f.exists():
            return None
        try:
            v.update({str(x.get('id')): x for x in json.loads(f.read_text()).get('verdicts', []) if x.get('verdict') in VERDICTS})
        except json.JSONDecodeError:
            return None
    return v


def sign_p(a, b):
    n, k = a + b, min(a, b)
    return 1.0 if n == 0 else float(min(Fraction(1), 2 * Fraction(sum(comb(n, i) for i in range(k + 1)), 2 ** n)))


def boot(rs, Bn=10000, seed=20261031):
    """The broad test's paired paper bootstrap (build.boot_diff's generator and draws), unrounded."""
    a = {k: np.array([r[k] for r in rs], float) for k in ('ref', 'x_held', 'x_n', 'y_held', 'y_n')}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(rs), (Bn, len(rs)))
    out = {}
    for name, (nx, dx, ny, dy) in {'recall': ('x_held', 'ref', 'y_held', 'ref'), 'precision': ('x_held', 'x_n', 'y_held', 'y_n')}.items():
        ex, ey = a[nx].sum() / max(a[dx].sum(), 1), a[ny].sum() / max(a[dy].sum(), 1)
        d = a[nx][idx].sum(1) / np.maximum(a[dx][idx].sum(1), 1) - a[ny][idx].sum(1) / np.maximum(a[dy][idx].sum(1), 1)
        lo, hi = np.percentile(d, [2.5, 97.5])
        out[name] = {'x': float(ex), 'y': float(ey), 'diff': float(ex - ey), 'lo': float(lo), 'hi': float(hi)}
    return out


COMPARISONS = {'catlog_vs_plain': ('catlog', 'plain', 'pairs_cp'), 'catlog_vs_enzyextract': ('catlog', 'enzyextract', 'pairs_ce')}


def in_scope(comp, s, k, R, x):
    if comp == 'catlog_vs_enzyextract':
        return R['catlog'][k]['kcat_record'] if s == 'catlog' else k not in x['out_e']
    return True


def paper_row(comp, p, R, x, J, rule, metric):
    sx, sy, pk = COMPARISONS[comp]
    right, neutral = RULES[rule]
    flags = x['flagset']
    inm = lambda s, k: (metric == 'all' or R[s][k]['metric'] == metric) and in_scope(comp, s, k, R, x)  # noqa: E731
    keep = {s: [k for k in range(len(R[s])) if inm(s, k) and J[s].get(k) not in neutral and J[s].get(k) != 'cannot_decide'] for s in (sx, sy)}
    ok = {s: {k for k in keep[s] if k not in flags[s] or J[s].get(k) in right} for s in (sx, sy)}
    pairs = [(a, b) for a, b in x[pk] if inm(sx, a) and inm(sy, b)]
    in_pair = {sx: {a for a, _ in pairs}, sy: {b for _, b in pairs}}
    ref = sum(1 for a, b in pairs if a in ok[sx] or b in ok[sy]) + sum(1 for s in (sx, sy) for k in ok[s] if k not in in_pair[s])
    wrong = {s: sum(1 for k in range(len(R[s])) if inm(s, k) and k in flags[s] and J[s].get(k) in WRONG_NUMBER) for s in (sx, sy)}
    return {'pmid': p, 'ref': ref, 'x_held': len(ok[sx]), 'x_n': len(keep[sx]), 'y_held': len(ok[sy]), 'y_n': len(keep[sy]),
            'x_wrong_numbers': wrong[sx], 'y_wrong_numbers': wrong[sy]}


def endpoints(comp, P, papers, rule=PRIMARY, metrics=('all', 'kcat', 'Km', 'kcat/Km')):
    if comp == 'catlog_vs_enzyextract':
        papers = [p for p in papers if P[p][1]['covered']]
    res = {}
    for metric in metrics:
        rs = [paper_row(comp, p, *P[p], rule, metric) for p in papers]
        other = COMPARISONS[comp][1]
        only_y = sum(r['y_wrong_numbers'] > 0 and not r['x_wrong_numbers'] for r in rs)
        only_x = sum(r['x_wrong_numbers'] > 0 and not r['y_wrong_numbers'] for r in rs)
        t = {k: sum(r[k] for r in rs) for k in ('ref', 'x_held', 'x_n', 'y_held', 'y_n', 'x_wrong_numbers', 'y_wrong_numbers')}
        res[metric] = {'papers': len(rs), 'papers_with_a_wrong_number': {'catlog': sum(r['x_wrong_numbers'] > 0 for r in rs),
                                                                          other: sum(r['y_wrong_numbers'] > 0 for r in rs), 'only_catlog': only_x,
                                                                          f'only_{other}': only_y, 'sign_test_p': sign_p(only_x, only_y)},
                       **(boot(rs) if rs else {}), 'totals': t}
        if metric == 'all':
            res[metric]['per_paper'] = rs
    return res


def not_right_papers(P, papers):
    """Secondary: papers holding a value not right under the measured-here rule (the earlier tests' count), CatLog
    against the plain reading."""
    right, _ = RULES['measured_here']
    a = b = 0
    for p in papers:
        R, x, J = P[p]
        bad = {s: any(k in x['flagset'][s] and J[s].get(k) not in right and J[s].get(k) != 'cannot_decide' for k in range(len(R[s])))
               for s in ('catlog', 'plain')}
        a += bad['plain'] and not bad['catlog']
        b += bad['catlog'] and not bad['plain']
    return {'only_plain': a, 'only_catlog': b, 'sign_test_p': sign_p(a, b)}


def wilson(k, n, z=1.959964):
    if n == 0:
        return None
    ph = k / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


PERSON_AS = {'confirmed': RIGHT, 'not found or wrong': 'not_found_in_paper'}


def person_decides(P, PV):
    """Endpoint 6: a value a person decided takes the person's verdict, and so does its match when the match has none of
    its own; every other value keeps its judge's verdict or its agreement."""
    Q = {}
    for p, (R, x, J) in P.items():
        pv = dict(PV.get(p, {}))
        for _, (sx, sy, pk) in COMPARISONS.items():
            for a, b in x[pk]:
                if (sx, a) in pv and (sy, b) not in pv:
                    pv[(sy, b)] = pv[(sx, a)]
                elif (sy, b) in pv and (sx, a) not in pv:
                    pv[(sx, a)] = pv[(sy, b)]
        fl = {s: set(x['flagset'][s]) for s in x['flagset']}
        J2 = {s: dict(J[s]) for s in J}
        for (s, k), (verdict, _) in pv.items():
            fl[s].add(k)
            J2[s][k] = PERSON_AS[verdict]
        Q[p] = (R, {**x, 'flagset': fl}, J2)
    return Q


def judge_and_person(P, PV, papers):
    agree, cross = Counter(), Counter()
    for p in papers:
        R, x, J = P[p]
        for (s, k), (verdict, page) in PV.get(p, {}).items():
            if k not in x['flagset'][s]:
                continue
            v = J[s].get(k, 'cannot_decide')
            cross[(page, verdict, s, v)] += 1
            if v in ('cannot_decide', 'repeat_of_one_printed_value'):
                agree[(page, 'left_out')] += 1
                continue
            same = (v in RULES[PRIMARY][0]) == (verdict == 'confirmed')
            agree[(page, 'agree' if same else 'disagree')] += 1
            agree[(page, s, 'agree' if same else 'disagree')] += 1
            if verdict == 'confirmed':
                agree[(page, 'confirmed', 'judged_not_right' if not same else 'judged_right')] += 1
                agree[(page, 'confirmed', 'judged_a_wrong_number')] += v in WRONG_NUMBER
    out = {}
    for page in ('present', 'older', 'both'):
        k = sum(c for key, c in agree.items() if len(key) == 2 and key[1] == 'agree' and (page == 'both' or key[0] == page))
        n = k + sum(c for key, c in agree.items() if len(key) == 2 and key[1] == 'disagree' and (page == 'both' or key[0] == page))
        out[page] = {'agree': k, 'of': n, 'share': k / n if n else None, 'wilson95': wilson(k, n),
                     'left_out': sum(c for key, c in agree.items() if len(key) == 2 and key[1] == 'left_out' and (page == 'both' or key[0] == page)),
                     'by_source': {s: {w: sum(c for key, c in agree.items() if len(key) == 3 and key[1] == s and key[2] == w and (page == 'both' or key[0] == page))
                                       for w in ('agree', 'disagree')} for s in ('catlog', 'plain', 'enzyextract')}}
        conf = {w: sum(c for key, c in agree.items() if len(key) == 3 and key[1] == 'confirmed' and key[2] == w and (page == 'both' or key[0] == page))
                for w in ('judged_right', 'judged_not_right', 'judged_a_wrong_number')}
        n_conf = conf['judged_right'] + conf['judged_not_right']
        out[page]['confirmed_values_judged'] = n_conf
        out[page]['judge_calls_a_confirmed_value_not_right'] = {'values': conf['judged_not_right'], 'share': conf['judged_not_right'] / n_conf if n_conf else None,
                                                                'wilson95': wilson(conf['judged_not_right'], n_conf)}
        out[page]['judge_calls_a_confirmed_value_a_wrong_number'] = {'values': conf['judged_a_wrong_number'], 'share': conf['judged_a_wrong_number'] / n_conf if n_conf else None,
                                                                     'wilson95': wilson(conf['judged_a_wrong_number'], n_conf)}
    out['table'] = [{'page': a, 'person': b, 'source': s, 'verdict': v, 'values': c} for (a, b, s, v), c in sorted(cross.items())]
    return out


def older_page_shares(P, decided, has_kcat, papers):
    """Endpoint 7: on the older page only, each source's share of the confirmed values (label-free)."""
    per = {}
    for p in papers:
        R = P[p][0]
        conf = [x for x in decided.get(p, []) if x[3] == 'older' and x[2] == 'confirmed']
        if not conf:
            continue
        hk = {i for i, x in enumerate(conf) if has_kcat.get(x[4])}
        held = {s: {i for i, _ in held_pairs(conf, [(v['metric'], v['value']) for v in R[s]])} for s in ('catlog', 'plain', 'enzyextract')}
        cov = P[p][1]['covered']
        per[p] = {'covered': cov, 'n': len(conf), 'n_kcat': len(hk), 'none_held': len(conf) - len(held['catlog'] | held['plain'] | held['enzyextract']),
                  **{f'{s}_held': len(held[s]) for s in held}, **{f'{s}_held_kcat': len(held[s] & hk) for s in held}}
    out = {'papers': len(per), 'confirmed_values': sum(r['n'] for r in per.values()),
           'none_of_the_three_holds': sum(r['none_held'] for r in per.values())}
    if not per:
        return out
    for s in ('catlog', 'plain'):
        out[f'{s}_share'] = sum(r[f'{s}_held'] for r in per.values()) / max(out['confirmed_values'], 1)
    out['catlog_minus_plain'] = {'diff': out['catlog_share'] - out['plain_share'], 'ci95': list(PA.boot(per, 'n', 'catlog_held', 'plain_held'))}
    cov = {p: r for p, r in per.items() if r['covered']}
    for lab, n, a, b in (('kcat_records', 'n_kcat', 'catlog_held_kcat', 'enzyextract_held_kcat'), ('all_confirmed', 'n', 'catlog_held', 'enzyextract_held')):
        tot = sum(r[n] for r in cov.values())
        if tot:
            out[f'three_way_{lab}'] = {'papers': len(cov), 'values': tot, 'catlog_share': sum(r[a] for r in cov.values()) / tot,
                                       'enzyextract_share': sum(r[b] for r in cov.values()) / tot,
                                       'catlog_minus_enzyextract': {'diff': (sum(r[a] for r in cov.values()) - sum(r[b] for r in cov.values())) / tot,
                                                                    'ci95': list(PA.boot(cov, n, a, b))}}
    out['per_paper'] = per
    return out


def broad_agreement(P, papers):
    """Secondary: on the broad test's papers, its verdicts against this test's on the same values (by value id)."""
    key = json.loads((BR / 'run' / 'key.json').read_text())
    same = Counter()
    mine = [p for p in papers if p in key]
    if not mine:
        return dict(same)
    with gzip.open(B.WORK / 'frame_values.json.gz', 'rt') as fh:
        frame = json.load(fh)
    for p in mine:
        R, x, J = P[p]
        ids = {('catlog', v['id']): k for k, v in enumerate(R['catlog'])}
        ids.update({('enzyextract', v['id']): k for k, v in enumerate(R['enzyextract'])})
        allv0 = frame[p]
        for _, c in key[p].get('parts', []):
            f = BR / 'run' / 'judged' / p / c
            if not f.exists():
                continue
            for e in json.loads(f.read_text())['verdicts']:
                s, k0 = key[p]['index'].get(str(e['id']), (None, None))
                if s is None:
                    continue
                k = ids.get((s, allv0[s][k0]['id']))
                if k is None or k not in x['flagset'][s] or k not in J[s]:
                    continue
                same['values'] += 1
                same['same_verdict'] += J[s][k] == e.get('verdict')
                same['same_wrong_number_or_not'] += (J[s][k] in WRONG_NUMBER) == (e.get('verdict') in WRONG_NUMBER)
    return dict(same)


def cmd_score(outdir, keydir, name, pmids):
    no_locked(pmids)
    outdir, keydir = Path(outdir), Path(keydir)
    allv = values()
    key = json.loads((keydir / 'key.json').read_text())
    P, missing, tally, second = {}, {}, {s: Counter() for s in ('catlog', 'plain', 'enzyextract')}, Counter()
    for p in pmids:
        R, _ = readings(p, allv, keydir)
        x = {**key[p], 'out_e': set(key[p]['out_e']), 'flagset': {s: set(v) for s, v in key[p]['flags'].items()}}
        parts = x['parts']
        V = read_checks(outdir / p, parts) if parts else {}
        if V is None:
            missing[p] = 'no verdict file'
            continue
        J = {s: {} for s in R}
        for i, (s, k) in x['index'].items():
            if k in x['flagset'][s]:
                J[s][k] = (V.get(i) or {}).get('verdict', 'cannot_decide')
                tally[s][J[s][k]] += 1
        V2 = read_checks(outdir / p, parts, 2) if parts else None
        for i in (V2 or {}):
            if i in V:
                second['values'] += 1
                second['same_verdict'] += V[i]['verdict'] == V2[i]['verdict']
                second['same_wrong_number_or_not'] += (V[i]['verdict'] in WRONG_NUMBER) == (V2[i]['verdict'] in WRONG_NUMBER)
        P[p] = (R, x, J)
    papers = list(P)
    decided, has_kcat = people(papers, allv)
    PV = {p: person_of(p, P[p][0], decided) for p in papers}
    page = {p: SET['page'].get(p) for p in papers}
    res = {'name': name, 'papers_listed': len(pmids), 'papers_scored': len(papers), 'papers_three_way': sum(1 for p in papers if P[p][1]['covered']),
           'missing': missing, 'verdicts': {s: dict(c) for s, c in tally.items()}, 'second_agent': dict(second), 'rules': {}}
    for rule in RULES:
        res['rules'][rule] = {comp: endpoints(comp, P, papers, rule) for comp in COMPARISONS}
    res['by_page'] = {pg: {comp: endpoints(comp, P, [p for p in papers if page[p] == pg], metrics=('all',)) for comp in COMPARISONS}
                      for pg in ('present', 'older')}
    res['not_right_under_measured_here_catlog_vs_plain'] = not_right_papers(P, papers)
    res['judge_and_person'] = judge_and_person(P, PV, papers)
    Q = person_decides(P, PV)
    res['person_decides'] = {pg: {comp: endpoints(comp, Q, [p for p in papers if pg == 'both' or page[p] == pg], metrics=('all',)) for comp in COMPARISONS}
                             for pg in ('older', 'present', 'both')}
    res['older_page_shares'] = older_page_shares(P, decided, has_kcat, [p for p in papers if page[p] == 'older'])
    res['broad_test_agreement'] = broad_agreement(P, papers)
    res['people_decided_values'] = {pg: Counter(x[2] for p in papers for x in decided.get(p, []) if x[3] == pg) for pg in ('present', 'older')}
    (keydir / f'results_{name}.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    a = res['rules'][PRIMARY]
    L = [f"# {name}: {len(papers)} of {len(pmids)} papers scored ({res['papers_three_way']} three-way)", '',
         f"Verdicts: {res['verdicts']}", f"Second agent: {res['second_agent']}", '']
    for comp in COMPARISONS:
        e = a[comp]['all']
        L += [f"## {comp} (primary rule, {e['papers']} papers)", f"- papers with a wrong number: {e['papers_with_a_wrong_number']}"]
        for m in ('recall', 'precision'):
            if m in e:
                L.append(f"- {m}: CatLog {e[m]['x']:.3f}, other {e[m]['y']:.3f}; CatLog minus other {e[m]['diff']:+.3f} ({e[m]['lo']:+.3f} to {e[m]['hi']:+.3f})")
        L.append('')
    jp = res['judge_and_person']['both']
    L += [f"## judge and person: {jp['agree']} of {jp['of']} agree ({res['judge_and_person']['older']['agree']} of {res['judge_and_person']['older']['of']} on the older page)", '']
    (keydir / f'RESULTS_{name}.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else ''
    if cmd == 'values':
        cmd_values()
    elif cmd == 'plain':
        cmd_plain(a[1], a[2], a[3:])
    elif cmd == 'tasks':
        cmd_tasks(a[1], a[2], a[3:])
    elif cmd == 'score':
        cmd_score(a[1], a[2], a[3], a[4:])
    else:
        sys.exit(__doc__)
