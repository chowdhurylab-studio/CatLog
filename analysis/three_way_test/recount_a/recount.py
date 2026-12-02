#!/usr/bin/env python3
"""Independent recount of the three-way test (PLAN.md), endpoints 1-7 and the secondary list.

  python3 -I -B recount.py            -> recount.json next to this file

Reads only, never writes outside this folder. Inputs:
  ../run/key.json, ../run/judged/<P>/{task*,check1*,check2*}.json, ../run/sample.json, ../arms.json, ../run/plain/<P>.json
  <the CatLog folder>/work/three_way_test_20261118/values.json.gz   (CatLog's and EnzyExtract's values,
      as build.py `values` wrote them; checked here against the tag's catalog.jsonl and the tag's export)
  git show paper-catalog-freeze-20261116:catalog.jsonl, :tools/human_review.py (CLEARED)
  <the CatLog folder>/work/paper_freeze_20261116/catlog_wide.jsonl.gz (the tag's export, sha256 checked)
  <the CatLog folder>/human_review/decisions.jsonl (sha256 checked against arms.json)
  ../../../../tools/units.py (to rebuild the plain values as build.py's plain_values does; read-only import)
Written without reading build.py's scoring code (cmd_score and what only it calls), results_set.json or any RESULTS file.
"""
import ast, gzip, hashlib, json, math, re, subprocess, sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TW = HERE.parent
RUN = TW / 'run'
WT = TW.parents[2]                                   # the worktree root
MAIN = Path('<the CatLog folder>')
TAG = 'paper-catalog-freeze-20261116'
VALUES = MAIN / 'work/three_way_test_20261118/values.json.gz'
EXPORT = MAIN / 'work/paper_freeze_20261116/catlog_wide.jsonl.gz'
EXPORT_SHA_PREFIX = 'e544a0d6'                       # PLAN.md "Sources"
DECISIONS = MAIN / 'human_review/decisions.jsonl'
METRICS = ('kcat', 'Km', 'kcat/Km')
MOLAR = {('kcat', 's^-1'), ('Km', 'mM'), ('kcat/Km', 'mM^-1 s^-1')}
B_BOOT, SEED = 10000, 20261031
Z = 1.959964

# ---------------------------------------------------------------------------------------------------------- verdicts
RIGHT_V = 'measured_here_at_this_scale'
OTHER_SCALE = 'measured_here_other_scale'
MIS_PRINTED = 'as_printed_but_misprint'
MIS_CORRECTED = 'corrected_misprint'
REPEAT = 'repeat_of_one_printed_value'
NOT_METRIC = 'not_this_metric'
CREDITED = 'credited_to_earlier_work'
NOT_FOUND = 'not_found_in_paper'
UNDECIDED = 'cannot_decide'
NINE = (RIGHT_V, OTHER_SCALE, MIS_PRINTED, MIS_CORRECTED, REPEAT, NOT_METRIC, CREDITED, NOT_FOUND, UNDECIDED)
WRONG_NUMBER = {OTHER_SCALE, NOT_METRIC, NOT_FOUND}   # PLAN.md "Verdicts and rules", endpoint 1's wording
AGREED = 'agreed'
P_RIGHT, P_WRONG = 'person:confirmed', 'person:not_found_or_wrong'

RULES = ('printed_here', 'measured_here')
VIEWS = ('as_printed', 'corrected')


def klass(status, rule='printed_here', view='as_printed'):
    """'right', 'not_right' or 'out' (left out of every count: cannot decide; a repeat under the printed-here rule)."""
    if status in (AGREED, P_RIGHT, RIGHT_V):
        return 'right'
    if status == P_WRONG:
        return 'not_right'
    if status == UNDECIDED:
        return 'out'
    if status == REPEAT:
        return 'out' if rule == 'printed_here' else 'not_right'
    if status == CREDITED:
        return 'right' if rule == 'printed_here' else 'not_right'
    if status == MIS_PRINTED:
        return 'right' if view == 'as_printed' else 'not_right'
    if status == MIS_CORRECTED:
        return 'right' if view == 'corrected' else 'not_right'
    if status in WRONG_NUMBER:
        return 'not_right'
    raise ValueError(status)


def wrong_number(status, view='as_printed', misprint_reading='A'):
    """Endpoint 1's 'wrong number'. Reading A (used): the three verdicts the plan lists, in every view. Reading B (an
    alternative, reported apart): the misprint verdict the view does not take as right counts as another scale too."""
    if status == P_WRONG:
        return True
    if status in WRONG_NUMBER:
        return True
    if misprint_reading == 'B':
        return status == (MIS_CORRECTED if view == 'as_printed' else MIS_PRINTED)
    return False


# ------------------------------------------------------------------------------------------------------------ helpers
def sha256_file(f):
    h = hashlib.sha256()
    with open(f, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def git_show(path):
    return subprocess.run(['git', '-C', str(MAIN), 'show', f'{TAG}:{path}'], capture_output=True, text=True,
                          check=True).stdout


def lab(x):                                          # the broad test's label key for exact repeats
    return re.sub(r'\s+', ' ', str(x if x is not None else '')).strip().lower()


def no_repeats(vals):                                # exact repeats: same paper, metric, value (6 sig. fig.) and labels
    seen, out = set(), []
    for v in vals:
        k = (v['pmid'], v['metric'], float(f"{v['value']:.6g}"), lab(v.get('enzyme')), lab(v.get('substrate')),
             lab(v.get('variant')))
        if k not in seen:
            seen.add(k)
            out.append(v)
    return out


def sign_p(a, b):
    """Exact two-sided sign test on a and b discordant papers (twice the smaller tail, at most 1)."""
    n = a + b
    if n == 0:
        return 1.0
    k = min(a, b)
    tail = Fraction(sum(comb(n, i) for i in range(k + 1)), 2 ** n)
    return float(min(Fraction(1), 2 * tail))


def wilson(k, n, z=Z):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def r6(x):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), 6)


# ------------------------------------------------------------------------------------------------------------- inputs
def load_units():
    sys.path.insert(0, str(WT / 'tools'))
    import units                                     # noqa: E402  (read-only; self-contained)
    return units


def plain_values(f, p, units):
    """build.py's plain_values, rebuilt: a row with no usable value or printed over a mass concentration is left out,
    then exact repeats are dropped. Positions are checked against the key's index and the judges' task files."""
    d = json.loads(Path(f).read_text())
    out, left = [], Counter()
    for k, r in enumerate(d.get('rows') or []):
        m, v = r.get('metric'), r.get('value')
        if m not in METRICS or isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            left['no usable value'] += 1
            continue
        try:
            _, u, _ = units.normalize(m, str(r.get('raw_value') or ''), str(r.get('raw_unit') or ''))
        except Exception:                            # noqa: BLE001
            u = None
        if u in units.MASS_UNIT.values():
            left['printed over a mass concentration'] += 1
            continue
        out.append({'src': 'plain', 'pmid': p, 'metric': m, 'value': float(v), 'id': f'p{k}',
                    'enzyme': str(r.get('enzyme') or ''), 'substrate': str(r.get('substrate') or ''),
                    'variant': str(r.get('variant') or '')})
    return no_repeats(out), dict(left)


def cleared_at_tag():
    src = git_show('tools/human_review.py')
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and any(getattr(t, 'id', None) == 'CLEARED' for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit('CLEARED not found')


def tag_catalog(want):
    """Every kcat, Km and kcat/Km row of catalog.jsonl at the tag for the papers in `want` (file order)."""
    rows = defaultdict(list)
    proc = subprocess.Popen(['git', '-C', str(MAIN), 'show', f'{TAG}:catalog.jsonl'], stdout=subprocess.PIPE, text=True)
    for line in proc.stdout:
        m = re.match(r'\{"pmid": "([^"]+)"', line)
        if m and m.group(1) not in want:
            continue
        r = json.loads(line)
        if r['pmid'] in want and r.get('metric') in METRICS:
            rows[r['pmid']].append(r)
    assert proc.wait() == 0
    return rows


def tag_export(want):
    """Row id -> (record id, does the record hold a kcat), from the tag's export; and the export's sha256."""
    rec, h = {}, hashlib.sha256()
    with gzip.open(EXPORT, 'rb') as f:
        for line in f:
            h.update(line)
            m = re.search(rb'"pubmed_id": "([^"]+)"', line[:400])
            if m and m.group(1).decode() in want:
                r = json.loads(line)
                k = r.get('kcat')
                has = k is not None and not isinstance(k, bool) and isinstance(float(k), float) and math.isfinite(float(k))
                for rid in r.get('row_ids') or []:
                    rec[rid] = (r['measurement_id'], has)
    return rec, h.hexdigest()


def load_inputs(log):
    arms = json.loads((TW / 'arms.json').read_text())
    S = arms['people_reviewed']
    sample = json.loads((RUN / 'sample.json').read_text())
    key = json.loads((RUN / 'key.json').read_text())
    papers_all = S['papers']
    analysed, without = set(sample['analysed']), set(sample['without_a_plain_reading'])
    assert analysed | without == set(papers_all) and not analysed & without
    assert set(key) == analysed, 'the key is not the census'
    assert set(sample['plain_failed']) == without
    census = [p for p in papers_all if p in analysed]      # arms.json order: the bootstrap's paper order
    three = set(S['three_way'])
    covered = {p for p in census if key[p]['covered']}
    assert covered == three & analysed, 'covered papers differ from the three-way papers in the census'
    page = {p: S['page'][p] for p in census}
    log['census'] = {'registered_papers': len(papers_all), 'with_a_plain_reading': len(census),
                     'without_a_plain_reading': len(without),
                     'without_by_reason': dict(Counter(sample['plain_failed'].values())),
                     'judge_failed': len(sample.get('judge_failed') or {}),
                     'three_way_registered': len(three), 'three_way_in_census': len(covered),
                     'by_page': dict(Counter(page.values())),
                     'three_way_by_page': dict(Counter(page[p] for p in covered))}

    # CatLog's and EnzyExtract's values (build.py `values`), checked against the tag
    with gzip.open(VALUES, 'rt') as f:
        V = json.load(f)
    vmeta, VP = V['meta'], V['papers']
    want = set(census)
    tagrows = tag_catalog(set(papers_all))       # all 1,257: people's rows are counted on the set too
    rec, esha = tag_export(want)
    assert esha.startswith(EXPORT_SHA_PREFIX), 'not the export of the freeze'
    chk = Counter()
    for p in census:
        d = VP[p]
        molar = [r for r in tagrows.get(p, []) if (r['metric'], r['unit']) in MOLAR]
        mine = {r['row_id']: [r['metric'], float(r['value'])] for r in molar}
        theirs = {k: [m, float(v)] for k, (m, v) in d['catlog_rows'].items()}
        chk['catlog_rows equal to the tag'] += mine == theirs
        cv_mine = no_repeats([{'pmid': p, 'metric': r['metric'], 'value': float(r['value']), 'id': r['row_id'],
                               'enzyme': r.get('enzyme'), 'substrate': r.get('substrate'), 'variant': r.get('variant')}
                              for r in molar])
        chk['CatLog values (ids, order) equal to the tag after exact repeats'] += \
            [v['id'] for v in cv_mine] == [v['id'] for v in d['catlog']]
        for v in d['catlog']:
            chk['CatLog value metric/value equal to the tag'] += mine.get(v['id']) == [v['metric'], float(v['value'])]
            r0 = rec.get(v['id'], (None, False))
            chk['CatLog value record/kcat_record equal to the export'] += \
                (v.get('record'), bool(v.get('kcat_record'))) == (r0[0], bool(r0[1]))
            chk['CatLog values'] += 1
        chk['covered flag equal to the key'] += bool(d['covered']) == bool(key[p]['covered'])
        chk['papers'] += 1
    log['values_check'] = {'values_json_meta': vmeta, 'export_sha256': esha, **dict(chk)}

    units = load_units()
    vals = {}
    for p in census:
        pv, left = plain_values(RUN / 'plain' / f'{p}.json', p, units)
        vals[p] = {'catlog': VP[p]['catlog'], 'plain': pv, 'enzyextract': VP[p]['enzyextract'],
                   'plain_left_out': left, 'catlog_rows': VP[p]['catlog_rows']}
    return arms, S, sample, key, census, covered, page, vals, tagrows, VP


def load_verdicts(key, census):
    first, second, parts_n = {}, {}, Counter()
    for p in census:
        e = key[p]
        if not e['parts']:
            continue
        v1 = {}
        for task, chk in e['parts']:
            c = json.loads((RUN / 'judged' / p / chk).read_text())
            assert str(c['pmid']) == p
            for v in c['verdicts']:
                assert v['verdict'] in NINE, (p, v)
                assert v['id'] not in v1 or v1[v['id']] == v['verdict']
                v1[v['id']] = v['verdict']
        parts_n[len(e['parts'])] += 1
        first[p] = v1
        f2 = RUN / 'judged' / p / 'check2.json'
        if f2.exists():
            c = json.loads(f2.read_text())
            assert str(c['pmid']) == p
            second[p] = {v['id']: v['verdict'] for v in c['verdicts']}
    return first, second, parts_n


# ------------------------------------------------------------------------------------------------- the key, checked
SOURCES = ('catlog', 'plain', 'enzyextract')


def within(a, b):                                    # the matcher's tolerance, for the check of the key's pairs
    return abs(a - b) <= 0.015 * max(a, b) * (1 + 1e-9)


def check_key(key, census, vals, VP, first, log):
    chk, bad = Counter(), []
    for p in census:
        e, d = key[p], vals[p]
        inv = {}
        for i, (s, j) in e['index'].items():
            assert (s, j) not in inv
            inv[(s, j)] = i
            chk['index letter is the order letter of its source'] += e['order'][re.match(r'[A-Z]+', i).group(0)] == s
        for s in SOURCES:
            ok = sorted(j for (ss, j) in inv if ss == s) == list(range(len(d[s])))
            chk[f'index positions equal to the {s} values'] += ok
            if not ok:
                bad.append((p, 'index', s))
        chk['plain_left_out equal to the key'] += d['plain_left_out'] == e['plain_left_out']
        for task, _ in e['parts']:
            t = json.loads((RUN / 'judged' / p / task).read_text())
            seen = set()
            for kk, lst in t.items():
                if not kk.startswith('reading_'):
                    continue
                letter = kk.split('_')[1]
                for v in lst:
                    s, j = e['index'][v['id']]
                    seen.add(v['id'])
                    x = d[s][j]
                    ok = (x['metric'] == v['metric'] and float(x['value']) == float(v['value_in_catalog_units'])
                          and e['order'][letter] == s)
                    chk['task values equal to the sources'] += ok
                    chk['task values'] += 1
                    if not ok:
                        bad.append((p, task, v['id']))
                    chk['task judge flag equal to the key'] += bool(v['judge']) == (j in set(e['flags'][s]))
            chk['task shows every value of the paper'] += seen == set(e['index'])
        # the pairs: same metric, within 1.5 %, one to one; CatLog-EnzyExtract only on records with a kcat
        cv, pv, ev = d['catlog'], d['plain'], d['enzyextract']
        pc = [tuple(x) for x in e['pairs_cp']]
        pe = [tuple(x) for x in e['pairs_ce']]
        chk['pairs_cp one to one'] += len({a for a, _ in pc}) == len(pc) == len({b for _, b in pc})
        chk['pairs_ce one to one'] += len({a for a, _ in pe}) == len(pe) == len({b for _, b in pe})
        for a, b in pc:
            ok = cv[a]['metric'] == pv[b]['metric'] and within(cv[a]['value'], pv[b]['value'])
            chk['pairs_cp within 1.5% and same metric'] += ok
            chk['pairs_cp'] += 1
        for a, b in pe:
            ok = cv[a]['metric'] == ev[b]['metric'] and within(cv[a]['value'], ev[b]['value']) and cv[a]['kcat_record']
            chk['pairs_ce within 1.5%, same metric, CatLog on a kcat record'] += ok
            chk['pairs_ce'] += 1
        pool = VP[p].get('f2_pool') or []
        for k in e['out_e']:
            ok = k not in {b for _, b in pe} and any(q['metric'] == ev[k]['metric'] and within(q['value'], ev[k]['value'])
                                                     for q in pool)
            chk['out_e: unmatched EnzyExtract value equal to a pool value'] += ok
            chk['out_e'] += 1
        if not e['covered']:
            chk['uncovered paper has no EnzyExtract values or pairs'] += not ev and not pe and not e['out_e']
        # the values to judge, rebuilt from the pairs as PLAN.md "Values to judge" says
        cp, ce = dict(pc), dict(pe)
        po, eo = {b for _, b in pc}, {b for _, b in pe}
        fc = {i for i, v in enumerate(cv) if not (i in cp and (not (e['covered'] and v['kcat_record']) or i in ce))}
        fp = {cp[i] for i in fc if i in cp} | {j for j in range(len(pv)) if j not in po}
        fe = {ce[i] for i in fc if i in ce} | {k for k in range(len(ev)) if k not in eo and k not in set(e['out_e'])}
        mine = {'catlog': sorted(fc), 'plain': sorted(fp), 'enzyextract': sorted(fe)}
        ok = all(mine[s] == sorted(e['flags'][s]) for s in SOURCES)
        chk['flags equal to the plan\'s rule rebuilt from the pairs'] += ok
        if not ok:
            bad.append((p, 'flags'))
        nflag = sum(len(e['flags'][s]) for s in SOURCES)
        chk['papers with values to judge'] += nflag > 0
        chk['papers with values to judge that have verdicts'] += nflag > 0 and p in first
        chk['flagged values with a first-agent verdict'] += sum(inv[(s, j)] in first.get(p, {}) for s in SOURCES
                                                               for j in e['flags'][s])
        chk['flagged values'] += nflag
        chk['verdicts on values not flagged'] += len(set(first.get(p, {})) - {inv[(s, j)] for s in SOURCES
                                                                             for j in e['flags'][s]})
        chk['papers'] += 1
    log['key_check'] = dict(chk)
    log['key_check_problems'] = bad[:50]
    return not bad


def judge_provenance(key, census, log):
    """Each scored check file: the attempt that the judge progress file records as ok, its model and effort."""
    ok = {}
    for line in (RUN / 'progress_judge.tsv').read_text().splitlines()[1:]:
        f = line.split('\t')
        if len(f) >= 4 and f[3] == 'ok':
            ok[f[1]] = f[2]
    got = Counter()
    for label, att in ok.items():
        name = label.replace(':', '_').replace('#', '_')
        rec = RUN / 'logs' / 'judge' / f'{name}.a{att}.json'
        if not rec.exists():
            got['ok job without its attempt record'] += 1
            continue
        r = json.loads(rec.read_text())
        cmd = r.get('command') or []
        eff = cmd[cmd.index('--effort') + 1] if '--effort' in cmd else None
        mod = cmd[cmd.index('--model') + 1] if '--model' in cmd else None
        got[f"{label.split(':')[0]} model={mod} effort={eff} replies={','.join(r.get('reply_models') or [])}"] += 1
    want = sum(len(key[p]['parts']) for p in census)
    second = sum(1 for p in census if (RUN / 'judged' / p / 'check2.json').exists())
    same_as_set_aside = 0
    for p in census:
        for _, chk in key[p]['parts']:
            mine = (RUN / 'judged' / p / chk).read_bytes()
            for d in ('judge_max_20261123', 'judge_high_20261122'):
                f = RUN / d / 'judged' / p / chk
                if f.exists() and f.read_bytes() == mine:
                    same_as_set_aside += 1
    log['judge_provenance'] = {'first_agent_jobs_in_the_key': want, 'second_agent_files': second,
                               'ok_jobs_in_progress_judge': len(ok), 'by_model_and_effort': dict(got),
                               'scored_check_files_identical_to_a_set_aside_one': same_as_set_aside}


# ------------------------------------------------------------------------------------------------------------ scoring
OSRC = {'cp': 'plain', 'ce': 'enzyextract'}
ONAME = {'cp': 'plain', 'ce': 'enzyextract'}


def base_status(key, census, vals, first):
    """Each value's status: 'agreed', or its first agent's verdict."""
    ST = {}
    for p in census:
        e = key[p]
        inv = {(s, j): i for i, (s, j) in e['index'].items()}
        v1 = first.get(p, {})
        ST[p] = {s: [v1[inv[(s, j)]] if j in set(e['flags'][s]) else AGREED for j in range(len(vals[p][s]))]
                 for s in SOURCES}
    return ST


def unitize(C, O, pairs):
    Cs, Os = set(C), set(O)
    assert all(a in Cs and b in Os for a, b in pairs)
    pa, pb = {a for a, _ in pairs}, {b for _, b in pairs}
    return C, O, [(a, b) for a, b in pairs] + [(a, None) for a in C if a not in pa] + [(None, b) for b in O if b not in pb]


def scopes(key, census, vals):
    """Per comparison and paper: CatLog's values in scope, the other source's, and the units of the reference
    (a pair, or an unmatched value)."""
    SC = {'cp': {}, 'ce': {}}
    for p in census:
        e, d = key[p], vals[p]
        SC['cp'][p] = unitize(list(range(len(d['catlog']))), list(range(len(d['plain']))),
                              [tuple(x) for x in e['pairs_cp']])
        if e['covered']:
            out = set(e['out_e'])
            SC['ce'][p] = unitize([i for i, v in enumerate(d['catlog']) if v['kcat_record']],
                                  [k for k in range(len(d['enzyextract'])) if k not in out],
                                  [tuple(x) for x in e['pairs_ce']])
    return SC


def paper_stats(comp, p, st, vals, SC, rule='printed_here', view='as_printed', metric=None, mis='A'):
    C, O, U = SC[comp][p]
    o = OSRC[comp]
    cv, ov = vals[p]['catlog'], vals[p][o]
    sc, so = st['catlog'], st[o]
    r = dict.fromkeys(('c_n', 'c_right', 'c_den', 'o_n', 'o_right', 'o_den', 'ref', 'c_held', 'o_held'), 0)
    r.update(c_wrong=False, o_wrong=False, c_mh_notright=False, o_mh_notright=False)
    for side, idx, vv, ss in (('c', C, cv, sc), ('o', O, ov, so)):
        for i in idx:
            if metric and vv[i]['metric'] != metric:
                continue
            r[f'{side}_n'] += 1
            k = klass(ss[i], rule, view)
            if k != 'out':
                r[f'{side}_den'] += 1
                r[f'{side}_right'] += k == 'right'
            r[f'{side}_wrong'] |= wrong_number(ss[i], view, mis)
            r[f'{side}_mh_notright'] |= klass(ss[i], 'measured_here', view) == 'not_right'
    for a, b in U:
        m = cv[a]['metric'] if a is not None else ov[b]['metric']
        if metric and m != metric:
            continue
        rc = a is not None and klass(sc[a], rule, view) == 'right'
        ro = b is not None and klass(so[b], rule, view) == 'right'
        r['ref'] += rc or ro
        r['c_held'] += rc
        r['o_held'] += ro
    return r


_M = {}


def boot_matrix(n):
    """Paper multiplicities of B resamples: numpy.random.default_rng(20261031).integers(0, n, size=(B, n)), one row
    per resample, papers in arms.json order."""
    if n not in _M:
        if len(_M) > 6:
            _M.clear()
        idx = np.random.default_rng(SEED).integers(0, n, size=(B_BOOT, n))
        M = np.empty((B_BOOT, n), dtype=np.float64)
        for b in range(B_BOOT):
            M[b] = np.bincount(idx[b], minlength=n)
        _M[n] = M
    return _M[n]


def boot_diff(nc, dc, no, do):
    M = boot_matrix(len(nc))
    with np.errstate(invalid='ignore', divide='ignore'):
        d = (M @ np.asarray(nc, float)) / (M @ np.asarray(dc, float)) - (M @ np.asarray(no, float)) / (M @ np.asarray(do, float))
    lo, hi = np.nanpercentile(d, [2.5, 97.5])
    return [r6(lo), r6(hi)], int(np.isnan(d).sum())


def ratio(a, b):
    return a / b if b else None


def endpoints(comp, papers, st_of, vals, SC, rule='printed_here', view='as_printed', metric=None, mis='A', boot=True):
    papers = [p for p in papers if p in SC[comp]]
    rows = [paper_stats(comp, p, st_of(p), vals, SC, rule, view, metric, mis) for p in papers]
    o = ONAME[comp]
    cw, ow = [r['c_wrong'] for r in rows], [r['o_wrong'] for r in rows]
    a = sum(1 for x, y in zip(cw, ow) if x and not y)
    b = sum(1 for x, y in zip(cw, ow) if y and not x)
    S = {k: sum(r[k] for r in rows) for k in ('c_n', 'c_right', 'c_den', 'o_n', 'o_right', 'o_den', 'ref', 'c_held', 'o_held')}
    out = {'papers': len(papers),
           'wrong_number_papers': {'catlog': sum(cw), o: sum(ow), 'only_catlog': a, f'only_{o}': b,
                                   'both': sum(1 for x, y in zip(cw, ow) if x and y),
                                   'neither': sum(1 for x, y in zip(cw, ow) if not x and not y),
                                   'sign_test_p': sign_p(a, b)},
           'values_in_scope': {'catlog': S['c_n'], o: S['o_n']},
           'precision': {'catlog': r6(ratio(S['c_right'], S['c_den'])), o: r6(ratio(S['o_right'], S['o_den'])),
                         'catlog_counts': [S['c_right'], S['c_den']], f'{o}_counts': [S['o_right'], S['o_den']]},
           'recall': {'catlog': r6(ratio(S['c_held'], S['ref'])), o: r6(ratio(S['o_held'], S['ref'])),
                      'reference': S['ref'], 'catlog_held': S['c_held'], f'{o}_held': S['o_held']}}
    pc, po = ratio(S['c_right'], S['c_den']), ratio(S['o_right'], S['o_den'])
    rc, ro = ratio(S['c_held'], S['ref']), ratio(S['o_held'], S['ref'])
    out['precision']['catlog_minus_' + o] = r6(pc - po) if pc is not None and po is not None else None
    out['recall']['catlog_minus_' + o] = r6(rc - ro) if rc is not None and ro is not None else None
    if boot and papers and S['c_den'] and S['o_den'] and S['ref']:
        out['precision']['ci95'], nanp = boot_diff([r['c_right'] for r in rows], [r['c_den'] for r in rows],
                                                   [r['o_right'] for r in rows], [r['o_den'] for r in rows])
        out['recall']['ci95'], nanr = boot_diff([r['c_held'] for r in rows], [r['ref'] for r in rows],
                                                [r['o_held'] for r in rows], [r['ref'] for r in rows])
        for k, ci in (('precision', out['precision']['ci95']), ('recall', out['recall']['ci95'])):
            out[k]['excludes_zero'] = ci[0] > 0 or ci[1] < 0
        if nanp or nanr:
            out['bootstrap_resamples_with_an_empty_denominator'] = [nanp, nanr]
    cm, om = [r['c_mh_notright'] for r in rows], [r['o_mh_notright'] for r in rows]
    a2 = sum(1 for x, y in zip(cm, om) if x and not y)
    b2 = sum(1 for x, y in zip(cm, om) if y and not x)
    out['not_right_measured_here_papers'] = {'catlog': sum(cm), o: sum(om), 'only_catlog': a2, f'only_{o}': b2,
                                             'sign_test_p': sign_p(a2, b2)}
    return out


# ------------------------------------------------------------------------------------------------------------- people
def decided_values(S, tagrows, cleared, log):
    """PLAN.md "People's verdicts": per paper of the set, the values a person decided, with the verdict."""
    raw = DECISIONS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == S['decisions_sha256'], 'decisions.jsonl changed'
    recs = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]
    assert len({r['key'] for r in recs}) == len(recs)
    sset = set(S['papers'])
    DV, cnt = defaultdict(list), Counter()
    rid_seen = {}
    for r in recs:
        p = r.get('pmid')
        if p not in sset:
            continue
        pg = 'present' if r.get('v2_pack') else 'older'
        assert S['page'][p] == pg, (p, pg)
        if r['status'] == 'approved' and not r['disagree']:
            verdict = 'confirmed'
        elif r['status'] == 'rejected' and r.get('category') in ('no_literature', 'value') and p not in cleared:
            verdict = 'not_found_or_wrong'
        else:
            verdict = None
            cnt[f"{pg}: record deciding no number ({r['status']}, disagree={r['disagree']}, category={r.get('category') or '-'}"
                f"{', cleared paper' if p in cleared else ''})"] += 1
            continue
        if pg == 'present':
            rows = {x['row_id']: x for x in tagrows.get(p, []) if (x['metric'], x['unit']) in MOLAR}
            for rid in r.get('row_ids') or []:
                if rid not in rows:
                    cnt['present: row id of a decided record not a molar row at the tag'] += 1
                    continue
                if rid in rid_seen:
                    cnt['present: row id decided again in another record'] += 1
                    if rid_seen[rid] != verdict:
                        cnt['present: row id decided twice with different verdicts'] += 1
                    continue
                rid_seen[rid] = verdict
                DV[p].append({'metric': rows[rid]['metric'], 'value': float(rows[rid]['value']), 'verdict': verdict,
                              'rid': rid, 'key': r['key'], 'has_kcat': None})
        else:
            for m in METRICS:
                v = r.get(m)
                if v is None:
                    continue
                if m == 'kcat/Km' and r.get('kcat/Km_derived'):
                    cnt['older: derived kcat/Km left out'] += 1
                    continue
                if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
                    cnt['older: value not a positive number'] += 1
                    continue
                DV[p].append({'metric': m, 'value': float(v), 'verdict': verdict, 'rid': None, 'key': r['key'],
                              'has_kcat': r.get('kcat') is not None})
        cnt[f'{pg}: decided records ({verdict})'] += 1
    vc = Counter((S['page'][p], x['verdict']) for p in DV for x in DV[p])
    log['people_on_the_set'] = {'decided_values': {f'{a} {b}': n for (a, b), n in sorted(vc.items())},
                                'total_decided_values': sum(vc.values()), **dict(sorted(cnt.items()))}
    return DV


GOLD_ROUND = 5.000001e-7                             # the head-to-head matcher's absolute floor (its close())


def close(v, r, tol):
    if tol == 'h2h':                                 # |a - b| <= max(1.5 % of the larger, 5e-7): the key's matcher
        return abs(v - r) <= max(0.015 * max(v, r), GOLD_ROUND)
    return abs(v - r) <= 0.015 * r * (1 + 1e-12)     # the person-anchored plan's |v - r| <= 0.015 r


def match_label_free(refs, src, closest='relative', tol='plan'):
    """One to one per metric within |v - r| <= 0.015 r, closest first (by |v - r| / r; ties: reference, then source
    order). Returns {source position: reference position}."""
    cand = []
    for i, r in enumerate(refs):
        for j, v in enumerate(src):
            if v['metric'] == r['metric'] and close(v['value'], r['value'], tol):
                d = abs(v['value'] - r['value'])
                cand.append((d / r['value'] if closest == 'relative' else d, i, j))
    cand.sort()
    ur, us, out = set(), set(), {}
    for _, i, j in cand:
        if i in ur or j in us:
            continue
        ur.add(i)
        us.add(j)
        out[j] = i
    return out


def person_matches(census, page, vals, DV, closest='relative', tol='plan', which=None, key=None):
    """Each source's values matched to the decided values. which=None: all of a source's values (the holding);
    'judged': only its judged values; 'ee_scope': EnzyExtract's values in scope only (F2 pool left out)."""
    PM = {}
    for p in census:
        refs = DV.get(p, [])
        PM[p] = {}
        for s in SOURCES:
            if s == 'catlog' and page[p] == 'present':
                byrid = {r['rid']: k for k, r in enumerate(refs)}
                PM[p][s] = {i: byrid[v['id']] for i, v in enumerate(vals[p][s]) if v['id'] in byrid}
                continue
            idx = list(range(len(vals[p][s])))
            if which == 'judged':
                fl = set(key[p]['flags'][s])
                idx = [i for i in idx if i in fl]
            elif which == 'ee_scope' and s == 'enzyextract':
                out = set(key[p]['out_e'])
                idx = [i for i in idx if i not in out]
            m = match_label_free(refs, [vals[p][s][i] for i in idx], closest, tol)
            PM[p][s] = {idx[j]: k for j, k in m.items()}
    return PM


def judge_and_person(census, page, ST, PM, DV):
    """Endpoint 5: every judged value matched to a decided value."""
    tab = Counter()
    for p in census:
        for s in SOURCES:
            for i, k in PM[p][s].items():
                st = ST[p][s][i]
                if st == AGREED:
                    continue
                tab[(page[p], s, DV[p][k]['verdict'], st)] += 1

    def summarise(sel):
        t = Counter()
        for (pg, s, pv, st), n in tab.items():
            if sel(pg, s):
                t[(pv, st)] += n
        res = {'verdicts': {f'{pv} | {st}': n for (pv, st), n in sorted(t.items())}}
        conf = Counter({st: n for (pv, st), n in t.items() if pv == 'confirmed'})
        nf = Counter({st: n for (pv, st), n in t.items() if pv == 'not_found_or_wrong'})
        out_rep, out_und = conf[REPEAT] + nf[REPEAT], conf[UNDECIDED] + nf[UNDECIDED]
        right = sum(n for st, n in conf.items() if klass(st) == 'right')
        notright = sum(n for st, n in conf.items() if klass(st) == 'not_right')
        wrong = sum(n for st, n in conf.items() if wrong_number(st))
        nf_right = sum(n for st, n in nf.items() if klass(st) == 'right')
        nf_not = sum(n for st, n in nf.items() if klass(st) == 'not_right')
        n = right + notright + nf_right + nf_not
        agree = right + nf_not
        res.update({'judged_values_matched': sum(t.values()), 'left_out_repeat': out_rep, 'left_out_cannot_decide': out_und,
                    'scored': n, 'agree': agree, 'agreement': r6(ratio(agree, n)),
                    'agreement_wilson95': [r6(x) for x in wilson(agree, n)] if n else None,
                    'confirmed_scored': right + notright,
                    'confirmed_called_not_right': notright,
                    'share_confirmed_called_not_right': r6(ratio(notright, right + notright)),
                    'share_confirmed_called_not_right_wilson95':
                        [r6(x) for x in wilson(notright, right + notright)] if right + notright else None,
                    'confirmed_called_wrong_number': wrong,
                    'share_confirmed_called_wrong_number': r6(ratio(wrong, right + notright)),
                    'share_confirmed_called_wrong_number_wilson95':
                        [r6(x) for x in wilson(wrong, right + notright)] if right + notright else None,
                    'not_found_or_wrong_scored': nf_right + nf_not})
        return res

    out = {'all': summarise(lambda pg, s: True)}
    for pg in ('present', 'older'):
        out[pg] = summarise(lambda g, s, pg=pg: g == pg)
        for s in SOURCES:
            out[f'{pg} {s}'] = summarise(lambda g, ss, pg=pg, s=s: g == pg and ss == s)
    for s in SOURCES:
        out[s] = summarise(lambda g, ss, s=s: ss == s)
    return out


def person_status(ST, PM, DV):
    def st_of(p):
        st = {s: list(ST[p][s]) for s in SOURCES}
        for s in SOURCES:
            for i, k in PM[p][s].items():
                st[s][i] = P_RIGHT if DV[p][k]['verdict'] == 'confirmed' else P_WRONG
        return st
    return st_of


def shares(papers, held_c, held_o, ref, oname):
    hc, ho, rf = sum(held_c), sum(held_o), sum(ref)
    out = {'papers': len(papers), 'reference': rf, 'catlog_held': hc, f'{oname}_held': ho,
           'catlog_share': r6(ratio(hc, rf)), f'{oname}_share': r6(ratio(ho, rf)),
           f'catlog_minus_{oname}': r6(ratio(hc - ho, rf)) if rf else None}
    if papers and rf:
        out['ci95'], _ = boot_diff(held_c, ref, held_o, ref)
        out['excludes_zero'] = out['ci95'][0] > 0 or out['ci95'][1] < 0
    return out


def older_page(census, page, covered, vals, key, DV, closest='relative', tol='plan'):
    """Endpoint 7 and its secondary: the share of person-confirmed values each source holds (older page only)."""
    older = [p for p in census if page[p] == 'older']
    res = {}

    def held(p, refs, s, scope):
        d = vals[p]
        if s == 'catlog':
            vv = [v for v in d['catlog'] if v['kcat_record']] if scope else d['catlog']
        elif s == 'enzyextract':
            out = set(key[p]['out_e'])
            vv = [v for k, v in enumerate(d['enzyextract']) if k not in out] if scope else d['enzyextract']
        else:
            vv = d['plain']
        return match_label_free(refs, vv, closest, tol)

    # CatLog minus the plain reading, over all confirmed values
    hc, ho, rf = [], [], []
    for p in older:
        refs = [r for r in DV.get(p, []) if r['verdict'] == 'confirmed']
        rf.append(len(refs))
        hc.append(len(held(p, refs, 'catlog', False)))
        ho.append(len(held(p, refs, 'plain', False)))
    res['catlog_vs_plain'] = shares(older, hc, ho, rf, 'plain')
    # CatLog minus EnzyExtract on the three-way older papers: three readings of "EnzyExtract's scope"
    o3 = [p for p in older if p in covered]
    for name, kfilter, scope in (('catlog_vs_enzyextract (records holding a kcat; values in scope)', True, True),
                                 ('catlog_vs_enzyextract (records holding a kcat; all values)', True, False),
                                 ('catlog_vs_enzyextract (all confirmed values; all values, as the person-anchored plan)',
                                  False, False)):
        hc, ho, rf = [], [], []
        for p in o3:
            refs = [r for r in DV.get(p, []) if r['verdict'] == 'confirmed' and (r['has_kcat'] or not kfilter)]
            rf.append(len(refs))
            hc.append(len(held(p, refs, 'catlog', scope)))
            ho.append(len(held(p, refs, 'enzyextract', scope)))
        res[name] = shares(o3, hc, ho, rf, 'enzyextract')
    # the confirmed values on the older page that none of the three holds
    none, tot, by_m = 0, 0, Counter()
    for p in older:
        refs = [r for r in DV.get(p, []) if r['verdict'] == 'confirmed']
        hit = set()
        for s in SOURCES:
            hit |= set(held(p, refs, s, False).values())
        tot += len(refs)
        for k, r in enumerate(refs):
            if k not in hit:
                none += 1
                by_m[r['metric']] += 1
    res['confirmed_values_none_of_the_three_holds'] = {'papers': len(older), 'confirmed_values': tot, 'held_by_none': none,
                                                      'share': r6(ratio(none, tot)), 'by_metric': dict(by_m)}
    return res


# ---------------------------------------------------------------------------------------------------------- secondary
CLASS5 = {RIGHT_V: 'right', MIS_PRINTED: 'right (misprint as printed)', MIS_CORRECTED: 'corrected misprint',
          OTHER_SCALE: 'wrong number', NOT_METRIC: 'wrong number', NOT_FOUND: 'wrong number',
          CREDITED: 'printed here, measured elsewhere', REPEAT: 'listed twice', UNDECIDED: 'undecided'}


def second_agent(first, second, log):
    t, cls, rn = Counter(), Counter(), Counter()
    pairs = Counter()
    for p, v2 in second.items():
        v1 = first[p]
        assert set(v1) == set(v2), p
        for i, a in v1.items():
            b = v2[i]
            t['values'] += 1
            t['same verdict'] += a == b
            cls['same class'] += CLASS5[a] == CLASS5[b]
            ka, kb = klass(a), klass(b)
            if 'out' not in (ka, kb):
                rn['both scored (primary rule)'] += 1
                rn['same right or not (primary rule)'] += ka == kb
            wa, wb = wrong_number(a), wrong_number(b)
            rn['same wrong number or not'] += wa == wb
            if a != b:
                pairs[f'{a} -> {b}'] += 1
    out = {'papers': len(second), **dict(t), **dict(cls), **dict(rn),
           'share_same_verdict': r6(ratio(t['same verdict'], t['values'])),
           'share_same_right_or_not': r6(ratio(rn['same right or not (primary rule)'], rn['both scored (primary rule)'])),
           'differences (first -> second)': dict(pairs)}
    log['second_agent_agreement'] = out


def verdict_counts(census, ST, SC, covered):
    out = {}
    for s in SOURCES:
        out[f'{s} (all its values)'] = dict(Counter(
            'out of scope (F2 pool)' if s == 'enzyextract' and p in covered and k not in set(SC['ce'][p][1]) else x
            for p in census for k, x in enumerate(ST[p][s])).most_common())
    out['catlog (records holding a kcat, three-way papers)'] = dict(Counter(
        ST[p]['catlog'][i] for p in census if p in covered for i in SC['ce'][p][0]).most_common())
    out['enzyextract (in scope)'] = dict(Counter(
        ST[p]['enzyextract'][k] for p in census if p in covered for k in SC['ce'][p][1]).most_common())
    return out


def refused_after_output(census):
    """Kept plain readings whose credited session was also refused (PLAN.md: listed for a check without them)."""
    ok = {}
    for line in (RUN / 'progress_plain.tsv').read_text().splitlines()[1:]:
        f = line.split('\t')
        if len(f) >= 4 and f[3] == 'ok' and f[1].startswith('plain:'):
            ok[f[1][6:]] = f[2]
    out, missing = [], []
    for p in census:
        att = ok.get(p)
        rec = RUN / 'logs' / 'plain' / f'plain_{p}.a{att}.json'
        if att is None or not rec.exists():
            missing.append(p)
            continue
        r = json.loads(rec.read_text())
        if r.get('refused') and r.get('valid_output'):
            out.append(p)
    return out, missing


def side_by_side(census, covered, ST, SC, vals):
    """On the three-way papers: the plain reading's and EnzyExtract's own results next to each other."""
    ps = [p for p in census if p in covered]
    pw = [any(wrong_number(x) for x in ST[p]['plain']) for p in ps]
    ew = [any(wrong_number(ST[p]['enzyextract'][k]) for k in SC['ce'][p][1]) for p in ps]
    a = sum(1 for x, y in zip(pw, ew) if x and not y)
    b = sum(1 for x, y in zip(pw, ew) if y and not x)
    return {'papers': len(ps), 'plain_wrong_number_papers': sum(pw), 'enzyextract_wrong_number_papers': sum(ew),
            'only_plain': a, 'only_enzyextract': b, 'both': sum(1 for x, y in zip(pw, ew) if x and y),
            'sign_test_p (descriptive)': sign_p(a, b)}


BROAD = TW.parent / 'enzyextract_broad_20261118'
BROAD_VALUES = MAIN / 'work/enzyextract_broad_20261118/frame_values.json.gz'


def broad_agreement(census, key, vals, first):
    """On the broad test's papers in this census: its first agents' verdicts against this test's, on the same values
    (CatLog by row id, EnzyExtract by its value id), each judged in both tests."""
    bk = json.loads((BROAD / 'run' / 'key.json').read_text())
    with gzip.open(BROAD_VALUES, 'rt') as fh:
        fv = json.load(fh)
    both = [p for p in census if p in bk]
    t, cls, diffs, chk = Counter(), Counter(), Counter(), Counter()
    for p in both:
        e = bk[p]
        bver = {}
        for task, chkf in e.get('parts') or []:
            tf = BROAD / 'run' / 'judged' / p / task
            cf = BROAD / 'run' / 'judged' / p / chkf
            if not cf.exists():
                chk['broad check file missing'] += 1
                continue
            for kk, lst in json.loads(tf.read_text()).items():   # the broad task's values against its frame values
                if kk.startswith('reading_'):
                    for v in lst:
                        s_, j = e['index'][v['id']]
                        x = fv[p][s_][j]
                        chk['broad task values equal to its frame values'] += (
                            x['metric'] == v['metric'] and float(x['value']) == float(v['value_in_catalog_units']))
                        chk['broad task values'] += 1
            for v in json.loads(cf.read_text())['verdicts']:
                s_, j = e['index'][v['id']]
                bver[(s_, fv[p][s_][j]['id'])] = (v['verdict'], fv[p][s_][j]['value'])
        inv = {(s_, j): i for i, (s_, j) in key[p]['index'].items()}
        tver = {}
        for s_ in ('catlog', 'enzyextract'):
            for j in key[p]['flags'][s_]:
                tver[(s_, vals[p][s_][j]['id'])] = (first[p][inv[(s_, j)]], vals[p][s_][j]['value'])
        for k_ in set(bver) & set(tver):
            a, b = bver[k_][0], tver[k_][0]
            t[f'{k_[0]} values judged in both'] += 1
            t[f'{k_[0]} same verdict'] += a == b
            cls[f'{k_[0]} same class'] += CLASS5[a] == CLASS5[b]
            t['value differs between the tests (F5 re-read)'] += abs(bver[k_][1] - tver[k_][1]) > 1e-12 * max(bver[k_][1], tver[k_][1])
            if a != b:
                diffs[f'{k_[0]}: broad {a} -> three-way {b}'] += 1
        t['judged in the broad test only'] += len(set(bver) - set(tver))
        t['judged in this test only (catlog, enzyextract)'] += len(set(tver) - set(bver))
    n = t['catlog values judged in both'] + t['enzyextract values judged in both']
    same = t['catlog same verdict'] + t['enzyextract same verdict']
    return {'broad_papers': len(bk), 'in_this_census': len(both), **dict(t), **dict(cls), **dict(chk),
            'all values judged in both': n, 'same verdict': same, 'share_same_verdict': r6(ratio(same, n)),
            'differences': dict(diffs.most_common())}


def table(R):
    """The registered endpoints in one place."""
    t = {}
    for k, nm, o in (('endpoint_1_and_3 catlog_vs_plain', 'catlog_vs_plain', 'plain'),
                     ('endpoint_2_and_4 catlog_vs_enzyextract', 'catlog_vs_enzyextract', 'enzyextract')):
        v = R[k]
        w = v['wrong_number_papers']
        e = '1' if o == 'plain' else '2'
        t[f'E{e} {nm}: papers, catlog wrong, {o} wrong, only catlog, only {o}, P'] = [
            v['papers'], w['catlog'], w[o], w['only_catlog'], w[f'only_{o}'], w['sign_test_p']]
        e = '3' if o == 'plain' else '4'
        t[f'E{e} {nm}: precision catlog, {o}, diff, ci95'] = [v['precision']['catlog'], v['precision'][o],
                                                           v['precision'][f'catlog_minus_{o}'], v['precision']['ci95']]
        t[f'E{e} {nm}: recall catlog, {o}, diff, ci95'] = [v['recall']['catlog'], v['recall'][o],
                                                        v['recall'][f'catlog_minus_{o}'], v['recall']['ci95']]
    e5 = R['endpoint_5 judge_and_person']
    for g in ('all', 'present', 'older', 'catlog', 'plain', 'enzyextract') + tuple(
            f'{pg} {s}' for pg in ('present', 'older') for s in SOURCES):
        x = e5[g]
        t[f'E5 {g}: scored, not right, share, wilson95, wrong number, share, wilson95, left out repeat, cannot decide'] = [
            x['scored'], x['confirmed_called_not_right'], x['share_confirmed_called_not_right'],
            x['share_confirmed_called_not_right_wilson95'], x['confirmed_called_wrong_number'],
            x['share_confirmed_called_wrong_number'], x['share_confirmed_called_wrong_number_wilson95'],
            x['left_out_repeat'], x['left_out_cannot_decide']]
    for k, v in R['endpoint_6 person_decides'].items():
        o = 'plain' if 'plain' in k else 'enzyextract'
        w = v['wrong_number_papers']
        t[f'E6 {k}: papers, wrong C, wrong O, only C, only O, P | prec C, O, diff, ci95 | rec C, O, diff, ci95'] = [
            v['papers'], w['catlog'], w[o], w['only_catlog'], w[f'only_{o}'], w['sign_test_p'],
            v['precision']['catlog'], v['precision'][o], v['precision'][f'catlog_minus_{o}'], v['precision'].get('ci95'),
            v['recall']['catlog'], v['recall'][o], v['recall'][f'catlog_minus_{o}'], v['recall'].get('ci95')]
    for k, v in R['endpoint_7 older_page_shares'].items():
        if 'ci95' in v:
            o = 'plain' if 'plain_share' in v else 'enzyextract'
            t[f'E7 {k}: papers, reference, catlog held, other held, catlog share, other share, diff, ci95'] = [
                v['papers'], v['reference'], v['catlog_held'], v[f'{o}_held'], v['catlog_share'], v[f'{o}_share'],
                v[f'catlog_minus_{o}'], v['ci95']]
    return t


# --------------------------------------------------------------------------------------------------------------- main
def main():
    log = {'what': 'independent recount of the three-way test (recount_a)',
           'bootstrap': {'B': B_BOOT, 'seed': SEED,
                         'draws': 'numpy.random.default_rng(20261031).integers(0, n, size=(10000, n)); row b = resample b; '
                                  'papers in arms.json order restricted to the comparison; a fresh generator for each '
                                  'interval; percentile interval, numpy.nanpercentile([2.5, 97.5]) (linear)',
                         'numpy': np.__version__}}
    arms, S, sample, key, census, covered, page, vals, tagrows, VP = load_inputs(log)
    hj = hashlib.sha256()
    for p in census:
        for f in sorted((RUN / 'judged' / p).glob('*.json')) if (RUN / 'judged' / p).exists() else []:
            hj.update(f'{p}/{f.name}\n'.encode())
            hj.update(f.read_bytes())
    hp = hashlib.sha256()
    for p in census:
        hp.update((RUN / 'plain' / f'{p}.json').read_bytes())
    log['input_hashes'] = {'run/key.json': sha256_file(RUN / 'key.json'), 'run/sample.json': sha256_file(RUN / 'sample.json'),
                           'arms.json': sha256_file(TW / 'arms.json'), 'values.json.gz': sha256_file(VALUES),
                           'run/judged/* (census papers, sorted, name + bytes)': hj.hexdigest(),
                           'run/plain/<P>.json (census order)': hp.hexdigest(),
                           'human_review/decisions.jsonl': sha256_file(DECISIONS)}
    first, second, parts_n = load_verdicts(key, census)
    log['judged'] = {'papers_with_values_to_judge': len(first), 'papers_by_parts': dict(parts_n),
                     'values_judged': sum(len(v) for v in first.values()),
                     'verdicts': dict(Counter(x for v in first.values() for x in v.values()).most_common()),
                     'second_agent_papers': len(second)}
    log['key_ok'] = check_key(key, census, vals, VP, first, log)
    judge_provenance(key, census, log)
    ST = base_status(key, census, vals, first)
    SC = scopes(key, census, vals)
    base = lambda p: ST[p]                                    # noqa: E731
    three = [p for p in census if p in covered]
    R = {}

    # endpoints 1-4: judged, primary rule, misprints as printed
    R['endpoint_1_and_3 catlog_vs_plain'] = endpoints('cp', census, base, vals, SC)
    R['endpoint_2_and_4 catlog_vs_enzyextract'] = endpoints('ce', three, base, vals, SC)

    # secondary: other rules and views; misprint reading B; by metric; by page
    sec = {}
    for rule in RULES:
        for view in VIEWS:
            if (rule, view) == ('printed_here', 'as_printed'):
                continue
            for comp, ps in (('cp', census), ('ce', three)):
                sec[f'{comp} rule={rule} misprints={view}'] = endpoints(comp, ps, base, vals, SC, rule, view)
    for view in VIEWS:
        for comp, ps in (('cp', census), ('ce', three)):
            sec[f'{comp} wrong-number reading B (the other misprint verdict counted as another scale) misprints={view}'] = \
                endpoints(comp, ps, base, vals, SC, 'printed_here', view, mis='B', boot=False)
    for m in METRICS:
        for comp, ps in (('cp', census), ('ce', three)):
            sec[f'{comp} metric={m}'] = endpoints(comp, ps, base, vals, SC, metric=m)
    for pg in ('present', 'older'):
        for comp, ps in (('cp', census), ('ce', three)):
            sec[f'{comp} page={pg}'] = endpoints(comp, [p for p in ps if page[p] == pg], base, vals, SC)
    sec['measured-here sign test (catlog_vs_plain; papers holding a value not right under the measured-here rule)'] = \
        R['endpoint_1_and_3 catlog_vs_plain']['not_right_measured_here_papers']
    sbs = side_by_side(census, covered, ST, SC, vals)
    cp3 = endpoints('cp', three, base, vals, SC)
    sbs['catlog_vs_plain on the three-way papers'] = {k: cp3[k] for k in ('wrong_number_papers', 'precision', 'recall')}
    sbs['catlog_vs_enzyextract'] = {k: R['endpoint_2_and_4 catlog_vs_enzyextract'][k] for k in ('wrong_number_papers', 'precision', 'recall')}
    sec['plain and enzyextract side by side (three-way papers)'] = sbs
    sec['verdict_counts'] = verdict_counts(census, ST, SC, covered)
    refused, missing = refused_after_output(census)
    sec['without readings from sessions refused after writing a valid output'] = {
        'papers_left_out': refused, 'papers_without_an_attempt_record': missing,
        'cp': endpoints('cp', [p for p in census if p not in set(refused)], base, vals, SC),
        'ce': endpoints('ce', [p for p in three if p not in set(refused)], base, vals, SC)}
    second_agent(first, second, log)
    sec["agreement with the broad test's verdicts on the same values"] = broad_agreement(census, key, vals, first)

    # people
    cleared = cleared_at_tag()
    DV = decided_values(S, tagrows, cleared, log)
    DVc = {p: DV.get(p, []) for p in census}
    PM = person_matches(census, page, vals, DVc)
    R['endpoint_5 judge_and_person'] = judge_and_person(census, page, ST, PM, DVc)
    pst = person_status(ST, PM, DVc)
    e6 = {}
    for pg in ('present', 'older'):
        for comp, ps, nm in (('cp', census, 'catlog_vs_plain'), ('ce', three, 'catlog_vs_enzyextract')):
            e6[f'{pg} {nm}'] = endpoints(comp, [p for p in ps if page[p] == pg], pst, vals, SC)
    for comp, ps, nm in (('cp', census, 'catlog_vs_plain'), ('ce', three, 'catlog_vs_enzyextract')):
        e6[f'both pages {nm} (not registered; for reference)'] = endpoints(comp, ps, pst, vals, SC)
    R['endpoint_6 person_decides'] = e6
    R['endpoint_7 older_page_shares'] = older_page(census, page, covered, vals, key, DVc)
    # the matching's open choices, each against the reading used
    variants = {'closest by absolute instead of relative difference': dict(closest='absolute'),
                "the key's matcher tolerance (1.5 % of the larger, floor 5e-7) instead of |v - r| <= 0.015 r": dict(tol='h2h'),
                'only judged values matched (endpoint 5)': dict(which='judged', key=key),
                "EnzyExtract's values in scope only": dict(which='ee_scope', key=key)}
    for name, kw in variants.items():
        PMv = person_matches(census, page, vals, DVc, **kw)
        e5v = judge_and_person(census, page, ST, PMv, DVc)
        ent = {'papers_and_sources_with_a_different_matching': sum(1 for p in census for s in SOURCES
                                                                   if PM[p][s] != PMv[p][s]),
               'endpoint_5': {g: {k: e5v[g][k] for k in ('scored', 'confirmed_called_not_right',
                                                          'share_confirmed_called_not_right', 'confirmed_called_wrong_number',
                                                          'left_out_repeat', 'left_out_cannot_decide')}
                              for g in ('all', 'present', 'older', 'catlog', 'plain', 'enzyextract')}}
        if 'which' not in kw:
            ent['endpoint_7'] = {k: [v.get('catlog_minus_plain', v.get('catlog_minus_enzyextract')), v.get('ci95')]
                                 for k, v in older_page(census, page, covered, vals, key, DVc, kw.get('closest', 'relative'),
                                                        kw.get('tol', 'plan')).items() if 'ci95' in v}
        pv = person_status(ST, PMv, DVc)
        ent['endpoint_6'] = {f'{pg} {nm}': {
            'wrong_number_papers': (x := endpoints(comp, [p for p in ps if page[p] == pg], pv, vals, SC, boot=False))
            ['wrong_number_papers'], 'precision_diff': x['precision'][f'catlog_minus_{ONAME[comp]}'],
            'recall_diff': x['recall'][f'catlog_minus_{ONAME[comp]}']}
            for pg in ('present', 'older') for comp, ps, nm in (('cp', census, 'catlog_vs_plain'), ('ce', three, 'catlog_vs_enzyextract'))}
        sec[f'people matching variant: {name}'] = ent
    pmatched = Counter()
    for p in census:
        for s in SOURCES:
            pmatched[f'{page[p]} {s}'] += len(PM[p][s])
    sec['values matched to a decided value (all values, agreed or judged)'] = dict(pmatched)
    log['results'] = R
    log['secondary'] = sec
    log['table'] = table(R)
    (HERE / 'recount.json').write_text(json.dumps(log, indent=1, ensure_ascii=False))
    print('written', HERE / 'recount.json')


if __name__ == '__main__':
    main()
