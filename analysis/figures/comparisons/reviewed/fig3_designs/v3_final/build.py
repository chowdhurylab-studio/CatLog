"""Fig. 3: CatLog against Opus 5.5 and EnzyExtract's database on the papers people reviewed.

What it shows: every value each source gives on the papers of two comparisons, CatLog against Opus 5.5 (Claude Opus
5.5 at maximum effort, one session per paper, given a two-line request) on 1,151 papers, and CatLog against
EnzyExtract's released database on records with a kcat on 586 papers. Each value is classed once within its
comparison: right when every source compared on its paper gives it, otherwise as decided against the paper by agents
not told which source gave it or by people's review. Values a paper reprints from other papers, values listed twice
and values given as a limit or left undecided are left out for both sources. Drawn are the classes (a), the papers in
which each source holds a wrong number (b) and the wrong numbers by kind (c). The reading by Opus 5.5 with CatLog's
rules is not drawn. Why the figure looks as it does: README.md.

Panels, 180 mm wide, a across the top and b and c side by side below it:
  a  Values each source gives: a table in two blocks, each labelled in grey with only its papers compared ("1,151
     papers", "586 papers"), rows CatLog and the other source; Right, Misprint kept as printed and Wrong number, each
     a count and a share of the three together, and a grey Other column (a count, left out for both). CatLog's Right
     share bold.
  b  Papers with a wrong number: for each comparison CatLog's dot and the other's on one share axis ("Papers (%)"),
     joined by a grey line that stops at the dots' edges, each labelled over it with its source and count ("CatLog 1",
     "Opus 5.5 206"): centred on the dot, or from its left edge or to its right edge where centring would leave the
     axis (the sign tests are in the legend). Each row is labelled in grey with only its papers compared, as a's and
     c's blocks are, level with its dots. Its axis runs along the top, on the rule under c's heads, its tick labels and
     "Papers (%)" on c's two head lines.
  c  What the wrong numbers were: counts by kind, in a's blocks under a's grey block labels; its last column stands
     under a's Other column and its rules end at a's right edge.

Each value's class (run/fig3_numbers_20261130.json, classes) is grouped as:
  Right = agreed + measured_here_at_this_scale + corrected_misprint; Misprint kept as printed = as_printed_but_misprint;
  Wrong number = not_found_in_paper + not_this_metric + measured_here_other_scale; Other (left out for both) =
  credited_to_earlier_work + repeat_of_one_printed_value + cannot_decide.

Inputs, in writing/research/three_way_test_20261118/: run/fig3_numbers_20261130.json, run_basic/results_basic.json and
  run/results_set.json, all committed: read with `git show HEAD:`, and the build stops if a working copy differs from
  HEAD.

The build stops at the first failed check: every count, share and P value equals its expected number (EXPECT, below)
and the registered scorers' totals; every drawn number and mark reads back as the files give it (recomputed apart from
the drawing code); a's and c's block labels and b's row labels are grey and name no source; each of b's dots carries
the name a's rows give its colour, then its count, over the dot, clear of the row's other dot and within the axis's
reach; three panels, b and c filling the row below a; no two texts overlap, no text, line or mark leaves the page, no
text touches a dot, square, line or rule; Arial
7 pt, with 8 pt bold titles and letters; bold only on the letters, the titles and CatLog's Right share; text in ink or
grey and colour only on marks; no vertical line but the ticks; no ruled-out word in the figure or the legend; the
legend at most 200 words, opening with Opus 5.5's setup (maximum effort, one session per paper, a two-line request,
and the same model having read most of CatLog's values), naming no agent and no other effort, with no semicolon, any
*K*m or *k*cat in italics, a's definition of a misprint kept as printed, every number one of the files' (its shares as
per cent), no panel d and no Extended Data Table 1 pointer.

    python3 -I -B writing/figures/comparisons/reviewed/fig3_designs/v3_final/build.py     (from the CatLog folder)
Writes fig3.png (300 dpi) and numbers.tsv beside itself and nothing else. Two runs write the same bytes.
"""
import hashlib
import json
import math
import os
import re
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]                                  # the CatLog folder
TEST = 'writing/research/three_way_test_20261118'
RULE = 'measured_here, misprint corrected'             # the registered rule whose classes a counts
PRIMARY = 'printed_here (primary)'                      # the registered primary rule (papers with a wrong number)
INPUTS = ('run/fig3_numbers_20261130.json', 'run_basic/results_basic.json', 'run/results_set.json')

# ----------------------------------------------------------------------------------------------- look
W, DPI = 180.0, 300
PT = 25.4 / 72                                          # mm per point
TXT, BIG = 7.0, 8.0                                     # text; titles and letters (bold)
INK, GREY = '#222222', '#6E6E6E'                        # names and numbers; block labels, papers and Other
RULE_C, LIGHT = '#222222', '#BDBDBD'                    # table rules and axes; the line joining b's dots
CATLOG, OPUS, ENZ = '#00A087', '#F39B7F', '#3C5488'     # marks only
ALPHA = 0.6                                             # fills; edges and lines opaque
DOT, SQ = 6.5, 5.0                                      # dot and square sizes, pt
EDGE = 0.8                                              # mark edges, pt
CAP = 0.716                                             # Arial's cap height, em: a line's capitals centre at baseline - CAP/2
BANNED = (r'\bcredit', r'\bquot', r'\brepeat', r'\bagree', r'\bjudg', r'\bverdict', r'\bscope', r'\broute',
          r'\bregist', r'\bcensus', r'\barms?\b', r'\bplain', r'\bbasic', r'\bendpoint', r'set aside', r'unit factor',
          r'\bF1\b', r'\bprecision', r'\brecall', r'\bearlier', r'\bFable\b', r'\bjudge', r'ultracode', r'multi-agent',
          r'\bsubagent')
LEGEND_BANNED = (r'\bagent', r'\bWilson', r'\binterval', r'\blooked up', r'Supplementary')   # d's words: d is gone
SUP = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻')

plt.rcParams.update({'font.family': 'Arial', 'font.size': TXT, 'text.color': INK, 'svg.fonttype': 'none'})


def stop(what):
    raise SystemExit('stopped: ' + what)


def same(what, a, b):
    if a != b:
        stop(f'{what}: {a!r} != {b!r}')


# ----------------------------------------------------------------------------------------------- inputs
GIT_ENV = dict(os.environ, GIT_OPTIONAL_LOCKS='0')


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, env=GIT_ENV)


def read(rel):
    """A test file's bytes and how they were read: from HEAD when committed (its working copy must equal HEAD), else from
    the working copy."""
    path = f'{TEST}/{rel}'
    shown = git('show', f'HEAD:{path}')
    if shown.returncode == 0:
        if git('diff', '--quiet', 'HEAD', '--', path).returncode != 0:
            stop(f'{path}: the working copy differs from HEAD')
        return shown.stdout, 'committed'
    return (ROOT / path).read_bytes(), 'not committed'


RAW = {rel: read(rel) for rel in INPUTS}
NUMS = json.loads(RAW['run/fig3_numbers_20261130.json'][0])
BASIC = json.loads(RAW['run_basic/results_basic.json'][0])
SET = json.loads(RAW['run/results_set.json'][0])
same('fig3_numbers names the rule whose classes it holds', NUMS['rule_shown_in_fig3'], RULE)

GROUPS = (('right', ('agreed', 'measured_here_at_this_scale', 'corrected_misprint')),
          ('misprint', ('as_printed_but_misprint',)),
          ('wrong', ('not_found_in_paper', 'not_this_metric', 'measured_here_other_scale')),
          ('other', ('credited_to_earlier_work', 'repeat_of_one_printed_value', 'cannot_decide')))
KINDS = (('not_found_in_paper', 'Not in the paper'), ('not_this_metric', 'Another kind of value'),
         ('measured_here_other_scale', 'Another scale'))
SRC_NUMS = f'{TEST}/run/fig3_numbers_20261130.json'
COMPS = (   # the comparisons, in the Results' order; `side` is the other source's key in its scorer's output
    dict(key='opus', name='Opus 5.5', block='Opus 5.5', colour=OPUS, side='plain',
         reg=BASIC['rules'][RULE]['all'], prim=BASIC['rules'][PRIMARY]['all'],
         reg_src=f'{TEST}/run_basic/results_basic.json#rules["{RULE}"].all',
         prim_src=f'{TEST}/run_basic/results_basic.json#rules["{PRIMARY}"].all'),
    dict(key='enzyextract', name='EnzyExtract', block='EnzyExtract’s database', colour=ENZ, side='enzyextract',
         reg=SET['rules'][RULE]['catlog_vs_enzyextract']['all'],
         prim=SET['rules'][PRIMARY]['catlog_vs_enzyextract']['all'],
         reg_src=f'{TEST}/run/results_set.json#rules["{RULE}"].catlog_vs_enzyextract.all',
         prim_src=f'{TEST}/run/results_set.json#rules["{PRIMARY}"].catlog_vs_enzyextract.all'),
)
SIDES = (('catlog', 'CatLog', CATLOG, 'x'), ('other', None, None, 'y'))   # CatLog's row above the other's

# The numbers the Results give, with the figure's other counts and the legend's shares: the build stops if a file
# gives another.
EXPECT = {
    ('opus', 'catlog'): dict(right=49410, misprint=1, wrong=1, other=32, share='99.996%',
                             kinds=dict(not_found_in_paper=1, not_this_metric=0, measured_here_other_scale=0)),
    ('opus', 'other'): dict(right=49966, misprint=28, wrong=3618, other=4547, share='93.20%',
                            kinds=dict(not_found_in_paper=2841, not_this_metric=774, measured_here_other_scale=3)),
    ('enzyextract', 'catlog'): dict(right=24794, misprint=30, wrong=20, other=19, share='99.80%',
                                    kinds=dict(not_found_in_paper=0, not_this_metric=20, measured_here_other_scale=0)),
    ('enzyextract', 'other'): dict(right=21768, misprint=89, wrong=1659, other=2799, share='92.57%',
                                   kinds=dict(not_found_in_paper=126, not_this_metric=575, measured_here_other_scale=958)),
}
EXPECT_PAPERS = {'opus': (1151, 1, 206, '2.0 × 10⁻⁶⁰'),
                 'enzyextract': (586, 3, 160, '8.9 × 10⁻⁴⁵')}
EXPECT_PRECISION = {'opus': (0.99980, 0.86512), 'enzyextract': (0.99722, 0.82721)}           # the scorers', 5 decimals
EXPECT_SHARE_RIGHT_ALL = {'opus': ('99.98%', '86.5%'), 'enzyextract': ('99.7%', '82.7%')}   # the legend's shares


def comma(n):
    return f'{n:,}'


def pct(k, n):
    """A share in per cent: two decimals, or as many more as keep a share above 0 or below 100 from rounding to it."""
    v = 100 * k / n
    for d in range(2, 7):
        s = f'{v:.{d}f}'
        if not (0 < k < n) or 0 < float(s) < 100:
            return s + '%'
    stop(f'a share of {k}/{n} rounds to 0 or 100 at six decimals')


def pct_legend(v):
    """A share of 1 in per cent as the legend writes it: one decimal, or more where one would round a share below 1 up
    to 100%."""
    for d in range(1, 5):
        s = f'{100 * v:.{d}f}'
        if float(s) < 100:
            return s + '%'
    stop(f'{v!r} rounds to 100%')


def ptext(p):
    m, e = f'{p:.1e}'.split('e')
    return f'{m} × 10{str(int(e)).translate(SUP)}'


# ----------------------------------------------------------------------------------------------- the numbers
DATA = {}                                               # (comparison, side) -> counts
for c in COMPS:
    cls = NUMS['classes'][c['key']]
    same(f"{c['key']}: classes has CatLog and the other source", sorted(cls), ['catlog', 'other'])
    t = c['reg']['totals']
    for side, *_r, xy in SIDES:
        k = cls[side]
        known = {v for _, vs in GROUPS for v in vs}
        same(f"{c['key']} {side}: every class falls in one group", sorted(set(k) - known), [])
        d = {g: sum(k.get(v, 0) for v in vs) for g, vs in GROUPS}
        d['kinds'] = {v: k.get(v, 0) for v, _ in KINDS}
        d['class'] = dict(k)
        d['n3'] = d['right'] + d['misprint'] + d['wrong']
        d['share'] = pct(d['right'], d['n3'])
        exp = EXPECT[(c['key'], side)]
        for g in ('right', 'misprint', 'wrong', 'other', 'share', 'kinds'):
            same(f"{c['key']} {side} {g}: the expected number", d[g], exp[g])
        # the registered scorers' totals under the same rule
        same(f"{c['key']} {side}: Right equals the scorer's values held", d['right'], t[f'{xy}_held'])
        same(f"{c['key']} {side}: Wrong number equals the scorer's wrong numbers", d['wrong'], t[f'{xy}_wrong_numbers'])
        # the legend's 'counting values reprinted or listed twice as not right': precision's values exclude only
        # cannot_decide (Opus 5.5's are its values given as a limit, < or >, left out)
        same(f"{c['key']} {side}: the scorer's values compared = Right + Misprint + Wrong + reprinted + listed twice",
             t[f'{xy}_n'], d['n3'] + k.get('credited_to_earlier_work', 0) + k.get('repeat_of_one_printed_value', 0))
        prec = c['reg']['precision'][xy]
        same(f"{c['key']} {side}: precision is Right over those", round(prec, 12), round(d['right'] / t[f'{xy}_n'], 12))
        same(f"{c['key']} {side}: the scorer's precision, the expected", round(prec, 5),
             EXPECT_PRECISION[c['key']][0 if side == 'catlog' else 1])
        d['share_all'] = pct_legend(prec)
        DATA[(c['key'], side)] = d
    same(f"{c['key']}: the legend's shares right", (DATA[(c['key'], 'catlog')]['share_all'],
                                                    DATA[(c['key'], 'other')]['share_all']),
         EXPECT_SHARE_RIGHT_ALL[c['key']])
    # papers with a wrong number: the registered primary rule; the same under the rule a counts
    w, wr = c['prim']['papers_with_a_wrong_number'], c['reg']['papers_with_a_wrong_number']
    same(f"{c['key']}: papers with a wrong number are the same under both rules", w, wr)
    same(f"{c['key']}: papers compared under both rules", c['prim']['papers'], c['reg']['papers'])
    c['papers'] = c['prim']['papers']
    c['wrong_papers'] = (w['catlog'], w[c['side']])
    c['p'] = w['sign_test_p']
    same(f"{c['key']}: papers, papers with a wrong number and P, the expected",
         (c['papers'], *c['wrong_papers'], ptext(c['p'])), EXPECT_PAPERS[c['key']])
same("Opus 5.5's values that could not be decided are its limits left out",
     DATA[('opus', 'other')]['class']['cannot_decide'], BASIC['how_decided']['a limit (< or >): left out'])
same('the papers of the Opus 5.5 comparison', BASIC['papers'], COMPS[0]['papers'])

# ----------------------------------------------------------------------------------------------- drawing kit
MEAS = plt.figure(dpi=DPI)
REND = MEAS.canvas.get_renderer()


def wmm(s, size=TXT, weight='normal'):
    """A text's width, mm."""
    prop = FontProperties(family='Arial', size=size, weight=weight)
    return REND.get_text_width_height_descent(s, prop, ismath=False)[0] / DPI * 25.4


def base(y, size=TXT):
    """The baseline that centres a line's capitals at y."""
    return y + CAP * size * PT / 2


TEXTS, LINES, DOTS, SQUARES = [], [], [], []
AX = None


def text(x, y, s, panel, role, size=TXT, weight='normal', color=INK, ha='left', key=None):
    """One line of text, its baseline at y (mm from the top). `key` names the number it shows for the read-back."""
    t = AX.text(x, y, s, fontsize=size, fontweight=weight, color=color, ha=ha, va='baseline', fontfamily='Arial')
    TEXTS.append(dict(artist=t, s=s, panel=panel, role=role, size=size, weight=weight, color=color, key=key))
    return t


def line(x0, y0, x1, y1, panel, role, lw=0.5, color=RULE_C, z=1):
    AX.plot([x0, x1], [y0, y1], color=color, linewidth=lw, solid_capstyle='butt', zorder=z)
    LINES.append(dict(x0=x0, y0=y0, x1=x1, y1=y1, lw=lw, color=color, panel=panel, role=role))


def dot(x, y, colour, panel, key, size=DOT):
    AX.plot([x], [y], marker='o', markersize=size, markerfacecolor=colour, markeredgecolor=colour,
            markeredgewidth=EDGE, alpha=None, linestyle='none', zorder=3)
    AX.lines[-1].set_markerfacecolor(matplotlib.colors.to_rgba(colour, ALPHA))
    DOTS.append(dict(x=x, y=y, r=(size + EDGE) / 2 * PT, colour=colour, panel=panel, key=key))


def square(x, y, colour, panel):
    AX.plot([x], [y], marker='s', markersize=SQ, markerfacecolor=matplotlib.colors.to_rgba(colour, ALPHA),
            markeredgecolor=colour, markeredgewidth=0.6, linestyle='none', zorder=3)
    SQUARES.append(dict(x=x, y=y, r=(SQ + 0.6) / 2 * PT, colour=colour, panel=panel))


def title(x, y, letter, words):
    text(x, y, letter, letter, 'letter', size=BIG, weight='bold')
    text(x + 4.2, y, words, letter, 'title', size=BIG, weight='bold')


def axis(panel, x0, x1, y, lo, hi, ticks, label, tick_y, label_y):
    """A horizontal axis along a panel's top: its line at y, ticks up, tick labels on the baseline tick_y and the axis
    label centred over them on the baseline label_y."""
    line(x0, y, x1, y, panel, 'axis', lw=0.5)
    for v in ticks:
        x = x0 + (v - lo) / (hi - lo) * (x1 - x0)
        line(x, y, x, y - 1.0, panel, 'tick', lw=0.5)
        text(x, tick_y, f'{v:g}', panel, 'tick label', ha='center')
    text((x0 + x1) / 2, label_y, label, panel, 'axis label', ha='center')


def xmap(x0, x1, lo, hi):
    return lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)


# ----------------------------------------------------------------------------------------------- layout (mm)
L0, X0 = 0.8, 5.0                                       # letters; panel a's title, table and b's content
A_TITLE = 4.2
RULE_GAP = 3.0                                          # a title's baseline to the rule over its table
A_RULE0 = A_TITLE + RULE_GAP
A_HEAD, A_SUB = A_RULE0 + 3.9, A_RULE0 + 7.1            # a's heads: two lines, a single-line head on the second
A_RULE1 = A_SUB + 2.1
ROW = 5.0                                               # a's row pitch
A_ROWS = [A_RULE1 + 4.6 + i * ROW for i in range(3)] + [A_RULE1 + 4.6 + 3 * ROW + 1.6 + i * ROW for i in range(3)]
A_RULE_MID = A_ROWS[3] - 3.9                            # between the blocks
A_RULE2 = A_ROWS[5] + 2.3
A_X1 = 179.2
Y0 = A_RULE2 + 9.0                                      # b and c: the titles' baseline
C_RULE0 = Y0 + RULE_GAP
C_HEAD = (C_RULE0 + 3.9, C_RULE0 + 7.1)
C_RULE1 = C_HEAD[1] + 2.1
C_ROWS = [C_RULE1 + 4.6 + i * ROW for i in range(3)] + [C_RULE1 + 4.6 + 3 * ROW + 1.6 + i * ROW for i in range(3)]
C_RULE_MID = C_ROWS[3] - 3.9                            # c's rows as a's: a block label, CatLog, the other; rule between
C_RULE2 = C_ROWS[5] + 2.3
AXIS_Y = C_RULE1                                        # b's axis on top, on the rule under c's heads
YR = [C_ROWS[3 * j] + 1.55 - CAP * TXT * PT / 2 for j in range(2)]   # b's rows (dots): b's names on c's block labels
H = round(C_RULE2 + 1.6, 1)                             # the page ends just under c's last rule
B_X0, B_X1 = 22.5, 80.5                                 # b's axis, 0 to 30 %
C_L, C_X0, C_X1 = 88.6, 92.8, A_X1                      # c's letter and table, its rules ending at a's right edge
C_STEP = 24.0                                           # c's columns' spacing; the last stands under a's Other column

FIG = plt.figure(figsize=(W / 25.4, H / 25.4), dpi=DPI)
AX = FIG.add_axes([0, 0, 1, 1])
AX.set_xlim(0, W)
AX.set_ylim(H, 0)
AX.axis('off')

# ----------------------------------------------------------------------------------------------- a
title(L0, A_TITLE, 'a', 'Values each source gives')
line(X0, A_RULE0, A_X1, A_RULE0, 'a', 'rule', lw=0.6)
line(X0, A_RULE1, A_X1, A_RULE1, 'a', 'rule', lw=0.4)
line(X0, A_RULE_MID, A_X1, A_RULE_MID, 'a', 'rule', lw=0.35, color=LIGHT)
line(X0, A_RULE2, A_X1, A_RULE2, 'a', 'rule', lw=0.6)
GROUP_HEAD = (('right', 'Right'), ('misprint', 'Misprint kept as printed'), ('wrong', 'Wrong number'))
GAP = 2.6                                               # between a count and its share
CENTRES = {'right': 62.0, 'misprint': 100.5, 'wrong': 138.0}
OTHER_R = A_X1 - 0.2                                    # the Other column's right edge
COLS = {}                                               # group -> (count's right edge, x of the share's decimal point)


def bold_of(g, side):
    return 'bold' if (g == 'right' and side == 'catlog') else 'normal'


def block_label(c):
    """A block's label, the same in a and c and in grey: only the papers compared, as the block's rows name the sources."""
    return f"{comma(c['papers'])} papers"


for g, head in GROUP_HEAD:                              # each group: counts right-aligned, shares on the decimal point
    cw = max(wmm(comma(DATA[k][g])) for k in DATA)
    shares = [(pct(DATA[k][g], DATA[k]['n3']), bold_of(g, k[1])) for k in DATA]
    iw = max(wmm(s.split('.')[0], weight=b) for s, b in shares)
    fw = max(wmm('.' + s.split('.')[1], weight=b) for s, b in shares)
    left = CENTRES[g] - (cw + GAP + iw + fw) / 2
    COLS[g] = (left + cw, left + cw + GAP + iw)
    text(CENTRES[g], A_SUB, head, 'a', 'head', ha='center')
other_w = max(wmm('left out for both'), wmm('Other'))
OTHER_C = OTHER_R - other_w / 2
text(OTHER_C, A_HEAD, 'Other', 'a', 'head', ha='center', color=GREY)
text(OTHER_C, A_SUB, 'left out for both', 'a', 'head', ha='center', color=GREY)
OTHER_X = OTHER_C + max(wmm(comma(DATA[k]['other'])) for k in DATA) / 2   # counts right-aligned, centred under the head
for b, c in enumerate(COMPS):
    y_block = A_ROWS[3 * b]
    text(X0, y_block, block_label(c), 'a', 'block', color=GREY, key=('a', c['key'], 'block'))
    for i, (side, name, colour, _xy) in enumerate(SIDES):
        y = A_ROWS[3 * b + 1 + i]
        d = DATA[(c['key'], side)]
        name, colour = name or c['name'], colour or c['colour']
        square(X0 + 1.0, y - CAP * TXT * PT / 2, colour, 'a')
        text(X0 + 2.9, y, name, 'a', 'source')
        for g, _h in GROUP_HEAD:
            cx, dx_ = COLS[g]
            text(cx, y, comma(d[g]), 'a', 'count', ha='right', key=('a', c['key'], side, g))
            s, bold = pct(d[g], d['n3']), bold_of(g, side)
            text(dx_ - wmm(s.split('.')[0], weight=bold), y, s, 'a', 'share', weight=bold,
                 key=('a', c['key'], side, g + ' share'))
        text(OTHER_X, y, comma(d['other']), 'a', 'count', ha='right', color=GREY, key=('a', c['key'], side, 'other'))

# ----------------------------------------------------------------------------------------------- b
title(L0, Y0, 'b', 'Papers with a wrong number')
bx = xmap(B_X0, B_X1, 0, 30)
R_OUT = (DOT + EDGE) / 2 * PT                           # a dot's outer edge


def dot_label(x, y, s, key):
    """A dot's source and count over it, 0.75 mm above it: centred on the dot, or starting at its left edge where that
    would run left of the axis's start (CatLog's dots sit near 0), or ending at its right edge where it would run past
    the axis's end."""
    w, ty = wmm(s), y - R_OUT - 0.75
    if x - w / 2 < B_X0 - R_OUT:
        return text(x - R_OUT, ty, s, 'b', 'dot label', key=key)
    if x + w / 2 > B_X1:
        return text(x + R_OUT, ty, s, 'b', 'dot label', ha='right', key=key)
    return text(x, ty, s, 'b', 'dot label', ha='center', key=key)


for j, c in enumerate(COMPS):
    y = YR[j]
    # the row's label: only its papers compared, in grey as a's and c's block labels, level with its dots (the dots'
    # own labels name the sources)
    text(X0, base(y), block_label(c), 'b', 'row', color=GREY, key=('b', c['key'], 'papers'))
    (kc, ko), n = c['wrong_papers'], c['papers']
    xc, xo = bx(100 * kc / n), bx(100 * ko / n)
    r = DOT / 2 * PT                                    # the line ends under the dots' opaque edges: no fill shows it
    if xo - xc <= 2 * r:
        stop(f"b {c['key']}: the two dots touch, so no joining line would show")
    line(xc + r, y, xo - r, y, 'b', 'join', lw=1.0, color=LIGHT, z=2)
    for x, k, colour, side, name in ((xc, kc, CATLOG, 'catlog', 'CatLog'), (xo, ko, c['colour'], 'other', c['name'])):
        dot(x, y, colour, 'b', ('b', c['key'], side))
        dot_label(x, y, f'{name} {comma(k)}', ('b', c['key'], side))
axis('b', B_X0, B_X1, AXIS_Y, 0, 30, (0, 10, 20, 30), 'Papers (%)', C_HEAD[1], C_HEAD[0])   # level with c's heads

# ----------------------------------------------------------------------------------------------- c
title(C_L, Y0, 'c', 'What the wrong numbers were')
line(C_X0, C_RULE0, C_X1, C_RULE0, 'c', 'rule', lw=0.6)
line(C_X0, C_RULE1, C_X1, C_RULE1, 'c', 'rule', lw=0.4)
line(C_X0, C_RULE_MID, C_X1, C_RULE_MID, 'c', 'rule', lw=0.35, color=LIGHT)
line(C_X0, C_RULE2, C_X1, C_RULE2, 'c', 'rule', lw=0.6)
C_HEADS = (('Not in the', 'paper'), ('Another kind', 'of value'), ('Another', 'scale'))
C_COLS = (OTHER_C - 2 * C_STEP, OTHER_C - C_STEP, OTHER_C)   # c's columns' centres
for cx, (h1, h2) in zip(C_COLS, C_HEADS):
    text(cx, C_HEAD[0], h1, 'c', 'head', ha='center')
    text(cx, C_HEAD[1], h2, 'c', 'head', ha='center')
c_num_w = max(wmm(comma(v)) for d in DATA.values() for v in d['kinds'].values())
for b, c in enumerate(COMPS):
    text(C_X0, C_ROWS[3 * b], block_label(c), 'c', 'block', color=GREY, key=('c', c['key'], 'block'))
    for i, (side, name, colour, _xy) in enumerate(SIDES):
        y = C_ROWS[3 * b + 1 + i]
        name, colour = name or c['name'], colour or c['colour']
        square(C_X0 + 1.0, y - CAP * TXT * PT / 2, colour, 'c')
        text(C_X0 + 2.9, y, name, 'c', 'source')
        for cx, (kind, _w) in zip(C_COLS, KINDS):
            text(cx + c_num_w / 2, y, comma(DATA[(c['key'], side)]['kinds'][kind]), 'c', 'count', ha='right',
                 key=('c', c['key'], side, kind))


# ----------------------------------------------------------------------------------------------- read-back
# Each drawn number again, from the files and not from the drawing code's variables.
def expected_texts():
    out = {}
    for c, key, other_key, other_name in ((BASIC['rules'][RULE]['all'], 'opus', 'plain', 'Opus 5.5'),
                                          (SET['rules'][RULE]['catlog_vs_enzyextract']['all'], 'enzyextract',
                                           'enzyextract', 'EnzyExtract')):
        cls = NUMS['classes'][key]
        for side, xy in (('catlog', 'x'), ('other', 'y')):
            right, wrong = c['totals'][f'{xy}_held'], c['totals'][f'{xy}_wrong_numbers']
            mis = cls[side].get('as_printed_but_misprint', 0)
            n3 = right + mis + wrong
            other = sum(cls[side].values()) - n3
            out[('a', key, side, 'right')] = comma(right)
            out[('a', key, side, 'misprint')] = comma(mis)
            out[('a', key, side, 'wrong')] = comma(wrong)
            out[('a', key, side, 'other')] = comma(other)
            for g, v in (('right', right), ('misprint', mis), ('wrong', wrong)):
                out[('a', key, side, g + ' share')] = pct(v, n3)
            for kind, _w in KINDS:
                out[('c', key, side, kind)] = comma(cls[side].get(kind, 0))
            same(f'{key} {side}: the kinds add up to the wrong numbers', sum(cls[side].get(k, 0) for k, _ in KINDS), wrong)
        prim = BASIC['rules'][PRIMARY]['all'] if key == 'opus' else SET['rules'][PRIMARY]['catlog_vs_enzyextract']['all']
        p = prim['papers_with_a_wrong_number']
        out[('b', key, 'catlog')] = f"CatLog {comma(p['catlog'])}"            # each dot's label: its source and count
        out[('b', key, 'other')] = f"{other_name} {comma(p[other_key])}"
        out[('b', key, 'papers')] = f"{comma(prim['papers'])} papers"
        out[('a', key, 'block')] = out[('c', key, 'block')] = f"{comma(prim['papers'])} papers"
    return out


EXP = expected_texts()
drawn = {t['key']: t['artist'].get_text() for t in TEXTS if t['key']}
same('every drawn number has its expected text, and no other', sorted(drawn, key=str), sorted(EXP, key=str))
for k, s in drawn.items():
    same(f'{k}: drawn as the files give it', s, EXP[k])
same('dots only in b', sorted({dt['panel'] for dt in DOTS}), ['b'])
for dt in DOTS:                                         # the dots' places
    _p, key, side = dt['key']
    c = next(c for c in COMPS if c['key'] == key)
    p = c['prim']['papers_with_a_wrong_number']
    k = p['catlog'] if side == 'catlog' else p[c['side']]
    same(f"b {key} {side}: the dot's share", round((dt['x'] - B_X0) / (B_X1 - B_X0) * 30, 9),
         round(100 * k / c['prim']['papers'], 9))
# a's and c's block labels: grey, and no source named twice (the block's rows name the sources)
same("block labels: two in a and two in c", sorted(t['panel'] for t in TEXTS if t['role'] == 'block'),
     ['a', 'a', 'c', 'c'])
same("b's row labels: one for each comparison", [t['key'] for t in TEXTS if t['role'] == 'row'],
     [('b', c['key'], 'papers') for c in COMPS])
for t in TEXTS:
    if t['role'] in ('block', 'row'):
        same(f"{t['panel']}'s {t['role']} label {t['s']!r}: grey", t['color'], GREY)
        for name in ('CatLog', 'Opus', 'EnzyExtract'):
            same(f"{t['panel']}'s {t['role']} label {t['s']!r} names no source ({name})", name in t['s'], False)
# b's dots: each labelled with the name a's rows give its colour, then its count (the read-back checks the count)
A_KEY = {}                                              # a's colour key: a square's colour -> the name on its row
for t in TEXTS:
    if t['panel'] == 'a' and t['role'] == 'source':
        ty = t['artist'].get_position()[1]
        sq = [m for m in SQUARES if m['panel'] == 'a' and abs(m['y'] - (ty - CAP * TXT * PT / 2)) < 1e-9]
        same(f"a's row {t['s']!r}: one square", len(sq), 1)
        same(f"a's colour key: {sq[0]['colour']} names one source", A_KEY.setdefault(sq[0]['colour'], t['s']), t['s'])
same("a's colour key: CatLog and the two others", sorted(A_KEY.values()), ['CatLog', 'EnzyExtract', 'Opus 5.5'])
same("b's dot labels: one for each dot", sorted(t['key'] for t in TEXTS if t['role'] == 'dot label'),
     sorted(dt['key'] for dt in DOTS))
for t in TEXTS:
    if t['role'] == 'dot label':
        dt = next(dt for dt in DOTS if dt['key'] == t['key'])
        name = A_KEY[dt['colour']]
        same(f"b's label {t['s']!r} names its dot's source, then a count", re.fullmatch(re.escape(name) + r' [\d,]+', t['s'])
             is not None, True)

# ----------------------------------------------------------------------------------------------- page checks
FIG.canvas.draw()
FR = FIG.canvas.get_renderer()


def box(t):
    e = t.get_window_extent(FR)
    return (e.x0 / DPI * 25.4, H - e.y1 / DPI * 25.4, e.x1 / DPI * 25.4, H - e.y0 / DPI * 25.4)


def apart(a, b, gap=0.0):
    return a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1]


BOXES = [(t, box(t['artist'])) for t in TEXTS]
for i, (t, a) in enumerate(BOXES):
    if not (0.3 <= a[0] and a[2] <= W - 0.3 and 0.3 <= a[1] and a[3] <= H - 0.3):
        stop(f"{t['s']!r} leaves the page: {a}")
    for u, b in BOXES[i + 1:]:
        if not apart(a, b, 0.15):
            stop(f"{t['s']!r} and {u['s']!r} overlap")
        if min(a[3], b[3]) - max(a[1], b[1]) > 0.5 and max(b[0] - a[2], a[0] - b[2]) < 1.5:
            stop(f"{t['s']!r} and {u['s']!r} stand closer than 1.5 mm on one line")   # they would read as one
    for m in DOTS + SQUARES:                            # no text touches a mark
        nx, ny = min(max(m['x'], a[0]), a[2]), min(max(m['y'], a[1]), a[3])
        if math.hypot(m['x'] - nx, m['y'] - ny) < m['r'] + 0.2:
            stop(f"{t['s']!r} touches a mark at {m['x']:.1f}, {m['y']:.1f}")
    for ln in LINES:                                    # nor a line, rule or tick
        hw = ln['lw'] * PT / 2 + 0.15
        lb = (min(ln['x0'], ln['x1']) - hw, min(ln['y0'], ln['y1']) - hw, max(ln['x0'], ln['x1']) + hw,
              max(ln['y0'], ln['y1']) + hw)
        if not apart(a, lb):
            stop(f"{t['s']!r} touches a {ln['role']} of {ln['panel']}")
for ln in LINES:                                        # nor a line or mark: the page ends under c's last rule
    hw = ln['lw'] * PT / 2
    if not (0.3 <= min(ln['x0'], ln['x1']) - hw and max(ln['x0'], ln['x1']) + hw <= W - 0.3
            and 0.3 <= min(ln['y0'], ln['y1']) - hw and max(ln['y0'], ln['y1']) + hw <= H - 0.3):
        stop(f"a {ln['role']} of {ln['panel']} leaves the page")
for m in DOTS + SQUARES:
    if not (0.3 <= m['x'] - m['r'] and m['x'] + m['r'] <= W - 0.3 and 0.3 <= m['y'] - m['r'] and m['y'] + m['r'] <= H - 0.3):
        stop(f"a mark of {m['panel']} at {m['x']:.1f}, {m['y']:.1f} leaves the page")
for t in TEXTS:
    a = t['artist']
    same(f"{t['s']!r}: Arial", a.get_fontname(), 'Arial')
    big = t['role'] in ('letter', 'title')
    same(f"{t['s']!r}: size", a.get_fontsize(), BIG if big else TXT)
    bold_ok = big or (t['role'] == 'share' and t['key'][2] == 'catlog' and t['key'][3] == 'right share')
    same(f"{t['s']!r}: bold only on letters, titles and CatLog's Right share", t['weight'] == 'bold', bold_ok)
    same(f"{t['s']!r}: text in ink or grey", t['color'] in (INK, GREY), True)
    for w in BANNED:
        if re.search(w, t['s'], re.I):
            stop(f"{t['s']!r}: a ruled-out word ({w})")
for ln in LINES:
    if abs(ln['x0'] - ln['x1']) < 1e-9:
        same(f"a vertical line in {ln['panel']} is a tick", (ln['role'], abs(ln['y1'] - ln['y0']) <= 1.0), ('tick', True))
    else:
        same(f"a line in {ln['panel']} is horizontal", abs(ln['y0'] - ln['y1']) < 1e-9, True)
    same('lines at least 0.25 pt', ln['lw'] >= 0.25, True)
    if ln['role'] == 'join':                            # b's joining lines stay out of the 0.6 fills
        for m in DOTS:
            if m['panel'] == ln['panel'] and abs(m['y'] - ln['y0']) < 1e-9:
                near = min(max(m['x'], ln['x0']), ln['x1'])
                same(f"the joining line of {ln['panel']} keeps out of the fill of the dot at {m['x']:.1f}",
                     abs(m['x'] - near) >= (DOT - EDGE) / 2 * PT - 1e-9, True)
same('three panels, a, b and c', sorted(t['s'] for t in TEXTS if t['role'] == 'letter'), ['a', 'b', 'c'])
for name, words in (('a', 'Values each source gives'), ('b', 'Papers with a wrong number'),
                    ('c', 'What the wrong numbers were')):
    same(f'{name}: its title', [t['s'] for t in TEXTS if t['role'] == 'title' and t['panel'] == name], [words])
# b and c fill the row below a: b stays left of c's letter with no wide gap, and c's table runs to a's right edge
B_RIGHT = max([a[2] for t, a in BOXES if t['panel'] == 'b'] + [m['x'] + m['r'] for m in DOTS])
same(f"b ends 1.5 to 10 mm left of c's letter ({C_L - B_RIGHT:.1f} mm)", 1.5 <= C_L - B_RIGHT <= 10, True)
C_RIGHT = max(a[2] for t, a in BOXES if t['panel'] == 'c')
same("c's rules end at a's right edge", {ln['x1'] for ln in LINES if ln['panel'] == 'c' and ln['role'] == 'rule'}, {A_X1})
same(f"c's last column ends within 10 mm of its rules' end ({C_X1 - C_RIGHT:.1f} mm)", 0 < C_X1 - C_RIGHT <= 10, True)
C_LAST = {round(a[2], 2) for t, a in BOXES if t['key'] and t['key'][0] == 'c' and t['key'][-1] == KINDS[-1][0]}
A_OTHER = {round(a[2], 2) for t, a in BOXES if t['key'] and t['key'][0] == 'a' and t['key'][-1] == 'other'}
same("c's last column: its counts end where a's Other counts end", (len(C_LAST), C_LAST == A_OTHER), (1, True))
# b's labels: each dot's stands over its own dot, 0.2 to 0.5 mm above it (so it reads with its dot, not the axis), 1.5 mm
# clear of the row's other dot and within the axis's reach; each row's stands level with its two dots and ends at least
# 1.5 mm left of them
for t, a in BOXES:
    if t['role'] == 'dot label':
        dt = next(dt for dt in DOTS if dt['key'] == t['key'])
        same(f"b's label {t['s']!r} stands 0.2 to 0.5 mm above its dot", 0.2 <= dt['y'] - dt['r'] - a[3] <= 0.5, True)
        same(f"b's label {t['s']!r} stands over its dot", a[0] <= dt['x'] <= a[2], True)
        for m in DOTS:
            if m is not dt and abs(m['y'] - dt['y']) < 1e-9:
                same(f"b's label {t['s']!r} keeps 1.5 mm clear of its row's other dot",
                     a[2] + 1.5 <= m['x'] - m['r'] or m['x'] + m['r'] + 1.5 <= a[0], True)
        same(f"b's label {t['s']!r} stays within the axis's reach", B_X0 - R_OUT - 1e-6 <= a[0] and a[2] <= B_X1, True)
    elif t['role'] == 'row':
        ty = t['artist'].get_position()[1]
        row = [m for m in DOTS if abs(m['y'] - (ty - CAP * TXT * PT / 2)) < 1e-9]
        same(f"b's row label {t['s']!r} stands level with two dots", len(row), 2)
        same(f"b's row label {t['s']!r} ends at least 1.5 mm left of its dots",
             a[2] + 1.5 <= min(m['x'] - m['r'] for m in row), True)
MARK_COLOURS = {CATLOG, OPUS, ENZ}
for m in DOTS + SQUARES:
    same('marks in the colour code', m['colour'] in MARK_COLOURS, True)
for line2d in AX.lines:
    fc = line2d.get_markerfacecolor()
    if line2d.get_marker() not in ('None', None, '') and not isinstance(fc, str):
        same('fills at 0.6', round(fc[3], 3), ALPHA)
same('a full-width page of a figure\'s height', (W, 80 <= H <= 200), (180.0, True))

# ----------------------------------------------------------------------------------------------- the legend
LEG = (HERE / 'legend.md').read_text(encoding='utf-8')
para = [p for p in LEG.split('\n\n') if p.startswith('**Fig. 3 |')]
same('legend.md: one legend paragraph', len(para), 1)
visible = re.sub(r'<sup>[^<]*</sup>', '', para[0]).replace('**', '').replace('*', '')
words = [w for w in visible.split() if re.search(r'[A-Za-z0-9]', w)]
same(f'the legend at most 200 words ({len(words)})', len(words) <= 200, True)
for w in BANNED + LEGEND_BANNED:
    if re.search(w, visible, re.I):
        stop(f'the legend: a ruled-out word ({w})')
same('the legend has no semicolon', ';' in visible, False)
same('the legend writes *k*cat, in italics, and no plain Km or kcat',
     ('*k*cat' in para[0], re.findall(r'\bKm\b|\bkcat\b', para[0])), (True, []))
same('the legend has no Extended Data Table 1 pointer', 'Extended Data Table' in visible, False)
same('the legend has panels a, b and c, in order, and no d', re.findall(r'\*\*([a-z])\*\*,', para[0]), ['a', 'b', 'c'])
SETUP = 'Opus 5.5 is Claude Opus 5.5 at maximum effort, one session per paper, given a two-line request'
same("the legend opens with Opus 5.5's setup", visible.split('reviewed. ', 1)[1].startswith(SETUP), True)
same("the legend names one effort, Opus 5.5's", len(re.findall(r'\beffort', visible, re.I)), 1)
MISPRINT_DEFS = ("A misprint kept as printed keeps a scale the paper's own numbers show is wrong.",   # Extended Data
                 "Misprint kept as printed: a scale the paper's own numbers show is wrong.")         # Fig. 1b's, or short
same("the legend defines a's Misprint kept as printed", any(s in visible for s in MISPRINT_DEFS), True)
o, e = COMPS
SA = [DATA[k]['share_all'] for k in (('opus', 'catlog'), ('opus', 'other'), ('enzyextract', 'catlog'),
                                     ('enzyextract', 'other'))]
need = [SETUP, "The same model read most of CatLog's values on these papers",
        f"{comma(o['papers'])} papers", f"{comma(e['papers'])} papers",
        'every source compared on a paper', 'so an error they share goes uncounted', 'Methods',
        f'gives {SA[0]} right against {SA[1]}, and {SA[2]} against {SA[3]}',
        'Two-sided exact sign tests', f"P = {ptext(o['p'])} and {ptext(e['p'])}", 'Wrong numbers by kind']
for s in need:
    same(f'the legend says {s!r}', s in visible, True)


def numbers_in(s):
    return re.findall(r'(?<![\w.])\d[\d,]*(?:\.\d+)?', s)


allowed = {n for s in need for n in numbers_in(s)} | {'3'}   # with Fig. 3
for n in numbers_in(visible):                           # every number of the legend is one of the files' or a name's
    if n not in allowed:
        stop(f'the legend: {n!r} is not a number of the files')

# ----------------------------------------------------------------------------------------------- outputs
FIG.savefig(HERE / 'fig3.png', dpi=DPI, facecolor='white', metadata={'Software': None})
plt.close(FIG)
plt.close(MEAS)

SRC = {}
for c in COMPS:
    for side, *_r, xy in SIDES:
        base_src = f"{SRC_NUMS}#classes.{c['key']}.{side}"
        SRC[(c['key'], side, 'right')] = f"{base_src} (agreed + measured_here_at_this_scale + corrected_misprint) = {c['reg_src']}.totals.{xy}_held"
        SRC[(c['key'], side, 'misprint')] = f'{base_src}.as_printed_but_misprint'
        SRC[(c['key'], side, 'wrong')] = f"{base_src} (not_found_in_paper + not_this_metric + measured_here_other_scale) = {c['reg_src']}.totals.{xy}_wrong_numbers"
        SRC[(c['key'], side, 'other')] = f'{base_src} (credited_to_earlier_work + repeat_of_one_printed_value + cannot_decide)'
ROWNAME = {('opus', 'catlog'): 'Opus 5.5 block: CatLog', ('opus', 'other'): 'Opus 5.5 block: Opus 5.5',
           ('enzyextract', 'catlog'): 'EnzyExtract block: CatLog', ('enzyextract', 'other'): 'EnzyExtract block: EnzyExtract'}
out = [('panel', 'row', 'what', 'drawn', 'exact', 'source')]
for c in COMPS:
    for side, *_r, xy in SIDES:
        d, rn = DATA[(c['key'], side)], ROWNAME[(c['key'], side)]
        for g, head in GROUP_HEAD:
            out.append(('a', rn, f'{head}: values', comma(d[g]), str(d[g]), SRC[(c['key'], side, g)]))
            out.append(('a', rn, f'{head}: share of Right + Misprint + Wrong', pct(d[g], d['n3']),
                        f"{d[g]}/{d['n3']} = {100 * d[g] / d['n3']:.6f}%", SRC[(c['key'], side, g)]))
        out.append(('a', rn, 'Other, left out for both: values', comma(d['other']),
                    ' + '.join(f"{v} {d['class'].get(v, 0)}" for v in GROUPS[3][1]), SRC[(c['key'], side, 'other')]))
for c in COMPS:
    out.append(('a, b, c', c['block'], 'papers compared (a and c: in the block label)', comma(c['papers']),
                str(c['papers']), f"{c['prim_src']}.papers"))
    for side, (k, colour) in zip(('CatLog', c['name']), ((c['wrong_papers'][0], CATLOG), (c['wrong_papers'][1], c['colour']))):
        out.append(('b', f"{c['name']} comparison: {side}", 'papers with a wrong number (the count over the dot)', comma(k),
                    f"{k}/{c['papers']} = {100 * k / c['papers']:.4f}% (the dot)", f"{c['prim_src']}.papers_with_a_wrong_number"))
    out.append(('legend', f"{c['name']} comparison", 'exact sign test P (b)', ptext(c['p']), repr(c['p']),
                f"{c['prim_src']}.papers_with_a_wrong_number.sign_test_p"))
for c in COMPS:
    for side, *_r, xy in SIDES:
        d, rn = DATA[(c['key'], side)], ROWNAME[(c['key'], side)]
        for kind, words_ in KINDS:
            out.append(('c', rn, words_, comma(d['kinds'][kind]), str(d['kinds'][kind]), f"{SRC_NUMS}#classes.{c['key']}.{side}.{kind}"))
for c in COMPS:
    for side, *_r, xy in SIDES:
        d = DATA[(c['key'], side)]
        out.append(('legend', ROWNAME[(c['key'], side)],
                    'share right (per cent) counting values reprinted or listed twice as not right',
                    d['share_all'], f"{c['reg']['precision'][xy]!r} = {d['right']}/{c['reg']['totals'][f'{xy}_n']}",
                    f"{c['reg_src']}.precision.{xy}"))
for rel, (_b, how) in RAW.items():
    out.append(('input', rel, 'how it was read', how, hashlib.sha256(_b).hexdigest()[:16], f'{TEST}/{rel}'))
with open(HERE / 'numbers.tsv', 'w', encoding='utf-8', newline='') as f:
    for r in out:
        f.write('\t'.join(str(x).replace('\t', ' ') for x in r) + '\n')

late = [rel for rel, (_b, how) in RAW.items() if how != 'committed']
print(f'wrote fig3.png ({W:.0f} x {H} mm, 300 dpi) and numbers.tsv; legend {len(words)} words')
if late:
    print('read from the working copy, not yet committed: ' + ', '.join(late))
