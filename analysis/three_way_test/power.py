#!/usr/bin/env python3
"""How many papers the three-way test needs (PLAN.md "How many papers"), run before any paper of the test is read.
Sizes now include the people-reviewed set (1,257 papers; PLAN.md as amended).

  python3 -I -B power.py        -> power_results.json, and the table on stdout

The primary sign test compares CatLog with the plain reading on papers holding a wrong number. A simulated test draws N
papers, with replacement, from the 230 papers of the two earlier tests (the random test and the locked test: `per_paper`
of their results.json; the kind of every wrong value from accuracy_check_20261114/supp_wrong_values.tsv). It counts the
papers where only one side holds a wrong value and runs the exact two-sided sign test. "Decides" means P < 0.05 with the
plain reading holding more; the share of simulated tests that decide is the power.

Per-paper flags, three ways (the earlier tests' verdicts were not this test's nine; supp_wrong_values.tsv maps them):
  counted   the earlier tests' count: any wrong value (plain 9 papers, CatLog 3). The ratio the main chat named.
  number_a  this test's "wrong number" (another scale, not this metric, not in the paper): the plain reading's Hill and
            activator constants (wrong_metric, 6 papers) count; its values the paper credits to earlier work
            (not_measured_here, 3 papers) do not. CatLog: its 34 unit changes in 9973343 and 10447675, which the locked
            test's page check found right from the paper's own numbers, as corrected misprints (not a wrong number);
            7334001 (wrong_scale, 2 judges of 3) counts. Plain 6, CatLog 1.
  number_b  as number_a, with the 34 counted at another scale. Plain 6, CatLog 3.
Each also with the plain reading's wrong papers halved (each of its wrong papers keeps its flag with probability 1/2 in a
simulated test), and with no difference at all (each drawn paper's two sides swapped at random: the false-claim rate).

The second sign test, CatLog against EnzyExtract, resamples the broad test's 300 papers as corrected (CORRECTIONS.md):
EnzyExtract alone 76, both 2, CatLog alone 0."""
import csv, json
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EV = HERE.parents[2] / 'paper' / 'evidence'
FILES = {'random': EV / 'random_papers_20261104' / 'full_record' / 'results.json',
         'locked': EV / 'locked_test_20261109' / 'result' / 'results.json'}
WRONG = EV / 'accuracy_check_20261114' / 'supp_wrong_values.tsv'
UNIT_CHANGES = {'9973343', '10447675'}   # the locked test's 34 unit changes, right on its page check
SEED, SIMS = 20261118, 20000
SIZES = (300, 400, 500, 600, 700, 800, 900, 1000, 1130, 1257)   # 1,257 papers in the set; about 1,130 analysed if 1 in 10 is refused


def load():
    kinds = defaultdict(Counter)
    for r in csv.DictReader(open(WRONG), delimiter='\t'):
        kinds[(r['test'], r['pmid'], r['source'].lower())][r['final_verdict']] += 1
    rows = []
    for t, f in FILES.items():
        for p, x in json.loads(f.read_text())['per_paper'].items():
            kp, kc = kinds.get((t, p, 'plain'), Counter()), kinds.get((t, p, 'catlog'), Counter())
            assert sum(kp.values()) == x['plain']['wrong'] and sum(kc.values()) == x['catlog']['wrong'], (t, p)
            rows.append({'test': t, 'pmid': p,
                         'counted': (x['plain']['wrong'] > 0, x['catlog']['wrong'] > 0),
                         'number_a': (kp['wrong_metric'] > 0, kc['wrong_scale'] > 0 and p not in UNIT_CHANGES),
                         'number_b': (kp['wrong_metric'] > 0, kc['wrong_scale'] > 0)})
    return rows


def ptable(nmax):
    """Exact two-sided sign test P for every (b, c) with b + c <= nmax. The tails are summed as Python integers (a numpy
    cumsum overflows int64 at 64 to 69 discordant papers: fixed 18 November, before the amended registration)."""
    P = np.ones((nmax + 1, nmax + 1))
    for n in range(1, nmax + 1):
        acc, tail = 0, []
        for i in range(n + 1):
            acc += comb(n, i)
            tail.append(acc / 2 ** n)
        for b in range(n + 1):
            P[b, n - b] = min(1.0, 2 * tail[min(b, n - b)])
    return P


def simulate(plain, catlog, N, rng, halve=False, swap=False):
    plain, catlog = np.asarray(plain, bool), np.asarray(catlog, bool)
    idx = rng.integers(0, len(plain), (SIMS, N))
    pw, cw = plain[idx], catlog[idx]
    if halve:  # each wrong plain paper of the pool keeps its flag with probability 1/2, once per simulated test
        keep = rng.random((SIMS, len(plain))) < 0.5
        pw = pw & np.take_along_axis(keep, idx, 1)
    if swap:
        s = rng.random((SIMS, N)) < 0.5
        pw, cw = np.where(s, cw, pw), np.where(s, pw, cw)
    b, c = (pw & ~cw).sum(1), (cw & ~pw).sum(1)
    P = ptable(int((b + c).max()) if len(b) else 0)
    p = P[b, c]
    return {'decides_plain_more': float(np.mean((p < 0.05) & (b > c))), 'claims_catlog_more': float(np.mean((p < 0.05) & (c > b))),
            'mean_plain_only': float(b.mean()), 'mean_catlog_only': float(c.mean())}


def main():
    rows = load()
    out = {'pool': {'papers': len(rows), 'by_test': dict(Counter(r['test'] for r in rows))}, 'seed': SEED, 'sims': SIMS, 'sizes': SIZES,
           'flags': {k: {'plain_papers': sum(r[k][0] for r in rows), 'catlog_papers': sum(r[k][1] for r in rows),
                         'both': sum(r[k][0] and r[k][1] for r in rows)} for k in ('counted', 'number_a', 'number_b')},
           'catlog_vs_plain': {}, 'catlog_vs_enzyextract': {}}
    rng = np.random.default_rng(SEED)
    for k in ('counted', 'number_a', 'number_b'):
        pl, ca = [r[k][0] for r in rows], [r[k][1] for r in rows]
        for variant, kw in (('as seen', {}), ('plain wrong papers halved', {'halve': True}), ('no difference (sides swapped)', {'swap': True})):
            out['catlog_vs_plain'][f'{k} / {variant}'] = {N: simulate(pl, ca, N, rng, **kw) for N in SIZES}
    ee = [True] * 76 + [True] * 2 + [False] * 222
    cl = [False] * 76 + [True] * 2 + [False] * 222
    out['catlog_vs_enzyextract']['as the corrected broad test'] = {N: simulate(ee, cl, N, rng) for N in SIZES}
    (HERE / 'power_results.json').write_text(json.dumps(out, indent=1) + '\n')
    print('flags in the pool of', len(rows), 'papers:', out['flags'])
    print('\nCatLog against the plain reading: share of simulated tests whose sign test decides (plain more), by papers analysed')
    print('scenario'.ljust(52) + ''.join(f'{N:>7}' for N in SIZES))
    for s, r in out['catlog_vs_plain'].items():
        key = 'claims_catlog_more' if 'swapped' in s else 'decides_plain_more'
        extra = '  (either way: ' + ', '.join(f"{r[N]['decides_plain_more'] + r[N]['claims_catlog_more']:.3f}" for N in (800, 1130)) + ' at 800, 1130)' if 'swapped' in s else ''
        print(s.ljust(52) + ''.join(f'{r[N][key]:>7.0%}' for N in SIZES) + extra)
    print('\nmean papers with a wrong value on one side only (plain; CatLog), at 800 and 1130:')
    for s, r in out['catlog_vs_plain'].items():
        if 'swapped' not in s:
            print('  ' + s + ': ' + '; '.join(f"{N}: {r[N]['mean_plain_only']:.1f}; {r[N]['mean_catlog_only']:.1f}" for N in (800, 1130)))
    r = out['catlog_vs_enzyextract']['as the corrected broad test']
    print('\nCatLog against EnzyExtract (corrected broad test resampled): ' + ', '.join(f"{N}: {r[N]['decides_plain_more']:.0%}" for N in SIZES))


if __name__ == '__main__':
    main()
