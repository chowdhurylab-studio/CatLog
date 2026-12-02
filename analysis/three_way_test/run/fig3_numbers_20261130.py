"""Added after the results (30 November 2026), for Fig. 3's table and the paper's text. Nothing is judged again and no
rule is new: every number comes from the registered scorers' own functions, files and bootstrap.

Fig. 3 shows, by a choice made after the results as the paper says, the registered rule that counts what CatLog keeps:
only values measured in the paper, and a misprinted value at its corrected scale (PLAN.md, "Verdicts and rules" and
"Misprints": "measured here, misprint corrected").

What it writes, for all three comparisons (CatLog against Opus 5.5 with CatLog's rules, Opus 5.5 and EnzyExtract):
- f1: F1, the harmonic mean of precision and recall (2 x values held / (values in scope + the reference)), CatLog minus
  the other with the registered scorer's paired paper bootstrap (its generator, seed 20261031 and 10,000 draws). The
  same draws must give the committed recall and precision intervals exactly; the build stops otherwise. All four
  registered rules.
- per_metric: kcat, Km and kcat/Km under every registered rule: precision, recall and F1 with their intervals, and the
  papers holding a wrong number with the exact sign test, from the registered endpoints() on the rebuilt papers (the
  'all' rows must equal the committed results key for key).
- classes: each value of each source in each comparison by what happened to it: agreed (all sources held it, not
  judged), or the judges' verdict.
- catlog_misses: under the rule Fig. 3 shows, the reference values CatLog does not hold, and how many of them CatLog's
  own checks had removed before the freeze (rejected.jsonl at the tag paper-catalog-freeze-20261116: same paper and
  constant, value within the registered matcher's 1.5%, and every number the other source printed for it among the
  removed row's printed numbers), by the reason the check gave.

Opens no paper. Reads work/three_way_test_20261118/values.json.gz (the test's values, not in git) as the scorers do.
  python3 -I -B writing/research/three_way_test_20261118/run/fig3_numbers_20261130.py     -> run/fig3_numbers_20261130.json
"""
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]                 # writing/research/three_way_test_20261118
REPO = HERE.parents[2]
OUT = Path(__file__).with_suffix('.json')
sys.path.insert(0, str(HERE))
import build_basic as BB  # noqa: E402
T = BB.T
SHOWN = 'measured_here, misprint corrected'                 # the rule Fig. 3 shows
FREEZE = 'paper-catalog-freeze-20261116'
TOL = 0.015                                                 # the registered matcher's tolerance


def stop(what, ok):
    if not ok:
        raise SystemExit(f'check failed: {what}')


# ------------------------------------------------------------------ the papers, as the registered scorers build them
def main_papers():
    """T.cmd_score's P for the first two comparisons (CatLog against Opus 5.5 with CatLog's rules and EnzyExtract)."""
    outdir, keydir = HERE / 'run' / 'judged', HERE / 'run'
    allv, key, P = T.values(), json.loads((keydir / 'key.json').read_text()), {}
    for p in BB.census():
        R, _ = T.readings(p, allv, keydir)
        x = {**key[p], 'out_e': set(key[p]['out_e']), 'flagset': {s: set(v) for s, v in key[p]['flags'].items()}}
        V = T.read_checks(outdir / p, x['parts']) if x['parts'] else {}
        if V is None:
            continue
        J = {s: {} for s in R}
        for i, (s, k) in x['index'].items():
            if k in x['flagset'][s]:
                J[s][k] = (V.get(i) or {}).get('verdict', 'cannot_decide')
        P[p] = (R, x, J)
    return P


def basic_papers():
    """BB.cmd_score's P for the comparison with Opus 5.5 (its 'plain' is the two-line reading)."""
    keydir = HERE / 'run_basic'
    key, allv, P = json.loads((keydir / 'key_basic.json').read_text()), T.values(), {}
    for p, k in key.items():
        R2 = {'catlog': allv[p]['catlog'], 'plain': T.readings(p, allv, keydir)[0]['plain'], 'enzyextract': allv[p]['enzyextract']}
        V = T.read_checks(keydir / 'judged' / p, k['parts']) if k['parts'] else {}
        if V is None:
            continue
        J = {'catlog': {}, 'plain': {}, 'enzyextract': {}}
        for sk, (v, _how) in k['decided'].items():
            s, kk = sk.split(':')
            J[s][int(kk)] = v
        flags = {s: set(v) for s, v in k['flags'].items()}
        for i, (s, kk) in k['index'].items():
            if kk in flags[s] and f'{s}:{kk}' not in k['decided']:
                J[s][kk] = (V.get(i) or {}).get('verdict', 'cannot_decide')
        x = {'covered': False, 'pairs_cp': k['pairs_cp'], 'pairs_ce': [], 'out_e': set(), 'flagset': {**flags, 'enzyextract': set()}}
        P[p] = (R2, x, J)
    return P, [p for p in T.SET['papers'] if p in P] or list(P)


PM = main_papers()
PB, BASIC_ORDER = basic_papers()
MAIN_ORDER = list(PM)
COMPS = {   # name: (P, papers, the scorer's comparison key, the committed results)
    'opus_with_rules': (PM, MAIN_ORDER, 'catlog_vs_plain'),
    'opus': (PB, BASIC_ORDER, 'catlog_vs_plain'),
    'enzyextract': (PM, MAIN_ORDER, 'catlog_vs_enzyextract'),
}
SET = json.loads((HERE / 'run' / 'results_set.json').read_text())
BASIC = json.loads((HERE / 'run_basic' / 'results_basic.json').read_text())


def committed(name, rule):
    return BASIC['rules'][rule] if name == 'opus' else SET['rules'][rule][COMPS[name][2]]


def papers_of(name):
    P, papers, comp = COMPS[name]
    return [p for p in papers if comp != 'catlog_vs_enzyextract' or P[p][1]['covered']]


# ------------------------------------------------------------------ F1 with the registered bootstrap
def f1_boot(rs, Bn=10000, seed=20261031):
    a = {k: np.array([r[k] for r in rs], float) for k in ('ref', 'x_held', 'x_n', 'y_held', 'y_n')}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(rs), (Bn, len(rs)))
    f = lambda h, n, ref: 2 * h / np.maximum(n + ref, 1)  # noqa: E731
    fx = float(f(a['x_held'].sum(), a['x_n'].sum(), a['ref'].sum()))
    fy = float(f(a['y_held'].sum(), a['y_n'].sum(), a['ref'].sum()))
    d = f(a['x_held'][idx].sum(1), a['x_n'][idx].sum(1), a['ref'][idx].sum(1)) - f(a['y_held'][idx].sum(1), a['y_n'][idx].sum(1), a['ref'][idx].sum(1))
    lo, hi = np.percentile(d, [2.5, 97.5])
    # the same draws give the registered recall and precision intervals (T.boot): checked by the caller
    rec = a['x_held'][idx].sum(1) / np.maximum(a['ref'][idx].sum(1), 1) - a['y_held'][idx].sum(1) / np.maximum(a['ref'][idx].sum(1), 1)
    pre = a['x_held'][idx].sum(1) / np.maximum(a['x_n'][idx].sum(1), 1) - a['y_held'][idx].sum(1) / np.maximum(a['y_n'][idx].sum(1), 1)
    return ({'x': fx, 'y': fy, 'diff': fx - fy, 'lo': float(lo), 'hi': float(hi)},
            [float(v) for v in np.percentile(rec, [2.5, 97.5])], [float(v) for v in np.percentile(pre, [2.5, 97.5])])


res = {'note': __doc__.split('\n\n')[0], 'rule_shown_in_fig3': SHOWN, 'inputs': {
    'results_set': 'run/results_set.json', 'results_basic': 'run_basic/results_basic.json',
    'values': 'work/three_way_test_20261118/values.json.gz', 'frozen_rejected': f'{FREEZE}:rejected.jsonl'},
    'f1': {}, 'per_metric': {}, 'classes': {}, 'catlog_misses': {}}
for rule in T.RULES:
    res['f1'][rule], res['per_metric'][rule] = {}, {}
    for name, (P, _papers, comp) in COMPS.items():
        ps = papers_of(name)
        rebuilt = T.endpoints(comp, P, [p for p in COMPS[name][1]], rule)
        reg = committed(name, rule)
        for k in ('papers', 'papers_with_a_wrong_number', 'recall', 'precision', 'totals'):
            stop(f'{name} {rule} all.{k}: the rebuilt papers give the committed result', rebuilt['all'][k] == reg['all'][k])
        stop(f'{name} {rule}: papers', len(ps) == reg['all']['papers'])
        res['per_metric'][rule][name] = {}
        for metric in ('all', 'kcat', 'Km', 'kcat/Km'):
            rs = [T.paper_row(comp, p, *P[p], rule, metric) for p in ps]
            f1, rci, pci = f1_boot(rs)
            e = rebuilt[metric]
            stop(f'{name} {rule} {metric}: the F1 draws give the registered recall interval', [round(v, 12) for v in rci] == [round(e['recall']['lo'], 12), round(e['recall']['hi'], 12)])
            stop(f'{name} {rule} {metric}: the F1 draws give the registered precision interval', [round(v, 12) for v in pci] == [round(e['precision']['lo'], 12), round(e['precision']['hi'], 12)])
            res['per_metric'][rule][name][metric] = {'papers': e['papers'], 'papers_with_a_wrong_number': e['papers_with_a_wrong_number'],
                                                     'precision': e['precision'], 'recall': e['recall'], 'f1': f1, 'totals': e['totals']}
        res['f1'][rule][name] = res['per_metric'][rule][name]['all']['f1']

# ------------------------------------------------------------------ each value's class, per source and comparison
for name, (P, _papers, comp) in COMPS.items():
    sx, sy, _pk = T.COMPARISONS[comp]
    out = {sx: Counter(), sy: Counter()}
    for p in papers_of(name):
        R, x, J = P[p]
        for s in (sx, sy):
            for k in range(len(R[s])):
                if T.in_scope(comp, s, k, R, x):
                    out[s]['agreed' if k not in x['flagset'][s] else J[s].get(k, 'cannot_decide')] += 1
    res['classes'][name] = {('catlog' if s == 'catlog' else 'other'): dict(sorted(c.items())) for s, c in out.items()}


# ------------------------------------------------------------------ CatLog's misses under the rule Fig. 3 shows
def frozen(name):
    txt = subprocess.run(['git', '-C', str(REPO), 'show', f'{FREEZE}:{name}'], capture_output=True, text=True, check=True).stdout
    return [json.loads(ln) for ln in txt.splitlines() if ln.strip()]


ALLP = set(PM) | set(PB)
REJ = {}
for r in frozen('rejected.jsonl'):
    if r.get('pmid') in ALLP and isinstance(r.get('value'), (int, float)):
        REJ.setdefault(r['pmid'], []).append(r)
NUM = re.compile(r'\d+(?:\.\d+)?')


def reason(why):
    w = str(why[0] if isinstance(why, list) else why)
    if w.startswith('audit: reprinted') or 'reprint' in w.lower():
        return 'printed again from an earlier paper'
    if w.startswith('audit: partial constant'):
        return "one product's or one site's share of a constant"
    if w.startswith('audit'):
        return 'other audit finding'
    if w.lower().startswith('verifier_reject') and 'duplicat' in w.lower():
        return 'a repeat within the paper'
    return 'other check: ' + re.split(r'[:(]', w)[0].strip()


right, neutral = T.RULES[SHOWN]
for name, (P, _papers, comp) in COMPS.items():
    sx, sy, pk = T.COMPARISONS[comp]
    cats, n_ref, n_miss = Counter(), 0, 0
    examples = {}
    for p in papers_of(name):
        R, x, J = P[p]
        flags = x['flagset']
        inm = lambda s, k: T.in_scope(comp, s, k, R, x)  # noqa: E731
        keep = {s: [k for k in range(len(R[s])) if inm(s, k) and J[s].get(k) not in neutral and J[s].get(k) != 'cannot_decide'] for s in (sx, sy)}
        ok = {s: {k for k in keep[s] if k not in flags[s] or J[s].get(k) in right} for s in (sx, sy)}
        pairs = [(a, b) for a, b in x[pk] if inm(sx, a) and inm(sy, b)]
        in_pair = {sx: {a for a, _ in pairs}, sy: {b for _, b in pairs}}
        miss = [b for a, b in pairs if b in ok[sy] and a not in ok[sx]] + [k for k in ok[sy] if k not in in_pair[sy]]
        n_miss += len(miss)
        for k in miss:
            o = R[sy][k]
            nums = set(NUM.findall(o.get('raw') or ''))
            hit = [r for r in REJ.get(p, []) if r['metric'] == o['metric'] and abs(r['value'] - o['value']) <= TOL * max(abs(r['value']), abs(o['value']))
                   and nums and nums <= set(NUM.findall(str(r.get('raw_value') or '')))]
            c = reason(hit[0]['why']) if hit else 'not removed by CatLog'
            cats[c] += 1
            if hit and len(examples.setdefault(c, [])) < 5:
                examples[c].append({'pmid': p, 'metric': o['metric'], 'printed': o.get('raw'), 'why': str(hit[0]['why'][0] if isinstance(hit[0]['why'], list) else hit[0]['why'])[:300]})
    reg = committed(name, SHOWN)['all']['totals']
    stop(f'{name}: the misses are the reference less the values CatLog holds', n_miss == reg['ref'] - reg['x_held'])
    res['catlog_misses'][name] = {'rule': SHOWN, 'reference': reg['ref'], 'catlog_holds': reg['x_held'], 'misses': n_miss,
                                  'removed_by_catlog_before_the_freeze': {c: n for c, n in cats.most_common() if c != 'not removed by CatLog'},
                                  'not_removed_by_catlog': cats['not removed by CatLog'], 'examples': examples}

OUT.write_text(json.dumps(res, indent=1, default=str) + '\n')
print(f'wrote {OUT.relative_to(REPO)}')
for rule in T.RULES:
    print(rule)
    for name in COMPS:
        e = res['per_metric'][rule][name]['all']
        print(f"  {name:16s} P {e['precision']['x']:.3f}/{e['precision']['y']:.3f} {e['precision']['diff']:+.3f} ({e['precision']['lo']:+.3f} to {e['precision']['hi']:+.3f})"
              f" | R {e['recall']['x']:.3f}/{e['recall']['y']:.3f} {e['recall']['diff']:+.3f} ({e['recall']['lo']:+.3f} to {e['recall']['hi']:+.3f})"
              f" | F1 {e['f1']['x']:.3f}/{e['f1']['y']:.3f} {e['f1']['diff']:+.3f} ({e['f1']['lo']:+.3f} to {e['f1']['hi']:+.3f})")
for name, m in res['catlog_misses'].items():
    print(name, 'misses', m['misses'], 'removed by CatLog:', m['removed_by_catlog_before_the_freeze'], 'not removed:', m['not_removed_by_catlog'])
