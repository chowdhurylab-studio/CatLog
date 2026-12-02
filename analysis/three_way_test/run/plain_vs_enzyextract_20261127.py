"""The plain reading against EnzyExtract (PLAN.md's secondaries, defined on 27 November before it was computed): on the
586 three-way papers, with the measures of endpoints 2 and 4, under the primary rule. Scope: the registered kcat-record
rule on each side's own records. The plain reading's values are grouped into records by enzyme, organism, variant,
substrate, cosubstrate, pH, temperature and place as written, and a value counts when its record holds a kcat in the
reading's rows as written, before exact repeats are dropped, as CatLog's records are flagged (every plain value, those
matching no CatLog value included); EnzyExtract's out-of-scope rule is unchanged. Pairs from the registered matcher,
among the values in scope on both sides; verdicts as judged in the main test, a value agreed with CatLog right. Uses build.py's own paper_row, sign test
and bootstrap (B 10,000, seed 20261031), with one comparison added; first checks that the same inputs reproduce the
committed CatLog-against-EnzyExtract endpoints exactly.
  python3 -I -B run/plain_vs_enzyextract_20261127.py <test folder> <out json>"""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
sys.path.insert(0, str(HERE))
import run_sessions as RS  # noqa: E402
T = RS.build()


FIELDS = ('enzyme', 'organism', 'variant', 'substrate', 'cosub', 'pH', 'temp', 'where')


def group(v):
    """A plain value's record: its fields as the reading wrote them (only outer spaces trimmed)."""
    return tuple(str(v.get(f) if v.get(f) is not None else '').strip() for f in FIELDS)


def plain_scope(p, pv):
    """Indices of the plain values (after exact repeats are dropped) whose own record holds a kcat. The record's kcat is
    looked for in the reading's rows as written, before the test drops exact repeats, as CatLog's records are flagged
    (a second agent's check, 27 November: the first version stripped signs, merging a '+' and a '-' assay record, and
    looked for the kcat after repeats were dropped)."""
    keep = T.B.no_repeats
    T.B.no_repeats = lambda out: out                 # the rows plain_values keeps, before exact repeats are dropped
    try:
        rows, _ = T.plain_values(HERE / 'run' / 'plain' / f'{p}.json', p)
    finally:
        T.B.no_repeats = keep
    with_kcat = {group(v) for v in rows if v['metric'] == 'kcat'}
    return {j for j, v in enumerate(pv) if group(v) in with_kcat}


allv = T.values()
key = json.loads((HERE / 'run' / 'key.json').read_text())
committed = json.loads((HERE / 'run' / 'results_set.json').read_text())
census = [p for p in T.SET['papers'] if (HERE / 'run' / 'plain' / f'{p}.json').exists()]
P, stats = {}, Counter()
for p in census:
    R, _ = T.readings(p, allv, HERE / 'run')
    x = {**key[p], 'out_e': set(key[p]['out_e']), 'flagset': {s: set(v) for s, v in key[p]['flags'].items()}}
    V = T.read_checks(HERE / 'run' / 'judged' / p, x['parts']) if x['parts'] else {}
    J = {s: {} for s in R}
    for i, (s, k) in x['index'].items():
        if k in x['flagset'][s]:
            J[s][k] = ((V or {}).get(i) or {}).get('verdict', 'cannot_decide')
    if x['covered']:
        ps = sorted(plain_scope(p, R['plain']))
        es = [k for k in range(len(R['enzyextract'])) if k not in x['out_e']]     # in-scope values on both sides
        m, _, _ = T.C.match([R['plain'][j] for j in ps], [R['enzyextract'][k] for k in es])
        x['pairs_pe'], x['plain_scope'] = [(ps[a], es[b]) for a, b, _ in m], set(ps)
        cp = {b for _, b in key[p]['pairs_cp']}
        stats['plain values'] += len(R['plain'])
        stats['plain values in scope'] += len(ps)
        stats['plain values matching no CatLog value'] += sum(1 for j in range(len(R['plain'])) if j not in cp)
        stats['of those, in scope'] += sum(1 for j in ps if j not in cp)
        stats['plain-EnzyExtract pairs'] += len(x['pairs_pe'])
    P[p] = (R, x, J)
covered = [p for p in census if P[p][1]['covered']]
check = T.endpoints('catlog_vs_enzyextract', P, census, T.PRIMARY)
same = check == committed['rules'][T.PRIMARY]['catlog_vs_enzyextract']
assert same, 'the inputs do not reproduce the committed CatLog-against-EnzyExtract endpoints'
T.COMPARISONS['plain_vs_enzyextract'] = ('plain', 'enzyextract', 'pairs_pe')
registered_in_scope = T.in_scope


def in_scope(comp, s, k, R, x):
    if comp == 'plain_vs_enzyextract':
        return k in x['plain_scope'] if s == 'plain' else k not in x['out_e']
    return registered_in_scope(comp, s, k, R, x)


T.in_scope = in_scope
res = T.endpoints('plain_vs_enzyextract', P, covered, T.PRIMARY)
for m, e in res.items():                     # build.py names the first side 'catlog'; here it is the plain reading
    w = e['papers_with_a_wrong_number']
    e['papers_with_a_wrong_number'] = {'plain': w.pop('catlog'), 'enzyextract': w['enzyextract'], 'only_plain': w.pop('only_catlog'),
                                       'only_enzyextract': w['only_enzyextract'], 'sign_test_p': w['sign_test_p']}
OUT.write_text(json.dumps({'definition': __doc__, 'papers': len(covered), 'reproduces_committed_catlog_vs_enzyextract': same,
                           'scope': dict(stats), 'rule': T.PRIMARY, 'endpoints': res}, indent=1, default=str) + '\n')
e = res['all']
w = e['papers_with_a_wrong_number']
print('papers', len(covered), '| reproduces the committed CatLog-EnzyExtract endpoints:', same, '| scope', dict(stats))
print(f"wrong-number papers: plain {w['plain']} vs EnzyExtract {w['enzyextract']} (only plain {w['only_plain']}, only EnzyExtract "
      f"{w['only_enzyextract']}, P {w['sign_test_p']:.2g})")
for k in ('recall', 'precision'):
    print(f"{k}: plain {e[k]['x']:.3f} EnzyExtract {e[k]['y']:.3f} diff {e[k]['diff']:+.3f} ({e[k]['lo']:+.3f} to {e[k]['hi']:+.3f})")
for m in ('kcat', 'Km', 'kcat/Km'):
    w = res[m]['papers_with_a_wrong_number']
    print(f"  {m}: wrong-number papers {w['plain']} vs {w['enzyextract']} (P {w['sign_test_p']:.2g}) | recall {res[m]['recall']['diff']:+.3f} "
          f"({res[m]['recall']['lo']:+.3f} to {res[m]['recall']['hi']:+.3f}) | precision {res[m]['precision']['diff']:+.3f} "
          f"({res[m]['precision']['lo']:+.3f} to {res[m]['precision']['hi']:+.3f})")
