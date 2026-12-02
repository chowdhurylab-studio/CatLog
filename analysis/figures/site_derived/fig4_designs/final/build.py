"""Fig. 4, final for the owner (27 November 2026): co-learning in four plain panels, PNG only. Design C, which won the
blind judging, with design D's panel a and the judges' fixes as the coordinating chat settled them. Checked
independently the same day (CHECK.md): c now counts papers by when they were first read (118 of 8,991, not 121), d is
titled by what it counts (times, not papers), its totals are in ink and its blocks are step areas.
30 Nov 2026, colour code: a's database row is navy (was brown) and d's one rule Fig. 1's pale catalogue green (was mint).
2 Dec 2026, d's halves named (the owner found the two directions confusing): After the rule above the line and Applied
back below it, by the y axis at the size of its title; its totals read 'on papers read after the rule' and 'applied back to
papers read before the rule'.

  a  Errors found        CatLog's values its checks removed (red) or corrected (green), each value once: under Audits when
                         an audit found it, else under Searches when a search for the same error did, else under Unit and
                         label checks (a fixed order, not the order in time: the 12 values a database check found before
                         an audit did sit under Audits); and 1.6 mm lower the database values CatLog's reading corrects
                         (navy); each count bold at its bar's end in the bar's colour (D's panel a, as Fig. 3 draws counts)
  b  Rules written       the 73 rules over papers read from the 12th paper on (32 in force there, as the checked builder
                         draws them), stacked by who found the error each answers; each learned layer named at its end,
                         its count bold in ink
  c  Misprinted unit headers caught   one rule start to finish, papers by when they were first read: 7 of the 1,285
                         papers read before it, 118 of the 8,991 read after it (each at its catch), each count over its
                         span in grey. The rule acted on 121 papers: the other 3 were read before it and caught after it,
                         when read again or fixed after reading, and d counts them as applied back
  d  Times the rules acted            the 16 rules and flags that acted on ten or more papers, per 100 papers read, in
                         steps of 500 papers (the last 276), each block one filled step area with no edges inside it (bar
                         edges ran through the block names): above the line the rule was in place when the paper was read
                         (2,966), below it was applied back (2,945), both totals in ink (they hold both blocks); the one
                         rule that holds most of the latter in Fig. 1's pale catalogue green, named on its block

Numbers: the checked builder ../../fig4_errors/build_fig4_preview.py, imported (it computes and asserts everything at
import and writes nothing), for b, c and d; ../../data/catlog_errors_freeze.json, ../../data/overview_freeze.json,
../../fig4_combined/relations.json, ../../fig4_checks/all_split.json and ../../fig4_errors/kinds.json for a; the
learning evidence's tests.json for the legend's audit counts. Every number drawn or named in the legend draft is checked
against its file here (lean.same stops the build when one differs) and written to numbers.tsv with its source. The
build also stops when two texts overlap, a text touches a mark it does not name or leaves the block it names, a text
comes within 1 mm of the page's edge, the page keeps more than 2 mm of white under its lowest text, a font or size is
not the owner's, a number on the art has no row in numbers.tsv, a number in README.md's panels, notes or legend draft
has none, or a mark read back off the PNG's pixels is not where its number puts it or not in its colour.

    python3 -I -B writing/figures/site_derived/fig4_designs/final/build.py      (seconds)
writes fig4.png and numbers.tsv beside this file and nothing else.
"""
import csv
import io
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent                  # writing/figures/site_derived/fig4_designs/final
SITE = HERE.parents[1]                                  # writing/figures/site_derived
FIGS = SITE.parent                                      # writing/figures (lean.py)
sys.path.insert(0, str(FIGS))
sys.path.insert(0, str(SITE / 'fig4_errors'))
import build_fig4_preview as B  # noqa: E402  (the checked builder: asserts at import, writes nothing)
import lean  # noqa: E402
# 30 Nov 2026, colour code: NAVY in place of BROWN (a's database row takes the databases' colour, as Fig. 1 and Fig. 2g)
from lean import Page, same, GREEN, RED, NAVY, SLATE, MINT, TAN, BLUE, INK  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.font_manager import FontProperties, findfont  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

W = lean.W                                              # 180 mm
PT = 25.4 / 72                                          # mm per point
FILL = '99'                                             # fills at alpha 0.6
ONE_FILL = '1F'                                         # d's one rule: Fig. 1's tint, 0.12 (30 Nov 2026, colour code)
SOFT = '#666666'                                        # the grey of c's spans (of 1,285, of 8,991), as design A's
KNOWN_FILL, KNOWN_LINE = '#D9D9D9', '#BDBDBD'           # rules from checking databases against papers: grey, as Fig. 1
SIZE, TITLE, LETTER, BIG = 6.5, 7.0, 8.0, 7.0          # pt: labels, ticks; titles; letters; bold counts (as Fig. 3)

NUMBERS = []                                            # (panel, what, value as drawn, source, on the art)


def number(panel, what, value, source, how='printed'):
    NUMBERS.append((panel, what, f'{value:,}' if isinstance(value, int) else value, source, how))
    return value


def fmt(n):
    return f'{n:,}'


BF = '../../fig4_errors/build_fig4_preview.py'           # the checked builder, as numbers.tsv names it
EV = 'writing/figures/fig4/v2/evidence/'

# =================================================================================== a: errors found (design D's a)
ERR = json.loads((SITE / 'data/catlog_errors_freeze.json').read_text())['catlog_errors']
REL = json.loads((SITE / 'fig4_combined/relations.json').read_text())
SPLIT = json.loads((SITE / 'fig4_checks/all_split.json').read_text())
OVER = json.loads((SITE / 'data/overview_freeze.json').read_text())
KINDS = json.loads((SITE / 'fig4_errors/kinds.json').read_text())
SRC_E = '../../data/catlog_errors_freeze.json catlog_errors'
SRC_R = '../../fig4_combined/relations.json'
ALL = REL['left']['all']
same("a: CatLog's values found wrong: all, removed, corrected (relations.json = all_split.json)",
     {k: ALL[k] for k in ('values', 'removed', 'corrected')}, {k: SPLIT['all'][k] for k in ('values', 'removed', 'corrected')})
same('a: all values and papers (relations.json = catlog_errors_freeze.json)', (ALL['values'], ALL['papers']),
     (ERR['all']['values'], ERR['all']['papers']))
same('a: the searches removed every value they found (reprinted, one-product constants, others)', ERR['sweep']['values'],
     ERR['sweep']['reprinted'] + ERR['sweep']['partial_constant'] + ERR['sweep']['other'])
same("a: removed = the audits' removed + the searches'", ALL['removed'], ERR['audit']['removed'] + ERR['sweep']['values'])
TWO = SPLIT['found_by_two_checks']
same('a: no value found by both an audit and a search', [k for k in TWO if 'audit' in k and 'sweep' in k], [])
OTHER = ALL['corrected'] - ERR['audit']['corrected']
same('a: values only the unit and label checks found (all corrected), two ways', OTHER,
     ALL['values'] - ERR['audit']['values'] - ERR['sweep']['values'])
same('a: and a third: units, labels, the misread cell and database differences, less the values an audit or a search '
     'also found (the 12 an audit found sit in two rows besides it)', OTHER,
     ERR['unit_fix']['values'] + ERR['label_fix']['values'] + ERR['misread_cell']['values']
     + ERR['difference_check']['values'] - sum(n for k, n in TWO.items() if 'audit' in k or 'sweep' in k)
     - TWO['audit + unit_fix + difference_check'])
S20 = {r['database']: r for r in OVER['figures']['S20_corrections_by_cause_and_database']['rows']}
DB = S20['All, each value once']['all_causes']
same("a: database values CatLog's reading corrects, and their papers (overview S20, relations.json, kinds.json)",
     (DB, REL['papers']['all_databases']), (REL['fig2f']['export_corrected'], KINDS['bars']['databases']['papers']))
same('a: the same values in kinds.json', DB, KINDS['bars']['databases']['values'])
same('a: the database values by who decided them (an agent, code)', sum(REL['found_by']['values'].values()), DB)
PARTS = {'units': ERR['unit_fix']['values'] - TWO['audit + unit_fix'] - TWO['sweep + unit_fix']
         - TWO['audit + unit_fix + difference_check'],
         'label': ERR['label_fix']['values'] - TWO['audit + label_fix'], 'cell': ERR['misread_cell']['values'],
         'differences': ERR['difference_check']['values'] - TWO['audit + unit_fix + difference_check']}
same("a: the unit and label checks' row by check (each value once)", PARTS,
     {'units': 334, 'label': 86, 'cell': 1, 'differences': 0})
same('a: they sum to the row', sum(PARTS.values()), OTHER)
same('a: the rows, as the brief gives them', (ERR['audit']['removed'], ERR['audit']['corrected'], ERR['sweep']['values'],
                                              OTHER, DB), (226, 39, 1873, 421, 4128))
A_ROWS = [  # (row name, [(value, colour)])
    ('Audits', [(number('a', 'audits: removed', ERR['audit']['removed'], f'{SRC_E}.audit.removed'), RED),
                (number('a', 'audits: corrected', ERR['audit']['corrected'], f'{SRC_E}.audit.corrected'), GREEN)]),
    ('Searches for the same error', [(number('a', 'searches for the same error: removed', ERR['sweep']['values'],
                                             f'{SRC_E}.sweep.values (all removed: 1,145 reprinted, 369 one-product '
                                             'constants, 359 others)'), RED)]),
    ('Unit and label checks', [(number('a', 'unit and label checks, values no audit or search found: corrected', OTHER,
                                       f'{SRC_R} left.all.corrected (460) less {SRC_E}.audit.corrected (39); '
                                       '= all.values - audit.values - sweep.values; = the checks less overlaps '
                                       '(../../fig4_checks/all_split.json)'), GREEN)]),
    # 30 Nov 2026, colour code: navy (was brown), the databases' colour in Fig. 1 and in Fig. 2g, which draws these papers
    ('In the databases', [(number('a', "database values CatLog's reading corrects, each value once", DB,
                                  '../../data/overview_freeze.json figures.S20_corrections_by_cause_and_database'
                                  f'.rows[All, each value once].all_causes (= {SRC_R} fig2f.export_corrected)'), NAVY)]),
]
same("a: CatLog's three rows hold each of its values once", sum(v for _, bars in A_ROWS[:3] for v, _ in bars),
     ALL['values'])

# ========================================================================================= b: rules written
ORDER = ('known', 'people', 'with', 'agents', 'code')    # bottom to top, as the checked builder stacks them
B_NAMES = {'people': 'people', 'with': 'people with an agent', 'agents': 'checking agents', 'code': 'code checks'}
B_COL = {'known': (KNOWN_FILL, KNOWN_LINE), 'people': (TAN + FILL, TAN), 'with': (BLUE + FILL, BLUE),
         'agents': (MINT + FILL, MINT), 'code': (SLATE + FILL, SLATE)}
same('b: rules by who found the error (A_COUNT)', {g: B.A_COUNT[g] for g in ORDER},
     {'known': 25, 'people': 5, 'with': 21, 'agents': 13, 'code': 9})
same('b: rules in all; the last entered at', (len(B.ENTRY), max(p for p, _ in B.ENTRY)), (73, 9900))
same('b: papers read at the end', B.NOW, 10276)
FIRST = 12                                              # the stack starts at the 12th paper read, as the checked builder
same('b: rules in force at the first paper and at the 12th (in_force)', (B.in_force(0), B.in_force(FIRST)), (11, 32))
B_STEPS = sorted({FIRST, B.NOW} | {p for p, _ in B.ENTRY if p > FIRST})


def b_count(g, x):
    return sum(1 for p, gg in B.ENTRY if gg == g and p <= x)


same('b: the stack at its start, by layer', {g: b_count(g, FIRST) for g in ORDER},
     {'known': 25, 'people': 0, 'with': 4, 'agents': 2, 'code': 1})

# ========================================================================= c: misprinted unit headers caught
C_BEFORE = sorted(B.BEFORE.values())
# c sets papers read before the rule against papers read after it ('7 of 1,285', '118 of 8,991'), so a paper counts by
# when it was first read (POS). Three of the 121 papers the rule acted on were first read before it and caught after it,
# when read again or fixed after reading: they are not among the 8,991, and d counts them as applied back (READ_BEFORE).
C_LATE = {p: (B.POS[p], x) for p, x in B.AFTER.items() if B.POS[p] < B.RULE_AT}
same('c: papers first read before the rule and caught after it (first read at, caught at)', C_LATE,
     {'18093993': (347, 6508), '21094652': (514, 6662), '36756200': (404, 1673)})
same("c: they are the header rule's papers applied back in d", set(C_LATE), B.READ_BEFORE['PP1'])
C_AFTER = sorted(x for p, x in B.AFTER.items() if p not in C_LATE)      # first read after the rule, at their catch
same('c: papers caught before the rule; first read after it and caught; the rule at', (len(C_BEFORE), len(C_AFTER),
     B.RULE_AT), (7, 118, 1285))
same('c: the rule acted on 121 papers in all (the Results, the rules list)', len(B.AFTER), 121)
same('c: papers read after the rule', B.NOW - B.RULE_AT, 8991)
same('c: every catch before the rule is before it, every catch after after it',
     (max(C_BEFORE) < B.RULE_AT, min(C_AFTER) >= B.RULE_AT), (True, True))
C_VALUES_AFTER = sum(n for p, n in B.REACH['PP1'].items() if p not in C_LATE)
C_RATES = (B.B_RATES[0], B.B_RATES[1], round(1000 * len(C_AFTER) / (B.NOW - B.RULE_AT), 1),
           round(1000 * C_VALUES_AFTER / (B.NOW - B.RULE_AT)))
same('c: papers and values caught per 1,000 papers read, before the rule and after it', C_RATES, (5.4, 161, 13.1, 149))

# ============================================================================== d: papers the rules acted on
D_BIN = 500                                              # papers read per step (the last step: the last 276)
D_EDGES = list(range(0, B.NOW, D_BIN)) + [B.NOW]
D_N = len(D_EDGES) - 1
D_WIDTH = [D_EDGES[i + 1] - D_EDGES[i] for i in range(D_N)]
same('d: steps and the last step\'s papers', (D_N, D_WIDTH[-1]), (21, 276))
D_ONE = 'RA10'                                           # the rule drawn apart: Record < x, > x and not-detected values
UP_O, UP_1, DN_O, DN_1 = ([0] * D_N for _ in range(4))   # in place / applied back; the other 15 / the one rule
for k in B.LEARNED:
    for p in B.REACH[k['id']]:
        i = min(B.POS[p] // D_BIN, D_N - 1)
        back = p in B.READ_BEFORE[k['id']]
        if k['id'] == D_ONE:
            (DN_1 if back else UP_1)[i] += 1
        else:
            (DN_O if back else UP_O)[i] += 1
same('d: the rules and flags drawn (ten or more papers); of them flags', (len(B.LEARNED),
     sorted(k['id'] for k in B.LEARNED if k['flag'])), (16, ['PP5', 'PP6']))
same('d: times they acted, of them on papers read before the rule (FULL_BACK)', B.FULL_BACK, (2945, 5911))
D_UP, D_DN = sum(UP_O) + sum(UP_1), sum(DN_O) + sum(DN_1)
same('d: rule in place when the paper was read; applied back', (D_UP, D_DN), (2966, 2945))
D_PAPERS = (len({p for k in B.LEARNED for p in B.REACH[k['id']] if p not in B.READ_BEFORE[k['id']]}),
            len({p for k in B.LEARNED for p in B.READ_BEFORE[k['id']]}))
same('d: papers under the two totals (the totals count times: a paper two rules acted on counts twice, so the title '
     'says times, not papers)', D_PAPERS, (2628, 2793))
same('d: the one rule: applied back, in place', (sum(DN_1), sum(UP_1)), (2609, 1595))
same('d: the other 15: applied back, in place', (sum(DN_O), sum(UP_O)), (336, 1371))
same('d: the one rule is Record < x, > x and not-detected values, found by checking agents, at 6,839 papers read',
     (B.text_of(B.LABEL[D_ONE]), B.finder(D_ONE), B.act_at(D_ONE)),
     ('Record < x, > x and not-detected values', 'agents', 6839))


def per100(counts):
    return [100 * c / w for c, w in zip(counts, D_WIDTH)]


UO, U1, DO, D1 = per100(UP_O), per100(UP_1), per100(DN_O), per100(DN_1)

# ================================================================= numbers the legend draft names (not on the art)
TESTS = json.loads((FIGS / 'fig4/v2/evidence/learning/tests.json').read_text())
TREND = next(t for t in TESTS['logistic'] if t['x'] == 'papers_at_read' and not t['covariates']
             and t['label'] == 'wrong ~ papers read when the value was read')
same('legend: random audits: values, refuted; odds ratio per 1,000 papers and P (the Results\')',
     (TESTS['snapshot']['values_audited'], TESTS['snapshot']['wrong'], round(TREND['odds_ratio'], 2), round(TREND['p'], 2)),
     (12502, 69, 0.98, 0.70))
G2 = REL['fig2g']
same('legend: the 984 papers: Fig. 2g\'s 709 (an agent judged a database misread), 37 copied a misprint only, 238 code',
     (G2['misread_papers'], G2['database_error_papers'] - G2['misread_papers'],
      REL['papers']['all_databases'] - G2['database_error_papers']), (709, 37, 238))
same('legend: values an agent judged, code decided', (REL['found_by']['values']['an agent'], REL['found_by']['values']['code']),
     (2694, 1434))
FOLD = (SITE / 'fig4_combined/README.md').read_text()
same('legend: only numbers 1.5-fold or more apart are checked (fig4_combined/README.md says so)',
     'Only numbers 1.5-fold or more apart are checked' in FOLD, True)
same('legend: values caught per 1,000 papers read before and after the header rule (B_RATES)', (B.B_RATES[1], B.B_RATES[3]),
     (161, 153))
same('legend: right values brought back (no unit in the header, ratio) and still out (D)',
     (sum(n for _, n, _ in B.D['unit']['back']), sum(n for _, n, _ in B.D['ratio']['back']), B.D['unit']['end']), (301, 36, 34))
STATUS = {s: sum(1 for k in B.RULES.values() if k['status'] == s) for s in ('rule', 'flag kept as printed', 'open')}
same('legend: kinds of error: rules, flags, open', (len(B.RULES), STATUS), (87, {'rule': 73, 'flag kept as printed': 4,
                                                                                  'open': 10}))
for what, v, src in (
        ("CatLog's values its checks found wrong, each once", fmt(ALL['values']), f'{SRC_R} left.all.values'),
        ('their papers', fmt(ALL['papers']), f'{SRC_R} left.all.papers'),
        ('removed, all', fmt(ALL['removed']), f'{SRC_R} left.all.removed'),
        ('corrected, all', fmt(ALL['corrected']), f'{SRC_R} left.all.corrected'),
        ('papers of the database values corrected', fmt(REL['papers']['all_databases']), f'{SRC_R} papers.all_databases'),
        ("of them, Fig. 2g's papers where an agent judged a database misread", fmt(G2['misread_papers']),
         f'{SRC_R} fig2g.misread_papers'),
        ('of them, papers where a database only copied a misprint', fmt(G2['database_error_papers'] - G2['misread_papers']),
         f'{SRC_R} fig2g.database_error_papers less misread_papers'),
        ('of them, papers that only code decided', fmt(REL['papers']['all_databases'] - G2['database_error_papers']),
         f'{SRC_R} papers.all_databases less fig2g.database_error_papers'),
        ('database values judged by an agent that knew which value was CatLog\'s', fmt(REL['found_by']['values']['an agent']),
         f'{SRC_R} found_by.values'),
        ('database values decided by code at an exact unit factor', fmt(REL['found_by']['values']['code']),
         f'{SRC_R} found_by.values'),
        ('database numbers checked only 1.5-fold or more from CatLog\'s', '1.5', '../../fig4_combined/README.md'),
        ('rules learned from errors found while CatLog read (73 less 25)', str(len(B.ENTRY) - B.A_COUNT['known']),
         f'{BF} A_COUNT'),
        ('rules and flags that acted on ten or more papers', str(len(B.LEARNED)), f'{BF} LEARNED'),
        ('times they acted', fmt(B.FULL_BACK[1]), f'{BF} FULL_BACK'),
        ("applied back by the one rule's pass over earlier papers", fmt(sum(DN_1)), f'{BF} READ_BEFORE[RA10]'),
        ('the one rule in place', fmt(sum(UP_1)), f'{BF} REACH less READ_BEFORE, RA10'),
        ('the other 15 applied back', fmt(sum(DN_O)), f'{BF} READ_BEFORE, LEARNED less RA10'),
        ('the other 15 in place', fmt(sum(UP_O)), f'{BF} REACH less READ_BEFORE, LEARNED less RA10'),
        ('papers read per step of d', fmt(D_BIN), 'the steps (a drawing choice)'),
        # 30 Nov 2026, colour code: README.md names the one rule's fill strength, so it has its row
        ("d's one rule: its fill, green at this alpha (Fig. 1's catalogue tint)", f'{int(ONE_FILL, 16) / 255:.2f}',
         'the fill (a drawing choice: GREEN + ONE_FILL, 31/255)'),
        ("papers in d's last step", fmt(D_WIDTH[-1]), f'{BF} NOW (10,276) less 10,000'),
        ('papers under d\'s total with the rule in place (the total counts times)', fmt(D_PAPERS[0]),
         f'{BF} REACH less READ_BEFORE, LEARNED, distinct papers'),
        ('papers under d\'s total applied back', fmt(D_PAPERS[1]), f'{BF} READ_BEFORE, LEARNED, distinct papers'),
        ('papers read where b to d stop', fmt(B.NOW), f'{BF} NOW ({EV}cases/cases.json papers_read_now)'),
        ('values caught per 1,000 papers read before the header rule', str(C_RATES[1]), f'{BF} B_RATES[1] (207 values)'),
        ('values caught per 1,000 papers read after it, in the 118 papers c draws', str(C_RATES[3]),
         f"{BF} REACH['PP1'] less the 3 papers read before the rule ({C_VALUES_AFTER:,} values) per 8,991 papers"),
        ('papers caught per 1,000 papers read before the header rule', str(C_RATES[0]), f'{BF} B_RATES[0]'),
        ('papers caught per 1,000 papers read after it', str(C_RATES[2]), '118 per 8,991 papers'),
        ('papers the header rule acted on in all', str(len(B.AFTER)), f'{BF} AFTER (= REACH[PP1])'),
        ('of them first read before the rule, caught after it (applied back, in d)', str(len(C_LATE)),
         f"{BF} AFTER with POS before RULE_AT (= READ_BEFORE['PP1'])"),
        ("applied back by the one rule's pass over earlier papers for these values alone",
         fmt(len(B.READ_BEFORE[D_ONE] & B.CENSORED_PASS)), f"{BF} READ_BEFORE['RA10'] & CENSORED_PASS"),
        ('right values code refused, brought back', str(sum(n for _, n, _ in B.D['unit']['back'])
                                                        + sum(n for _, n, _ in B.D['ratio']['back'])),
         f"{BF} D['unit'] and D['ratio'] back, summed"),
        ('random audits: values audited', fmt(TESTS['snapshot']['values_audited']),
         f'{EV}learning/tests.json snapshot.values_audited'),
        ('random audits: values refuted', str(TESTS['snapshot']['wrong']), f'{EV}learning/tests.json snapshot.wrong'),
        ('random audits: odds ratio per 1,000 papers read', f"{TREND['odds_ratio']:.2f}",
         f'{EV}learning/tests.json logistic[wrong ~ papers read when the value was read]'),
        ('random audits: P', f"{TREND['p']:.2f}", f'{EV}learning/tests.json logistic[wrong ~ papers read when the value was read]'),
        ('kinds of error', str(len(B.RULES)), f'{BF} RULES ({EV}rules/rules.csv)'),
        ('kinds that became flags', str(STATUS['flag kept as printed']), f'{BF} RULES status'),
        ('kinds left open', str(STATUS['open']), f'{BF} RULES status'),
        ("b's stack starts at this paper read, as the checked builder's", str(FIRST), f'{BF} panel_a (first = 12)'),
        ('rules in force there', str(B.in_force(FIRST)), f'{BF} in_force(12)'),
        ('rules in force at the first paper read', str(B.in_force(0)), f'{BF} in_force(0)'),
        ("d's acts counted per this many papers read (its axis)", '100', 'the axis unit (not data)'),
        ("c's rates counted per this many papers read (legend notes)", '1,000', f'{BF} B_RATES (per 1,000)'),
        ('searches: reprinted values', fmt(ERR['sweep']['reprinted']), f'{SRC_E}.sweep.reprinted'),
        ('searches: one-product constants', fmt(ERR['sweep']['partial_constant']), f'{SRC_E}.sweep.partial_constant'),
        ('searches: other errors', fmt(ERR['sweep']['other']), f'{SRC_E}.sweep.other'),
        ('unit and label checks: units the paper misprinted, no audit or search found', fmt(PARTS['units']),
         f'{SRC_E}.unit_fix less the values an audit or a search also found (../../fig4_checks/all_split.json)'),
        ("unit and label checks: one paper's organism label, no audit found", fmt(PARTS['label']),
         f'{SRC_E}.label_fix less audit + label_fix (../../fig4_checks/all_split.json)'),
        ('unit and label checks: a misread cell', fmt(PARTS['cell']), f'{SRC_E}.misread_cell'),
        ('values a database check found before an audit did, drawn under Audits (a fixed order, not time)',
         str(TWO['audit + unit_fix + difference_check']), "../../fig4_checks/all_split.json found_by_two_checks; the "
         "tag's sources/database_corrections.tsv dates each such check on or before the audit's log.tsv line"),
        ('audits: values (226 removed + 39 corrected)', fmt(ERR['audit']['values']), f'{SRC_E}.audit.values'),
        ('audits: papers', fmt(ERR['audit']['papers']), f'{SRC_E}.audit.papers'),
        ('searches: papers', fmt(ERR['sweep']['papers']), f'{SRC_E}.sweep.papers')):
    number('legend', what, v, src, 'legend')

# =================================================================================================== layout (mm)
LX, RX = 1.5, 95.0                                       # the panels' letters, left and right column
T1 = 3.0                                                 # row 1: the titles' capitals centred here
# a (design D's geometry)
BAR_H, BAR_GAP, NUM_GAP, PAD, GROUP_GAP = 2.4, 0.7, 1.2, 3.6, 1.6
A_KEY = T1 + 5.4                                         # the key's line
A_TOP = T1 + 8.6                                         # the rows' band
A_LAB, A_L, A_R, A_MAX = 37.0, 39.5, 80.5, 5000          # names right-aligned at A_LAB; the values axis, 0 to 5,000
A_TICKS = (0, 1000, 2000, 3000, 4000, 5000)
A_BANDS = [len(bars) * BAR_H + (len(bars) - 1) * BAR_GAP + PAD for _, bars in A_ROWS]
A_BANDS[-1] += GROUP_GAP                                 # the database row sits 1.6 mm further down
A_AXIS = A_TOP + sum(A_BANDS)
# b
B_L, B_R, B_T, B_YMAX = 104.0, 151.0, 8.4, 78.0
B_B = A_AXIS                                             # b's papers axis level with a's values axis
# row 2: c and d
T2 = A_AXIS + 12.0                                       # their titles
R2_T, R2_B = T2 + 5.6, T2 + 45.6                         # their plots, 40 mm high
C_L, C_R, C_YMAX = 10.0, 89.0, 150.0                     # c wide enough for 'of 1,285' left of the rule
D_L, D_R, D_YMAX = 104.0, 177.0, 70.0                    # d under b, its y axis in line with b's
H = round(R2_B + 7.6, 1)                                 # trimmed: the lowest text ends 1 to 2 mm above the page's foot
LINE_W = 0.5                                             # a's bar edges and d's bar edges (pt): half lies outside

pg = Page(H, HERE, HERE)
FIG = pg.fig
R = FIG.canvas.get_renderer()
TEXTS = []                                               # dict(arts, s, may, panel)
MARKS = []                                               # (x0, y0, x1, y1, name) mm: rectangles texts must not touch
KEYS = []                                                # (name, colour, mm box) of a's key squares
BARS = []                                                # a's bars: dict(value, colour, x0, x1, y0, y1)


def baseline(y, size=SIZE):
    """The baseline, mm from the page's top, of a line whose capitals are centred on y (lean.baseline)."""
    return y + 0.358 * size * PT


def width_mm(s, size=SIZE, weight='normal', style='normal'):
    prop = FontProperties(family='Arial', size=size, weight=weight, style=style)
    return R.get_text_width_height_descent(s, prop, ismath=False)[0] / FIG.dpi * 25.4


def line(x, y, runs, ha='left', may=(), panel='', base=SIZE):
    """One line from runs (text, size, bold, italic, colour), all on one baseline: the capitals of `base` centred on y."""
    runs = [(s, sz, 'bold' if b else 'normal', 'italic' if it else 'normal', c) for s, sz, b, it, c in runs]
    total = sum(width_mm(s, sz, wt, st) for s, sz, wt, st, _ in runs)
    at = x - total * {'left': 0.0, 'center': 0.5, 'right': 1.0}[ha]
    yb = baseline(y, base)
    arts = []
    for s, sz, wt, st, c in runs:
        arts.append(FIG.text(at / W, 1 - yb / H, s, fontsize=sz, fontweight=wt, fontstyle=st, color=c, ha='left',
                             va='baseline', family='Arial'))
        at += width_mm(s, sz, wt, st)
    TEXTS.append(dict(arts=arts, s=''.join(r[0] for r in runs), may=set(may), panel=panel))
    return arts


def text(x, y, s, size=SIZE, bold=False, color=INK, ha='left', may=(), panel=''):
    return line(x, y, [(s, size, bold, False, color)], ha=ha, may=may, panel=panel, base=size)


def from_label(parts, size=SIZE, color=INK):
    """The checked builder's runs (text, '' | 'i' | 'b') as runs of line()."""
    return [(s, size, k == 'b', k == 'i', color) for s, k in parts]


def title(x, y, letter, name, rest=''):
    text(x, y, letter, size=LETTER, bold=True)
    runs = [(name, TITLE, True, False, INK)]
    if rest:
        runs.append((' ' + rest, TITLE, False, False, INK))
    line(x + 4.5, y, runs, base=TITLE)


def axes(left, top, right, bottom, xlim, ylim):
    ax = pg.box(left, top, right - left, bottom - top)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis='both', labelsize=SIZE, pad=1.5, colors=INK)
    return ax


def papers_axis(ax, panel):
    ticks = (0, 2000, 4000, 6000, 8000, 10000)
    ax.set_xticks(list(ticks))
    ax.set_xticklabels([fmt(v) for v in ticks])
    for v in ticks:
        number(panel, 'papers read axis tick', fmt(v), 'the axis scale (not data)', 'tick')
    ax.set_xlabel('Papers read', fontsize=SIZE, labelpad=2)


def x_mm(left, right, lo, hi, v):
    return left + (v - lo) / (hi - lo) * (right - left)


def y_mm(top, bottom, lo, hi, v):
    return bottom - (v - lo) / (hi - lo) * (bottom - top)


# ======================================================================================================= panel a
title(LX, T1, 'a', 'Errors found')
kx = LX + 4.5
for name, col in (('Removed from CatLog', RED), ('Corrected in CatLog', GREEN)):
    sq = (kx, A_KEY - 1.1, kx + 3.0, A_KEY + 1.1)
    pg.canvas(kx, A_KEY - 1.1, 3.0, 2.2).add_patch(Rectangle((0.05, 0.05), 2.9, 2.1, facecolor=col + FILL, edgecolor=col,
                                                             linewidth=0.6))
    KEYS.append((name, col, sq))
    MARKS.append(sq + ('a key ' + name,))
    text(kx + 4.2, A_KEY, name, panel='a')
    kx += 4.2 + width_mm(name) + 3.2
ax_a = pg.box(A_L, A_TOP, A_R - A_L, A_AXIS - A_TOP)
ax_a.set_xlim(0, A_MAX)
ax_a.set_ylim(A_AXIS - A_TOP, 0)                          # y in mm from the band's top
ax_a.set_yticks([])
ax_a.set_xticks(list(A_TICKS))
ax_a.set_xticklabels([fmt(t) for t in A_TICKS])
for t in A_TICKS:
    number('a', 'values axis tick', fmt(t), 'the axis scale (not data)', 'tick')
for s in ('top', 'right', 'left'):
    ax_a.spines[s].set_visible(False)
ax_a.tick_params(axis='x', labelsize=SIZE, pad=1.5, colors=INK)
ax_a.set_xlabel('Values', fontsize=SIZE, labelpad=2)
y = A_TOP
for i, ((name, bars), band) in enumerate(zip(A_ROWS, A_BANDS)):
    mid = y + (band + (GROUP_GAP if i == len(A_ROWS) - 1 else 0)) / 2
    text(A_LAB, mid, name, ha='right', panel='a')
    first = mid - (len(bars) * BAR_H + (len(bars) - 1) * BAR_GAP) / 2
    for j, (v, col) in enumerate(bars):
        y0 = first + j * (BAR_H + BAR_GAP)
        same(f'a: a bar of {v} on the axis', 0 < v <= A_MAX, True)
        ax_a.add_patch(Rectangle((0, y0 - A_TOP), v, BAR_H, facecolor=col + FILL, edgecolor=col, linewidth=0.6, zorder=3,
                                 clip_on=False))
        x1 = A_L + v / A_MAX * (A_R - A_L)
        BARS.append(dict(value=v, colour=col, x0=A_L, x1=x1, y0=y0, y1=y0 + BAR_H, lw=0.6 * PT))
        MARKS.append((A_L - 0.15, y0 - 0.15, x1 + 0.15, y0 + BAR_H + 0.15, f'a bar {v}'))
        text(x1 + NUM_GAP, y0 + BAR_H / 2, fmt(v), size=BIG, bold=True, color=col, panel='a')
    y += band

# ======================================================================================================= panel b
title(RX, T1, 'b', 'Rules written', 'by who found the error')
ax_b = axes(B_L, B_T, B_R, B_B, (0, B.NOW), (0, B_YMAX))
base = [0] * len(B_STEPS)
B_TOPS = {}
for g in ORDER:
    top = [base[j] + b_count(g, x) for j, x in enumerate(B_STEPS)]
    ax_b.fill_between(B_STEPS, base, top, step='post', color=B_COL[g][0], lw=0, zorder=1)
    ax_b.step(B_STEPS, top, where='post', color=B_COL[g][1], lw=0.8, zorder=2)
    B_TOPS[g] = (base[-1], top[-1])
    base = top
same('b: the layers at the end (bottom, top)', B_TOPS,
     {'known': (0, 25), 'people': (25, 30), 'with': (30, 51), 'agents': (51, 64), 'code': (64, 73)})
ax_b.set_yticks([0, 25, 73])
ax_b.set_yticklabels(['0', '25', '73'])
for lab in ax_b.get_yticklabels():
    if lab.get_text() == '73':
        lab.set_fontweight('bold')
for v in (0, 25, 73):
    number('b', 'rules axis tick', str(v), f"the axis scale at 0, the known layer's top (25) and the total (73): {BF} A_COUNT",
           'tick')
ax_b.set_ylabel('Rules', fontsize=SIZE, labelpad=1.5)
ax_b.spines['left'].set_bounds(0, 73)
papers_axis(ax_b, 'b')
B_KNOWN = line(B_L + 1.6, y_mm(B_T, B_B, 0, B_YMAX, 12.5), [('25', SIZE, True, False, INK),
               (' from checking databases against papers', SIZE, False, False, INK)], may={'b known layer'}, panel='b')
number('b', 'rules from checking databases against papers', '25', f"{BF} A_COUNT['known'] (rules.csv)")
B_NAME_X = B_R + 1.5 + width_mm('21', BIG, 'bold')       # the counts right-aligned here, the names after them
for g in ('people', 'with', 'agents', 'code'):
    lo, hi = B_TOPS[g]
    y = y_mm(B_T, B_B, 0, B_YMAX, (lo + hi) / 2)
    n = hi - lo
    text(B_NAME_X, y, str(n), size=BIG, bold=True, ha='right', panel='b')
    text(B_NAME_X + 1.2, y, B_NAMES[g], panel='b')
    number('b', f'rules from errors found by {B_NAMES[g]}', str(n), f"{BF} A_COUNT['{g}'] (rules.csv)")
MARKS.append((B_L, B_T, B_R, B_B, 'b plot'))

# ======================================================================================================= panel c
title(LX, T2, 'c', 'Misprinted unit headers caught')
ax_c = axes(C_L, R2_T, C_R, R2_B, (0, B.NOW), (0, C_YMAX))
bx = [0] + C_BEFORE + [max(C_BEFORE)]                     # before the rule: an open step to its last catch
by = [0] + list(range(1, len(C_BEFORE) + 1)) + [len(C_BEFORE)]
ax_c.step(bx, by, where='post', color=GREEN, lw=0.9, zorder=2)
axx = [B.RULE_AT] + C_AFTER + [B.NOW]                     # after it: CatLog's catches, filled, to the papers read now
ayy = [0] + list(range(1, len(C_AFTER) + 1)) + [len(C_AFTER)]
ax_c.fill_between(axx, 0, ayy, step='post', color=GREEN + FILL, lw=0, zorder=1)
ax_c.step(axx, ayy, where='post', color=GREEN, lw=0.9, zorder=2)
ax_c.plot([B.RULE_AT] * 2, [0, C_YMAX], color=INK, lw=0.6, zorder=3, clip_on=False)
ax_c.set_yticks([0, 50, 100, 150])
for v in (0, 50, 100, 150):
    number('c', 'papers caught axis tick', str(v), 'the axis scale (not data)', 'tick')
ax_c.set_ylabel('Papers caught', fontsize=SIZE, labelpad=1.5)
papers_axis(ax_c, 'c')
XR = x_mm(C_L, C_R, 0, B.NOW, B.RULE_AT)
text(XR, R2_T - 1.7, 'rule', ha='center', panel='c')
number('c', 'papers read at the rule (the line, at its place on the axis)', fmt(B.RULE_AT),
       f'{BF} RULE_AT (rules.csv PP1 papers_read_at_rule)', 'mark')
# the counts, each over its span in grey: before the rule left of its line, after it over the curve's end
C_LO = y_mm(R2_T, R2_B, 0, C_YMAX, 7) - 0.6 - 1.15       # 'of 1,285' just over the step's top (7)
C_TEXTS = {}
C_TEXTS['before: of'] = text(XR - 0.6, C_LO, f'of {fmt(B.RULE_AT)}', color=SOFT, ha='right', panel='c')
C_TEXTS['before: caught'] = text(XR - 0.6, C_LO - 2.75, str(len(C_BEFORE)), size=BIG, bold=True, color=GREEN, ha='right',
                                 panel='c')
number('c', 'papers caught before the rule', str(len(C_BEFORE)), f'{BF} BEFORE (rules/catches_by_paper.csv, PP1 before the rule)')
number('c', 'papers read before the rule (grey, under the 7)', fmt(B.RULE_AT), f'{BF} RULE_AT')
C_HI = y_mm(R2_T, R2_B, 0, C_YMAX, len(C_AFTER)) - 0.6 - 1.15
C_TEXTS['after: of'] = text(C_R - 0.3, C_HI, f'of {fmt(B.NOW - B.RULE_AT)}', color=SOFT, ha='right', panel='c')
C_TEXTS['after: caught'] = text(C_R - 0.3, C_HI - 2.75, str(len(C_AFTER)), size=BIG, bold=True, color=GREEN, ha='right',
                                panel='c')
number('c', 'papers first read after the rule and caught', str(len(C_AFTER)),
       f'{BF} AFTER (rules/catches_by_paper.csv, PP1 since the rule, 121 papers) less the 3 first read before the rule '
       '(POS): 18093993, 21094652, 36756200')
number('c', 'papers read after the rule (grey, under the 118)', fmt(B.NOW - B.RULE_AT), f'{BF} NOW less RULE_AT')
MARKS.append((C_L, R2_T, C_R, R2_B, 'c plot'))

# ======================================================================================================= panel d
title(RX, T2, 'd', 'Times the rules acted')               # times, not papers: 2,966 acts fell on 2,628 papers
ax_d = axes(D_L, R2_T, D_R, R2_B, (0, B.NOW), (-D_YMAX, D_YMAX))
# each block one filled step area (the other 15's fill at 0.6, the one rule's at 0.12) with one line along its outer
# edge (opaque), as b and c draw their steps: no edges inside a block, so no line runs through a block's name. The one
# rule's line, where that rule has no height, lies under the other 15's line drawn after it; where the one rule begins
# or ends, its line rises from the other 15's edge and closes it. 30 Nov 2026, colour code: the one rule's block is
# Fig. 1's pale catalogue green (GREEN + ONE_FILL) with a green line, both mint before, so mint is only b's agents.
STEP = lambda v: list(v) + [v[-1]]                       # noqa: E731  (step='post': the last step runs to NOW)
UP_TOP = [a + b for a, b in zip(UO, U1)]
DN_TOP = [a + b for a, b in zip(DO, D1)]
for lo, hi, alpha in (([0] * D_N, UO, FILL), (UO, UP_TOP, ONE_FILL),
                      ([0] * D_N, [-v for v in DO], FILL), ([-v for v in DO], [-v for v in DN_TOP], ONE_FILL)):
    ax_d.fill_between(D_EDGES, STEP(lo), STEP(hi), step='post', facecolor=GREEN + alpha, edgecolor='none', lw=0, zorder=1)
for edge, col, z in ((UP_TOP, GREEN, 2), (UO, GREEN, 3), ([-v for v in DN_TOP], GREEN, 2), ([-v for v in DO], GREEN, 3)):
    ax_d.step(D_EDGES, STEP(edge), where='post', color=col, lw=LINE_W, zorder=z)
ax_d.axhline(0, color=INK, lw=0.5, zorder=4)
ax_d.set_yticks([-60, -40, -20, 0, 20, 40, 60])
ax_d.set_yticklabels(['60', '40', '20', '0', '20', '40', '60'])
for v in (60, 40, 20, 0):
    number('d', 'rule acts per 100 papers axis tick (both ways)', str(v), 'the axis scale (not data)', 'tick')
papers_axis(ax_d, 'd')


def dx(v):
    return x_mm(D_L, D_R, 0, B.NOW, v)


def dy(v):
    return y_mm(R2_T, R2_B, -D_YMAX, D_YMAX, v)


D_HALF = (R2_B - R2_T) / 2 / D_YMAX                      # mm per act per 100 papers
# 2 Dec 2026, the halves named (the owner found the two directions confusing): each half of the y axis carries its name
# in plain words, at the size of the axis title and the ticks, turned like the title and centred on its half, just left
# of the tick labels where the title stood; the title moves one line further out, in line with the letter d
HALF_SIZE, HALF_GAP, TITLE_GAP = SIZE, 1.5 * PT, 0.6     # pt; mm from the ticks (the title's gap before); mm to the title
D_TICK_L = D_L - 3.5 * PT - width_mm('60')               # the tick labels' left edge: tick 2 pt, pad 1.5 pt, then '60'
D_HALVES = {}
for key, name, v in (('after', 'After the rule', D_YMAX / 2), ('back', 'Applied back', -D_YMAX / 2)):
    D_HALVES[key] = FIG.text((D_TICK_L - HALF_GAP) / W, 1 - dy(v) / H, name, rotation=90, ha='right', va='center',
                             fontsize=HALF_SIZE, color=INK, family='Arial')
    TEXTS.append(dict(arts=[D_HALVES[key]], s=name, may=set(), panel='d'))
HALF_W = max(t.get_window_extent(R).width for t in D_HALVES.values()) / FIG.dpi * 25.4   # a turned line's depth, mm
ax_d.set_ylabel('Rule acts per 100 papers read', fontsize=SIZE, labelpad=(HALF_GAP + HALF_W + TITLE_GAP) / PT)
D_TEXTS = {}
# the two totals in ink, as b's counts: each holds both blocks (2,966 = 1,371 + 1,595; 2,945 = 336 + 2,609), so green,
# the colour of one block, would give it to that block
D_TEXTS['up'] = line(dx(250), dy(50), [(fmt(D_UP), BIG, True, False, INK),
                                       (' on papers read after the rule', SIZE, False, False, INK)], panel='d')
number('d', 'times a rule in place when the paper was read acted on it', fmt(D_UP), f'{BF} REACH less READ_BEFORE, the '
       '16 rules and flags of LEARNED')
D_TEXTS['down'] = line(dx(B.NOW - 250), dy(-50),
                       [(fmt(D_DN), BIG, True, False, INK),
                        (' applied back to papers read before the rule', SIZE, False, False, INK)],
                       ha='right', panel='d')
number('d', 'times a rule written after the paper was read acted on it', fmt(D_DN), f'{BF} READ_BEFORE (FULL_BACK[0]), the '
       '16 rules and flags of LEARNED')


def fits(lo_mm, hi_mm, x0, x1, inside):
    """True when the band lo_mm..hi_mm above the zero line (mm; negative below it) lies inside `inside`(i) = (low, high)
    in acts per 100 papers, with 0.35 mm to spare, for every bar under x0..x1 (papers read)."""
    for i in range(D_N):
        if D_EDGES[i + 1] <= x0 - 40 or D_EDGES[i] >= x1 + 40:     # 40 papers (0.3 mm) to spare at each end
            continue
        low, high = inside(i)
        if lo_mm < low * D_HALF + 0.35 or hi_mm > high * D_HALF - 0.35:
            return False
    return True


def place(runs, inside, x0, ys):
    """The height (acts per 100 papers) among ys where the line, from x0 papers read, sits deepest inside its block: the
    least room left over or under its box, in every bar under it, is largest there (at least 0.35 mm)."""
    w = sum(width_mm(s, sz, 'bold' if b else 'normal', 'italic' if it else 'normal') for s, sz, b, it, _ in runs)
    x1 = x0 + w / (D_R - D_L) * B.NOW
    em = SIZE * PT                                       # the line's box, as matplotlib measures it: 0.358 em over its
    best = None                                          # capitals' centre, 0.568 em under it
    for yv in ys:
        lo_mm, hi_mm = yv * D_HALF - 0.568 * em, yv * D_HALF + 0.358 * em
        room = min(min(hi - hi_mm, lo_mm - lo) for lo, hi in
                   ((a * D_HALF, b * D_HALF) for a, b in (inside(i) for i in range(D_N)
                                                          if not (D_EDGES[i + 1] <= x0 - 40 or D_EDGES[i] >= x1 + 40))))
        if room >= 0.35 and (best is None or room > best[0]):
            best = (room, yv)
    if best is None:
        raise SystemExit(f'd: no place inside its block for {"".join(r[0] for r in runs)!r}')
    return x0, best[1]


OTHER_RUNS = [('the other 15', SIZE, False, False, INK)]
x15, y15 = place(OTHER_RUNS, lambda i: (0, UO[i]), 1550, [v / 4 for v in range(12, 41)])
D_TEXTS['other'] = line(dx(x15), dy(y15), OTHER_RUNS, may={'d bars'}, panel='d')
number('d', 'the other rules and flags, beside the one rule (16 less 1)', '15', f'{BF} LEARNED (16) less RA10')
ONE_RUNS = from_label(B.LABEL[D_ONE])
x1r, y1r = place(ONE_RUNS, lambda i: (-(DO[i] + D1[i]), -DO[i]), 600, [-v / 2 for v in range(24, 70)])
D_TEXTS['one'] = line(dx(x1r), dy(y1r), ONE_RUNS, may={'d bars'}, panel='d')
for i in range(D_N):                                     # the bars as marks, for the layout check
    MARKS.append((dx(D_EDGES[i]), dy(UO[i] + U1[i]) - 0.1, dx(D_EDGES[i + 1]), dy(-(DO[i] + D1[i])) + 0.1, 'd bars'))
for i in range(D_N):
    number('d', f'step {fmt(D_EDGES[i])} to {fmt(D_EDGES[i + 1])} papers read: in place (other 15, one rule); applied '
                f'back (other 15, one rule), acts per 100 papers', f'{UO[i]:.1f}, {U1[i]:.1f}; {DO[i]:.1f}, {D1[i]:.1f}',
           f'{BF} REACH, POS, READ_BEFORE; counts {UP_O[i]}, {UP_1[i]}; {DN_O[i]}, {DN_1[i]} in {D_WIDTH[i]} papers', 'mark')

# ================================================================================================ the checks
FIG.canvas.draw()


def box_mm(arts):
    bs = [a.get_window_extent(R) for a in arts]
    return (min(b.x0 for b in bs) / FIG.dpi * 25.4, H - max(b.y1 for b in bs) / FIG.dpi * 25.4,
            max(b.x1 for b in bs) / FIG.dpi * 25.4, H - min(b.y0 for b in bs) / FIG.dpi * 25.4)


def overlap(a, b, gap=0.0):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])


ALL_T = [dict(t, box=box_mm(t['arts'])) for t in TEXTS if t['s'].strip()]
for ax in FIG.axes:                                       # tick labels and axis names too
    if not ax.axison:
        continue
    for t in ax.get_xticklabels() + ax.get_yticklabels() + [ax.xaxis.label, ax.yaxis.label]:
        if t.get_visible() and t.get_text().strip():
            ALL_T.append(dict(arts=[t], s=t.get_text(), may=set(), panel='axis', box=box_mm([t])))
problems = []
for i in range(len(ALL_T)):
    for j in range(i + 1, len(ALL_T)):
        if overlap(ALL_T[i]['box'], ALL_T[j]['box'], gap=0.15):
            problems.append(f"texts overlap: {ALL_T[i]['s']!r} and {ALL_T[j]['s']!r}")
low_text = max(t['box'][3] for t in ALL_T)
for t in ALL_T:
    b = t['box']
    if b[0] < 1 or b[1] < 1 or b[2] > W - 1 or b[3] > H - 1:
        problems.append(f"text within 1 mm of the edge: {t['s']!r} {tuple(round(v, 1) for v in b)}")
    for m in MARKS:
        if m[4] in t['may'] or m[4].endswith('plot'):
            continue
        if overlap(b, m[:4], gap=0.3):
            problems.append(f"text on a mark: {t['s']!r} on {m[4]}")
if not 1.0 <= H - low_text <= 2.0:
    problems.append(f'the page keeps {H - low_text:.2f} mm under its lowest text (trim it to 1 to 2 mm)')
# b: the known layer's name inside its layer, and the names at the layer ends clear of the plot
kb = box_mm(B_KNOWN)
if not (kb[0] > B_L + 0.5 and kb[2] < B_R - 0.5 and kb[1] > y_mm(B_T, B_B, 0, B_YMAX, 25) + 0.4 and kb[3] < B_B - 0.4):
    problems.append(f'b: the known layer\'s name leaves its layer: {kb}')
# c: the counts and spans clear of the curves, the rule's line and the axis
CURVE_TOP = {'before': lambda x: sum(1 for p in C_BEFORE if p <= x) if x <= max(C_BEFORE) else 0,
             'after': lambda x: sum(1 for p in C_AFTER if p <= x) if x >= B.RULE_AT else 0}
for key, arts in C_TEXTS.items():
    b = box_mm(arts)
    p0, p1 = [(v - C_L) / (C_R - C_L) * B.NOW for v in (b[0], b[2])]
    hi = max(max(CURVE_TOP['before'](x), CURVE_TOP['after'](x)) for x in range(int(p0), int(p1) + 2))
    if b[3] > y_mm(R2_T, R2_B, 0, C_YMAX, hi) - 0.4:
        problems.append(f'c: {key!r} within 0.4 mm of the curve under it ({hi} papers caught)')
    if key.startswith('before') and not (b[0] > C_L + 0.4 and b[2] < XR - 0.4):
        problems.append(f'c: {key!r} not between the axis and the rule\'s line: {b}')
    if key.startswith('after') and not (b[0] > XR + 0.4 and b[2] < C_R):
        problems.append(f'c: {key!r} not between the rule\'s line and the plot\'s end: {b}')
# d: the totals off the bars; the two names inside their own blocks
for key in ('up', 'down'):
    b = box_mm(D_TEXTS[key])
    for m in MARKS:
        if m[4] == 'd bars' and overlap(b, m[:4], gap=0.3):
            problems.append(f'd: the total {key!r} touches the bars')
for key, inside in (('other', lambda i: (0, UO[i])), ('one', lambda i: (-(DO[i] + D1[i]), -DO[i]))):
    b = box_mm(D_TEXTS[key])
    p0, p1 = [(v - D_L) / (D_R - D_L) * B.NOW for v in (b[0], b[2])]
    y0 = dy(0)
    if not fits(y0 - b[3], y0 - b[1], p0, p1, inside):
        problems.append(f'd: the name {key!r} leaves its block: {y0 - b[3]:.2f} to {y0 - b[1]:.2f} mm over the line, '
                        f'papers {p0:.0f} to {p1:.0f}; blocks ' + ', '.join(
                            f'{D_EDGES[i]}: {inside(i)[0] * D_HALF:.2f}..{inside(i)[1] * D_HALF:.2f}' for i in range(D_N)
                            if not (D_EDGES[i + 1] <= p0 or D_EDGES[i] >= p1)))
# d: each half's name centred inside its own half of the y axis, between the axis title and the tick labels, and the
# title starting at the letter d, as every panel's content starts at its letter, so well clear of c (2 Dec 2026)
TICK_L = min(box_mm([t])[0] for t in ax_d.get_yticklabels() if t.get_visible() and t.get_text().strip())
YT = box_mm([ax_d.yaxis.label])
for key, v in (('after', D_YMAX / 2), ('back', -D_YMAX / 2)):
    b = box_mm([D_HALVES[key]])
    lo, hi = (R2_T, dy(0)) if v > 0 else (dy(0), R2_B)
    if not (lo + 0.5 <= b[1] and b[3] <= hi - 0.5 and abs((b[1] + b[3]) / 2 - dy(v)) < 0.05):
        problems.append(f'd: the name of the {key!r} half is not centred inside its half ({lo:.2f} to {hi:.2f} mm): {b}')
    if not (YT[2] + 0.4 <= b[0] and b[2] <= TICK_L - 0.3):
        problems.append(f'd: the name of the {key!r} half is not between the axis title ({YT[2]:.2f}) and the tick labels '
                        f'({TICK_L:.2f}): {b}')
if not (YT[0] >= RX - 0.1 and R2_T <= YT[1] and YT[3] <= R2_B):
    problems.append(f'd: the axis title starts left of the letter d ({RX} mm) or is longer than the axis: {YT}')
# fonts: Arial at the owner's sizes only
SIZES = {SIZE, TITLE, LETTER, BIG}
for t in ALL_T:
    for a in t['arts']:
        fp = a.get_fontproperties()
        if fp.get_size_in_points() not in SIZES:
            problems.append(f"size {fp.get_size_in_points()} pt: {a.get_text()!r}")
        if Path(findfont(fp)).name.lower() not in ('arial.ttf', 'arial bold.ttf', 'arial italic.ttf',
                                                    'arial bold italic.ttf', 'arialbd.ttf', 'ariali.ttf'):
            problems.append(f'font {findfont(fp)}: {a.get_text()!r}')
# every number on the art has its row in numbers.tsv (printed, tick or mark)
drawn = {tok for t in ALL_T for tok in re.findall(r'\d[\d,]*', t['s'])}
listed = {v for _, _, v, _, how in NUMBERS if how != 'legend'}
for tok in sorted(drawn - listed):
    problems.append(f'a number on the art without its row in numbers.tsv: {tok}')
# every number in README.md's panels, notes and legend draft has a row (drawn or legend)
README = HERE / 'README.md'
if README.exists():
    words = README.read_text()
    part = words[words.index('## Panels'):] if '## Panels' in words else ''
    part = re.sub(r'`[^`]*`', '', part)                   # file names and commands
    part = '\n'.join(ln for ln in part.split('\n') if not ln.startswith('#'))   # headings (the legend's word count)
    for tok in sorted(set(re.findall(r'(?<![\w.])\d[\d,]*(?:\.\d+)?', part))):
        if tok.rstrip(',') not in {v for _, _, v, _, _ in NUMBERS} | {'1', '2', '3', '4'}:   # 1 to 4: list words
            problems.append(f'README.md names a number with no row in numbers.tsv: {tok}')
if problems:
    raise SystemExit('\n'.join(problems))

# ================================================================================================ PNG and read-back
buf = io.BytesIO()
FIG.savefig(buf, dpi=lean.DPI, facecolor='white', format='png')
buf.seek(0)
img = Image.open(buf).convert('RGB')
PX = lean.DPI / 25.4                                      # px per mm
same('PNG size (px)', img.size, (int(W * PX), int(H * PX)))
pix = img.load()
SX, SY = img.size[0] / W, img.size[1] / H


def px(x_, y_):
    return pix[int(x_ * SX), int(y_ * SY)]


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def over_white(c, alpha=0x99 / 255):
    return tuple(round(alpha * v + (1 - alpha) * 255) for v in rgb(c))


def dist(c, want):
    return max(abs(c[i] - want[i]) for i in range(3))


def white(c):
    return min(c) >= 235                                  # faint anti-aliased edge pixels count as white


def walk(x_, y_, dx_, dy_, stop=4, limit=200.0):
    """From (x_, y_) mm, one pixel at a time along (dx_, dy_) while the pixels are not white (a gap of fewer than `stop`
    white pixels is crossed: the white edges between stacked parts); the last place that is not white, mm."""
    last, gap, n = None, 0, 0
    xx, yy = x_, y_
    while n < limit * PX:
        if white(px(xx, yy)):
            gap += 1
            if gap >= stop and last is not None:
                break
        else:
            gap, last = 0, (xx, yy)
        xx, yy, n = xx + dx_ / PX, yy + dy_ / PX, n + 1
    return last


def nearest(x_, y_want, colour, span=0.6):
    """The y, mm, of the pixel nearest y_want (within span mm) whose colour is nearest `colour`, at x_ mm."""
    rows = [y_want + k / PX for k in range(-int(span * PX), int(span * PX) + 1)]
    best = min(rows, key=lambda r: (dist(px(x_, r), colour), abs(r - y_want)))
    return best, dist(px(x_, best), colour)


back = []
for bar in BARS:                                          # a: each bar's end along its top edge line, and its fill
    line_c = rgb(bar['colour'])
    xm = (bar['x0'] + bar['x1']) / 2
    yy, d = nearest(xm, bar['y0'], line_c, 0.25)
    if d > 12:
        problems.append(f"a: the bar of {bar['value']}: no line of its colour along its top")
    xx = int(xm * SX)
    while dist(pix[xx + 1, int(yy * SY)], line_c) <= 40:
        xx += 1
    end = (xx + 1) / SX - bar['lw'] / 2
    got = (end - A_L) / (A_R - A_L) * A_MAX
    back.append(('a', f"bar {fmt(bar['value'])}", fmt(bar['value']), f'{got:.0f}'))
    if abs(end - bar['x1']) > 0.15:
        problems.append(f"a: the bar of {bar['value']} ends at {end:.2f} mm, its count puts it at {bar['x1']:.2f}")
    if bar['x1'] - bar['x0'] > 1.0:
        fill = px(bar['x0'] + 0.5, bar['y0'] + 0.9)
        if dist(fill, over_white(bar['colour'])) > 6:
            problems.append(f"a: the bar of {bar['value']} is filled {fill}, not {over_white(bar['colour'])}")
for name, col, (x0, y0, x1, y1) in KEYS:                  # a's key squares in their colours
    if dist(px((x0 + x1) / 2, (y0 + y1) / 2), over_white(col)) > 6:
        problems.append(f'a: the key square of {name!r} is not its colour')
xe = x_mm(B_L, B_R, 0, B.NOW, B.NOW - 150)                # b: each layer's top line at the end, in its colour
for g in ORDER:
    lo, hi = B_TOPS[g]
    want = y_mm(B_T, B_B, 0, B_YMAX, hi)
    got, d = nearest(xe, want, rgb(B_COL[g][1]))
    back.append(('b', f'the top of the {g} layer at the end', hi, round(B_YMAX * (B_B - got) / (B_B - B_T), 1)))
    if d > 30 or abs(got - want) > 0.3:
        problems.append(f'b: the top of the {g} layer is at {got:.2f} mm ({d} off its colour), {hi} rules put it at {want:.2f}')
for at in (40, 2000, 6000):                               # b: the stack's top along the way, from its start at the 12th paper
    xb = x_mm(B_L, B_R, 0, B.NOW, at)
    have = B.in_force(at)
    got = walk(xb, B_B - 0.4, 0, -1)[1]
    want = y_mm(B_T, B_B, 0, B_YMAX, have)
    back.append(('b', f'the stack at {fmt(at)} papers read', have, round(B_YMAX * (B_B - got) / (B_B - B_T), 1)))
    if abs(got - want) > 0.3:
        problems.append(f'b: the stack at {at} is at {got:.2f} mm, {have} rules put it at {want:.2f}')
if not white(px(B_L - 0.5, y_mm(B_T, B_B, 0, B_YMAX, 20))):   # b: no line left of the stack's start (the old stroke)
    problems.append('b: a mark left of the y axis')
C_GAPS = sorted(zip(C_AFTER, C_AFTER[1:]), key=lambda g: g[0] - g[1])[:4]   # c: the curve mid-stretch, walking up
for at in sorted((a + b) // 2 for a, b in C_GAPS):
    have = sum(1 for x in C_AFTER if x <= at)
    got = walk(x_mm(C_L, C_R, 0, B.NOW, at), R2_B - 0.4, 0, -1)[1]
    want = y_mm(R2_T, R2_B, 0, C_YMAX, have)
    back.append(('c', f'papers caught by {fmt(at)} papers read', have, round(C_YMAX * (R2_B - got) / (R2_B - R2_T), 1)))
    if abs(got - want) > 0.3:
        problems.append(f'c: the curve at {at} is at {got:.2f} mm, {have} puts it at {want:.2f}')
for at, have in ((515, 2), (1100, 7)):                    # c: the open step before the rule, in green
    got, d = nearest(x_mm(C_L, C_R, 0, B.NOW, at), y_mm(R2_T, R2_B, 0, C_YMAX, have), rgb(GREEN), 0.5)
    back.append(('c', f'the step before the rule at {fmt(at)} papers read', have,
                 round(C_YMAX * (R2_B - got) / (R2_B - R2_T), 1)))
    if at <= max(C_BEFORE) and (d > 40 or abs(got - y_mm(R2_T, R2_B, 0, C_YMAX, have)) > 0.3):
        problems.append(f'c: the step before the rule at {at} is not at {have}')
    if at > max(C_BEFORE) and d <= 40:
        problems.append('c: the step before the rule runs past its last catch')
yr = (R2_T + R2_B) / 2                                    # c: the rule's line
xs_ink = [x / SX for x in range(int((XR - 1) * SX), int((XR + 1) * SX)) if dist(pix[x, int(yr * SY)], rgb(INK)) < 60]
got = sum(xs_ink) / len(xs_ink) if xs_ink else -1
back.append(('c', "the rule's line, papers read", fmt(B.RULE_AT), round((got - C_L) / (C_R - C_L) * B.NOW)))
if abs(got - XR) > 0.1:
    problems.append(f"c: the rule's line is at {got:.2f} mm, 1,285 papers read put it at {XR:.2f}")
Y0 = dy(0)                                                # d: each bar's end, walking out from the zero line
for i in range(D_N):
    xc = dx(D_EDGES[i] + D_WIDTH[i] / 2)
    for side, v, sign in (('above', UO[i] + U1[i], -1), ('below', DO[i] + D1[i], 1)):
        if v < 1.5:                                       # under 0.4 mm: a sliver, not read back
            continue
        got = walk(xc, Y0 + sign * 0.35, 0, sign)[1] - sign * LINE_W * PT / 2
        want = Y0 + sign * v * D_HALF
        back.append(('d', f'step {fmt(D_EDGES[i])}-{fmt(D_EDGES[i + 1])} {side}', round(v, 1), round(abs(got - Y0) / D_HALF, 1)))
        if abs(got - want) > 0.15:
            problems.append(f'd: bar {i} {side} ends at {got:.2f} mm, {v:.1f} puts it at {want:.2f}')
# d: each name sits on its own colour: the fill just over its box, mid-bar, in every bar under it (30 Nov 2026, colour
# code: the one rule's fill is green at ONE_FILL, 0.12, where it was mint at 0.6)
for key, want in (('other', over_white(GREEN)), ('one', over_white(GREEN, int(ONE_FILL, 16) / 255))):
    b = box_mm(D_TEXTS[key])
    p0, p1 = [(v - D_L) / (D_R - D_L) * B.NOW for v in (b[0], b[2])]
    for i in range(D_N):
        mid = D_EDGES[i] + D_WIDTH[i] / 2
        if p0 <= mid <= p1:
            c = px(dx(mid), b[1] - 0.15)
            if dist(c, want) > 8:
                problems.append(f'd: the name {key!r} is not on its colour over bar {i} ({c})')
if problems:
    raise SystemExit('\n'.join(problems))
img.save(HERE / 'fig4.png', dpi=(lean.DPI, lean.DPI))
plt.close(FIG)
with open(HERE / 'numbers.tsv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['panel', 'what', 'value as drawn', 'source (paths from this folder)', 'on the art'])
    w.writerows(NUMBERS)
    for p, what, want, got in back:
        w.writerow([p, f'read back off fig4.png: {what}', f'{want} (read {got})', "the PNG's pixels", 'read back'])
print(f'wrote fig4.png ({W:.0f} x {H} mm, {img.size[0]} x {img.size[1]} px) and numbers.tsv ({len(NUMBERS)} numbers, '
      f'{len(back)} marks read back); lowest text {H - low_text:.2f} mm above the foot')
print('d names at', (x15, y15), (x1r, y1r))
