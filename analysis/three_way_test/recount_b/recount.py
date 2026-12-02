#!/usr/bin/env python3
"""Recount (b) of the three-way test (../PLAN.md), from its inputs, with code of its own.

    python3 -I -B recount.py          -> recount.json beside this file (nothing else is written)
    python3 -I -B recount.py compare  -> prints the comparison of recount.json with ../run/results_set.json (writes
                                         nothing; written after recount.json, and never run by the default command)

Read, read-only:
  ../arms.json, ../run/sample.json, ../run/key.json, ../run/judged/<P>/task*.json, check1*.json, check2*.json,
  ../run/plain/<P>.json (the kept plain readings, rebuilt into values as the plan says),
  catalog.jsonl at the tag paper-catalog-freeze-20261116 (git show), the tag's export
  work/paper_freeze_20261116/catlog_wide.jsonl.gz (records: which CatLog row sits on a record with a kcat; the F2 pool),
  human_review/decisions.jsonl (sha256 57b80cd0...), CLEARED from the tag's tools/human_review.py (by ast, nothing run),
  EnzyExtract's value lists from work/three_way_test_20261118/values.json.gz (only those lists; checked first against
  every judge task and against the key's counts),
  the broad test's run/key.json and run/judged/ (verdicts only), for the 47-paper agreement.
The worktree's tools/units.py is imported only to find a plain row printed over a mass concentration."""
import ast, gzip, hashlib, json, math, random, re, subprocess, sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TEST = HERE.parent
RUN = TEST / 'run'
WT = TEST.parents[2]                                   # the worktree
MAIN = Path('<the CatLog folder>')
TAG = 'paper-catalog-freeze-20261116'
EXPORT = MAIN / 'work/paper_freeze_20261116/catlog_wide.jsonl.gz'
EXPORT_SHA = 'e544a0d626682dcc20e34937be6148ef9bafb0e0052fc9936e1b131356553acf'   # of the uncompressed export
DECISIONS = MAIN / 'human_review/decisions.jsonl'
DECISIONS_SHA = '57b80cd0b8ed55b70978abd01dd510d5e2f2f298398cb6dbd83517ab3a4a7f37'
VALUES = MAIN / 'work/three_way_test_20261118/values.json.gz'
BROAD = WT / 'writing/research/enzyextract_broad_20261118/run'
METRICS = ('kcat', 'Km', 'kcat/Km')
CAT_UNITS = ('s^-1', 'mM', 'mM^-1 s^-1')
SRCS = ('catlog', 'plain', 'enzyextract')
B_BOOT, SEED = 10000, 20261031
TOL = 0.015

# ------------------------------------------------------------------------------------------------ verdicts and rules
V_RIGHT = 'measured_here_at_this_scale'
V_OTHER = 'measured_here_other_scale'
V_ASPR = 'as_printed_but_misprint'
V_CORR = 'corrected_misprint'
V_REP = 'repeat_of_one_printed_value'
V_NTM = 'not_this_metric'
V_CRED = 'credited_to_earlier_work'
V_NF = 'not_found_in_paper'
V_CD = 'cannot_decide'
NINE = (V_RIGHT, V_OTHER, V_ASPR, V_CORR, V_REP, V_NTM, V_CRED, V_NF, V_CD)
WRONG = {V_OTHER, V_NTM, V_NF}                         # the plan's "Wrong number" class
RULES = ('printed_here', 'measured_here')
VIEWS = ('as_printed', 'corrected')
PRIMARY = ('printed_here', 'as_printed')
PERSON_OK, PERSON_BAD = 'person:confirmed', 'person:not found or wrong'


def is_right(st, rule, view):
    if st in ('agreed', PERSON_OK):
        return True
    if st == PERSON_BAD:
        return False
    if st == V_RIGHT:
        return True
    if st == (V_ASPR if view == 'as_printed' else V_CORR):
        return True
    return rule == 'printed_here' and st == V_CRED


def is_excluded(st, rule):
    """Left out of a precision denominator: cannot-decide always; repeats under the printed-here rule."""
    return st == V_CD or (rule == 'printed_here' and st == V_REP)


def is_wrong(st, view, alt=False):
    """A wrong number. alt: the misprint verdict that does not follow the view's convention counts as one too."""
    if st == PERSON_BAD:
        return True
    if st in WRONG:
        return True
    return alt and st == (V_CORR if view == 'as_printed' else V_ASPR)


# ------------------------------------------------------------------------------------------------------- helpers
def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def pkey(p):
    return (0, int(p)) if p.isdigit() else (1, p)


def lab(x):
    return re.sub(r'\s+', ' ', str(x if x is not None else '')).strip().lower()


def num(s):
    """A plain numeric cell -> float; anything else (bounds, blanks) -> None."""
    if s is None or (isinstance(s, float) and math.isnan(s)):
        return None
    s = str(s).strip()
    return float(s) if re.fullmatch(r'-?\d*\.?\d+(?:[eE][-+]?\d+)?', s) else None


def close(a, b):
    """The head-to-head's tolerance: |a-b| <= 1.5% of the larger (with its 5e-7 floor)."""
    if a is None or b is None or a <= 0 or b <= 0:
        return False
    return abs(a - b) <= max(TOL * max(a, b), 5.000001e-7)


def max_matching(left, right, ok):
    """Size of a maximum one-to-one matching between two lists (augmenting paths)."""
    adj = [[j for j, b in enumerate(right) if ok(a, b)] for a in left]
    mate = {}

    def aug(i, seen):
        for j in adj[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in mate or aug(mate[j], seen):
                mate[j] = i
                return True
        return False
    sys.setrecursionlimit(10000)
    return sum(1 for i in range(len(left)) if aug(i, set()))


def sign_p(a, b):
    """Exact two-sided sign test on a papers one way and b the other."""
    n = a + b
    if n == 0:
        return 1.0
    k = min(a, b)
    tail = Fraction(sum(comb(n, i) for i in range(k + 1)), 2 ** n)
    return float(min(Fraction(1), 2 * tail))


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


_W = {}


def weights(n):
    """The paired paper bootstrap's draws: numpy default_rng(20261031), one integers(0, n, size=(10000, n)) call,
    row b = resample b, columns in the paper order (PMID, numeric). Returned as counts per paper (10000 x n, int64)."""
    if n not in _W:
        if len(_W) >= 2:
            _W.pop(next(iter(_W)))
        rng = np.random.default_rng(SEED)
        idx = rng.integers(0, n, size=(B_BOOT, n))
        flat = (np.arange(B_BOOT, dtype=np.int64)[:, None] * n + idx).ravel()
        _W[n] = np.bincount(flat, minlength=B_BOOT * n).reshape(B_BOOT, n).astype(np.int64)
    return _W[n]


def boot_diff(nc, dc, nx, dx):
    """Difference of pooled ratios sum(nc)/sum(dc) - sum(nx)/sum(dx), and its paired paper bootstrap 95% interval
    (the same resamples for both sources)."""
    nc, dc, nx, dx = (np.asarray(a, dtype=np.int64) for a in (nc, dc, nx, dx))
    n = len(nc)
    out = {'n_papers': n}
    if n == 0 or dc.sum() == 0 or dx.sum() == 0:
        out.update(diff=None, ci95=[None, None], excludes_zero=None)
        return out
    W = weights(n)
    with np.errstate(invalid='ignore', divide='ignore'):
        d = (W @ nc) / (W @ dc) - (W @ nx) / (W @ dx)
    bad = int(np.isnan(d).sum())
    lo, hi = np.nanpercentile(d, [2.5, 97.5])
    out.update(diff=float(nc.sum() / dc.sum() - nx.sum() / dx.sum()), ci95=[float(lo), float(hi)],
               excludes_zero=bool(lo > 0 or hi < 0))
    if bad:
        out['resamples_with_an_empty_denominator'] = bad
    return out


def fmt(R):
    o = {'n_papers': R['n_papers'], 'diff': r6(R['diff']), 'ci95': [r6(t) for t in R['ci95']], 'excludes_zero': R['excludes_zero']}
    if 'resamples_with_an_empty_denominator' in R:
        o['resamples_with_an_empty_denominator'] = R['resamples_with_an_empty_denominator']
    return o


def r6(x):
    return None if x is None else round(float(x), 6)


# ---------------------------------------------------------------------------------------------------------- inputs
def load_census(checks):
    arms = json.loads((TEST / 'arms.json').read_text())['people_reviewed']
    sample = json.loads((RUN / 'sample.json').read_text())
    key = json.loads((RUN / 'key.json').read_text())
    papers = arms['papers']
    without = set(sample['without_a_plain_reading'])
    census = sorted((p for p in papers if p not in without), key=pkey)
    checks['set_papers'] = len(papers)
    checks['without_a_plain_reading'] = len(without)
    checks['without_a_plain_reading_split'] = {
        'dropped_by_owner': len(set(sample['dropped_by_owner'])),
        'no_valid_reading_after_two_tries': len(without - set(sample['dropped_by_owner'])),
        'plain_failed_listed': len(sample['plain_failed'])}
    checks['census_equals_sample_analysed'] = census == sorted(sample['analysed'], key=pkey)
    checks['census_equals_key_papers'] = set(census) == set(key)
    checks['judge_failed'] = len(sample.get('judge_failed') or {})
    three = set(arms['three_way'])
    checks['three_way_in_census'] = sum(1 for p in census if p in three)
    checks['key_covered_equals_three_way'] = {p for p in census if key[p]['covered']} == {p for p in census if p in three}
    return arms, sample, key, census


def catalog_rows(want):
    """Every row of catalog.jsonl at the tag for the census papers, in file order."""
    rows = defaultdict(list)
    proc = subprocess.Popen(['git', '-C', str(MAIN), 'show', f'{TAG}:catalog.jsonl'], stdout=subprocess.PIPE, text=True)
    for line in proc.stdout:
        m = re.match(r'\{"pmid": "([^"]+)"', line)
        if m and m.group(1) not in want:
            continue
        r = json.loads(line)
        if r.get('pmid') in want:
            rows[r['pmid']].append(r)
    if proc.wait() != 0:
        sys.exit('git show of catalog.jsonl failed')
    return rows


def catlog_list(rows):
    """CatLog's values as the plan has them: stored kcat, Km, kcat/Km in catalogue units (a Km over a mass
    concentration and its kcat/Km left out), exact repeats (paper, metric, value, labels) dropped."""
    out, seen = [], set()
    for r in rows:
        if r.get('unit') not in CAT_UNITS or r.get('value') in (None, ''):
            continue
        k = (r['pmid'], r['metric'], float(f"{float(r['value']):.6g}"), lab(r.get('enzyme', '')), lab(r.get('substrate', '')),
             lab(r.get('variant', '')))
        if k in seen:
            continue
        seen.add(k)
        out.append({'id': r['row_id'], 'metric': r['metric'], 'value': float(r['value']),
                    'cell': f"{r.get('raw_value', '')} {r.get('raw_unit', '') or ''}".strip(),
                    'enzyme': str(r.get('enzyme') or '').strip()[:120], 'substrate': str(r.get('substrate') or '').strip()[:120],
                    'variant': str(r.get('variant') or '').strip()[:80]})
    return out


def export_records(want):
    """From the tag's export: row id -> its record holds a kcat; per paper, the values on records without a kcat
    (Km in mM, printed kcat/Km): the F2 pool."""
    kcat_rec, pool, h = {}, defaultdict(list), hashlib.sha256()
    with gzip.open(EXPORT, 'rb') as f:
        for line in f:
            h.update(line)
            m = re.search(rb'"pubmed_id": "([^"]+)"', line[:400])
            if not m or m.group(1).decode() not in want:
                continue
            r = json.loads(line)
            has = num(r.get('kcat')) is not None
            for rid in r.get('row_ids') or []:
                kcat_rec[rid] = has
            if not has:
                p = r['pubmed_id']
                if num(r.get('km')) is not None and r.get('km_unit') == 'mM':
                    pool[p].append({'metric': 'Km', 'value': float(r['km'])})
                if num(r.get('kcat_over_km')) is not None and r.get('kcat_over_km_source') == 'printed':
                    pool[p].append({'metric': 'kcat/Km', 'value': float(r['kcat_over_km'])})
    return kcat_rec, pool, h.hexdigest()


def plain_list(p, units):
    d = json.loads((RUN / 'plain' / f'{p}.json').read_text())
    out, left, seen = [], Counter(), set()
    for r in d.get('rows') or []:
        m, v = r.get('metric'), r.get('value')
        if m not in METRICS or isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            left['no usable value'] += 1
            continue
        try:
            _, u, _ = units.normalize(m, str(r.get('raw_value') or ''), str(r.get('raw_unit') or ''))
        except Exception:  # noqa: BLE001  (an unreadable unit leaves the row as the reading converted it)
            u = None
        if u in units.MASS_UNIT.values():
            left['printed over a mass concentration'] += 1
            continue
        k = (p, m, float(f'{float(v):.6g}'), lab(r.get('enzyme') or ''), lab(r.get('substrate') or ''), lab(r.get('variant') or ''))
        if k in seen:
            continue
        seen.add(k)
        out.append({'metric': m, 'value': float(v), 'cell': f"{str(r.get('raw_value') or '')} {str(r.get('raw_unit') or '')}".strip(),
                    'enzyme': str(r.get('enzyme') or '').strip()[:120], 'substrate': str(r.get('substrate') or '').strip()[:120],
                    'variant': str(r.get('variant') or '').strip()[:80]})
    return out, dict(left), d.get('model')


def same_shown(y, v):
    return (y['metric'] == v['metric'] and y['value_in_catalog_units'] == v['value'] and y['cell_as_this_reading_wrote_it'] == v['cell']
            and y['enzyme'] == v['enzyme'] and y['substrate'] == v['substrate'] and y['variant'] == v['variant'])


# --------------------------------------------------------------------------------------------------------- papers
def build_papers(key, census, checks, crow):
    sys.path.insert(0, str(WT / 'tools'))
    import units  # noqa: E402
    want = set(census)
    kcat_rec, pool, esha = export_records(want)
    checks['export_sha256_ok'] = esha == EXPORT_SHA
    with gzip.open(VALUES, 'rt') as f:
        vals = json.load(f)['papers']
    c = Counter()
    P = {}
    for p in census:
        k = key[p]
        cv = catlog_list(crow.get(p, []))
        for v in cv:
            v['kcat_record'] = kcat_rec.get(v['id'], False)
            if v['id'] not in kcat_rec:
                c['catlog_rows_not_in_export'] += 1
        pv, left, model = plain_list(p, units)
        c['plain_model_' + str(model)] += 1
        if left != k['plain_left_out']:
            c['plain_left_out_differs'] += 1
        ev = []
        # the values file's CatLog side, against the tag rebuild (row ids and kcat records): a check only
        vc = vals[p]['catlog']
        if [x['id'] for x in vc] != [x['id'] for x in cv]:
            c['values_file_catlog_ids_differ'] += 1
        if [bool(x['kcat_record']) for x in vc] != [x['kcat_record'] for x in cv]:
            c['values_file_kcat_record_differs'] += 1
        if bool(vals[p]['covered']) != bool(k['covered']):
            c['values_file_covered_differs'] += 1
        if k['covered']:
            for e in vals[p]['enzyextract']:
                ev.append({'metric': e['metric'], 'value': float(e['value']), 'cell': e.get('raw'),
                           'enzyme': str(e.get('enzyme') or '').strip()[:120], 'substrate': str(e.get('substrate') or '').strip()[:120],
                           'variant': str(e.get('variant') or '').strip()[:80]})
            vp = sorted((x['metric'], round(x['value'], 9)) for x in vals[p]['f2_pool'])
            mp = sorted((x['metric'], round(x['value'], 9)) for x in pool.get(p, []))
            if vp != mp:
                c['f2_pool_differs'] += 1
        L = {s: [] for s in SRCS}
        L['catlog'], L['plain'], L['enzyextract'] = cv, pv, ev
        # the key's index: letters and positions
        n_idx = Counter(s for s, _ in k['index'].values())
        for s in k['order'].values():
            if n_idx[s] != len(L[s]):
                c[f'index_length_differs_{s}'] += 1
        for i, (s, pos) in k['index'].items():
            if k['order'][i[0]] != s:
                c['index_letter_differs'] += 1
        # the judges' tasks: every reading as the judge saw it, the judge flags
        letter = {s: l for l, s in k['order'].items()}
        shown_judge = {s: set() for s in SRCS}
        for t, _ in k['parts']:
            T = json.loads((RUN / 'judged' / p / t).read_text())
            for s, l in letter.items():
                lst = T['reading_' + l]
                if len(lst) != len(L[s]):
                    c[f'task_length_differs_{s}'] += 1
                for pos, (y, v) in enumerate(zip(lst, L[s])):
                    if y['id'] != f'{l}{pos}':
                        c['task_id_order_differs'] += 1
                    if not same_shown(y, v):
                        c[f'task_value_differs_{s}'] += 1
                    if y['judge']:
                        shown_judge[s].add(pos)
        for s in k['order'].values():
            if k['parts'] and shown_judge[s] != set(k['flags'][s]):
                c[f'task_flags_differ_from_key_{s}'] += 1
        P[p] = {'key': k, 'L': L, 'pool': pool.get(p, []), 'rows_all': crow.get(p, [])}
    checks['lists'] = dict(c)
    return P


def check_key(P, census, checks):
    """The key's pairs, scope and flags, against the plan's rules, on the values themselves."""
    c = Counter()
    for p in census:
        k, L = P[p]['key'], P[p]['L']
        cv, pv, ev = L['catlog'], L['plain'], L['enzyextract']
        cp = [tuple(x) for x in k['pairs_cp']]
        ce = [tuple(x) for x in k['pairs_ce']]
        for (a, b) in cp:
            if cv[a]['metric'] != pv[b]['metric'] or not close(cv[a]['value'], pv[b]['value']):
                c['pairs_cp_not_within_tolerance'] += 1
        if len({a for a, _ in cp}) != len(cp) or len({b for _, b in cp}) != len(cp):
            c['pairs_cp_not_one_to_one'] += 1
        for m in METRICS:
            A = [v['value'] for v in cv if v['metric'] == m]
            Bv = [v['value'] for v in pv if v['metric'] == m]
            got = sum(1 for a, _ in cp if cv[a]['metric'] == m)
            if got != max_matching(A, Bv, close):
                c['pairs_cp_not_maximum'] += 1
        if not k['covered']:
            if ce or k['out_e'] or k['flags']['enzyextract']:
                c['uncovered_with_enzyextract_data'] += 1
        else:
            for (a, b) in ce:
                if not cv[a]['kcat_record']:
                    c['pairs_ce_catlog_off_a_kcat_record'] += 1
                if cv[a]['metric'] != ev[b]['metric'] or not close(cv[a]['value'], ev[b]['value']):
                    c['pairs_ce_not_within_tolerance'] += 1
            if len({a for a, _ in ce}) != len(ce) or len({b for _, b in ce}) != len(ce):
                c['pairs_ce_not_one_to_one'] += 1
            ematched = {b for _, b in ce}
            eu = [j for j in range(len(ev)) if j not in ematched]
            if set(k['out_e']) - set(eu):
                c['out_e_holds_a_matched_value'] += 1
            for m in METRICS:
                A = [v['value'] for v in cv if v['metric'] == m and v['kcat_record']]
                Bv = [v['value'] for v in ev if v['metric'] == m]
                got = sum(1 for a, _ in ce if cv[a]['metric'] == m)
                if got != max_matching(A, Bv, close):
                    c['pairs_ce_not_maximum'] += 1
                pool = [x['value'] for x in P[p]['pool'] if x['metric'] == m]
                eum = [ev[j]['value'] for j in eu if ev[j]['metric'] == m]
                oe = [ev[j]['value'] for j in k['out_e'] if ev[j]['metric'] == m]
                if len(oe) != max_matching(pool, eum, close) or max_matching(oe, pool, close) != len(oe):
                    c['out_e_not_a_maximum_pool_matching'] += 1
        # flags by the plan's "Values to judge"
        cpd, pcd = dict(cp), {b: a for a, b in cp}
        ced, ecd = dict(ce), {b: a for a, b in ce}
        fc, fp, fe = set(), set(), set()
        for i, v in enumerate(cv):
            in_e_scope = k['covered'] and v['kcat_record']
            agreed = i in cpd and (not in_e_scope or i in ced)
            if agreed:
                continue
            fc.add(i)
            if i in cpd:
                fp.add(cpd[i])
            if i in ced:
                fe.add(ced[i])
        fp |= {j for j in range(len(pv)) if j not in pcd}
        if k['covered']:
            fe |= {j for j in range(len(ev)) if j not in ecd and j not in set(k['out_e'])}
        for s, f in (('catlog', fc), ('plain', fp), ('enzyextract', fe)):
            if f != set(k['flags'][s]):
                c[f'flags_differ_{s}'] += 1
            if len(f) != k['to_judge'].get(s, 0):
                c[f'to_judge_differs_{s}'] += 1
    checks['key'] = dict(c)


# -------------------------------------------------------------------------------------------------------- verdicts
def load_verdicts(P, census, checks):
    c = Counter()
    for p in census:
        k = P[p]['key']
        V1, V2 = {}, {}
        for t, ch in k['parts']:
            for name, store in ((ch, V1), (ch.replace('check1', 'check2'), V2)):
                f = RUN / 'judged' / p / name
                if not f.exists():
                    if store is V1:
                        c['check1_missing'] += 1
                    continue
                d = json.loads(f.read_text())
                if str(d.get('pmid')) != p:
                    c['check_pmid_differs'] += 1
                for x in d['verdicts']:
                    if x['id'] in store:
                        c['duplicate_verdict_id'] += 1
                    if x['verdict'] not in NINE:
                        c['unknown_verdict'] += 1
                    store[x['id']] = x['verdict']
        status = {s: {} for s in SRCS}
        for s in k['order'].values():
            letter = [l for l, x in k['order'].items() if x == s][0]
            fl = set(k['flags'][s])
            for pos in range(len(P[p]['L'][s])):
                vid = f'{letter}{pos}'
                if pos in fl:
                    if vid not in V1:
                        c['flagged_without_verdict'] += 1
                        status[s][pos] = None
                    else:
                        status[s][pos] = V1[vid]
                else:
                    if vid in V1:
                        c['verdict_for_an_unflagged_value'] += 1
                    status[s][pos] = 'agreed'
        P[p]['status'] = status
        P[p]['v1'], P[p]['v2'] = V1, V2
    checks['verdicts'] = dict(c)


# --------------------------------------------------------------------------------------------------------- people
def cleared_at_tag():
    src = subprocess.run(['git', '-C', str(MAIN), 'show', f'{TAG}:tools/human_review.py'], capture_output=True, text=True, check=True).stdout
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'CLEARED' for t in node.targets):
            return ast.literal_eval(node.value)
    sys.exit('CLEARED not found')


def people(crow, set_papers, census, page, checks):
    """Decided values per paper of the set: [{'ref': i, 'metric', 'value', 'verdict', 'row_id' (present page),
    'has_kcat' (older)}]. crow: every row of the tag's catalog.jsonl for the set's papers."""
    raw = DECISIONS.read_bytes()
    checks['decisions_sha256_ok'] = sha_bytes(raw) == DECISIONS_SHA
    CLEARED = cleared_at_tag()
    want = set(set_papers)
    incensus = set(census)
    rows = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]
    c = Counter()
    dec = defaultdict(list)
    seen_row = {}
    for r in rows:
        p = r.get('pmid')
        if p not in want:
            continue
        pg = 'present' if r.get('v2_pack') else 'older'
        if pg != page[p]:
            c['record_page_differs_from_arms'] += 1
        if p not in incensus:
            pg = 'set_only_' + pg
        if r['status'] == 'approved' and not r['disagree']:
            verdict = 'confirmed'
        elif r['status'] == 'rejected' and r.get('category') in ('no_literature', 'value') and p not in CLEARED:
            verdict = 'not found or wrong'
        else:
            c[f'{pg}_records_deciding_no_number'] += 1
            if r['status'] == 'rejected' and r.get('category') in ('no_literature', 'value'):
                c[f'{pg}_rejections_on_cleared_papers'] += 1
            continue
        c[f'{pg}_records_{verdict}'] += 1
        if pg.endswith('present'):
            byid = {x['row_id']: x for x in crow.get(p, [])}
            for rid in r.get('row_ids') or []:
                x = byid.get(rid)
                if x is None:
                    c[f'{pg}_row_not_at_the_tag'] += 1
                    continue
                if x.get('unit') not in CAT_UNITS or x.get('value') in (None, ''):
                    c[f'{pg}_row_not_in_catalogue_units'] += 1
                    continue
                if rid in seen_row:
                    c[f'{pg}_row_decided_twice'] += 1
                    if seen_row[rid] != verdict:
                        c[f'{pg}_row_decided_both_ways'] += 1
                    continue
                seen_row[rid] = verdict
                dec[p].append({'metric': x['metric'], 'value': float(x['value']), 'verdict': verdict, 'row_id': rid})
        else:
            for m in METRICS:
                v = r.get(m)
                if v is None:
                    continue
                if m == 'kcat/Km' and r.get('kcat/Km_derived'):
                    c[f'{pg}_derived_kcat_over_km_left_out'] += 1
                    continue
                dec[p].append({'metric': m, 'value': float(v), 'verdict': verdict, 'has_kcat': r.get('kcat') is not None})
    for p in dec:
        for i, d in enumerate(dec[p]):
            d['ref'] = i
    n, ns = Counter(), Counter()
    for p in set_papers:
        for d in dec.get(p, []):
            ns[(page[p], d['verdict'])] += 1
            if p in incensus:
                n[(page[p], d['verdict'])] += 1
    checks['people'] = dict(sorted(c.items()))
    checks['people_decided_values'] = {f'{a}|{b}': v for (a, b), v in sorted(n.items())}
    checks['people_decided_values_on_the_1257'] = {f'{a}|{b}': v for (a, b), v in sorted(ns.items())}
    return dec


def hold(refs, vals, tol='ref', dist='relative', tie='position'):
    """Label-free holding: per metric, one to one, within 1.5%, closest first. refs, vals: lists of (key, metric, value).
    tol 'ref': |v - r| <= 0.015 r (the person-anchored plan); 'larger': 1.5% of the larger. Equal distances: the earlier
    decided value, then the earlier source value ('position'), or the later source value ('reverse'). -> {ref key: val key}."""
    out = {}
    for m in METRICS:
        R = [(a, x) for a, mm, x in refs if mm == m]
        Vv = [(b, y) for b, mm, y in vals if mm == m]
        cand = []
        for ri, (a, x) in enumerate(R):
            for vi, (b, y) in enumerate(Vv):
                ok = abs(y - x) <= TOL * x if tol == 'ref' else close(x, y)
                if ok:
                    d = abs(y - x) / x if dist == 'relative' else abs(y - x)
                    cand.append((d, ri, vi if tie == 'position' else -vi, a, b))
        cand.sort(key=lambda t: t[:3])
        ur, uv = set(), set()
        for _, _, _, a, b in cand:
            if a in ur or b in uv:
                continue
            ur.add(a)
            uv.add(b)
            out[a] = b
    return out


def person_marks(P, census, page, dec, tol='ref', dist='relative', only=None, tie='position'):
    """Per paper and source: position -> (person verdict, ref index). CatLog on the present page by row id; every other
    source, and CatLog on the older page, label-free over the source's whole list (only: a predicate on (p, s, pos) to
    restrict the source values that take part)."""
    marks = {}
    for p in census:
        D = dec.get(p, [])
        marks[p] = {s: {} for s in SRCS}
        if not D:
            continue
        refs = [(d['ref'], d['metric'], d['value']) for d in D]
        for s in P[p]['key']['order'].values():
            L = P[p]['L'][s]
            if s == 'catlog' and page[p] == 'present':
                rid = {d['row_id']: d for d in D}
                for pos, v in enumerate(L):
                    if v['id'] in rid and (only is None or only(p, s, pos)):
                        marks[p][s][pos] = (rid[v['id']]['verdict'], rid[v['id']]['ref'])
                continue
            vals = [(pos, v['metric'], v['value']) for pos, v in enumerate(L) if only is None or only(p, s, pos)]
            for a, b in hold(refs, vals, tol, dist, tie).items():
                marks[p][s][b] = (D[a]['verdict'], a)
    return marks


# -------------------------------------------------------------------------------------------------------- scoring
COMPS = {'catlog_vs_plain': ('plain', 'pairs_cp'), 'catlog_vs_enzyextract': ('enzyextract', 'pairs_ce')}


def scope(P, p, comp):
    k, L = P[p]['key'], P[p]['L']
    x, pk = COMPS[comp]
    if comp == 'catlog_vs_plain':
        sc = list(range(len(L['catlog'])))
        sx = list(range(len(L['plain'])))
    else:
        sc = [i for i, v in enumerate(L['catlog']) if v['kcat_record']]
        oe = set(k['out_e'])
        sx = [j for j in range(len(L['enzyextract'])) if j not in oe]
    return sc, sx, [tuple(t) for t in k[pk]]


def paper_stats(P, p, comp, rule='printed_here', view='as_printed', metric='all', marks=None, alt_wrong=False, keep=()):
    x, _ = COMPS[comp]
    L = P[p]['L']
    sc, sx, pairs = scope(P, p, comp)
    stc, stx = dict(P[p]['status']['catlog']), dict(P[p]['status'][x])
    if marks is not None:          # a person's verdict decides (keep: judge verdicts a person's verdict leaves alone)
        for pos, (verdict, _) in marks[p]['catlog'].items():
            if stc[pos] not in keep:
                stc[pos] = PERSON_OK if verdict == 'confirmed' else PERSON_BAD
        for pos, (verdict, _) in marks[p][x].items():
            if stx[pos] not in keep:
                stx[pos] = PERSON_OK if verdict == 'confirmed' else PERSON_BAD

    def m_ok(v):
        return metric == 'all' or v['metric'] == metric
    sc = [i for i in sc if m_ok(L['catlog'][i])]
    sx = [j for j in sx if m_ok(L[x][j])]
    ssc, ssx = set(sc), set(sx)
    pairs = [(a, b) for a, b in pairs if a in ssc]
    assert all(b in ssx for _, b in pairs), (p, comp)
    ref = hc = hx = 0
    for a, b in pairs:
        ra, rb = is_right(stc[a], rule, view), is_right(stx[b], rule, view)
        if ra or rb:
            ref += 1
            hc += ra
            hx += rb
    pa, pb = {a for a, _ in pairs}, {b for _, b in pairs}
    for a in sc:
        if a not in pa and is_right(stc[a], rule, view):
            ref += 1
            hc += 1
    for b in sx:
        if b not in pb and is_right(stx[b], rule, view):
            ref += 1
            hx += 1
    out = {'ref': ref, 'held_c': hc, 'held_x': hx,
           'right_c': sum(is_right(stc[a], rule, view) for a in sc), 'den_c': sum(not is_excluded(stc[a], rule) for a in sc),
           'right_x': sum(is_right(stx[b], rule, view) for b in sx), 'den_x': sum(not is_excluded(stx[b], rule) for b in sx),
           'n_c': len(sc), 'n_x': len(sx),
           'wrong_c': any(is_wrong(stc[a], view, alt_wrong) for a in sc), 'wrong_x': any(is_wrong(stx[b], view, alt_wrong) for b in sx),
           'notright_mh_c': any(stc[a] not in ('agreed', PERSON_OK) and stc[a] != V_CD and not is_right(stc[a], 'measured_here', view) for a in sc),
           'notright_mh_x': any(stx[b] not in ('agreed', PERSON_OK) and stx[b] != V_CD and not is_right(stx[b], 'measured_here', view) for b in sx)}
    return out


def endpoint_set(P, papers, comp, rule='printed_here', view='as_printed', metric='all', marks=None, alt_wrong=False, boot=True, keep=()):
    """Endpoints 1/2 (papers holding a wrong number, sign test) and 3/4 (precision and recall, bootstrap) of one
    comparison on the papers given (in PMID order)."""
    rows = [paper_stats(P, p, comp, rule, view, metric, marks, alt_wrong, keep) for p in papers]
    a = sum(1 for r in rows if r['wrong_c'] and not r['wrong_x'])
    b = sum(1 for r in rows if r['wrong_x'] and not r['wrong_c'])
    tot = {k: int(sum(r[k] for r in rows)) for k in ('ref', 'held_c', 'held_x', 'right_c', 'den_c', 'right_x', 'den_x', 'n_c', 'n_x')}
    x = COMPS[comp][0]
    out = {'papers': len(papers), 'rule': rule, 'misprints': view, 'metric': metric,
           'wrong_number_papers': {'catlog': sum(r['wrong_c'] for r in rows), x: sum(r['wrong_x'] for r in rows),
                                   'both': sum(1 for r in rows if r['wrong_c'] and r['wrong_x']),
                                   'only_catlog': a, f'only_{x}': b, 'sign_test_p': sign_p(a, b)},
           'totals': tot,
           'recall': {'catlog': r6(tot['held_c'] / tot['ref']) if tot['ref'] else None,
                      x: r6(tot['held_x'] / tot['ref']) if tot['ref'] else None},
           'precision': {'catlog': r6(tot['right_c'] / tot['den_c']) if tot['den_c'] else None,
                         x: r6(tot['right_x'] / tot['den_x']) if tot['den_x'] else None}}
    if boot:
        R = boot_diff([r['held_c'] for r in rows], [r['ref'] for r in rows], [r['held_x'] for r in rows], [r['ref'] for r in rows])
        Pr = boot_diff([r['right_c'] for r in rows], [r['den_c'] for r in rows], [r['right_x'] for r in rows], [r['den_x'] for r in rows])
        out['recall_diff'] = fmt(R)
        out['precision_diff'] = fmt(Pr)
    return out, rows


def mh_sign(P, papers, view='as_printed'):
    """Secondary: papers holding a value not right under the measured-here rule, CatLog against the plain reading."""
    rows = [paper_stats(P, p, 'catlog_vs_plain', 'measured_here', view) for p in papers]
    a = sum(1 for r in rows if r['notright_mh_c'] and not r['notright_mh_x'])
    b = sum(1 for r in rows if r['notright_mh_x'] and not r['notright_mh_c'])
    return {'papers': len(papers), 'misprints': view, 'catlog': sum(r['notright_mh_c'] for r in rows),
            'plain': sum(r['notright_mh_x'] for r in rows), 'only_catlog': a, 'only_plain': b, 'sign_test_p': sign_p(a, b)}


# ----------------------------------------------------------------------------------------------------- people's endpoints
def endpoint5(P, census, page, marks):
    cnt = defaultdict(Counter)
    for p in census:
        for s in P[p]['key']['order'].values():
            for pos, (verdict, _) in marks[p][s].items():
                st = P[p]['status'][s][pos]
                if st == 'agreed':
                    cnt[(page[p], s, verdict)]['agreed (not judged)'] += 1
                    continue
                cnt[(page[p], s, verdict)][st] += 1

    def summ(C):
        n_all = sum(C[v] for v in NINE)
        left = {'repeat': C[V_REP], 'cannot_decide': C[V_CD]}
        n = n_all - C[V_REP] - C[V_CD]
        nr = sum(C[v] for v in (V_OTHER, V_CORR, V_NTM, V_NF))       # not right under the primary rule
        wn = sum(C[v] for v in WRONG)
        return {'judged_values_matched': n_all, 'left_out': left, 'n': n,
                'agree_judge_right': n - nr, 'agreement': r6((n - nr) / n) if n else None,
                'agreement_wilson95': [r6(t) for t in wilson(n - nr, n)],
                'not_right': nr, 'not_right_share': r6(nr / n) if n else None, 'not_right_wilson95': [r6(t) for t in wilson(nr, n)],
                'wrong_number': wn, 'wrong_number_share': r6(wn / n) if n else None, 'wrong_number_wilson95': [r6(t) for t in wilson(wn, n)]}
    out = {'confirmed': {}, 'not found or wrong': {}}
    for verdict in out:
        groups = {}
        for pg in ('present', 'older', 'all'):
            for s in SRCS + ('all',):
                C = Counter()
                for (a, b, c), v in cnt.items():
                    if c == verdict and (pg == 'all' or a == pg) and (s == 'all' or b == s):
                        C.update(v)
                groups[f'{pg}|{s}'] = {'summary': summ(C), 'table': {k: C[k] for k in NINE + ('agreed (not judged)',) if C[k]}}
        out[verdict] = groups
    return out


def endpoint7(P, papers, dec, marks_all, comp, ref_filter, src_only=None):
    """Share of the confirmed values (older page) each source holds; CatLog minus the other with the bootstrap."""
    x = COMPS[comp][0]
    rows = []
    for p in papers:
        refs = [d for d in dec.get(p, []) if d['verdict'] == 'confirmed' and ref_filter(d)]
        rset = {d['ref'] for d in refs}
        if src_only is None:
            mk = marks_all[p]
            hc = sum(1 for pos, (v, r) in mk['catlog'].items() if r in rset)
            hx = sum(1 for pos, (v, r) in mk[x].items() if r in rset)
        else:
            rr = [(d['ref'], d['metric'], d['value']) for d in refs]
            L = P[p]['L']
            sc, sx, _ = scope(P, p, comp)
            hc = len(hold(rr, [(i, L['catlog'][i]['metric'], L['catlog'][i]['value']) for i in sc]))
            hx = len(hold(rr, [(j, L[x][j]['metric'], L[x][j]['value']) for j in sx]))
        rows.append((len(refs), hc, hx))
    n = sum(r[0] for r in rows)
    hc = sum(r[1] for r in rows)
    hx = sum(r[2] for r in rows)
    R = fmt(boot_diff([r[1] for r in rows], [r[0] for r in rows], [r[2] for r in rows], [r[0] for r in rows]))
    return {'papers': len(papers), 'papers_with_confirmed_values': sum(1 for r in rows if r[0]), 'confirmed_values': n,
            'held': {'catlog': hc, x: hx}, 'share': {'catlog': r6(hc / n) if n else None, x: r6(hx / n) if n else None},
            'diff': R['diff'], 'ci95': R['ci95'], 'excludes_zero': R['excludes_zero']}


# --------------------------------------------------------------------------------------------------------- second agent
def class_primary(v):
    if v in (V_RIGHT, V_ASPR, V_CRED):
        return 'right'
    if v in WRONG:
        return 'wrong number'
    if v == V_CORR:
        return 'misprint, corrected'
    if v == V_REP:
        return 'repeat'
    return 'cannot decide'


def second_agent(P, census):
    pairs = []
    papers = 0
    for p in census:
        V1, V2 = P[p]['v1'], P[p]['v2']
        if not V2:
            continue
        papers += 1
        for i, v2 in V2.items():
            if i in V1:
                pairs.append((V1[i], v2))
    n = len(pairs)
    same = sum(1 for a, b in pairs if a == b)
    same_c = sum(1 for a, b in pairs if class_primary(a) == class_primary(b))
    same_r = sum(1 for a, b in pairs if (class_primary(a) == 'right') == (class_primary(b) == 'right'))
    # Cohen's kappa on the nine verdicts
    c1, c2 = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(c1[v] * c2[v] for v in NINE) / (n * n) if n else 0
    kappa = (same / n - pe) / (1 - pe) if n and pe < 1 else None
    conf = Counter(f'{a} | {b}' for a, b in pairs if a != b)
    return {'papers': papers, 'values': n, 'same_verdict': same, 'same_verdict_share': r6(same / n) if n else None,
            'cohen_kappa_nine': r6(kappa), 'same_primary_class': same_c, 'same_primary_class_share': r6(same_c / n) if n else None,
            'same_right_or_not': same_r, 'same_right_or_not_share': r6(same_r / n) if n else None,
            'disagreements_first_then_second': dict(conf.most_common())}


# ------------------------------------------------------------------------------------------------ broad test agreement
def broad_agreement(P, census):
    key = json.loads((BROAD / 'key.json').read_text())
    both = [p for p in census if p in key]
    c = Counter()
    conf = Counter()
    per_src = defaultdict(Counter)
    for p in both:
        bk = key[p]
        if not bk.get('parts'):
            c['broad_paper_with_nothing_judged'] += 1
            continue
        bv, bt = {}, {}
        for t, ch in bk['parts']:
            T = json.loads((BROAD / 'judged' / p / t).read_text())
            for l, s in bk['order'].items():
                for y in T['reading_' + l]:
                    if y['judge']:
                        bt[y['id']] = (s, y)
            d = json.loads((BROAD / 'judged' / p / ch).read_text())
            for x in d['verdicts']:
                bv[x['id']] = x['verdict']
        # this test's judged values of the same source, by what the judge was shown
        mine = defaultdict(list)
        k = P[p]['key']
        for s in ('catlog', 'enzyextract'):
            if s not in k['order'].values():
                continue
            for pos, st in P[p]['status'][s].items():
                if st in (None, 'agreed'):
                    continue
                v = P[p]['L'][s][pos]
                mine[(s, v['metric'], v['cell'], v['enzyme'], v['substrate'], v['variant'])].append((pos, st, v['value']))
        for i, (s, y) in bt.items():
            if i not in bv:
                continue
            kk = (s, y['metric'], y['cell_as_this_reading_wrote_it'], y['enzyme'], y['substrate'], y['variant'])
            hits = mine.get(kk, [])
            if len(hits) != 1:
                c['broad_value_not_judged_here' if not hits else 'broad_value_ambiguous_here'] += 1
                continue
            pos, st, val = hits[0]
            if abs(val - y['value_in_catalog_units']) > 1e-9 * max(1, abs(val)):
                c['same_value_other_number_here (F5)'] += 1
            c['values_compared'] += 1
            per_src[s]['values'] += 1
            if st == bv[i]:
                c['same_verdict'] += 1
                per_src[s]['same_verdict'] += 1
            else:
                conf[f'{bv[i]} | {st}'] += 1
            if class_primary(st) == class_primary(bv[i]):
                c['same_primary_class'] += 1
                per_src[s]['same_primary_class'] += 1
    n = c['values_compared']
    return {'papers_in_both': len(both), 'counts': dict(c), 'same_verdict_share': r6(c['same_verdict'] / n) if n else None,
            'same_primary_class_share': r6(c['same_primary_class'] / n) if n else None, 'by_source': {s: dict(v) for s, v in per_src.items()},
            'disagreements_broad_then_here': dict(conf.most_common())}


# ------------------------------------------------------------------------------- added after opening results_set.json
def wrong_values(P, papers, comp, marks=None, keep=()):
    """Values judged a wrong number in a comparison's scope (a person's confirmation removes one)."""
    x = COMPS[comp][0]
    nc = nx = 0
    for p in papers:
        sc, sx, _ = scope(P, p, comp)
        for s, pos, n in (('catlog', sc, 'c'), (x, sx, 'x')):
            for i in pos:
                st = P[p]['status'][s][i]
                if marks is not None and i in marks[p][s] and st not in keep:
                    st = PERSON_OK if marks[p][s][i][0] == 'confirmed' else PERSON_BAD
                if is_wrong(st, 'as_printed'):
                    if n == 'c':
                        nc += 1
                    else:
                        nx += 1
    return {'catlog': nc, x: nx}


def boot_order_statistics(rows, B=B_BOOT, seed=SEED):
    """The other bootstrap: random.Random(seed), one randrange(n) per draw, B resamples, sorted, the 250th and the
    9,749th of the differences (0-based), papers in the order given."""
    rr = random.Random(seed)
    n = len(rows)
    ds = []
    for _ in range(B):
        s0 = s1 = s2 = 0
        for _ in range(n):
            a, b, c = rows[rr.randrange(n)]
            s0 += a
            s1 += b
            s2 += c
        ds.append(s1 / s0 - s2 / s0)
    ds.sort()
    return [r6(ds[int(0.025 * B)]), r6(ds[int(0.975 * B) - 1])]


def after_comparison(P, census, three, pages, key, dec, marks, crow, page):
    """Numbers results_set.json reports that this recount had not computed, and the two reconciliations its
    comparison called for. Nothing in it changes a number written before."""
    A = {'note': 'computed after results_set.json was opened; every number outside this block is as it was before'}
    # 1. kcat, Km and kcat/Km apart under every rule and view, and the counts of values judged a wrong number
    per = {}
    for rule in RULES:
        for view in VIEWS:
            for m in METRICS:
                for comp in COMPS:
                    e = endpoint_set(P, census if comp == 'catlog_vs_plain' else three, comp, rule, view, metric=m)[0]
                    per[f'{rule}|{view}|{m}|{comp}'] = {k: e[k] for k in ('papers', 'wrong_number_papers', 'totals', 'recall', 'precision',
                                                                           'recall_diff', 'precision_diff')}
    A['by_metric_every_rule'] = per
    wv = {}
    for comp in COMPS:
        papers = census if comp == 'catlog_vs_plain' else three
        wv[f'all|{comp}'] = wrong_values(P, papers, comp)
        for m in METRICS:
            sub = {s: 0 for s in ('catlog', COMPS[comp][0])}
            for p in papers:
                sc, sx, _ = scope(P, p, comp)
                for s, pos in (('catlog', sc), (COMPS[comp][0], sx)):
                    sub[s] += sum(1 for i in pos if P[p]['L'][s][i]['metric'] == m and is_wrong(P[p]['status'][s][i], 'as_printed'))
            wv[f'{m}|{comp}'] = sub
        for pg, v in pages.items():
            pp = [p for p in v if comp == 'catlog_vs_plain' or key[p]['covered']]
            wv[f'page {pg}|{comp}'] = wrong_values(P, pp, comp)
            wv[f'person decides, page {pg}|{comp}'] = wrong_values(P, pp, comp, marks)
        wv[f'person decides, both pages|{comp}'] = wrong_values(P, papers, comp, marks)
    A['values_judged_a_wrong_number'] = wv
    # 2. agreement on "a wrong number or not" (second agent; the broad test)
    pairs = [(P[p]['v1'][i], v2) for p in census for i, v2 in P[p]['v2'].items() if i in P[p]['v1']]
    A['second_agent_same_wrong_number_or_not'] = sum(1 for a, b in pairs if (a in WRONG) == (b in WRONG))
    bk = json.loads((BROAD / 'key.json').read_text())
    same = n = 0
    for p in census:
        if p not in bk or not bk[p].get('parts'):
            continue
        bv, bt = {}, {}
        for t, ch in bk[p]['parts']:
            T = json.loads((BROAD / 'judged' / p / t).read_text())
            for l, s in bk[p]['order'].items():
                for y in T['reading_' + l]:
                    if y['judge']:
                        bt[y['id']] = (s, y)
            for x in json.loads((BROAD / 'judged' / p / ch).read_text())['verdicts']:
                bv[x['id']] = x['verdict']
        mine = defaultdict(list)
        for s in ('catlog', 'enzyextract'):
            if s in P[p]['key']['order'].values():
                for pos, st in P[p]['status'][s].items():
                    if st not in (None, 'agreed'):
                        v = P[p]['L'][s][pos]
                        mine[(s, v['metric'], v['cell'], v['enzyme'], v['substrate'], v['variant'])].append(st)
        for i, (s, y) in bt.items():
            hits = mine.get((s, y['metric'], y['cell_as_this_reading_wrote_it'], y['enzyme'], y['substrate'], y['variant']), [])
            if i in bv and len(hits) == 1:
                n += 1
                same += (hits[0] in WRONG) == (bv[i] in WRONG)
    A['broad_test_same_wrong_number_or_not'] = {'values': n, 'same': same}
    # 3. endpoint 5 and endpoint 6 under the reading results_set.json matches: a decided CatLog row that the list
    #    dropped as an exact repeat is held by the CatLog value left (a decided value left after the row-id match is
    #    matched label-free to CatLog's values left), and a person's verdict on one member of a matched pair goes to
    #    the other member too
    mk = {p: {s: dict(v) for s, v in marks[p].items()} for p in census}
    for p in census:
        if page[p] != 'present':
            continue
        D = dec.get(p, [])
        used = {r for _, (v, r) in mk[p]['catlog'].items()}
        rest = [(d['ref'], d['metric'], d['value']) for d in D if d['ref'] not in used]
        L = P[p]['L']['catlog']
        free = [(i, v['metric'], v['value']) for i, v in enumerate(L) if i not in mk[p]['catlog']]
        for a, b in hold(rest, free).items():
            mk[p]['catlog'][b] = (D[a]['verdict'], a)
    e5 = endpoint5(P, census, page, mk)
    A['endpoint_5_their_reading'] = {g: x['summary'] for g, x in e5['confirmed'].items()}
    A['endpoint_5_their_reading_extra_catlog_values'] = sorted(
        [p, P[p]['L']['catlog'][i]['id'], P[p]['status']['catlog'][i]] for p in census for i in mk[p]['catlog']
        if i not in marks[p]['catlog'] and P[p]['status']['catlog'][i] != 'agreed')
    mk2 = {p: {s: dict(v) for s, v in mk[p].items()} for p in census}
    spread = []
    for p in census:
        k = P[p]['key']
        for s, pk in (('plain', 'pairs_cp'), ('enzyextract', 'pairs_ce')):
            if s not in k['order'].values():
                continue
            for a, b in k[pk]:
                if a in mk2[p]['catlog'] and b not in mk2[p][s]:
                    mk2[p][s][b] = mk2[p]['catlog'][a]
                    if P[p]['status'][s][b] not in ('agreed', V_RIGHT, V_ASPR, V_CRED):
                        spread.append([p, s, b, P[p]['status'][s][b]])
                elif b in mk2[p][s] and a not in mk2[p]['catlog']:
                    mk2[p]['catlog'][a] = mk2[p][s][b]
                    if P[p]['status']['catlog'][a] not in ('agreed', V_RIGHT, V_ASPR, V_CRED):
                        spread.append([p, 'catlog', a, P[p]['status']['catlog'][a]])
    A['endpoint_6_their_reading_values_whose_verdict_changes'] = spread
    e6 = {}
    for pg, v in list(pages.items()) + [('both_pages', census)]:
        for comp in COMPS:
            e = endpoint_set(P, [p for p in v if comp == 'catlog_vs_plain' or key[p]['covered']], comp, marks=mk2)[0]
            e6[f'{pg}|{comp}'] = {kk: e[kk] for kk in ('papers', 'wrong_number_papers', 'totals', 'recall', 'precision', 'recall_diff', 'precision_diff')}
    A['endpoint_6_their_reading'] = e6
    # 4. endpoint 7 with the other bootstrap, on the papers holding a confirmed value
    rows = {}
    for p in pages['older']:
        D = [d for d in dec.get(p, []) if d['verdict'] == 'confirmed']
        if not D:
            continue
        rs = {d['ref'] for d in D}
        rk = {d['ref'] for d in D if d['has_kcat']}
        h = {s: {r for _, (v, r) in marks[p][s].items()} for s in SRCS}
        rows[p] = {'cp': (len(rs), len(h['catlog'] & rs), len(h['plain'] & rs)),
                   'cek': (len(rk), len(h['catlog'] & rk), len(h['enzyextract'] & rk)),
                   'cea': (len(rs), len(h['catlog'] & rs), len(h['enzyextract'] & rs)), 'covered': key[p]['covered']}
    order = sorted(rows, key=pkey)
    A['endpoint_7_other_bootstrap'] = {
        'how': boot_order_statistics.__doc__.strip(),
        'catlog_minus_plain': {'papers': len(order), 'ci95': boot_order_statistics([rows[p]['cp'] for p in order])},
        'catlog_minus_enzyextract_kcat_records': {'papers': sum(1 for p in order if rows[p]['covered']),
                                                   'ci95': boot_order_statistics([rows[p]['cek'] for p in order if rows[p]['covered']])},
        'catlog_minus_enzyextract_all_confirmed': {'papers': sum(1 for p in order if rows[p]['covered']),
                                                    'ci95': boot_order_statistics([rows[p]['cea'] for p in order if rows[p]['covered']])}}
    # and this recount's own bootstrap on those same papers (so the paper set and the method are seen apart)
    A['endpoint_7_own_bootstrap_on_papers_with_a_confirmed_value'] = {
        'catlog_minus_plain': fmt(boot_diff(*zip(*[(rows[p]['cp'][1], rows[p]['cp'][0], rows[p]['cp'][2], rows[p]['cp'][0]) for p in order]))),
        'catlog_minus_enzyextract_kcat_records': fmt(boot_diff(*zip(*[(rows[p]['cek'][1], rows[p]['cek'][0], rows[p]['cek'][2], rows[p]['cek'][0]) for p in order if rows[p]['covered']]))),
        'catlog_minus_enzyextract_all_confirmed': fmt(boot_diff(*zip(*[(rows[p]['cea'][1], rows[p]['cea'][0], rows[p]['cea'][2], rows[p]['cea'][0]) for p in order if rows[p]['covered']])))}
    return A


# --------------------------------------------------------------------------------------------------------------- main
def main():
    checks = {}
    arms, sample, key, census = load_census(checks)
    page = arms['page']
    crow = catalog_rows(set(arms['papers']))
    P = build_papers(key, census, checks, crow)
    check_key(P, census, checks)
    load_verdicts(P, census, checks)
    three = [p for p in census if key[p]['covered']]
    pages = {pg: [p for p in census if page[p] == pg] for pg in ('present', 'older')}
    out = {'what': 'recount (b) of the three-way test, PLAN.md; numbers from the inputs with this folder\'s code',
           'bootstrap': {'B': B_BOOT, 'seed': SEED, 'rng': 'numpy.random.default_rng(20261031).integers(0, n, size=(10000, n)), '
                         'one call per bootstrap, row b = resample b, papers in PMID order (numeric, stand-in ids last); '
                         'percentile interval, numpy.nanpercentile [2.5, 97.5], linear'},
           'checks': checks}
    out['census'] = {'papers_in_the_set': len(arms['papers']), 'with_a_plain_reading': len(census),
                     'without': checks['without_a_plain_reading'], 'three_way': len(three), 'two_way': len(census) - len(three),
                     'by_page': {pg: len(v) for pg, v in pages.items()},
                     'three_way_by_page': {pg: sum(1 for p in v if key[p]['covered']) for pg, v in pages.items()},
                     'papers_with_values_to_judge': sum(1 for p in census if key[p]['parts']),
                     'judge_sessions_first_agent': sum(len(key[p]['parts']) for p in census),
                     'papers_catlog_vs_plain': census, 'papers_catlog_vs_enzyextract': three}
    judged = sorted((p for p in census if key[p]['parts']), key=pkey)
    seeded = sorted(random.Random('three_way:second').sample(judged, max(1, round(0.10 * len(judged)))), key=pkey)
    checks['second_agent_papers_are_the_seeded_10pct'] = seeded == sorted((p for p in census if P[p]['v2']), key=pkey)
    # values and verdicts per source
    vc = {}
    for s in SRCS:
        C = Counter()
        n = j = 0
        for p in census:
            if s not in key[p]['order'].values():
                continue
            st = P[p]['status'][s]
            n += len(st)
            for v in st.values():
                if v != 'agreed':
                    j += 1
                    C[v] += 1
        vc[s] = {'values': n, 'judged': j, 'verdicts': {v: C[v] for v in NINE}}
    # verdict counts in the CE scope, and on the three-way papers for plain (side by side)
    sc_counts = {}
    for comp in COMPS:
        x = COMPS[comp][0]
        papers = census if comp == 'catlog_vs_plain' else three
        for s, side in (('catlog', 0), (x, 1)):
            C = Counter()
            n = 0
            for p in papers:
                sc, sx, _ = scope(P, p, comp)
                pos = sc if side == 0 else sx
                n += len(pos)
                for i in pos:
                    C[P[p]['status'][s][i]] += 1
            sc_counts[f'{comp}|{s}'] = {'values_in_scope': n, 'agreed': C['agreed'], 'verdicts': {v: C[v] for v in NINE}}
    out['values_and_verdicts'] = {'all_values': vc, 'in_each_comparison_scope': sc_counts}

    # ---- endpoints 1-4 (primary) on the census
    E = {}
    e_cp, rows_cp = endpoint_set(P, census, 'catlog_vs_plain')
    e_ce, rows_ce = endpoint_set(P, three, 'catlog_vs_enzyextract')
    E['endpoint_1_wrong_number_papers_catlog_vs_plain'] = e_cp['wrong_number_papers'] | {'papers': len(census)}
    E['endpoint_2_wrong_number_papers_catlog_vs_enzyextract'] = e_ce['wrong_number_papers'] | {'papers': len(three)}
    E['endpoint_3_catlog_minus_plain'] = {k: e_cp[k] for k in ('papers', 'totals', 'recall', 'precision', 'recall_diff', 'precision_diff')}
    E['endpoint_4_catlog_minus_enzyextract'] = {k: e_ce[k] for k in ('papers', 'totals', 'recall', 'precision', 'recall_diff', 'precision_diff')}
    out['primary'] = E

    # ---- secondary: rules and views, metrics, pages, the other reading of a misprint as a wrong number
    S = {}
    for rule in RULES:
        for view in VIEWS:
            S[f'{rule}|{view}'] = {comp: endpoint_set(P, census if comp == 'catlog_vs_plain' else three, comp, rule, view)[0] for comp in COMPS}
    S_alt = {view: {comp: endpoint_set(P, census if comp == 'catlog_vs_plain' else three, comp, 'printed_here', view, alt_wrong=True, boot=False)[0]['wrong_number_papers']
                    for comp in COMPS} for view in VIEWS}
    S_metric = {m: {comp: endpoint_set(P, census if comp == 'catlog_vs_plain' else three, comp, metric=m)[0] for comp in COMPS} for m in METRICS}
    S_page = {pg: {comp: endpoint_set(P, [p for p in v if comp == 'catlog_vs_plain' or key[p]['covered']], comp)[0] for comp in COMPS}
              for pg, v in pages.items()}
    S_mh = {view: mh_sign(P, census, view) for view in VIEWS}
    # plain against EnzyExtract, side by side, on the three-way papers (each in its own comparison with CatLog)
    side = {'papers': len(three)}
    pw = [paper_stats(P, p, 'catlog_vs_plain') for p in three]
    ew = [paper_stats(P, p, 'catlog_vs_enzyextract') for p in three]
    a = sum(1 for u, v in zip(pw, ew) if u['wrong_x'] and not v['wrong_x'])
    b = sum(1 for u, v in zip(pw, ew) if v['wrong_x'] and not u['wrong_x'])
    side['wrong_number_papers'] = {'plain (all its values)': sum(u['wrong_x'] for u in pw), 'enzyextract (its scope)': sum(v['wrong_x'] for v in ew),
                                   'both': sum(1 for u, v in zip(pw, ew) if u['wrong_x'] and v['wrong_x']), 'only_plain': a, 'only_enzyextract': b,
                                   'sign_test_p': sign_p(a, b)}
    side['catlog_wrong_number_papers_on_these'] = {'all its values': sum(u['wrong_c'] for u in pw), 'its enzyextract scope': sum(v['wrong_c'] for v in ew)}
    side['precision_primary'] = {'plain': r6(sum(u['right_x'] for u in pw) / sum(u['den_x'] for u in pw)),
                                 'enzyextract': r6(sum(v['right_x'] for v in ew) / sum(v['den_x'] for v in ew)),
                                 'catlog (all its values)': r6(sum(u['right_c'] for u in pw) / sum(u['den_c'] for u in pw)),
                                 'catlog (enzyextract scope)': r6(sum(v['right_c'] for v in ew) / sum(v['den_c'] for v in ew))}
    side['recall_primary_in_each_comparison'] = {'plain vs catlog': r6(sum(u['held_x'] for u in pw) / sum(u['ref'] for u in pw)),
                                                 'catlog vs plain': r6(sum(u['held_c'] for u in pw) / sum(u['ref'] for u in pw)),
                                                 'enzyextract vs catlog': r6(sum(v['held_x'] for v in ew) / sum(v['ref'] for v in ew)),
                                                 'catlog vs enzyextract': r6(sum(v['held_c'] for v in ew) / sum(v['ref'] for v in ew))}
    out['secondary'] = {'rules_and_views': S, 'misprint_not_following_the_view_as_a_wrong_number': S_alt, 'by_metric': S_metric,
                        'by_page': S_page, 'not_right_under_measured_here_sign_test': S_mh, 'plain_vs_enzyextract_side_by_side': side,
                        'second_agent': second_agent(P, census)}
    try:
        out['secondary']['broad_test_agreement'] = broad_agreement(P, census)
    except Exception as e:  # noqa: BLE001
        out['secondary']['broad_test_agreement'] = {'error': repr(e)}

    # ---- people
    dec = people(crow, arms['papers'], census, page, checks)
    marks = person_marks(P, census, page, dec)
    out['people'] = {'decided_values': checks['people_decided_values'], 'decisions': checks['people']}
    out['people']['endpoint_5'] = endpoint5(P, census, page, marks)
    E6 = {}
    for pg, v in pages.items():
        E6[pg] = {comp: endpoint_set(P, [p for p in v if comp == 'catlog_vs_plain' or key[p]['covered']], comp, marks=marks)[0] for comp in COMPS}
    E6['both_pages'] = {comp: endpoint_set(P, census if comp == 'catlog_vs_plain' else three, comp, marks=marks)[0] for comp in COMPS}
    out['people']['endpoint_6'] = E6
    older = pages['older']
    older3 = [p for p in older if key[p]['covered']]
    E7 = {'catlog_minus_plain_all_confirmed': endpoint7(P, older, dec, marks, 'catlog_vs_plain', lambda d: True),
          'catlog_minus_enzyextract_confirmed_of_records_with_a_kcat': endpoint7(P, older3, dec, marks, 'catlog_vs_enzyextract', lambda d: d['has_kcat']),
          'secondary_catlog_minus_enzyextract_all_confirmed': endpoint7(P, older3, dec, marks, 'catlog_vs_enzyextract', lambda d: True),
          'other_reading_enzyextract_scope_on_the_sources_too': endpoint7(P, older3, dec, marks, 'catlog_vs_enzyextract', lambda d: d['has_kcat'], src_only=True)}
    # confirmed values on the older page that none of the sources holds
    none_held = Counter()
    for p in older:
        refs = [d for d in dec.get(p, []) if d['verdict'] == 'confirmed']
        held = set()
        for s in P[p]['key']['order'].values():
            held |= {r for _, (_, r) in marks[p][s].items()}
        tag = 'three_way' if key[p]['covered'] else 'two_way'
        none_held[f'{tag}_confirmed'] += len(refs)
        none_held[f'{tag}_held_by_none'] += sum(1 for d in refs if d['ref'] not in held)
    E7['confirmed_held_by_none'] = dict(none_held)
    out['people']['endpoint_7'] = E7
    # sensitivity of the people's matching: tolerance of the larger, absolute distance, judged values only
    sens = {}
    for name, kw in (('tolerance_of_the_larger', {'tol': 'larger'}), ('absolute_distance', {'dist': 'absolute'}),
                     ('ties_to_the_later_source_value', {'tie': 'reverse'})):
        mk = person_marks(P, census, page, dec, **kw)
        e5 = endpoint5(P, census, page, mk)
        e6 = {}
        for pg, v in pages.items():
            for comp in COMPS:
                e = endpoint_set(P, [p for p in v if comp == 'catlog_vs_plain' or key[p]['covered']], comp, marks=mk)[0]
                e6[f'{pg}|{comp}'] = {'wrong_number_papers': e['wrong_number_papers'], 'recall': e['recall'], 'precision': e['precision'],
                                      'recall_diff': e['recall_diff'], 'precision_diff': e['precision_diff']}
        sens[name] = {'endpoint_5_by_group': {g: x['summary'] for g, x in e5['confirmed'].items()},
                      'endpoint_6': e6,
                      'endpoint_7': {'catlog_minus_plain': endpoint7(P, older, dec, mk, 'catlog_vs_plain', lambda d: True),
                                     'catlog_minus_enzyextract': endpoint7(P, older3, dec, mk, 'catlog_vs_enzyextract', lambda d: d['has_kcat'])}}
    e6 = {}
    for pg, v in pages.items():
        for comp in COMPS:
            e = endpoint_set(P, [p for p in v if comp == 'catlog_vs_plain' or key[p]['covered']], comp, marks=marks, keep=(V_REP, V_CD))[0]
            e6[f'{pg}|{comp}'] = {'wrong_number_papers': e['wrong_number_papers'], 'recall': e['recall'], 'precision': e['precision'],
                                  'recall_diff': e['recall_diff'], 'precision_diff': e['precision_diff']}
    sens['repeats_and_cannot_decide_keep_their_verdict'] = {'endpoint_6': e6}
    mk = person_marks(P, census, page, dec, only=lambda p, s, pos: P[p]['status'][s][pos] not in (None, 'agreed'))
    sens['judged_values_only_in_the_matching'] = {'endpoint_5_all': endpoint5(P, census, page, mk)['confirmed']['all|all']['summary']}
    out['people']['matching_sensitivity'] = sens
    # Everything above was written before results_set.json was opened (recount.json then: sha256 1feb31a0...).
    out['added_after_opening_results_set'] = after_comparison(P, census, three, pages, key, dec, marks, crow, page)
    (HERE / 'recount.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print('wrote', HERE / 'recount.json')


def compare():
    """Every number of ../run/results_set.json this recount has a counterpart for, at 6 decimals (P values to 1e-9
    relative), and the per-paper rows. Prints; writes nothing."""
    me = json.loads((HERE / 'recount.json').read_text())
    sc = json.loads((RUN / 'results_set.json').read_text())
    A = me['added_after_opening_results_set']
    rows = []

    def cmp(group, label, a, b, kind='num'):
        if isinstance(b, float) and kind == 'p':
            ok = a is not None and abs(a - b) <= 1e-9 * abs(b)
        elif isinstance(b, float):
            ok = a is not None and abs(a - round(b, 6)) < 1e-12
        else:
            ok = a == b
        rows.append((group, label, a, b, ok))
    RV = {'printed_here (primary)': 'printed_here|as_printed', 'measured_here': 'measured_here|as_printed',
          'printed_here, misprint corrected': 'printed_here|corrected', 'measured_here, misprint corrected': 'measured_here|corrected'}

    def block(group, lab, mine, theirs, comp, wv=None):
        x = COMPS[comp][0]
        cmp(group, lab + ' papers', mine['papers'], theirs['papers'])
        w, tw = mine['wrong_number_papers'], theirs['papers_with_a_wrong_number']
        for k in ('catlog', x, 'only_catlog', 'only_' + x):
            cmp(group, lab + ' wrong-number papers ' + k, w[k], tw[k])
        cmp(group, lab + ' sign test P', w['sign_test_p'], tw['sign_test_p'], 'p')
        for stat in ('recall', 'precision'):
            cmp(group, lab + f' {stat} CatLog', mine[stat]['catlog'], theirs[stat]['x'])
            cmp(group, lab + f' {stat} {x}', mine[stat][x], theirs[stat]['y'])
            d = mine[stat + '_diff']
            cmp(group, lab + f' {stat} diff', d['diff'], theirs[stat]['diff'])
            cmp(group, lab + f' {stat} lo', d['ci95'][0], theirs[stat]['lo'])
            cmp(group, lab + f' {stat} hi', d['ci95'][1], theirs[stat]['hi'])
        t, tt = mine['totals'], theirs['totals']
        for a, b in (('ref', 'ref'), ('held_c', 'x_held'), ('den_c', 'x_n'), ('held_x', 'y_held'), ('den_x', 'y_n')):
            cmp(group, lab + f' totals {b}', t[a], tt[b])
        if wv is not None:
            cmp(group, lab + ' values judged a wrong number, CatLog', wv['catlog'], tt['x_wrong_numbers'])
            cmp(group, lab + f' values judged a wrong number, {x}', wv[x], tt['y_wrong_numbers'])
    cmp('census', 'papers scored', me['census']['with_a_plain_reading'], sc['papers_scored'])
    cmp('census', 'papers listed', me['census']['with_a_plain_reading'], sc['papers_listed'])
    cmp('census', 'three-way papers', me['census']['three_way'], sc['papers_three_way'])
    for s in SRCS:
        for v, n in me['values_and_verdicts']['all_values'][s]['verdicts'].items():
            cmp('verdict counts', f'{s} {v}', n, sc['verdicts'][s].get(v, 0))
    for rn, mk in RV.items():
        for comp in COMPS:
            grp = 'endpoints 1-4 (primary)' if mk == 'printed_here|as_printed' else 'secondary: rules and views'
            block(grp, f'[{mk}] {comp}', me['secondary']['rules_and_views'][mk][comp], sc['rules'][rn][comp]['all'], comp,
                  A['values_judged_a_wrong_number'][f'all|{comp}'])
            for m in METRICS:
                mine = me['secondary']['by_metric'][m][comp] if mk == 'printed_here|as_printed' else A['by_metric_every_rule'][f'{mk}|{m}|{comp}']
                block('secondary: metrics' + ('' if mk == 'printed_here|as_printed' else ', other rules (added after)'), f'[{mk}] {comp} {m}',
                      mine, sc['rules'][rn][comp][m], comp, A['values_judged_a_wrong_number'][f'{m}|{comp}'])
    for pg in ('present', 'older'):
        for comp in COMPS:
            block('secondary: pages', f'[page {pg}] {comp}', me['secondary']['by_page'][pg][comp], sc['by_page'][pg][comp]['all'], comp,
                  A['values_judged_a_wrong_number'][f'page {pg}|{comp}'])
    m, t = me['secondary']['not_right_under_measured_here_sign_test']['as_printed'], sc['not_right_under_measured_here_catlog_vs_plain']
    for k in ('only_plain', 'only_catlog'):
        cmp('secondary: measured-here sign test', k, m[k], t[k])
    cmp('secondary: measured-here sign test', 'P', m['sign_test_p'], t['sign_test_p'], 'p')
    cmp('secondary: second agent', 'values', me['secondary']['second_agent']['values'], sc['second_agent']['values'])
    cmp('secondary: second agent', 'same verdict', me['secondary']['second_agent']['same_verdict'], sc['second_agent']['same_verdict'])
    cmp('secondary: second agent', 'same wrong number or not (added after)', A['second_agent_same_wrong_number_or_not'],
        sc['second_agent']['same_wrong_number_or_not'])
    ba = me['secondary']['broad_test_agreement']
    cmp('secondary: broad test', 'values', ba['counts']['values_compared'], sc['broad_test_agreement']['values'])
    cmp('secondary: broad test', 'same verdict', ba['counts']['same_verdict'], sc['broad_test_agreement']['same_verdict'])
    cmp('secondary: broad test', 'same wrong number or not (added after)', A['broad_test_same_wrong_number_or_not']['same'],
        sc['broad_test_agreement']['same_wrong_number_or_not'])
    cmp('people', 'decided present confirmed', me['people']['decided_values']['present|confirmed'], sc['people_decided_values']['present']['confirmed'])
    cmp('people', 'decided older confirmed', me['people']['decided_values']['older|confirmed'], sc['people_decided_values']['older']['confirmed'])

    def e5(group, E5, tag=''):
        for pg, spg in (('present', 'present'), ('older', 'older'), ('all', 'both')):
            s, t = E5[f'{pg}|all'], sc['judge_and_person'][spg]
            L = spg + tag
            cmp(group, f'E5 {L} n', s['n'], t['of'])
            cmp(group, f'E5 {L} agree', s['agree_judge_right'], t['agree'])
            cmp(group, f'E5 {L} agreement', s['agreement'], t['share'])
            cmp(group, f'E5 {L} agreement Wilson lo', s['agreement_wilson95'][0], t['wilson95'][0])
            cmp(group, f'E5 {L} agreement Wilson hi', s['agreement_wilson95'][1], t['wilson95'][1])
            cmp(group, f'E5 {L} left out', s['left_out']['repeat'] + s['left_out']['cannot_decide'], t['left_out'])
            for mk, tk in (('not_right', 'judge_calls_a_confirmed_value_not_right'), ('wrong_number', 'judge_calls_a_confirmed_value_a_wrong_number')):
                cmp(group, f'E5 {L} {mk}', s[mk], t[tk]['values'])
                cmp(group, f'E5 {L} {mk} share', s[mk + '_share'], t[tk]['share'])
                cmp(group, f'E5 {L} {mk} Wilson lo', s[mk + '_wilson95'][0], t[tk]['wilson95'][0])
                cmp(group, f'E5 {L} {mk} Wilson hi', s[mk + '_wilson95'][1], t[tk]['wilson95'][1])
            for src in SRCS:
                s2 = E5[f'{pg}|{src}']
                cmp(group, f'E5 {L} {src} agree', s2['agree_judge_right'], t['by_source'][src]['agree'])
                cmp(group, f'E5 {L} {src} disagree', s2['not_right'], t['by_source'][src]['disagree'])
    e5('endpoint 5', {g: x['summary'] for g, x in me['people']['endpoint_5']['confirmed'].items()})
    e5('endpoint 5, their reading (added after)', A['endpoint_5_their_reading'], ' (their reading)')
    tab = {(r['page'], r['source'], r['verdict']): r['values'] for r in sc['judge_and_person']['table'] if r['person'] == 'confirmed'}
    mine_tab = {(pg, src, v): n for pg in ('present', 'older') for src in SRCS
                for v, n in me['people']['endpoint_5']['confirmed'][f'{pg}|{src}']['table'].items() if v != 'agreed (not judged)'}
    for k in sorted(set(tab) | set(mine_tab)):
        cmp('endpoint 5 table', ' '.join(k), mine_tab.get(k, 0), tab.get(k, 0))
    for pg, spg in (('present', 'present'), ('older', 'older'), ('both_pages', 'both')):
        for comp in COMPS:
            wk = f'person decides, {"both pages" if pg == "both_pages" else "page " + pg}|{comp}'
            block('endpoint 6', f'[E6 {spg}] {comp}', me['people']['endpoint_6'][pg][comp], sc['person_decides'][spg][comp]['all'], comp,
                  A['values_judged_a_wrong_number'][wk])
            block('endpoint 6, their reading (added after)', f'[E6 {spg}, their reading] {comp}', A['endpoint_6_their_reading'][f'{pg}|{comp}'],
                  sc['person_decides'][spg][comp]['all'], comp)
    E7, T7 = me['people']['endpoint_7'], sc['older_page_shares']
    a = E7['catlog_minus_plain_all_confirmed']
    cmp('endpoint 7', 'CatLog-plain papers with a confirmed value', a['papers_with_confirmed_values'], T7['papers'])
    cmp('endpoint 7', 'CatLog-plain confirmed values', a['confirmed_values'], T7['confirmed_values'])
    cmp('endpoint 7', 'CatLog-plain CatLog share', a['share']['catlog'], T7['catlog_share'])
    cmp('endpoint 7', 'CatLog-plain plain share', a['share']['plain'], T7['plain_share'])
    cmp('endpoint 7', 'CatLog-plain diff', a['diff'], T7['catlog_minus_plain']['diff'])
    cmp('endpoint 7', 'CatLog-plain lo', a['ci95'][0], T7['catlog_minus_plain']['ci95'][0])
    cmp('endpoint 7', 'CatLog-plain hi', a['ci95'][1], T7['catlog_minus_plain']['ci95'][1])
    nh = E7['confirmed_held_by_none']
    cmp('endpoint 7', 'confirmed values no source holds', nh['two_way_held_by_none'] + nh['three_way_held_by_none'], T7['none_of_the_three_holds'])
    o = A['endpoint_7_other_bootstrap']['catlog_minus_plain']
    cmp('endpoint 7, their bootstrap (added after)', 'CatLog-plain papers', o['papers'], T7['papers'])
    cmp('endpoint 7, their bootstrap (added after)', 'CatLog-plain lo', o['ci95'][0], T7['catlog_minus_plain']['ci95'][0])
    cmp('endpoint 7, their bootstrap (added after)', 'CatLog-plain hi', o['ci95'][1], T7['catlog_minus_plain']['ci95'][1])
    for mk, tk, ok in (('catlog_minus_enzyextract_confirmed_of_records_with_a_kcat', 'three_way_kcat_records', 'catlog_minus_enzyextract_kcat_records'),
                       ('secondary_catlog_minus_enzyextract_all_confirmed', 'three_way_all_confirmed', 'catlog_minus_enzyextract_all_confirmed')):
        a, t = E7[mk], T7[tk]
        cmp('endpoint 7', f'{tk} values', a['confirmed_values'], t['values'])
        cmp('endpoint 7', f'{tk} CatLog share', a['share']['catlog'], t['catlog_share'])
        cmp('endpoint 7', f'{tk} EnzyExtract share', a['share']['enzyextract'], t['enzyextract_share'])
        cmp('endpoint 7', f'{tk} diff', a['diff'], t['catlog_minus_enzyextract']['diff'])
        cmp('endpoint 7', f'{tk} lo', a['ci95'][0], t['catlog_minus_enzyextract']['ci95'][0])
        cmp('endpoint 7', f'{tk} hi', a['ci95'][1], t['catlog_minus_enzyextract']['ci95'][1])
        o = A['endpoint_7_other_bootstrap'][ok]
        cmp('endpoint 7, their bootstrap (added after)', f'{tk} papers', o['papers'], t['papers'])
        cmp('endpoint 7, their bootstrap (added after)', f'{tk} lo', o['ci95'][0], t['catlog_minus_enzyextract']['ci95'][0])
        cmp('endpoint 7, their bootstrap (added after)', f'{tk} hi', o['ci95'][1], t['catlog_minus_enzyextract']['ci95'][1])
    groups = {}
    for g, *_, ok in rows:
        n, k = groups.get(g, (0, 0))
        groups[g] = (n + 1, k + ok)
    for g, (n, k) in groups.items():
        print(f'{g}: {k} of {n} the same')
    print(f'all: {sum(r[-1] for r in rows)} of {len(rows)} the same')
    late = [r for r in rows if 'added after' in r[0] or 'added after' in r[1] or 'values judged a wrong number' in r[1]]
    early = [r for r in rows if r not in late]
    print(f'recounted before opening results_set.json: {sum(r[-1] for r in early)} of {len(early)} the same; '
          f'added after: {sum(r[-1] for r in late)} of {len(late)} the same')
    for g, lab, a, b, ok in rows:
        if not ok:
            print('DIFFERS |', g, '|', lab, '| recount_b', a, '| results_set', b)
    # per-paper rows
    checks = {}
    arms, sample, key, census = load_census(checks)
    crow = catalog_rows(set(arms['papers']))
    P = build_papers(key, census, checks, crow)
    load_verdicts(P, census, checks)
    page = arms['page']
    dec = people(crow, arms['papers'], census, page, checks)
    marks = person_marks(P, census, page, dec)
    tot = same = 0
    bad = []
    blocks = [(f'{rn}', sc['rules'][rn], rule, view, None) for rn, (rule, view) in
              {'printed_here (primary)': ('printed_here', 'as_printed'), 'measured_here': ('measured_here', 'as_printed'),
               'printed_here, misprint corrected': ('printed_here', 'corrected'),
               'measured_here, misprint corrected': ('measured_here', 'corrected')}.items()]
    blocks += [(f'page {pg}', sc['by_page'][pg], 'printed_here', 'as_printed', None) for pg in ('present', 'older')]
    blocks += [(f'endpoint 6 {pg}', sc['person_decides'][pg], 'printed_here', 'as_printed', marks) for pg in ('present', 'older', 'both')]
    for lab, Bk, rule, view, mk in blocks:
        for comp in COMPS:
            if 'per_paper' not in Bk[comp]['all']:
                continue
            for t in Bk[comp]['all']['per_paper']:
                p = t['pmid']
                m = paper_stats(P, p, comp, rule, view, marks=mk)
                mine = (m['ref'], m['held_c'], m['den_c'], m['held_x'], m['den_x'])
                th = (t['ref'], t['x_held'], t['x_n'], t['y_held'], t['y_n'])
                tot += 1
                same += mine == th
                if mine != th:
                    bad.append((lab, comp, p, mine, th))
    pp = sc['older_page_shares']['per_paper']
    for p, t in pp.items():
        D = [d for d in dec.get(p, []) if d['verdict'] == 'confirmed']
        rs, rk = {d['ref'] for d in D}, {d['ref'] for d in D if d['has_kcat']}
        h = {s: {r for _, (v, r) in marks[p][s].items()} for s in SRCS}
        mine = {'n': len(rs), 'n_kcat': len(rk), 'catlog_held': len(h['catlog'] & rs), 'plain_held': len(h['plain'] & rs),
                'enzyextract_held': len(h['enzyextract'] & rs), 'catlog_held_kcat': len(h['catlog'] & rk), 'plain_held_kcat': len(h['plain'] & rk),
                'enzyextract_held_kcat': len(h['enzyextract'] & rk), 'none_held': len(rs - h['catlog'] - h['plain'] - h['enzyextract']),
                'covered': key[p]['covered']}
        tot += 1
        same += all(mine[k] == t[k] for k in t)
        if not all(mine[k] == t[k] for k in t):
            bad.append(('endpoint 7', '', p, mine, t))
    print(f'per-paper rows: {same} of {tot} the same')
    for b in bad:
        print('DIFFERS (per paper) |', *b)


if __name__ == '__main__':
    compare() if sys.argv[1:] == ['compare'] else main()
