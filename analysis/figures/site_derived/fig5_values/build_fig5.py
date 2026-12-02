"""Fig. 5, what the checked values show: the Extended Data figure ../ed_values made a main figure, counted on the
catalogue frozen for the paper (PNG only while the owner iterates). Its builder (../ed_values/build_ed_values.py),
changed only as three reviewers agreed (README.md, "What changed from ../ed_values"):

a  The same wild-type enzyme and substrate in two papers, now with the cosubstrate matched too: two papers' values pair
   only when the enzyme, the substrate and the cosubstrate (both the same, or both none) agree, as the website's other
   analyses pair records (pairs.py; pairs.json, rules.matched). Above, per parameter, the fold difference between the
   two papers' values, in quarter-decade bars from 1-fold (the last bar holds 100-fold and more), the median as a dot
   on the axis; y axis pairs (%), one scale for the three, labelled once. Below, each parameter's pairs as one 100% bar:
   within 2-fold (darker), 2- to 10-fold (lighter), more than 10-fold apart (open), for all pairs and for pairs at a
   temperature and pH both papers give; the numbers are percent of the pairs, each rounded on its own (a number too
   wide for its open segment stands just right of the bar); the median fold at the right.
b  Variants against their paper's wild type: as in ../ed_values (the website's Figure 10).
c  Substrate specificity: the histogram only (best over worst kcat/Km of one wild-type enzyme on three or more
   substrates in one paper and assay, half decades from 1-fold, the last bar 10^6-fold and more), taller, its median a
   dot on the axis with its value under it in the row of tick labels, where the label 10^2 gives way to it (the dot is
   0.5 mm from that tick). The rows by number of substrates are gone.
d  Single substitutions, in one palette colour, green: the map from white to green on the website's log scale, the
   bars over its columns and the five commonest substitutions in green at 0.6 with opaque edges; the diagonal light
   grey; "New residue" on the line of its letters, right of them.

Colour: kcat slate, Km cyan, kcat/Km salmon in a, b and c (as ../ed_conditions); a's 100% bars brown, tan and open,
edged in brown; d green. Fills at alpha 0.6 ('99'), lines and text opaque. (30 Nov 2026, colour code: kcat slate, was
navy, so navy stays the databases' colour.)

Numbers: a from pairs.json (rules.matched); b, c and d from ../data/overview_freeze.json (the website's own code over
the frozen catalogue). The build stops when pairs.json's site rule is not exactly overview_freeze.json's
between_papers (the numbers ../ed_values draws), when pairs.json did not count the frozen export, when a count does not
add up, when two texts overlap or come within 1 mm of the page's edge, when a text comes within 0.4 mm of a bar, dot,
line or grid line (a's numbers inside their own 100% bars apart), or when the page is over 170 mm tall.

Run from anywhere (seconds; writes fig5.png and numbers.tsv beside itself; pairs.py first, once):
    python3 -I -B writing/figures/site_derived/fig5_values/build_fig5.py
Shared drawing code: ../../lean.py (imported, not edited): its rcParams (Arial), palette names and `same`.
"""
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True                      # lean.py lives outside this folder: leave no __pycache__ beside it
HERE = Path(__file__).resolve().parent              # writing/figures/site_derived/fig5_values
FIGS = HERE.parents[1]                              # writing/figures: lean.py
DATA = HERE.parent / 'data'                         # writing/figures/site_derived/data: the numbers at the freeze
FREEZE = FIGS.parents[1] / 'work' / 'paper_freeze_20261116'
sys.path.insert(0, str(FIGS))
import lean  # noqa: E402
# 30 Nov 2026, colour code: SLATE in place of NAVY (kcat's colour; navy stays the databases')
from lean import BLUE as CYAN, BROWN, GREEN, GRID, INK, SLATE, TAN, same  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

# ------------------------------------------------------------------------------------------------------------------
# Data
SOURCE = DATA / 'overview_freeze.json'
SOURCE_SHA = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
J = json.loads(SOURCE.read_text())
same('the selection counted: the whole frozen catalogue', J['selection'], 'catalogue')
INS = J['overview']['from_paper_insights']
KEY = 'overview.from_paper_insights'
MU, SR, SU = INS['mutations'], INS['substrate_range'], INS['substitutions']
PAIRS = HERE / 'pairs.json'
PAIRS_SHA = hashlib.sha256(PAIRS.read_bytes()).hexdigest()
PJ = json.loads(PAIRS.read_text())


def listed(path, name):
    """The sha256 a freeze checksum file gives for `name`."""
    return next(line.split()[0] for line in Path(path).read_text().splitlines() if line.split()[1:] == [name])


same('a: pairs.json counted the frozen export', PJ['inputs']['export_sha256_gz'],
     listed(FREEZE / 'SHA256_gz.txt', 'catlog_wide.jsonl.gz'))
same('a: pairs.json checked itself against this overview_freeze.json', PJ['inputs']['overview_freeze_sha256'], SOURCE_SHA)
same('a: the site rule of pairs.json is the website\'s between_papers (../ed_values draws it)', PJ['rules']['site'],
     INS['between_papers'])
BP = PJ['rules']['matched']                         # a: the cosubstrate matched too
A_SRC = 'pairs.json: rules.matched'
PARAMS = ('kcat', 'km', 'kcat_over_km')
SCOPE_NOTE = {'all': 'all pairs', 'same': 'same temperature and pH'}

# a: quarter decades from 1-fold, nine bars (the website's STATS_PAIR_BINS), the last 100-fold and more
same('a: bar width', BP['bin_width'], 0.25)
for _m in PARAMS:
    _s = BP['metrics'][_m]
    same(f'a: {_m} bars', len(_s['counts']), 9)
    same(f'a: {_m} bars hold every pair', sum(_s['counts']), _s['pairs'])
    for _scope, _t in (('all', _s), ('same temperature and pH', BP['same_conditions']['metrics'][_m])):
        same(f'a: {_m} {_scope}, within 2-fold <= within 10-fold <= pairs', _t['within_2'] <= _t['within_10'] <= _t['pairs'], True)
        same(f'a: {_m} {_scope}, median at least 1', _t['median'] >= 1, True)
# b: quarter decades centred on whole quarters from 10^-4 to 10^3 (29 bars), the end bars holding everything beyond
same('b: bar width', MU['bin_width'], 0.25)
same('b: first bar centred at 10^-4', MU['log10_start'], -4)
for _m in PARAMS:
    _s = MU['metrics'][_m]
    same(f'b: {_m} bars', len(_s['counts']), 29)
    same(f'b: {_m} bars hold every variant record', sum(_s['counts']), _s['n'])
    same(f'b: {_m} lower and higher within n', _s['lower'] + _s['higher'] <= _s['n'], True)
# c: half decades from 1-fold, 13 bars (STATS_RANGE_BINS), the last 10^6-fold and more
same('c: bar width', SR['bin_width'], 0.5)
same('c: bars', len(SR['counts']), 13)
same('c: bars hold every series', sum(SR['counts']), SR['panels'])
# d: a 20 x 20 count matrix in the website's residue order
RES = SU['residues']
same('d: residues', RES, 'ARNDCQEGHILKMFPSTWYV')
COUNTS = SU['counts']
same('d: 20 rows of 20', [len(r) for r in COUNTS], [20] * 20)
same('d: every variant in one cell', sum(map(sum, COUNTS)), SU['variants'])
same('d: no residue changed to itself', [COUNTS[i][i] for i in range(20)], [0] * 20)
NAME3 = {'A': 'Ala', 'R': 'Arg', 'N': 'Asn', 'D': 'Asp', 'C': 'Cys', 'Q': 'Gln', 'E': 'Glu', 'G': 'Gly', 'H': 'His',
         'I': 'Ile', 'L': 'Leu', 'K': 'Lys', 'M': 'Met', 'F': 'Phe', 'P': 'Pro', 'S': 'Ser', 'T': 'Thr', 'W': 'Trp',
         'Y': 'Tyr', 'V': 'Val'}
CELLS = [(COUNTS[r][c], r, c) for r in range(20) for c in range(20) if COUNTS[r][c]]
ORDER = sorted(CELLS, key=lambda t: (-t[0], t[1]))         # the website's order: most first, then by wild-type residue
TOP = ORDER[:5]                                            # the five commonest (the website lists five)
same('d: the fifth commonest is clear of the sixth', TOP[-1][0] > ORDER[5][0], True)
HIGHEST = max(n for n, _, _ in CELLS)

# ------------------------------------------------------------------------------------------------------------------
# Colour: fills at alpha 0.6 ('99'), lines opaque. One colour per parameter, as ../ed_conditions draws them (kcat slate,
# Km cyan, kcat/Km salmon); a's 100% bars brown and tan (an ordered pair of the palette: salmon has no lighter partner);
# d green, the map's cells, its bars and the commonest substitutions alike. 30 Nov 2026, colour code: kcat slate, was
# navy, so navy stays the databases' colour
SALMON = '#F39B7F'
COLOUR = {'kcat': SLATE, 'km': CYAN, 'kcat_over_km': SALMON}     # 30 Nov 2026, colour code: kcat SLATE (was NAVY)
BAND = {'within 2-fold': BROWN, '2- to 10-fold': TAN}
BAND_EDGE = BROWN
VARIANTS = GREEN                    # d: a count of variants
DIAGONAL = '#DCDCDC'                # d: a residue to itself, no substitution: light grey (white is a pair with none)
same('the colours of a, b, c and d are distinct', len({*COLOUR.values(), *BAND.values(), VARIANTS}), 6)


def shade(count):
    """d: a cell's colour, the website's shading in green: green at an opacity of 0.08 + 0.84 x (ln count / ln
    highest)^1.6 over white (statsSubstitutionsFigure's formula)."""
    a = 0.08 + 0.84 * (math.log(count) / math.log(max(HIGHEST, 2))) ** 1.6
    green = np.array([int(VARIANTS[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return (1 - a) * np.ones(3) + a * green


# ------------------------------------------------------------------------------------------------------------------
# Type and text, as fig3/v2/build_fig3_v2.py sets it: 6.5 pt labels, keys and ticks; 7 pt bold titles; 8 pt bold
# letters; exponents and subscripts 5 pt
PT = 25.4 / 72                      # mm per point
TEXT, TITLE, LETTER, SMALL = 6.5, 7.0, 8.0, 5.0
RISE, DROP = 0.40, 0.22             # a raised or lowered run moves by this many ems of the text it sits in
TICK_GAP = 3.5                      # points from an axis line to the top of its tick labels
W, DPI = 180.0, 300                 # the paper's figures' width, mm (lean.W) and resolution
TEXTS = []                          # (words, artists, inside) of every line drawn: the layout check's input; inside:
                                    # a number drawn inside its own bar on purpose (a's 100% bars)
MARKS = []                          # (name, box in mm) of the bars, dots, lines and grid lines a text keeps clear of
NUMBERS = []                        # (panel, label, value, drawn as, source): numbers.tsv


class Page(lean.Page):
    """lean.Page W mm wide: positions in mm from the page's top left."""

    def __init__(self, height):
        self.h = height
        self.fig = plt.figure(figsize=(W / 25.4, height / 25.4), dpi=DPI)

    def box(self, left, top, width, height):
        return self.fig.add_axes([left / W, 1 - (top + height) / self.h, width / W, height / self.h])


def run(text, size=TEXT, italic=False, bold=False, rise=0.0):
    return (text, size, 'italic' if italic else 'normal', 'bold' if bold else 'normal', rise)


def sup(text, base=TEXT, bold=False):
    return run(text, SMALL, bold=bold, rise=RISE * base)


def sub(text, base=TEXT, bold=False):
    return run(text, SMALL, bold=bold, rise=-DROP * base)


def power(e, base=TEXT, sign=''):
    """10 to the power e; `sign` (≥) before it marks an end bar that holds everything beyond."""
    return ([run(sign + ' ', base)] if sign else []) + [run('10', base), sup(str(e).replace('-', '−'), base)]


def symbol(key, size=TEXT, bold=False):
    k = [run('k', size, True, bold), sub('cat', size, bold)]
    m = [run('K', size, True, bold), sub('m', size, bold)]
    return {'kcat': k, 'km': m, 'kcat_over_km': k + [run('/', size, bold=bold)] + m}[key]


def width(fig, text, size=TEXT, style='normal', weight='normal'):
    """The width of a run in mm."""
    prop = FontProperties(family='Arial', style=style, weight=weight, size=size)
    return fig.canvas.get_renderer().get_text_width_height_descent(text, prop, ismath=False)[0] / fig.dpi * 25.4


def span(fig, parts):
    return sum(width(fig, t, s, st, wt) for t, s, st, wt, _ in parts)


def runs(page, x, y, parts, ha='left', rotation=0, color=INK, inside=False):
    """One line set from runs, its baseline at y (mm from the page's top); rotation 90 reads upwards from y; inside:
    drawn inside its own bar on purpose (the mark check passes it). Returns the line's left and right ends (mm)."""
    fig = page.fig
    widths = [width(fig, t, s, st, wt) for t, s, st, wt, _ in parts]
    total = sum(widths)
    shift = {'left': 0.0, 'center': 0.5, 'right': 1.0}[ha] * total
    at = x - shift if rotation == 0 else y + shift
    drawn = []
    for (t, s, st, wt, rise), w in zip(parts, widths):
        px, py = (at, y - rise * PT) if rotation == 0 else (x - rise * PT, at)
        drawn.append(fig.text(px / W, 1 - py / page.h, t, fontsize=s, fontstyle=st, fontweight=wt, color=color,
                              va='baseline', ha='left', rotation=rotation, rotation_mode='anchor'))
        at = at + w if rotation == 0 else at - w
    TEXTS.append((''.join(p[0] for p in parts), drawn, inside))
    return x - shift, x - shift + total


def caps(y, size=TEXT):
    """The baseline for a line whose capitals are centred at y."""
    return y + 0.358 * size * PT


def title(page, letter, x, y, name):
    """A panel's letter (8 pt bold) and title (7 pt bold) on one baseline."""
    base = caps(y, TITLE)
    runs(page, x, base, [run(letter, LETTER, bold=True)])
    runs(page, x + 4.5, base, name if isinstance(name, list) else [run(name, TITLE, bold=True)])


def tick_base(parts):
    """mm from an axis line down to the baseline of its tick labels: the top of the highest run TICK_GAP below it."""
    return (TICK_GAP + max(0.716 * s + r for _, s, _, _, r in parts)) * PT


def x_labels(page, left, bottom, wid, xlim, ticks):
    """Tick labels under an x axis, all on one baseline: ticks = [(value, parts)]. The baseline's offset, mm."""
    base = max(tick_base(p) for _, p in ticks)
    for v, parts in ticks:
        runs(page, left + (v - xlim[0]) / (xlim[1] - xlim[0]) * wid, bottom + base, parts, ha='center')
    return base


def axis(ax, xlim, ylim, ticks, grid=False, yticks=None):
    """An x axis: the baseline with its ticks (labels set by x_labels); a y axis too where `yticks` are given (its line
    and ticks; labels set by y_labels)."""
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.patch.set_alpha(0)
    for s in ('top', 'right') + (() if yticks else ('left',)):
        ax.spines[s].set_visible(False)
    ax.set_yticks(list(yticks or []))
    if yticks:
        ax.set_yticklabels([''] * len(yticks))
        ax.tick_params(axis='y', length=2, pad=1.5)
    ax.set_xticks(ticks)
    ax.set_xticklabels([''] * len(ticks))
    ax.tick_params(axis='x', length=2, pad=1.5)
    if grid:
        ax.grid(axis='x', color=GRID, linewidth=0.5)
        ax.set_axisbelow(True)


def y_labels(page, left, top, height, ylim, values):
    """Tick labels left of a y axis (its line at `left`), capitals centred on each tick."""
    for v in values:
        y = top + height * (1 - (v - ylim[0]) / (ylim[1] - ylim[0]))
        runs(page, left - TICK_GAP * PT, caps(y), [run(f'{v}')], ha='right')


def y_title(page, right, top, height, words):
    """An axis title reading upwards, centred on the axis' height, its glyphs ending 1 mm left of `right` (mm)."""
    runs(page, right - 1.0 - 0.21 * TEXT * PT, top + height / 2, [run(words)], ha='center', rotation=90)


def mark(name, x0, y0, x1, y1):
    """A bar, dot or line a text keeps clear of (mm from the page's top left)."""
    MARKS.append((name, (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))))


def bar_marks(name, left, top, wid, hgt, xlim, ylim, lefts, bin_width, heights):
    """The boxes of a histogram's bars, in mm."""
    to_x = lambda v: left + (v - xlim[0]) / (xlim[1] - xlim[0]) * wid
    to_y = lambda v: top + hgt * (1 - (v - ylim[0]) / (ylim[1] - ylim[0]))
    for x, h in zip(lefts, heights):
        if h:
            mark(name, to_x(x), to_y(h), to_x(x + bin_width), to_y(0))


def dot(ax, x, y, colour, size=3.8):
    """A dot on an axis: fill at alpha 0.6 over a white disc (no line shows through), edge opaque."""
    ax.plot([x], [y], marker='o', markersize=size, markerfacecolor='white', markeredgecolor='none', linestyle='none',
            zorder=5, clip_on=False)
    ax.plot([x], [y], marker='o', markersize=size, markerfacecolor=colour + '99', markeredgecolor=colour,
            markeredgewidth=0.8, linestyle='none', zorder=6, clip_on=False)


def bars(ax, lefts, bin_width, heights, colour):
    """A histogram's bars, touching: fill at alpha 0.6, edges opaque in the same colour."""
    ax.bar(lefts, heights, width=bin_width, align='edge', color=colour + '99', edgecolor=colour, linewidth=0.35,
           zorder=2)


def pct(n, of):
    """A share in whole percent, halves rounded up."""
    return int(math.floor(100 * n / of + 0.5))


def fold(v):
    """A fold to two significant figures, as the website rounds it: 2.0, 0.57, 91, 890."""
    return f'{round(v):,}' if v >= 10 else f'{v:#.2g}'.rstrip('.')


def note(panel, label, value, drawn, source):
    NUMBERS.append((panel, label, value, drawn, source))


def ticks(panel, where, decades, last=''):
    """numbers.tsv rows for an axis's tick labels (a scale, not data): 10 to the power of each of `decades`, `last`
    (≥) where the last bar holds everything beyond its tick."""
    for j, d in enumerate(decades):
        sign = last if j == len(decades) - 1 else ''
        value = str(10 ** d) if d >= 0 else f'{10.0 ** d:.{-d}f}'
        note(panel, f'{where}: axis tick {sign + " " if sign else ""}10^{d}', value, 'axis tick', 'scale (not data)')


def scale(panel, where, values):
    """numbers.tsv rows for a linear axis's tick labels (a scale, not data)."""
    for v in values:
        note(panel, f'{where}: axis tick {v}', v, 'axis tick', 'scale (not data)')


# ------------------------------------------------------------------------------------------------------------------
# Layout (mm): two columns; a and b on top, c and d under them. First laid out on a page 183 mm wide; at 180 mm every
# place and width across the page is scaled by SX (180/183), type is not
SX = W / 183.0
LX, RX = 4.0 * SX, 96.0 * SX        # the panel letters
CL = LX + 1.8                       # a and c: their content's left edge
L_END, R_END = 91.0 * SX, 179.0 * SX  # the columns' right ends
ROT = (0.75 + 0.21) * TEXT * PT     # the across-width of a line reading upwards (an axis title), mm
Y_T1 = 4.4                          # the first row of titles (capitals' centre)
HEAD1 = 9.5                         # a's histogram heads and b's heads (clear of the y axes' tops)
A_TOP, A_H = 11.6, 14.0             # a's histograms
A_GAP = 4.5 * SX                    # a: between its histograms
A_TICKS = (0, 20, 40)               # a's histograms: pairs (%), one scale for the three
A_INSET = 0.08                      # a and c: the x axis starts this many decades before the first bar (clear of the y axis)
A_KEY = 36.0                        # a's key and its Median head
A_BAR0, A_PITCH, A_GROUP, A_BAR_H = 40.2, 3.45, 1.7, 2.6
A_SCALE = 1.4                       # a: from the last 100% bar down to the axis under the bars
A_OUT = 1.0                         # a: a number too wide for its open segment stands this far right of the bar
B_TOP, B_ROW, B_GAP = 11.6, 12.6, 3.7      # b's rows: B_ROW at least; main() makes them as tall as ends b level with a
B_IN = 0.8                          # b: the shares lower than the wild type (and Lower) stand this far off the y axis
B_TICKS = (10, 20)                  # b's rows: variant records (%), one scale for the three; each row's 0 is its
                                    # baseline (a 0 label there would meet the x axis' first tick label)
GAP_ROWS = 9.0                      # from the lower of a and b to the second row of titles
C_H = 40.0                          # c: the histogram's height before main() levels c's end with d's
C_TICKS = (0, 5, 10, 15)            # c's histogram: series (%)
CELL = 2.2 * SX                     # d: a cell's side
MARGIN_H = 7.0                      # d: the bars of the new residues' totals
TOP_PITCH, TOP_BAR = 6.2, 3.0       # d: the commonest substitutions' rows and their bars' height
DOT_R = 3.8 / 2 * PT                # a dot's radius, mm (markersize 3.8 pt)


def panel_a(page):
    fig = page.fig
    title(page, 'a', LX, Y_T1, 'The same wild-type enzyme and substrate in two papers')
    m_all, m_same = BP['metrics'], BP['same_conditions']['metrics']
    # three histograms, one scale: each bar the share of that parameter's pairs, the tallest 96% of the box; a y axis
    # on each, its tick labels and its title (Pairs (%)) once, left of the first
    tick_w = max(width(fig, f'{v}') for v in A_TICKS)
    x0, gap = LX + ROT + 1.0 + tick_w + TICK_GAP * PT, A_GAP
    hw = (L_END - x0 - 2 * gap) / 3
    ytop = max(100 * c / m_all[m]['pairs'] for m in PARAMS for c in m_all[m]['counts']) / 0.96
    same('a: the histograms\' highest tick under their top', A_TICKS[-1] < ytop, True)
    xlim = (-A_INSET, 9 * 0.25)
    for i, m in enumerate(PARAMS):
        s, colour = m_all[m], COLOUR[m]
        left = x0 + i * (hw + gap)
        ax = page.box(left, A_TOP, hw, A_H)
        heights = [100 * c / s['pairs'] for c in s['counts']]
        bars(ax, [0.25 * k for k in range(9)], 0.25, heights, colour)
        bar_marks(f'a {m} bar', left, A_TOP, hw, A_H, xlim, (0, ytop), [0.25 * k for k in range(9)], 0.25, heights)
        axis(ax, xlim, (0, ytop), [0, 1, 2], yticks=A_TICKS)
        mark(f'a {m} y axis', left - 0.1, A_TOP, left + 0.1, A_TOP + A_H)
        if i == 0:
            y_labels(page, left, A_TOP, A_H, (0, ytop), A_TICKS)
        dot(ax, math.log10(s['median']), 0, colour)
        xd = left + (math.log10(s['median']) - xlim[0]) / (xlim[1] - xlim[0]) * hw
        mark(f'a {m} median dot', xd - DOT_R, A_TOP + A_H - DOT_R, xd + DOT_R, A_TOP + A_H + DOT_R)
        runs(page, left, caps(HEAD1), symbol(m))
        base = x_labels(page, left, A_TOP + A_H, hw, xlim, [(d, power(d, sign='≥' if d == 2 else '')) for d in (0, 1, 2)])
        ticks('a', f'{m} histogram (fold difference)', (0, 1, 2), last='≥')
        for k, c in enumerate(s['counts']):
            edge = 'or more' if k == 8 else f'to 10^{0.25 * (k + 1):g}'
            note('a', f'{m}: pairs of papers, fold 10^{0.25 * k:g} {edge} (bar)', c, 'bar height (share of pairs)',
                 f'{A_SRC}.metrics.{m}.counts[{k}]')
        note('a', f'{m}: pairs of papers (the bars\' total)', s['pairs'], 'bar heights (denominator)', f'{A_SRC}.metrics.{m}.pairs')
        note('a', f'{m}: median fold, all pairs (dot on the axis)', s['median'], 'dot', f'{A_SRC}.metrics.{m}.median')
    y_title(page, x0 - TICK_GAP * PT - tick_w, A_TOP, A_H, 'Pairs (%)')
    scale('a', 'histograms, pairs (%) (labelled left of the kcat histogram; Km and kcat/Km on the same scale)', A_TICKS)
    runs(page, x0 + hw + gap + hw / 2, A_TOP + A_H + base + 2.45, [run('Fold difference between the two papers')], ha='center')

    # the 100% bars: all pairs and pairs at the same temperature and pH, per parameter. A number that does not fit its
    # open segment stands A_OUT right of the bar's end, so the bars end that much earlier
    scope_words = {'all': 'All pairs', 'same': 'Same temperature and pH'}
    sym_w = max(span(fig, symbol(m)) for m in PARAMS)
    scope_x = CL + sym_w + 1.6
    bar_l = scope_x + max(width(fig, w) for w in scope_words.values()) + 1.8
    medians = [fold(t[m]['median']) + '×' for t in (m_all, m_same) for m in PARAMS]
    med_w = max([width(fig, 'Median')] + [width(fig, v) for v in medians])
    outside = max(width(fig, f'{pct(t[m]["pairs"] - t[m]["within_10"], t[m]["pairs"])}') for t in (m_all, m_same) for m in PARAMS)
    bar_r = L_END - med_w - 2.0 - A_OUT - outside
    cv = page.canvas(0, 0, W, page.h)
    y = A_BAR0
    for m in PARAMS:
        pair_mid = y + A_PITCH / 2
        runs(page, CL, caps(pair_mid), symbol(m))
        for scope, table in (('all', m_all), ('same', m_same)):
            s = table[m]
            n, w2, w10 = s['pairs'], s['within_2'], s['within_10']
            at = f'{A_SRC}.' + ('' if scope == 'all' else 'same_conditions.') + f'metrics.{m}'
            runs(page, scope_x, caps(y), [run(scope_words[scope])])
            parts = [('within 2-fold', w2, BAND['within 2-fold'] + '99'), ('2- to 10-fold', w10 - w2, BAND['2- to 10-fold'] + '99'),
                     ('more than 10-fold apart', n - w10, 'white')]
            x = bar_l
            for j, (words, count, face) in enumerate(parts):
                w = (bar_r - bar_l) * count / n
                cv.add_patch(Rectangle((x, y - A_BAR_H / 2), w, A_BAR_H, facecolor=face, edgecolor=BAND_EDGE, linewidth=0.5,
                                       zorder=2))
                p = pct(count, n)
                label = f'{p}'
                if width(fig, label) + 0.8 <= w:                        # inside its segment
                    runs(page, x + w / 2, caps(y), [run(label)], ha='center', inside=True)
                    where = 'number in the bar and segment length'
                else:                                                    # only the open, last segment may not fit
                    same(f'a: {m} {scope}, {words} ({p}) fits its segment or is the last', j, 2)
                    runs(page, bar_r + A_OUT, caps(y), [run(label)])
                    where = 'number right of the bar and segment length'
                note('a', f'{m}, {SCOPE_NOTE[scope]}: {words} (% of {n:,} pairs; segment)', p, where,
                     f'{at}: ' + {'within 2-fold': 'within_2', '2- to 10-fold': 'within_10 - within_2',
                                  'more than 10-fold apart': 'pairs - within_10'}[words] + f' = {count:,}')
                x += w
            same(f'a: {m} {scope}, the bar ends at its right end', round(x, 6), round(bar_r, 6))
            mark(f'a {m} {scope} 100% bar', bar_l, y - A_BAR_H / 2, bar_r, y + A_BAR_H / 2)
            runs(page, L_END, caps(y), [run(fold(s['median']) + '×')], ha='right')
            note('a', f'{m}, {SCOPE_NOTE[scope]}: median fold', s['median'], 'number at the right', f'{at}.median')
            note('a', f'{m}, {SCOPE_NOTE[scope]}: pairs of papers (the bar\'s total)', n, 'bar (denominator)', f'{at}.pairs')
            y += A_PITCH
        y += A_GROUP
    # the key (the bars' own three fills) and the Median head
    x = CL
    for words, face, edges in (('Within 2-fold', BAND['within 2-fold'] + '99', (2,)),
                               ('2- to 10-fold', BAND['2- to 10-fold'] + '99', (2, 10)),
                               ('More than 10-fold', 'white', (10,))):
        cv.add_patch(Rectangle((x, A_KEY - 0.8), 2.6, 1.6, facecolor=face, edgecolor=BAND_EDGE, linewidth=0.5))
        _, end = runs(page, x + 3.4, caps(A_KEY), [run(words)])
        x = end + 2.6
        for e in edges:
            note('a', f'key: {words} (a fold band\'s edge)', e, 'key label', 'scale (not data)')
    runs(page, L_END, caps(A_KEY), [run('Median')], ha='right')
    # the axis under the 100% bars: the numbers in them are percent of the pairs
    first_top, last_bottom = A_BAR0 - A_BAR_H / 2, y - A_GROUP - A_PITCH + A_BAR_H / 2
    line_y = last_bottom + A_SCALE
    sx = page.box(bar_l, first_top, bar_r - bar_l, line_y - first_top)
    axis(sx, (0, 100), (0, 1), [0, 50, 100])
    base = x_labels(page, bar_l, line_y, bar_r - bar_l, (0, 100), [(v, [run(f'{v}')]) for v in (0, 50, 100)])
    scale('a', '100% bars, pairs (%) (the axis under the bars)', (0, 50, 100))
    end = line_y + base + 2.45
    runs(page, (bar_l + bar_r) / 2, end, [run('Pairs (%)')], ha='center')
    # for the legend: the pairs' records, papers and enzymes, and the website's rule (no cosubstrate) beside them
    for scope, t, at in (('all pairs', BP, A_SRC), ('same temperature and pH', BP['same_conditions'], f'{A_SRC}.same_conditions')):
        for k, words in (('records', 'records'), ('papers', 'papers'), ('proteins', 'enzymes (UniProt accessions)')):
            note('a', f'{scope}: {words}', t[k], 'not drawn (for the legend)', f'{at}.{k}')
    for m in PARAMS:
        note('a', f'{m}: identical pairs left out', m_all[m]['identical_left_out'], 'not drawn (for the legend)',
             f'{A_SRC}.metrics.{m}.identical_left_out')
        site = PJ['rules']['site']['metrics'][m]
        note('a', f'{m}: pairs without the cosubstrate matched (the website\'s rule, ../ed_values)', site['pairs'],
             'not drawn (for the legend)', f'pairs.json: rules.site.metrics.{m}.pairs')
        note('a', f'{m}: median fold without the cosubstrate matched', site['median'], 'not drawn (for the legend)',
             f'pairs.json: rules.site.metrics.{m}.median')
    return end + 0.21 * TEXT * PT


def panel_b(page, b_row):
    fig = page.fig
    title(page, 'b', RX, Y_T1, 'Variants against their paper’s wild type')
    src = f'{KEY}.mutations'
    start, bw = MU['log10_start'], MU['bin_width']
    xlim = (start - bw / 2, start - bw / 2 + 29 * bw)            # -4.125 to 3.125
    # left to right: the y axes' one title (reading upwards), each row's symbol, its tick labels, the plot
    sym_w = max(span(fig, symbol(m)) for m in PARAMS)
    tick_w = max(width(fig, f'{v}') for v in B_TICKS)
    sym_r = RX + ROT + 1.0 + sym_w
    plot_l = sym_r + 2.0 + tick_w + TICK_GAP * PT
    meds = [fold(MU['metrics'][m]['median']) + '×' for m in PARAMS]
    med_w = max([width(fig, 'Median')] + [width(fig, v) for v in meds])
    plot_r = R_END - med_w - 2.6
    pw = plot_r - plot_l
    mm_per = pw / (xlim[1] - xlim[0])
    ytop = max(100 * c / MU['metrics'][m]['n'] for m in PARAMS for c in MU['metrics'][m]['counts']) / 0.96
    same('b: the rows\' highest tick under their top', B_TICKS[-1] < ytop, True)
    lefts = [start - bw / 2 + k * bw for k in range(29)]
    bottom = None
    for i, m in enumerate(PARAMS):
        s, colour = MU['metrics'][m], COLOUR[m]
        top = B_TOP + i * (b_row + B_GAP)
        ax = page.box(plot_l, top, pw, b_row)
        heights = [100 * c / s['n'] for c in s['counts']]
        bars(ax, lefts, bw, heights, colour)
        bar_marks(f'b {m} bar', plot_l, top, pw, b_row, xlim, (0, ytop), lefts, bw, heights)
        axis(ax, xlim, (0, ytop), list(range(-4, 4)), yticks=B_TICKS)
        y_labels(page, plot_l, top, b_row, (0, ytop), B_TICKS)
        mark(f'b {m} y axis', plot_l - 0.1, top, plot_l + 0.1, top + b_row)
        scale('b', f'{m} row, variant records (%)', B_TICKS)
        if i < len(PARAMS) - 1:
            ax.tick_params(axis='x', length=0)
        dot(ax, math.log10(s['median']), 0, colour)
        xd = plot_l + (math.log10(s['median']) - xlim[0]) * mm_per
        mark(f'b {m} median dot', xd - DOT_R, top + b_row - DOT_R, xd + DOT_R, top + b_row + DOT_R)
        base = caps(top + b_row / 2)                    # the row's label, its two shares and its median on one line
        runs(page, sym_r, base, symbol(m), ha='right')
        low, high = pct(s['lower'], s['n']), pct(s['higher'], s['n'])
        ends = [runs(page, plot_l + B_IN, base, [run(f'{low}%')]), runs(page, plot_r, base, [run(f'{high}%')], ha='right')]
        # the shares at the row's ends clear the bars under them by 0.4 mm or more
        text_bottom = base + 0.21 * TEXT * PT                                   # mm from the page's top
        for x0_, x1_ in ends:
            lo, hi = xlim[0] + (x0_ - plot_l) / mm_per, xlim[0] + (x1_ - plot_l) / mm_per
            tallest = max(h for left_, h in zip(lefts, heights) if left_ < hi and left_ + bw > lo)
            same(f'b: {m}, a corner number clears its bars', top + b_row * (1 - tallest / ytop) >= text_bottom + 0.4, True)
        runs(page, R_END, base, [run(fold(s['median']) + '×')], ha='right')
        for k, c in enumerate(s['counts']):
            centre = start + k * bw
            where = ('or less' if k == 0 else 'or more' if k == 28 else '')
            note('b', f'{m}: variant records at variant ÷ wild type 10^{centre:g} {where}'.rstrip() + ' (bar)', c,
                 'bar height (share of variant records)', f'{src}.metrics.{m}.counts[{k}]')
        note('b', f'{m}: variant records (the bars\' total)', s['n'], 'bar heights (denominator)', f'{src}.metrics.{m}.n')
        note('b', f'{m}: lower than the wild type (% of variant records)', low, 'number at the left',
             f'{src}.metrics.{m}.lower = {s["lower"]:,}')
        note('b', f'{m}: higher than the wild type (% of variant records)', high, 'number at the right',
             f'{src}.metrics.{m}.higher = {s["higher"]:,}')
        note('b', f'{m}: median variant ÷ wild type', s['median'], 'dot on the axis and number at the right',
             f'{src}.metrics.{m}.median')
        bottom = top + b_row
    # the wild type: a dashed line through the rows at 1, its name and the two sides' words above them
    wt = plot_l + (0 - xlim[0]) * mm_per
    line = page.canvas(0, 0, W, page.h)
    line.plot([wt, wt], [B_TOP + 0.3, bottom], color=INK, linewidth=0.6, linestyle=(0, (2.2, 1.6)), zorder=7)
    mark('b wild type line', wt - 0.1, B_TOP + 0.3, wt + 0.1, bottom)
    y_title(page, RX + ROT + 1.0, B_TOP, bottom - B_TOP, 'Variant records (%)')
    runs(page, plot_l + B_IN, caps(HEAD1), [run('Lower')])
    runs(page, wt, caps(HEAD1), [run('Wild type')], ha='center')
    runs(page, plot_r, caps(HEAD1), [run('Higher')], ha='right')
    runs(page, R_END, caps(HEAD1), [run('Median')], ha='right')
    base = x_labels(page, plot_l, bottom, pw, xlim,
                    [(d, power(d)) for d in range(-4, 4)])   # no <= or >= on the end bars: ../ed_values, CHECK3.md
    ticks('b', 'variant ÷ wild type', range(-4, 4))
    runs(page, plot_l + pw / 2, bottom + base + 2.45, [run('Variant ÷ wild type')], ha='center')
    for k in ('variants', 'variant_count', 'papers', 'ambiguous', 'no_wild_type', 'no_shared'):
        note('b', f'{k} (the pairing\'s counts)', MU[k], 'not drawn (for the legend)', f'{src}.{k}')
    return bottom + base + 2.45 + 0.21 * TEXT * PT


def panel_c(page, y_t, c_h):
    fig = page.fig
    title(page, 'c', LX, y_t, 'Substrate specificity')
    src = f'{KEY}.substrate_range'
    colour = COLOUR['kcat_over_km']
    tick_w = max(width(fig, f'{v}') for v in C_TICKS)
    x0 = LX + ROT + 1.0 + tick_w + TICK_GAP * PT              # the y axis' title and tick labels before the plot
    top = y_t + (HEAD1 - Y_T1)            # the top of the plot as far under the title as a's and b's heads
    pw = L_END - x0
    xlim = (-A_INSET, 13 * 0.5)
    n = SR['panels']
    heights = [100 * c / n for c in SR['counts']]
    ylim = (0, max(heights) / 0.96)
    same('c: the highest tick under the top', C_TICKS[-1] < ylim[1], True)
    ax = page.box(x0, top, pw, c_h)
    lefts = [0.5 * k for k in range(13)]
    bars(ax, lefts, 0.5, heights, colour)
    bar_marks('c bar', x0, top, pw, c_h, xlim, ylim, lefts, 0.5, heights)
    axis(ax, xlim, ylim, list(range(7)), yticks=C_TICKS)
    y_labels(page, x0, top, c_h, ylim, C_TICKS)
    y_title(page, x0 - TICK_GAP * PT - tick_w, top, c_h, 'Series (%)')
    mark('c y axis', x0 - 0.1, top, x0 + 0.1, top + c_h)
    scale('c', 'histogram, series (%)', C_TICKS)
    med = math.log10(SR['median'])
    dot(ax, med, 0, colour)
    ax.xaxis.set_zorder(7)              # the ticks over the dot: it stands by the tick at 10^2
    to_x = lambda v: x0 + (v - xlim[0]) / (xlim[1] - xlim[0]) * pw
    xm = to_x(med)
    mark('c median dot', xm - DOT_R, top + c_h - DOT_R, xm + DOT_R, top + c_h + DOT_R)
    # the tick labels, and the median's value under its dot in their row: the decade it stands by gives way to it
    words = [run('Median ' + fold(SR['median']) + '×')]
    near = round(med)
    labels = [(d, power(d, sign='≥' if d == 6 else '')) for d in range(7) if d != near] + [(med, words)]
    base = x_labels(page, x0, top + c_h, pw, xlim, labels)
    ticks('c', 'histogram (best ÷ worst)', [d for d in range(7) if d != near], last='≥')
    label_base = top + c_h + base + 2.45
    runs(page, x0 + pw / 2, label_base, symbol('kcat_over_km') + [run(', best substrate ÷ worst')], ha='center')
    for k, c in enumerate(SR['counts']):
        edge = 'or more' if k == 12 else f'to 10^{0.5 * (k + 1):g}'
        note('c', f'series with best ÷ worst kcat/Km 10^{0.5 * k:g} {edge} (bar)', c, 'bar height (share of series)',
             f'{src}.counts[{k}]')
    note('c', 'series: one wild-type enzyme on three or more substrates in one paper and assay (the bars\' total)',
         n, 'bar heights (denominator)', f'{src}.panels')
    note('c', f'median best ÷ worst kcat/Km (dot on the axis; "{words[0][0]}" under it)', SR['median'],
         'dot on the axis and number', f'{src}.median')
    for k in ('records', 'papers', 'enzymes', 'p25', 'p75', 'at_least_10', 'at_least_1000'):
        note('c', f'{k} (for the legend)', SR[k], 'not drawn (for the legend)', f'{src}.{k}')
    return label_base + 0.21 * TEXT * PT


def panel_d(page, y_t):
    fig = page.fig
    title(page, 'd', RX, y_t, 'Single substitutions')
    src = f'{KEY}.substitutions'
    rot_x = RX + 2.4                              # the rotated row title's baseline
    letters_r = rot_x + 3.2                       # the row letters' right ends
    hx0 = letters_r + 1.0
    m_top = y_t + (HEAD1 - Y_T1)                  # the new residues' totals, over the cells (level with c's histogram;
                                                  # as far under the title as a's and b's heads)
    hy0 = m_top + MARGIN_H + 1.2                  # the cells; their column letters under them, "New residue" beside
    side = 20 * CELL
    # each new residue's variants, a bar over its column; the commonest one's share beside its bar
    totals = [sum(COUNTS[r][c] for r in range(20)) for c in range(20)]
    same('d: the columns hold every variant', sum(totals), SU['variants'])
    most = max(totals)
    mx = page.box(hx0, m_top, side, MARGIN_H)
    mx.bar([c + 0.5 for c in range(20)], totals, width=0.72, color=VARIANTS + '99', edgecolor=VARIANTS, linewidth=0.5,
           zorder=2)
    mx.set_xlim(0, 20)
    mx.set_ylim(0, most)
    mx.axis('off')
    for c, n in enumerate(totals):
        mark(f'd bar {RES[c]}', hx0 + (c + 0.14) * CELL, m_top + MARGIN_H * (1 - n / most), hx0 + (c + 0.86) * CELL,
             m_top + MARGIN_H)
    first = totals.index(most)
    share = pct(most, SU['variants'])
    x0_, x1_ = runs(page, hx0 + (first + 0.86) * CELL + 0.6, caps(m_top + 1.2), [run(f'{share}%')])
    lo, hi = int((x0_ - hx0) // CELL), int((x1_ - hx0) // CELL)
    under = max(totals[c] for c in range(lo, hi + 1) if c != first)
    same('d: the share beside the commonest new residue clears the bars under it',
         m_top + MARGIN_H * (1 - under / most) >= m_top + 1.2 + 0.358 * TEXT * PT + 0.6, True)
    for c, n in enumerate(totals):
        note('d', f'new residue {NAME3[RES[c]]} ({RES[c]}): variants (bar over its column)', n, 'bar height',
             f'sum of column {c} of {src}.counts')
    note('d', f'new residue {NAME3[RES[first]]}: % of all variants with one substitution', share, 'number beside its bar',
         f'column {first} of {src}.counts = {most:,} of {src}.variants = {SU["variants"]:,}')
    # the cells: white where no variant has the pair, light grey on the diagonal (a residue to itself)
    ax = page.box(hx0, hy0, side, side)
    rgb = np.ones((20, 20, 3))
    for i in range(20):
        rgb[i, i] = np.array([int(DIAGONAL[j:j + 2], 16) for j in (1, 3, 5)]) / 255
    for c_, r, c in CELLS:
        rgb[r, c] = shade(c_)
    ax.imshow(rgb, extent=(0, 20, 20, 0), interpolation='nearest', aspect='auto', zorder=1)
    ax.set_xlim(0, 20)
    ax.set_ylim(20, 0)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(INK)
        s.set_linewidth(0.5)
    mark('d cells', hx0, hy0, hx0 + side, hy0 + side)
    letters_base = hy0 + side + tick_base([run('A')])          # the column letters under the cells, as tick labels
    for i, res in enumerate(RES):
        runs(page, hx0 + (i + 0.5) * CELL, letters_base, [run(res)], ha='center')
        runs(page, letters_r, caps(hy0 + (i + 0.5) * CELL), [run(res)], ha='right')
    runs(page, rot_x, hy0 + side / 2, [run('Wild-type residue')], ha='center', rotation=90)
    runs(page, hx0 + side + 1.6, letters_base, [run('New residue')])        # on its letters' line, right of them
    for c_, r, c in CELLS:
        note('d', f'{NAME3[RES[r]]} → {NAME3[RES[c]]} ({RES[r]}{RES[c]}): variants', c_, 'cell shade',
             f'{src}.counts[{r}][{c}]')
    note('d', 'variants with one substitution (all cells)', SU['variants'], 'not drawn (for the legend)', f'{src}.variants')
    note('d', 'papers of those variants', SU['papers'], 'not drawn (for the legend)', f'{src}.papers')

    # right of the cells: the five commonest substitutions (one-letter code) from the bars' top, the key under them,
    # ending over "New residue"
    x_l = hx0 + side + 3.6 * SX
    names = [f'{RES[r]} → {RES[c]}' for _, r, c in TOP]
    lab_r = x_l + max(width(fig, t) for t in names)
    num_w = max(width(fig, f'{n:,}') for n, _, _ in TOP)
    bar_l, bar_r = lab_r + 1.4, R_END - num_w - 0.9
    cv = page.canvas(0, 0, W, page.h)
    runs(page, x_l, caps(m_top + 0.9), [run('Commonest substitutions')])
    row0 = m_top + 4.4 + TOP_BAR / 2
    for j, ((n, r, c), words) in enumerate(zip(TOP, names)):
        y = row0 + j * TOP_PITCH
        w = (bar_r - bar_l) * n / TOP[0][0]
        cv.add_patch(Rectangle((bar_l, y - TOP_BAR / 2), w, TOP_BAR, facecolor=VARIANTS + '99', edgecolor=VARIANTS,
                               linewidth=0.5))
        mark(f'd commonest bar {words}', bar_l, y - TOP_BAR / 2, bar_l + w, y + TOP_BAR / 2)
        runs(page, lab_r, caps(y), [run(words)], ha='right')
        runs(page, bar_l + w + 0.8, caps(y), [run(f'{n:,}')])
        note('d', f'commonest substitutions: {words} ({NAME3[RES[r]]} → {NAME3[RES[c]]})', n, 'bar and number',
             f'{src}.counts[{r}][{c}]')
    note('d', f'sixth commonest substitution ({RES[ORDER[5][1]]} → {RES[ORDER[5][2]]}; not listed)', ORDER[5][0],
         'not drawn (for the legend)', f'{src}.counts[{ORDER[5][1]}][{ORDER[5][2]}]')
    # the key: the cells' shading on a log scale, 1 to the most in one cell; its tick labels end as far over
    # "New residue" as the list's last bar stands over the key's title
    k_h = 1.8
    new_top = letters_base - 0.716 * TEXT * PT                 # the capitals' top of "New residue"
    list_end = row0 + (len(TOP) - 1) * TOP_PITCH + TOP_BAR / 2
    k_tick = tick_base([run('1')])                              # the key's bar down to its tick labels' baseline
    k_title = 2.4                                               # the key's title (capitals' centre) over its bar
    # gap g on both sides: list_end + g = title's capitals' top; ticks' baseline + g = new_top
    g = (new_top - list_end - (k_title + 0.358 * TEXT * PT) - k_h - k_tick) / 2
    same('d: the key fits between the list and "New residue"', g >= 2.0, True)
    k_y = list_end + g + 0.358 * TEXT * PT + k_title
    runs(page, x_l, caps(k_y - k_title), [run('Variants')])
    k_l, k_r = x_l, R_END - 2.0
    steps = 200
    grad = np.array([[shade(math.exp(math.log(HIGHEST) * t / (steps - 1))) for t in range(steps)]])
    kx = page.box(k_l, k_y, k_r - k_l, k_h)
    kx.imshow(grad, extent=(0, math.log10(HIGHEST), 0, 1), interpolation='bilinear', aspect='auto')
    kx.set_xlim(0, math.log10(HIGHEST))
    kx.set_ylim(0, 1)
    kx.set_yticks([])
    kx.set_xticks([0, 1, 2, math.log10(HIGHEST)])
    kx.set_xticklabels([''] * 4)
    kx.tick_params(axis='x', length=2, pad=1.5)
    for s in kx.spines.values():
        s.set_color(INK)
        s.set_linewidth(0.5)
    mark('d key', k_l, k_y, k_r, k_y + k_h)
    x_labels(page, k_l, k_y + k_h, k_r - k_l, (0, math.log10(HIGHEST)),
             [(0, [run('1')]), (1, [run('10')]), (2, [run('100')]), (math.log10(HIGHEST), [run(f'{HIGHEST:,}')])])
    note('d', 'key: the most variants in one cell (Arg → Ala)', HIGHEST, 'key\'s last tick', f'max of {src}.counts')
    for v in (1, 10, 100):
        note('d', f'key tick {v}', v, 'key tick', 'scale (not data)')
    return letters_base + 0.21 * TEXT * PT


def check_layout(page, margin=1.0, clear=0.4):
    """Stop the build when two texts overlap (bounding boxes, a line of runs as one), a text comes within `margin`
    mm of the page's edge (fig4/v2/final/build_fig4_v2.py's check) or within `clear` mm of a bar, dot, line or grid
    line (MARKS; a's numbers inside their own 100% bars apart)."""
    fig = page.fig
    fig.canvas.draw()
    fw, fh = fig.bbox.width, fig.bbox.height

    def mm(bs):
        return (min(b.x0 for b in bs) / fw * W, (1 - max(b.y1 for b in bs) / fh) * page.h,
                max(b.x1 for b in bs) / fw * W, (1 - min(b.y0 for b in bs) / fh) * page.h)

    boxes = [(words, mm([t.get_window_extent() for t in drawn]), inside) for words, drawn, inside in TEXTS
             if words.strip()]
    for i, (n1, a, inside) in enumerate(boxes):
        if a[0] < margin or a[1] < margin or a[2] > W - margin or a[3] > page.h - margin:
            raise SystemExit(f'{n1!r} reaches the page edge: {a}')
        for n2, b, _ in boxes[i + 1:]:
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                raise SystemExit(f'texts overlap: {n1!r} {a} and {n2!r} {b}')
        if inside:
            continue
        for n2, b in MARKS:
            if a[0] < b[2] + clear and b[0] < a[2] + clear and a[1] < b[3] + clear and b[1] < a[3] + clear:
                raise SystemExit(f'a text meets a mark: {n1!r} {a} and {n2} {b}')
    return tuple(f(b[j] for _, b, _ in boxes) for j, f in enumerate((min, min, max, max)))


def build(height, c_h, b_row):
    page = Page(height)
    a_end = panel_a(page)
    b_end = panel_b(page, b_row)
    y_t2 = max(a_end, b_end) + GAP_ROWS
    c_end = panel_c(page, y_t2, c_h)
    d_end = panel_d(page, y_t2)
    return page, (a_end, b_end, c_end, d_end)


def main():
    # a first pass on a tall page finds where the panels end; b's rows then take the height that ends b level with a
    # (B_ROW at least), c's histogram the height that ends c level with d (everything under it moves with it), and the
    # page is cut 3 mm under the lowest panel
    page, ends = build(200.0, C_H, B_ROW)
    plt.close(page.fig)
    TEXTS.clear()
    MARKS.clear()
    NUMBERS.clear()
    b_row = max(B_ROW, B_ROW + (ends[0] - ends[1]) / 3)
    c_h = C_H + ends[3] - ends[2]
    same('c: the histogram at least 20 mm tall', c_h >= 20.0, True)
    height = round(max(ends[0], ends[1] + 3 * (b_row - B_ROW), ends[3]) + 3.0, 1)
    same('the figure is at most 170 mm tall', height <= 170.0, True)
    page, ends = build(height, c_h, b_row)
    same('a and b end level (or b holds its least row height)', abs(ends[0] - ends[1]) < 0.05 or b_row == B_ROW, True)
    same('c and d end level', abs(ends[2] - ends[3]) < 0.05, True)
    left, top, right, bottom = check_layout(page)
    png = HERE / 'fig5.png'
    page.fig.savefig(png, dpi=DPI, facecolor='white')
    plt.close(page.fig)
    from PIL import Image
    with Image.open(png) as im:
        im.convert('RGB').save(png, dpi=(DPI, DPI))
    with open(HERE / 'numbers.tsv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['panel', 'label', 'value', 'drawn_as', 'source'])
        for row in NUMBERS:
            w.writerow(row)
        w.writerow(['all', 'sha256 of overview_freeze.json (b, c, d)', SOURCE_SHA, 'not drawn',
                    str(SOURCE.relative_to(FIGS.parent.parent))])
        w.writerow(['all', 'sha256 of pairs.json (a)', PAIRS_SHA, 'not drawn', str(PAIRS.relative_to(FIGS.parent.parent))])
    print(f'wrote {png.name} ({W:.0f} x {height:.1f} mm, {DPI} dpi) and numbers.tsv ({len(NUMBERS)} numbers)')
    print(f'text from {left:.1f} to {right:.1f} mm across, {top:.1f} to {bottom:.1f} mm down; panel ends',
          [round(e, 1) for e in ends], f'(b\'s rows {b_row:.1f} mm, c\'s histogram {c_h:.1f} mm tall)')


if __name__ == '__main__':
    main()
