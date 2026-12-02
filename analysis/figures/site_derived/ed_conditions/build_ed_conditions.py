"""Extended Data figure: assay conditions and substrates. Redrawn from the website's Stats Figures S13 (kcat and assay
temperature), S14 (Km and substrate size) and S15 (units as printed), counted on the catalogue frozen for the paper.

a  kcat of wild-type records by assay temperature: a row per 10 degree bin, the median (dot) and the middle 80% (line,
   10th to 90th percentile) on a log axis; beside it, the fold change of kcat per 10 degrees (Q10) within one paper's
   temperature series, as a histogram of tenth-decade bins (the end bars hold every series beyond them, so they are
   ticked at their inner edges, < 0.35 and >= 9), a dashed line at no change and the median as a dot on the axis.
   The key to the dot and the line (median, middle 80%) stands once, on a's title line, where those marks first
   appear; it holds for b.
b  Km of wild-type records by substrate size (non-hydrogen atoms), drawn as a's rows; beside it, Spearman's rho of
   size and Km within one enzyme's substrates, bars 0.25 wide, a dashed line at no trend and the median's dot (rho
   lies between -1 and 1, so b's end bars hold nothing beyond their ticks and take no <= or >=).
c  The units the papers print, across the whole bottom row: a row per unit, the values printed in it on a log axis,
   grouped by constant; a filled dot for the unit CatLog stores, an open dot for units code converts to it, each dot's
   count beside it (right of it, or left where the right would pass the axis' end). Two columns, kcat and Km under a,
   kcat/Km under b (its head under b's letter), on one axis, 10^1.8 to 10^5.2 values, the same mm per decade, ticked
   at each decade with no grid line: the counts give the values. A unit printed fewer times than the axis's start (Km
   in pM, 2 values) is counted in Other, so no row leaves the column empty. A light line per row leads from its label
   across the axis, broken around its count; the key stands on the title's line, off the axis, where its dots cannot
   be read as values.

The typical wild-type enzyme (the website's S11: kcat, Km and kcat/Km side by side on one log axis) is out: Fig. 2a
draws it. TYPICAL = True draws the earlier layout again, c that panel and d the units beside it in the room left (the
PNG and numbers.tsv of 26 November, byte for byte), with its numbers in --report. In it, BAR_EVEN_SHAPE =
None leaves out the average enzyme of Bar-Even et al. (kcat/Km about 10^5 M-1 s-1, the constant the website draws);
'^' draws it again, an open triangle on the kcat/Km line named by a key line inside c's plot, and its row of
numbers.tsv.

Colour: one palette colour per constant, the same in every panel (kcat slate, Km cyan, kcat/Km salmon); key marks
neutral grey (Bar-Even et al.'s triangle, when drawn, brown). Fills at alpha 0.6, lines and text opaque. Arial: 6.5 pt
labels, keys, ticks and counts (scripts 5 pt), 7 pt bold titles, 8 pt bold letters. 180 mm wide, as the paper's
figures (lean.W), PNG at 300 dpi (RGB). kcat was navy until 30 Nov 2026, colour code: it is slate, as in Fig. 5, so
navy stays the databases' colour in the paper, and TYPICAL redraws the 26 November PNG with kcat slate (its
numbers.tsv byte for byte). 30 Nov 2026, no vertical gridlines (the owner): a's and b's light line at each decade is
out, in TYPICAL's layout too, so no panel draws a vertical grid line (c never did).

Numbers: ../data/overview_freeze.json (overview.from_paper_insights.{temperature, km_by_size, printed_units}, and
typical with TYPICAL, counted on the catalogue frozen for the paper with the website's own code; ../data/README.md).
With TYPICAL only, the Bar-Even constant as cloudflare/app/catlog-static.js draws it (STATS_BAR_EVEN) is read and
asserted; it is not drawn while BAR_EVEN_SHAPE is None. Nothing is typed by hand: the build stops when a drawn number
is not the number of its file (lean.same), when two texts overlap or come within 1 mm of the page's edge, when a label
meets a bar, dot or line, or when the art carries a date or a word the owner ruled out. numbers.tsv lists every number
on the art: the data with their keys, the scales' ticks, the bins' edges in the row labels and the two numbers in the
words (Middle 80%, per 10 °C).
--report also reads the catalogue's totals in paper/evidence/catalog_freeze_20261116/FREEZE.md (the units' values
beside Fig. 2's) and counts, in the frozen export that file names, the wild-type kcat records of assays at exactly 0 C, which
the website's export leaves without a temperature (a's note); neither is drawn.

Run (seconds; writes ed_conditions.png and numbers.tsv beside this script):
    python3 -I -B writing/figures/site_derived/ed_conditions/build_ed_conditions.py
    python3 -I -B writing/figures/site_derived/ed_conditions/build_ed_conditions.py --report    (the legend's numbers)
"""
import io
import json
import math
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True               # lean.py lives outside this folder: leave no __pycache__ beside it
HERE = Path(__file__).resolve().parent        # writing/figures/site_derived/ed_conditions
FIGS = HERE.parents[1]                        # writing/figures: lean.py
ROOT = HERE.parents[3]                        # the CatLog folder
DATA = HERE.parent / 'data' / 'overview_freeze.json'
STATIC = ROOT / 'cloudflare' / 'app' / 'catlog-static.js'
FREEZE = ROOT / 'paper' / 'evidence' / 'catalog_freeze_20261116' / 'FREEZE.md'          # --report only
EXPORT = ROOT / 'work' / 'paper_freeze_20261116' / 'catlog_wide.jsonl.gz'                # --report only
sys.path.insert(0, str(FIGS))
import lean  # noqa: E402

lean.W = 180.0                                # the paper's figures' width; lean's Page reads lean.W when it is built
# 30 Nov 2026, colour code: SLATE in place of NAVY (kcat's colour, below); BROWN stays for Bar-Even et al.'s triangle
from lean import Page, same, INK, GRID, SLATE, BLUE, BROWN  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from PIL import Image  # noqa: E402

SALMON = '#F39B7F'
KEY = '#666666'                               # key marks: neutral, they stand for every constant's colour
DASH = '#555555'                              # the dashed lines at no change and no trend
# 30 Nov 2026, colour code: kcat slate (#8491B4), was navy (#3C5488): as Fig. 5, so navy stays the databases' colour
COLOUR = {'kcat': SLATE, 'km': BLUE, 'kcat_over_km': SALMON}
OUT_PNG, OUT_TSV = HERE / 'ed_conditions.png', HERE / 'numbers.tsv'

# ============================================================================================================ data
D = json.loads(DATA.read_text(encoding='utf-8'))
same('the selection the paper counts', D['selection'], 'catalogue')
same('the frozen catalogue', (D['selection_counts']['records'], D['selection_counts']['papers_with_records']), (139944, 10054))
INS = D['overview']['from_paper_insights']
TEMP, SIZE, TYP, UNITS = INS['temperature'], INS['km_by_size'], INS['typical'], INS['printed_units']
KEYS = 'overview.from_paper_insights'

# a: temperature bins and series
same('a: the bins hold every record', sum(b['n'] for b in TEMP['bins']), TEMP['records'])
same('a: the bin edges', [(b['from'], b['below']) for b in TEMP['bins']],
     [(None, 20), (20, 30), (30, 40), (40, 50), (50, 60), (60, 70), (70, 80), (80, None)])
for b in TEMP['bins']:
    same(f"a: {b['from']}-{b['below']}: p10 < median < p90", b['p10'] < b['median'] < b['p90'], True)
SER = TEMP['series']
same('a: Q10 bins: width, first centre, number', (SER['bin_width'], SER['log10_start'], len(SER['counts'])), (0.1, -0.5, 16))
same('a: the Q10 bars hold every series', sum(SER['counts']), SER['series'])
same('a: series rising or falling', SER['rising'] + SER['falling'] <= SER['series'], True)

# b: size bins and substrate series
same('b: the bins hold every record', sum(b['n'] for b in SIZE['bins']), SIZE['records'])
same('b: the bin edges', [(b['from'], b['to']) for b in SIZE['bins']],
     [(1, 5), (6, 10), (11, 15), (16, 20), (21, 30), (31, 50), (51, None)])
for b in SIZE['bins']:
    same(f"b: {b['from']}-{b['to']}: p10 < median < p90", b['p10'] < b['median'] < b['p90'], True)
PAN = SIZE['panels']
same('b: rho bins: width, number', (PAN['bin_width'], len(PAN['counts'])), (0.25, 9))
same('b: the rho bars hold every substrate series', sum(PAN['counts']), PAN['panels'])
same('b: falls and rises', PAN['falls'] + PAN['rises'] <= PAN['panels'], True)

# The typical wild-type enzyme (the website's S11) is out: Fig. 2a draws it. TYPICAL = True draws the earlier layout
# again (c that panel, d the units beside it), with its rows in numbers.tsv and its numbers in --report
TYPICAL = False
U = 'd' if TYPICAL else 'c'                   # the letter of the units panel
BAR_EVEN_SHAPE = None                         # with TYPICAL only; not drawn: the figures hold CatLog's own numbers only
                                              # ('^': an open triangle, never CatLog's diamond)
same('c: the average enzyme of Bar-Even et al. does not carry CatLog\'s mark', BAR_EVEN_SHAPE == lean.CATLOG['marker'], False)
if TYPICAL:                                   # c: the typical wild-type enzyme, and the website's Bar-Even constant
    same('c: the three constants', sorted(TYP), ['kcat', 'kcat_over_km', 'km'])
    for k, t in TYP.items():
        same(f'c: {k}: p10 < median < p90', t['p10'] < t['median'] < t['p90'], True)
    _m = re.search(r'const STATS_BAR_EVEN = \{[^}]*href: "([^"]+)"[^}]*log10KcatOverKm:\s*(\d+)\s*\}',
                   STATIC.read_text(encoding='utf-8'))
    same('c: the website names Bar-Even et al. 2011 by its DOI', _m.group(1), 'https://doi.org/10.1021/bi2002289')
    same('c: the website draws the average enzyme at 10^5 M-1 s-1', int(_m.group(2)), 5)
    BAR_EVEN_LOG_M = int(_m.group(2))         # log10 of kcat/Km in M-1 s-1
    BAR_EVEN_MM = 10 ** (BAR_EVEN_LOG_M - 3)  # in mM-1 s-1, the unit c draws: 100

# the units panel: units as printed
STORED = {'kcat': 's-1', 'km': 'mM', 'kcat_over_km': 'mM-1 s-1'}
for k, u in UNITS.items():
    same(f'units: {k}: the units and other add up', sum(n for _, n in u['units']) + u['other'], u['values'])
    same(f'units: {k}: commonest first', [n for _, n in u['units']], sorted((n for _, n in u['units']), reverse=True))
    same(f'units: {k}: the stored unit is among those printed', STORED[k] in [x for x, _ in u['units']], True)
same('units: every value read from the papers', sum(u['values'] for u in UNITS.values()), D['overview']['from_paper']['values'])
# Both columns share one axis, 10^1.8 to 10^5.2 values (a dot keeps 0.1 decade inside it). A unit printed fewer times
# than that axis's start would hold its column's left three decades for one dot: it is counted in Other instead. Only Km
# in pM (2 values) is, and the legend says so: asserted.
U_XLIM = (1.8, 5.2)
ROWS_U, FOLDED = {}, []
for k, u in UNITS.items():
    few = [(x, n) for x, n in u['units'] if math.log10(n) <= U_XLIM[0] + 0.1]
    FOLDED += [(k, x, n) for x, n in few]
    ROWS_U[k] = ([(x, n) for x, n in u['units'] if (x, n) not in few], u['other'] + sum(n for _, n in few))
    same(f'units: {k}: the rows drawn and Other add up', sum(n for _, n in ROWS_U[k][0]) + ROWS_U[k][1], u['values'])
same('units: the units counted in Other', [(k, x) for k, x, _ in FOLDED], [('km', 'pM')])

# =========================================================================================================== drawing
PT = 25.4 / 72                                # mm per point
TEXT, TITLE, LETTER, SMALL = 6.5, 7.0, 8.0, 5.0
SCRIPT = {'^': 0.42, '_': -0.22}              # rise of a script, in ems of its line (as lean.rich)
TICK_GAP = 3.5                                # points from an axis line to its tick labels (tick 2 + pad 1.5)
LINES = []                                    # (name, artists) of every line of text: the layout check's input
MARKS = []                                    # (name, box in mm) of marks a text must keep clear of
SCALES = []                                   # (panel, part, label, value, unit) of every tick label: numbers.tsv
SIDES = {}                                    # d: (constant, unit) -> the side of its dot its count stands on


def rich(pg, x, y, parts, size=TEXT, ha='left', color=INK, rotation=0, name=None):
    """One line set from runs (text, kind), its baseline at y mm (x mm for rotation 90, reading upwards from y). kind
    holds 'i' italic, 'b' bold, '^' raised, '_' lowered (scripts 0.72 of the line, never under 5 pt). The width, mm."""
    renderer = pg.fig.canvas.get_renderer()
    items = []
    for text, kind in parts:
        script = '^' in kind or '_' in kind
        fs = max(SMALL, 0.72 * size) if script else size
        style, weight = ('italic' if 'i' in kind else 'normal'), ('bold' if 'b' in kind else 'normal')
        rise = (SCRIPT['^'] if '^' in kind else SCRIPT['_'] if '_' in kind else 0.0) * size * PT
        prop = FontProperties(family='Arial', style=style, weight=weight, size=fs)
        w = renderer.get_text_width_height_descent(text, prop, ismath=False)[0] / pg.fig.dpi * 25.4
        items.append((text, fs, style, weight, rise, w))
    total = sum(i[-1] for i in items)
    at = (x if rotation == 0 else y) + (-1 if rotation == 0 else 1) * {'left': 0, 'center': 0.5, 'right': 1}[ha] * total
    drawn = []
    for text, fs, style, weight, rise, w in items:
        px, py = (at, y - rise) if rotation == 0 else (x - rise, at)
        drawn.append(pg.fig.text(px / lean.W, 1 - py / pg.h, text, fontsize=fs, fontstyle=style, fontweight=weight,
                                 color=color, va='baseline', ha='left', rotation=rotation, rotation_mode='anchor'))
        at = at + w if rotation == 0 else at - w
    LINES.append((name or ''.join(t for t, _ in parts), drawn))
    return total


def caps(y, size=TEXT):
    """The baseline for a line whose capitals are centred at y mm."""
    return y + 0.358 * size * PT


def power(e):
    return [('10', ''), (str(e).replace('-', '−'), '^')]


def unit_parts(unit):
    """A unit as the data writes it ('uM-1 min-1') as runs: µM⁻¹ min⁻¹."""
    out = []
    for i, word in enumerate(unit.replace('u', 'µ').split()):
        lead = ' ' if i else ''
        if word.endswith('-1'):
            out += [(lead + word[:-2], ''), ('−1', '^')]
        else:
            out.append((lead + word, ''))
    return out


K = {'kcat': [('k', 'i'), ('cat', '_')], 'km': [('K', 'i'), ('m', '_')],
     'kcat_over_km': [('k', 'i'), ('cat', '_'), ('/', ''), ('K', 'i'), ('m', '_')]}


def bold(parts):
    return [(t, k + 'b') for t, k in parts]


def title(pg, letter, x, y, parts):
    """A panel's letter (8 pt bold) and title (7 pt bold), capitals centred at y."""
    base = caps(y, TITLE)
    rich(pg, x, base, [(letter, 'b')], size=LETTER, name=f'letter {letter}')
    rich(pg, x + 4.5, base, bold(parts), size=TITLE, name=f'title {letter}')


class Box:
    """Axes placed in mm (left, top, width, height) and their data-to-page conversion."""

    def __init__(self, pg, left, top, width, height, xlim, ylim):
        self.pg, self.left, self.top, self.w, self.h = pg, left, top, width, height
        self.ax = pg.box(left, top, width, height)
        self.ax.set_xlim(*xlim)
        self.ax.set_ylim(*ylim)
        self.xlim, self.ylim = xlim, ylim
        for s in ('top', 'right'):
            self.ax.spines[s].set_visible(False)
        self.ax.tick_params(axis='both', length=2, width=0.5, pad=1.5, color=INK, labelbottom=False, labelleft=False)

    def x(self, v):
        return self.left + (v - self.xlim[0]) / (self.xlim[1] - self.xlim[0]) * self.w

    def y(self, v):
        return self.top + (1 - (v - self.ylim[0]) / (self.ylim[1] - self.ylim[0])) * self.h

    def xv(self, mm):
        """The data x at `mm` across the page."""
        return self.xlim[0] + (mm - self.left) / self.w * (self.xlim[1] - self.xlim[0])

    @property
    def bottom(self):
        return self.top + self.h


POWER_BASE = (TICK_GAP + 0.716 * SMALL + SCRIPT['^'] * TEXT) * PT   # axis line to the baseline of tick labels with powers
TITLE_BELOW = POWER_BASE + 2.95                                     # axis line to the baseline of an axis title


def x_ticks(box, ticks, base=POWER_BASE):
    """Tick marks and labels under an x axis: ticks = [(value, runs)]."""
    box.ax.set_xticks([v for v, _ in ticks])
    for v, parts in ticks:
        rich(box.pg, box.x(v), box.bottom + base, parts, ha='center', name=f'tick {"".join(t for t, _ in parts)}')


def y_ticks(box, ticks):
    """Tick marks and labels left of a y axis: ticks = [(value, runs)], capitals centred on the tick."""
    box.ax.set_yticks([v for v, _ in ticks])
    widest = 0.0
    for v, parts in ticks:
        widest = max(widest, rich(box.pg, box.left - TICK_GAP * PT, caps(box.y(v)), parts, ha='right',
                                  name=f'ytick {"".join(t for t, _ in parts)}'))
    return widest


def y_title(box, parts, left_of):
    """An axis title reading upwards, centred on the axis, its glyphs ending 1 mm left of `left_of` (mm)."""
    rich(box.pg, left_of - 1.0 - 0.21 * TEXT * PT, box.top + box.h / 2, parts, ha='center', rotation=90,
         name=f'axis {"".join(t for t, _ in parts)}')


def row_axes(pg, left, top, width, height, n, xlim):
    """A dot plot of n rows (row 0 at the top) on a log axis of whole decades, ticked at each decade, with no grid line.
    Its decades, for numbers.tsv."""
    b = Box(pg, left, top, width, height, xlim, (n - 0.5, -0.5))
    b.ax.spines['left'].set_visible(False)
    b.ax.set_yticks([])
    decades = list(range(math.ceil(xlim[0]), math.floor(xlim[1]) + 1))
    # 30 Nov 2026, no vertical gridlines (the owner): a's and b's light grey line at each decade (GRID, as Fig. 3c-e
    # drew them) is out, and with it the `grid` switch that c turned off; the ticks mark the decades
    x_ticks(b, [(d, power(d)) for d in decades])
    return b


def dot(ax, x, y, colour, size=3.9, hollow=False, marker='o', edge=None, mew=0.8, z=4, halo=0.0):
    """A mark filled at alpha 0.6 over a white disc (no line shows through), its edge opaque; hollow: white inside;
    halo: a white ring this many points wide around it, so it stands off the bars behind it (as Fig. 4's dot)."""
    ax.plot([x], [y], marker=marker, markersize=size + 2 * halo, markerfacecolor='white', markeredgecolor='none',
            linestyle='none', zorder=z, clip_on=False)
    ax.plot([x], [y], marker=marker, markersize=size, markerfacecolor='white' if hollow else colour + '99',
            markeredgecolor=edge or colour, markeredgewidth=mew, linestyle='none', zorder=z + 0.1, clip_on=False)


def segment(ax, xs, ys, colour, z=3):
    ax.plot(xs, ys, color=colour, linewidth=1.0, solid_capstyle='round', zorder=z, clip_on=False)


def spread_rows(pg, box, bins, colour, labels, axis_title, unit_parts_):
    """a's and b's rows: the median (dot) and the middle 80% (line) of each bin, the bin's label right-aligned left of
    the plot, an axis title reading upwards left of the labels, and the x axis title under the axis."""
    widest = 0.0
    for i, (b, label) in enumerate(zip(bins, labels)):
        segment(box.ax, [math.log10(b['p10']), math.log10(b['p90'])], [i, i], colour)
        dot(box.ax, math.log10(b['median']), i, colour)
        widest = max(widest, rich(pg, box.left - 1.5, caps(box.y(i)), [(label, '')], ha='right', name=f'row {label}'))
    y_title(box, axis_title, box.left - 1.5 - widest)
    rich(pg, box.left + box.w / 2, box.bottom + TITLE_BELOW, unit_parts_, ha='center', name='axis title')
    return widest


def histogram(pg, box, centres, counts, width, colour, at_none, median, ticks, yticks, x_title, y_title_parts, none_word):
    """Bars filled at 0.6 with opaque edges, a dashed line where nothing changes (its word at the top, right of the
    line), and the median as a dot on the axis: a dot is a median in every panel."""
    ax = box.ax
    for c, n in zip(centres, counts):
        if n:
            ax.bar(c, n, width=width, color=colour + '99', edgecolor=colour, linewidth=0.5, zorder=2)
            MARKS.append((f'bar {c:+.2f}', (box.x(c - width / 2), box.y(n), box.x(c + width / 2), box.bottom)))
    ax.plot([at_none, at_none], [0, box.ylim[1]], color=DASH, linewidth=0.6, linestyle=(0, (2.4, 1.6)), zorder=3)
    word_x = box.x(at_none) + 0.8
    rich(pg, word_x, box.top + 2.35, [(none_word, '')], name=f'word {none_word}')
    dot(ax, median, 0, colour, z=6, halo=0.9)
    ax.xaxis.set_zorder(7)                       # the ticks over the dot and its ring: they covered a's tick at 2
    MARKS.append(('median dot', (box.x(median) - 1.0, box.bottom - 1.0, box.x(median) + 1.0, box.bottom + 1.0)))
    x_ticks(box, ticks)
    widest = y_ticks(box, yticks)
    y_title(box, y_title_parts, box.left - TICK_GAP * PT - widest)
    rich(pg, box.left + box.w / 2, box.bottom + TITLE_BELOW, x_title, ha='center', name='axis title')
    return widest


# ------------------------------------------------------------------------------------------------------ layout (mm)
W = lean.W
LEFT = 2.5                                     # the letters' left edge
Y_T1, TOP1, H1 = 4.0, 9.6, 36.0                # row 1: titles' capitals, the plots' top, their height
HIST_W = 27.0                                  # the two histograms' width
GAP_HIST = 11.4                                # a row plot's right end to the histogram's left edge (title, ticks)
GAP_PANEL = 5.6                                # a's histogram's right end to b's letter
H2 = 45.0                                      # row 2: the plots' height (the units' rows; with TYPICAL also c's axis)
U_LINES = 11                                   # units: lines per column, H2 / U_LINES apart (heads and units: 11 left, 10 right)
U_COLS = 6.5                                   # units: the left column's axis end to the right column's head, at least
DOT_R = 3.9 / 2 * PT                           # a dot's radius, mm (markersize 3.9 pt)
U_OFF = 1.3                                    # units: a dot's centre to the near end of its count, mm
U_GAP = 0.6                                    # units: the row's line stops this far short of the count, both sides
GAP_CD = 6.0                                   # TYPICAL: c's frame to d's letter (row 1's gap between panels is 5.6)
C_NAME = (TICK_GAP + 0.716 * TEXT) * PT + 0.5  # TYPICAL: c's axis line to the baselines of the constants' names and units
C_UNIT = C_NAME + 3.3


def text_w(pg, parts, size=TEXT):
    renderer = pg.fig.canvas.get_renderer()
    total = 0.0
    for text, kind in parts:
        script = '^' in kind or '_' in kind
        fs = max(SMALL, 0.72 * size) if script else size
        prop = FontProperties(family='Arial', style='italic' if 'i' in kind else 'normal',
                              weight='bold' if 'b' in kind else 'normal', size=fs)
        total += renderer.get_text_width_height_descent(text, prop, ismath=False)[0] / pg.fig.dpi * 25.4
    return total


ROT = (0.75 + 0.21) * TEXT * PT                # the across-width of a line reading upwards (ascent and descent), mm


def temp_label(b):
    return f"Below {b['below']}" if b['from'] is None else f"{b['from']} or more" if b['below'] is None \
        else f"{b['from']} to <{b['below']}"


def size_label(b):
    return f"{b['from']} or more" if b['to'] is None else f"{b['from']}–{b['to']}"


def panel_ab(pg):
    """Row 1: a (temperature rows and Q10) and b (size rows and rho), four plots side by side, widths from the text."""
    t_labels = [temp_label(b) for b in TEMP['bins']]
    s_labels = [size_label(b) for b in SIZE['bins']]
    lab_a = max(text_w(pg, [(t, '')]) for t in t_labels)
    lab_b = max(text_w(pg, [(t, '')]) for t in s_labels)
    # a-left's plot starts after the upward title, 1 mm, the labels and 1.5 mm; b-left's the same from b's letter
    a0 = LEFT + ROT + 1.0 + lab_a + 1.5
    b_pre = ROT + 1.0 + lab_b + 1.5
    row_w = (W - 2.0 - a0 - 2 * (GAP_HIST + HIST_W) - GAP_PANEL - b_pre) / 2
    same('row 1: the row plots at least 30 mm wide', row_w >= 30.0, True)

    # a
    title(pg, 'a', LEFT, Y_T1, K['kcat'] + [(' and assay temperature', '')])
    al = row_axes(pg, a0, TOP1, row_w, H1, len(TEMP['bins']), (-2, 3))
    scale('a', 'rows axis', [(10 ** d if d >= 0 else 10.0 ** d, f'10^{d}') for d in range(-2, 4)], 's-1')
    spread_rows(pg, al, TEMP['bins'], COLOUR['kcat'], t_labels, [('Assay temperature (°C)', '')],
                K['kcat'] + [(' (s', ''), ('−1', '^'), (')', '')])
    ar_left = al.left + al.w + GAP_HIST
    ar = Box(pg, ar_left, TOP1, HIST_W, H1, (SER['log10_start'] - 0.05, SER['log10_start'] + 0.1 * 15 + 0.05), (0, 120))
    # the end bars hold every series beyond them, so they are ticked at their inner edges, with < and >= (as ../ed_values
    # a and c tick their last bars): the first bar holds Q10 below 10^-0.45 = 0.355 (its four series: 0.0001 to 0.30),
    # the last 10^0.95 = 8.91 and more (its three: 9.3, 9.96 and 38; CHECK3.md recounted them from the frozen export),
    # so < 0.35 and >= 9 are true of every series in them. A tick at a bar's centre (0.3, 10) with <= or >= would not be:
    # two of the last bar's three series lie under 10. 0.5 is not ticked: its label would meet < 0.35's
    lo_edge, hi_edge = SER['log10_start'] + 0.05, SER['log10_start'] + SER['bin_width'] * 15 - 0.05
    ends = (0.35, 9)
    same('a: < 0.35 stands in the first bar, at its inner edge', lo_edge - 0.01 < math.log10(ends[0]) < lo_edge, True)
    same('a: >= 9 stands in the last bar, at its inner edge', hi_edge < math.log10(ends[1]) < hi_edge + 0.01, True)
    q10_ticks = [(ends[0], '< 0.35'), (1, '1'), (2, '2'), (5, '5'), (ends[1], '≥ 9')]
    histogram(pg, ar, [SER['log10_start'] + SER['bin_width'] * i for i in range(16)], SER['counts'], SER['bin_width'],
              COLOUR['kcat'], 0.0, math.log10(SER['median']),
              [(math.log10(v), [(t, '')]) for v, t in q10_ticks],
              [(v, [(str(v), '')]) for v in (0, 50, 100)],
              [('Q', ''), ('10', '_'), (' (fold change per 10 °C)', '')], [('Number of series', '')], 'No change')
    scale('a', 'histogram x axis', [(v, t) for v, t in q10_ticks], 'fold per 10 °C')
    scale('a', 'histogram y axis', [(v, str(v)) for v in (0, 50, 100)], 'temperature series')
    key_ab(pg, ar.left + ar.w)

    # b
    bx = ar.left + ar.w + GAP_PANEL
    title(pg, 'b', bx, Y_T1, K['km'] + [(' and substrate size', '')])
    bl = row_axes(pg, bx + b_pre, TOP1, row_w, H1, len(SIZE['bins']), (-3, 2))
    scale('b', 'rows axis', [(10 ** d if d >= 0 else 10.0 ** d, f'10^{d}') for d in range(-3, 3)], 'mM')
    spread_rows(pg, bl, SIZE['bins'], COLOUR['km'], s_labels, [('Size (non-hydrogen atoms)', '')],
                K['km'] + [(' (mM)', '')])
    br = Box(pg, bl.left + bl.w + GAP_HIST, TOP1, HIST_W, H1, (-1.125, 1.125), (0, 700))
    same('row 1 ends 2 mm from the page edge', round(br.left + br.w, 6), round(W - 2.0, 6))
    histogram(pg, br, [-1 + PAN['bin_width'] * i for i in range(9)], PAN['counts'], PAN['bin_width'], COLOUR['km'], 0.0,
              PAN['median_rho'], [(v, [(t, '')]) for v, t in ((-1, '−1'), (-0.5, '−0.5'), (0, '0'), (0.5, '0.5'), (1, '1'))],
              [(v, [(str(v), '')]) for v in (0, 200, 400, 600)],
              [('Spearman’s ρ, size and ', '')] + K['km'], [('Number of series', '')], 'No trend')
    scale('b', 'histogram x axis', [(v, t) for v, t in ((-1, '−1'), (-0.5, '−0.5'), (0, '0'), (0.5, '0.5'), (1, '1'))], 'rho')
    scale('b', 'histogram y axis', [(v, str(v)) for v in (0, 200, 400, 600)], 'substrate series')
    return al, ar, bl, br


def key_ab(pg, right):
    """The key to the dot (median) and the line (middle 80%) of a and b (and of c with TYPICAL), once, on a's title
    line, ending at `right`: grey marks, as they stand for every constant's colour."""
    words = ('Median', 'Middle 80%')
    k2 = right - text_w(pg, [(words[1], '')]) - 1.8            # the line's centre, 1.8 mm left of its words
    k1 = k2 - 1.0 - 3.2 - text_w(pg, [(words[0], '')]) - 1.5   # the dot's, 1.5 mm left of its words
    key = pg.canvas(k1 - 1.2, Y_T1 - 1.0, k2 - k1 + 2.4, 2.0)
    dot(key, 1.2, 1.0, KEY)
    key.plot([k2 - k1 + 1.2 - 1.0, k2 - k1 + 1.2 + 1.0], [1.0, 1.0], color=KEY, linewidth=1.0, solid_capstyle='round')
    rich(pg, k1 + 1.5, caps(Y_T1), [(words[0], '')], name='key median')
    rich(pg, k2 + 1.8, caps(Y_T1), [(words[1], '')], name='key middle')


def scale(panel, part, ticks, unit):
    """numbers.tsv rows for an axis's tick labels (a scale, not data): ticks = [(value, label)]."""
    for v, t in ticks:
        SCALES.append((panel, part, f'tick {t}', v, unit))


def panel_c(pg, top, height):
    """With TYPICAL only. The typical wild-type enzyme: three columns on one log axis (the dot and the line are keyed on
    a's title line). With BAR_EVEN_SHAPE set, the average enzyme of Bar-Even et al. as an open triangle on the kcat/Km
    line, named by a key line inside the plot's top left (above kcat's line)."""
    title(pg, 'c', LEFT, top - 5.6, [('The typical wild-type enzyme', '')])
    order = ['kcat', 'km', 'kcat_over_km']
    tick_w = text_w(pg, power(-3))
    left = LEFT + ROT + 1.0 + tick_w + TICK_GAP * PT
    pitch = 12.0                                                 # mm between columns: the widest unit line fits
    c = Box(pg, left, top, 3 * pitch, height, (-0.5, 2.5), (-3, 4))
    c.ax.tick_params(axis='x', length=0)
    c.ax.set_xticks([])
    y_ticks(c, [(d, power(d)) for d in range(-3, 5)])
    scale('c', 'y axis', [(10 ** d if d >= 0 else 10.0 ** d, f'10^{d}') for d in range(-3, 5)], 'value (s-1, mM or mM-1 s-1)')
    y_title(c, [('Value', '')], left - TICK_GAP * PT - tick_w)
    for i, k in enumerate(order):
        t = TYP[k]
        segment(c.ax, [i, i], [math.log10(t['p10']), math.log10(t['p90'])], COLOUR[k])
        dot(c.ax, i, math.log10(t['median']), COLOUR[k])
        MARKS.append((f'c line {k}', (c.x(i) - 0.9, c.y(math.log10(t['p90'])) - 0.9, c.x(i) + 0.9,
                                       c.y(math.log10(t['p10'])) + 0.9)))
        unit = {'kcat': [('(s', ''), ('−1', '^'), (')', '')], 'km': [('(mM)', '')],
                'kcat_over_km': [('(mM', ''), ('−1', '^'), (' s', ''), ('−1', '^'), (')', '')]}[k]
        same(f'c: the unit line of {k} fits its column', text_w(pg, unit) <= pitch - 0.5, True)
        rich(pg, c.x(i), c.bottom + C_NAME, K[k], ha='center', name=f'c name {k}')
        rich(pg, c.x(i), c.bottom + C_UNIT, unit, ha='center', name=f'c unit {k}')
    # the average enzyme of Bar-Even et al.: an open triangle on the kcat/Km line, named in the key (the legend cites it)
    # 4.9 pt wide and high, so it covers about the area of a dot
    yb, reference = math.log10(BAR_EVEN_MM), dict(size=4.9, hollow=True, marker=BAR_EVEN_SHAPE, mew=0.9)
    if BAR_EVEN_SHAPE:
        dot(c.ax, 2, yb, BROWN, z=5, **reference)
        MARKS.append(('c Bar-Even et al.', (c.x(2) - 1.2, c.y(yb) - 1.2, c.x(2) + 1.2, c.y(yb) + 1.2)))
        kx, ky = c.left + 1.6, c.top + 1.9                       # its key line, inside the plot's top left
        key = pg.canvas(c.left, c.top, c.w, c.h)
        dot(key, kx - c.left, ky - c.top, BROWN, **reference)
        rich(pg, kx + 1.9, caps(ky), [('Bar-Even et al.', '')], name='key Bar-Even et al.')
    return c


def panel_units(pg, x0, top, letter, x_right=None):
    """Units as printed: two columns of rows (kcat and Km; kcat/Km) on one log axis of values (U_XLIM, the same mm per
    decade; ticks, no grid lines), a light line per row from its label across the axis, broken round its count; a filled
    dot for the stored unit, open for those code converts, each with its count beside it (right of it, or left where the
    right would pass the axis' end); the key on the title's line. The left column starts at x0 with the letter; the
    right column's head stands at x_right (under b's letter) when given, else U_COLS mm after the left column's axis
    (TYPICAL's layout). Either way the right column's axis ends 2 mm from the page's edge."""
    title(pg, letter, x0, top - 5.6, [('Units as printed', '')])

    def block(k):                                # a constant's head, its units drawn (ROWS_U) and Other
        units, other = ROWS_U[k]
        return [('head', k), *[('unit', k, u, n) for u, n in units], ('unit', k, None, other)]

    cols = [block('kcat') + block('km'), block('kcat_over_km')]
    same('units: lines per column', [len(c) for c in cols], [U_LINES, U_LINES - 1])
    labels = [[unit_parts(r[2]) if r[0] == 'unit' and r[2] else [('Other', '')] for r in col if r[0] == 'unit'] for col in cols]
    lab_w = [max(text_w(pg, p) for p in ls) for ls in labels]
    span = U_XLIM[1] - U_XLIM[0]
    if x_right is None:
        gap = U_COLS
        per_decade = (W - 2.0 - x0 - lab_w[0] - 1.5 - gap - lab_w[1] - 1.5) / (2 * span)
    else:                                        # the right column fills from x_right to the edge; the left keeps its scale
        per_decade = (W - 2.0 - x_right - lab_w[1] - 1.5) / span
        gap = x_right - (x0 + lab_w[0] + 1.5 + per_decade * span)
        same(f'units: the columns at least {U_COLS} mm apart', gap >= U_COLS, True)
    same('units: at least 8 mm per decade', per_decade >= 8.0, True)
    boxes, x = [], x0
    for j, col in enumerate(cols):
        left = x + lab_w[j] + 1.5
        lo, hi = U_XLIM
        plot_w = (hi - lo) * per_decade
        # 30 Nov 2026, no vertical gridlines (the owner): row_axes draws none now, so c no longer passes grid=False
        b = row_axes(pg, left, top, plot_w, H2, U_LINES, (lo, hi))
        scale(letter, f'{"left" if j == 0 else "right"} column axis', [(10 ** d if d >= 0 else 10.0 ** d, f'10^{d}') for d in
                                                                      range(math.ceil(lo), math.floor(hi) + 1)], 'values')
        for i, r in enumerate(col):
            if r[0] == 'head':
                rich(pg, x, caps(b.y(i)), bold(K[r[1]]), name=f'{letter} head {r[1]}')
                continue
            _, k, u, n = r
            same(f'units: {k} {u} inside its axis', lo + 0.1 < math.log10(n) < hi - 0.1, True)
            xd, yd = b.x(math.log10(n)), b.y(i)
            count = f'{n:,}'
            same(f'units: {k} {u}: the count printed is its file\'s', int(count.replace(',', '')), n)
            w_ = text_w(pg, [(count, '')])
            for at in (xd + U_OFF, xd - U_OFF - w_):                 # right of the dot, or left at the axis' end
                if b.left + 0.3 <= at and at + w_ <= b.left + b.w - 0.3:
                    break
            else:
                raise SystemExit(f'units: {k} {u}: its count {count} fits on neither side of its dot')
            rich(pg, at, caps(yd), [(count, '')], name=f'{letter} count {k} {u}')
            SIDES[(k, u)] = 'right' if at > xd else 'left'
            # the row's line runs across the whole axis (a log axis has no zero), but for a gap round the count
            for s0, s1 in ((b.left, at - U_GAP), (at + w_ + U_GAP, b.left + b.w)):
                if s1 - s0 > 0.2:
                    b.ax.plot([b.xv(s0), b.xv(s1)], [i, i], color=GRID, linewidth=0.5, zorder=0, solid_capstyle='butt')
                    MARKS.append((f'{letter} line {k} {u}', (s0, yd - 0.1, s1, yd + 0.1)))
            dot(b.ax, math.log10(n), i, COLOUR[k], hollow=u != STORED[k])
            MARKS.append((f'{letter} dot {k} {u}', (xd - DOT_R, yd - DOT_R, xd + DOT_R, yd + DOT_R)))
            rich(pg, left - 1.5, caps(b.y(i)), unit_parts(u) if u else [('Other', '')], ha='right',
                 name=f'{letter} row {k} {u}')
        rich(pg, left + plot_w / 2, b.bottom + TITLE_BELOW, [('Values', '')], ha='center', name=f'{letter} axis {j}')
        boxes.append(b)
        x = left + plot_w + gap
    same(f'{letter} ends 2 mm from the page edge', round(x - gap, 6), round(W - 2.0, 6))
    # the key, on the title's line, ending where the axis ends
    ky, words = top - 5.6, ('Stored unit', 'Converted by code')
    k2 = W - 2.0 - text_w(pg, [(words[1], '')]) - 1.5            # the open dot's centre, 1.5 mm left of its word
    k1 = k2 - 3.2 - text_w(pg, [(words[0], '')]) - 1.5           # the filled dot's
    key = pg.canvas(k1 - 1.0, ky - 1.0, k2 - k1 + 2.0, 2.0)
    dot(key, 1.0, 1.0, KEY)
    dot(key, 1.0 + k2 - k1, 1.0, KEY, hollow=True)
    rich(pg, k1 + 1.5, caps(ky), [(words[0], '')], name='key stored')
    rich(pg, k2 + 1.5, caps(ky), [(words[1], '')], name='key converted')
    return boxes


# ================================================================================================== checks and build
BANNED = re.compile(r'\b(v2|routes?|second ai|accepted|overview|freeze|frozen|site|measurements?|entries)\b', re.I)
DATE = re.compile(r'\b(1[89]|20)\d\d\b')


def mm_box(pg, artists):
    pg.fig.canvas.draw()
    fw, fh = pg.fig.bbox.width, pg.fig.bbox.height
    bs = [a.get_window_extent() for a in artists]
    return (min(b.x0 for b in bs) / fw * W, (1 - max(b.y1 for b in bs) / fh) * pg.h,
            max(b.x1 for b in bs) / fw * W, (1 - min(b.y0 for b in bs) / fh) * pg.h)


def check(pg, margin=1.0):
    """Stop when two lines of text overlap, a text comes within `margin` mm of the page's edge or meets a bar or mark,
    or the art carries a date or a word ruled out. Returns the text's extreme edges (mm)."""
    boxes = [(name, mm_box(pg, drawn)) for name, drawn in LINES]
    words = ' '.join(''.join(a.get_text() for a in drawn) for _, drawn in LINES)
    same('no date on the art', DATE.findall(words), [])
    same('no word ruled out on the art', BANNED.findall(words), [])
    for i, (n1, a) in enumerate(boxes):
        if a[0] < margin or a[1] < margin or a[2] > W - margin or a[3] > pg.h - margin:
            raise SystemExit(f'{n1!r} reaches the page edge: {a}')
        for n2, b in boxes[i + 1:]:
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                raise SystemExit(f'texts overlap: {n1!r} {a} and {n2!r} {b}')
        for n2, b in MARKS:                     # 0.5 mm clear of every bar and mark
            if a[0] < b[2] + 0.5 and b[0] < a[2] + 0.5 and a[1] < b[3] + 0.5 and b[1] < a[3] + 0.5:
                raise SystemExit(f'text meets a mark: {n1!r} {a} and {n2} {b}')
    return tuple(f(b[j] for _, b in boxes) for j, f in enumerate((min, min, max, max))), len(words.split())


def build():
    LINES.clear()
    MARKS.clear()
    SCALES.clear()
    SIDES.clear()
    top2 = TOP1 + H1 + 18.6                      # row 2: a's axis titles end about 7 mm under row 1's axes
    # 2 mm under the baseline of TYPICAL's c unit line, with or without it: the page keeps its height, so a and b stay
    # on the pixels checked (a page 0.3 mm shorter moves them by half a pixel); the units' axis titles end 2.3 mm above
    # the page's foot
    height = round(top2 + H2 + C_UNIT + 2.0, 1)
    pg = Page(height, HERE, HERE)
    al, ar, bl, br = panel_ab(pg)
    if TYPICAL:
        c = panel_c(pg, top2, H2)
        panel_units(pg, c.left + c.w + GAP_CD, top2, 'd')
    else:                                        # the whole row: kcat and Km under a, kcat/Km under b's letter
        panel_units(pg, LEFT, top2, 'c', x_right=ar.left + ar.w + GAP_PANEL)
    edges, n_words = check(pg)
    buf = io.BytesIO()
    pg.fig.savefig(buf, dpi=lean.DPI, facecolor='white', format='png')
    plt.close(pg.fig)
    Image.open(buf).convert('RGB').save(OUT_PNG, dpi=(lean.DPI, lean.DPI))
    print(f'wrote {OUT_PNG} ({W:.0f} x {height:.1f} mm at {lean.DPI} dpi; text from {edges[0]:.1f} to {edges[2]:.1f} mm '
          f'across and {edges[1]:.1f} to {edges[3]:.1f} mm down; {n_words} words and numbers)')


# ====================================================================================================== numbers.tsv
NAME = {'kcat': 'kcat', 'km': 'Km', 'kcat_over_km': 'kcat/Km'}
SPREAD = (('median', 'median (dot)'), ('p10', '10th percentile (line start)'), ('p90', '90th percentile (line end)'))


def temp_words(b):
    return f"below {b['below']} °C" if b['from'] is None else f"{b['from']} °C or more" if b['below'] is None \
        else f"{b['from']} to <{b['below']} °C"


def q10_span(i):
    lo, hi = SER['log10_start'] + SER['bin_width'] * i - 0.05, SER['log10_start'] + SER['bin_width'] * i + 0.05
    return f'below 10^{hi:.2f}' if i == 0 else f'10^{lo:.2f} or more' if i == len(SER['counts']) - 1 \
        else f'10^{lo:.2f} to below 10^{hi:.2f}'


def numbers():
    """Every number on the art, with the key it comes from: the data, then the bins' edges in the row labels, then the
    scales' tick labels (source 'scale (not data)')."""
    rows = [('panel', 'part', 'label', 'value', 'unit', 'source')]
    src = f'writing/figures/site_derived/data/overview_freeze.json {KEYS}'
    for i, b in enumerate(TEMP['bins']):
        for q, word in SPREAD:
            rows.append(('a', 'rows', f'assay at {temp_words(b)}: kcat {word}', b[q], 's-1', f'{src}.temperature.bins[{i}].{q}'))
    for i, n in enumerate(SER['counts']):
        rows.append(('a', 'histogram', f'bar {i + 1}: Q10 {q10_span(i)}', n, 'temperature series', f'{src}.temperature.series.counts[{i}]'))
    rows.append(('a', 'histogram', 'median Q10 (dot on the axis)', SER['median'], 'fold per 10 °C', f'{src}.temperature.series.median'))
    rows.append(('a', 'histogram', 'no change (dashed line)', 1, 'fold per 10 °C', 'Q10 = 1 by definition'))
    for i, b in enumerate(SIZE['bins']):
        for q, word in SPREAD:
            rows.append(('b', 'rows', f'substrates of {size_label(b)} non-hydrogen atoms: Km {word}', b[q], 'mM', f'{src}.km_by_size.bins[{i}].{q}'))
    for i, n in enumerate(PAN['counts']):
        centre = -1 + PAN['bin_width'] * i
        rows.append(('b', 'histogram', f'bar {i + 1}: rho {centre - 0.125:+.3f} to {centre + 0.125:+.3f} (centred at {centre:+.2f})', n,
                     'substrate series', f'{src}.km_by_size.panels.counts[{i}]'))
    rows.append(('b', 'histogram', 'median rho (dot on the axis)', PAN['median_rho'], 'rho', f'{src}.km_by_size.panels.median_rho'))
    rows.append(('b', 'histogram', 'no trend (dashed line)', 0, 'rho', 'rho = 0 by definition'))
    unit = {'kcat': 's-1', 'km': 'mM', 'kcat_over_km': 'mM-1 s-1'}
    if TYPICAL:                                 # the typical wild-type enzyme, drawn only then
        for k in ('kcat', 'km', 'kcat_over_km'):
            for q, word in SPREAD:
                rows.append(('c', 'columns', f'{NAME[k]} {word}', TYP[k][q], unit[k], f'{src}.typical.{k}.{q}'))
        if BAR_EVEN_SHAPE:
            rows.append(('c', 'columns', 'average enzyme of Bar-Even et al. 2011, kcat/Km (open triangle)', BAR_EVEN_MM, 'mM-1 s-1',
                         'cloudflare/app/catlog-static.js STATS_BAR_EVEN.log10KcatOverKm = 5 (10^5 M-1 s-1); Bar-Even et al., '
                         'Biochemistry 50, 4402-4410, doi:10.1021/bi2002289, abstract'))
    for k in ('kcat', 'km', 'kcat_over_km'):
        index = {u: i for i, (u, _) in enumerate(UNITS[k]['units'])}
        drawn, other = ROWS_U[k]
        for u, n in drawn:
            rows.append((U, 'rows', f'{NAME[k]} printed in {u.replace("u", "µ")}' + (' (the stored unit: filled dot' if u == STORED[k] else ' (open dot')
                         + f'; the count {SIDES[(k, u)]} of it)', n, 'values', f'{src}.printed_units.{k}.units[{index[u]}]'))
        few = [u for kk, u, _ in FOLDED if kk == k]
        rows.append((U, 'rows', f'{NAME[k]} printed in a unit not read as one of these'
                     + ''.join(f', or in {u.replace("u", "µ")}' for u in few) + f' (Other: open dot; the count {SIDES[(k, None)]} of it)',
                     other, 'values',
                     f'{src}.printed_units.{k}.other' + ''.join(f' + {src}.printed_units.{k}.units[{index[u]}] ({u})' for u in few)))
    # the numbers in the row labels: the bins' edges
    for i, b in enumerate(TEMP['bins']):
        for edge in ('from', 'below'):
            if b[edge] is not None:
                rows.append(('a', 'row label', f'row "{temp_label(b)}": {"lower edge" if edge == "from" else "upper edge (below it)"}',
                             b[edge], '°C', f'{src}.temperature.bins[{i}].{edge}'))
    for i, b in enumerate(SIZE['bins']):
        for edge in ('from', 'to'):
            if b[edge] is not None:
                rows.append(('b', 'row label', f'row "{size_label(b)}": {"fewest" if edge == "from" else "most"} non-hydrogen atoms',
                             b[edge], 'atoms', f'{src}.km_by_size.bins[{i}].{edge}'))
    # the numbers in the words: the key's 80% and Q10's 10 °C, by definition
    rows.append(('a', 'key', 'Middle 80%: the line from the 10th to the 90th percentile '
                 + ('(a, b and c)' if TYPICAL else '(a and b)'), 80, '%', 'definition (not data)'))
    rows.append(('a', 'histogram x axis title', 'Q10 (fold change per 10 °C): the 10 of Q10 and of its title', 10, '°C',
                 'definition (not data)'))
    for panel, part, label, v, unit in SCALES:
        rows.append((panel, part, label, v, unit, 'scale (not data)'))
    with open(OUT_TSV, 'w', encoding='utf-8') as f:
        for r in rows:
            f.write('\t'.join(str(x) for x in r) + '\n')
    print(f'wrote {OUT_TSV} ({len(rows) - 1} numbers)')


def freeze_totals():
    """The catalogue's totals at the freeze as FREEZE.md states them (Fig. 2 counts the same), checked against the units
    panel's."""
    text = ' '.join(FREEZE.read_text(encoding='utf-8').split())
    m = re.search(r'([\d,]+) values \(kcat ([\d,]+); Km ([\d,]+); kcat/Km ([\d,]+)\) in ([\d,]+) records from ([\d,]+) '
                  r'papers with values', text)
    mass = re.search(r'Of them, ([\d,]+) Km and ([\d,]+) kcat/Km are printed over a mass concentration', text)
    total, kcat, km, kk, records, papers, mass_km, mass_kk = (int(g.replace(',', '')) for g in m.groups() + mass.groups())
    same('FREEZE.md: kcat, Km and kcat/Km add up', kcat + km + kk, total)
    same('units: kcat as FREEZE.md', UNITS['kcat']['values'], kcat)
    same('units: Km as FREEZE.md, less those over a mass concentration', UNITS['km']['values'], km - mass_km)
    same('units: kcat/Km as FREEZE.md, less those over a mass concentration', UNITS['kcat_over_km']['values'], kk - mass_kk)
    return {'values': total, 'records': records, 'papers': papers, 'mass_km': mass_km, 'mass_kk': mass_kk}


def zero_celsius():
    """Wild-type records with a kcat from an assay at exactly 0 C, in the frozen export (its hash checked): the
    website's export leaves such a temperature blank (a guard written for the earlier database rows), so a leaves them
    out. Wild type as the website decides it (enzyme_form): wild_type true and no mutation signature."""
    import gzip
    import hashlib
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    digest, papers = hashlib.sha256(), []
    with gzip.open(EXPORT, 'rb') as f:
        for line in f:
            digest.update(line)
            r = json.loads(line)
            signature = re.sub(r'[\s_-]+', '', str(r.get('mutation_signature') or '').strip().lower())
            wild = r.get('wild_type') is True and signature in ('', 'unknown', 'wt', 'wildtype', 'none', 'na', 'n/a')
            if wild and num(r.get('kcat')) and num(r.get('temperature_c')) and r['temperature_c'] == 0:
                papers.append(r['pubmed_id'])
    same('the frozen export', digest.hexdigest(), D['inputs_sha256']['catlog_wide.jsonl'])
    return len(papers), len(set(papers))


def report():
    """The numbers the legend needs and the art leaves out (python3 -I -B build_ed_conditions.py --report)."""
    pct = lambda n, of: f'{100 * n / of:.1f}%'
    zero, zero_papers = zero_celsius()
    print(f"a: {TEMP['records']:,} wild-type records with kcat and assay temperature, {TEMP['papers']:,} papers, "
          f"{TEMP['enzymes']:,} enzymes; per bin (records, papers): "
          + '; '.join(f"{temp_words(b)} {b['n']:,} ({b['papers']:,})" for b in TEMP['bins'])
          + f"; left out: {zero} records ({zero_papers} papers) of assays at exactly 0 °C")
    print(f"a: {SER['series']} temperature series ({SER['records']:,} records, {SER['papers']} papers, {SER['enzymes']} enzymes); "
          f"median Q10 {SER['median']} (middle half {SER['p25']}-{SER['p75']}); kcat rises in {SER['rising']} ({pct(SER['rising'], SER['series'])}), "
          f"falls in {SER['falling']} ({pct(SER['falling'], SER['series'])}), "
          f"flat in {SER['series'] - SER['rising'] - SER['falling']}; end bars: Q10 {q10_span(0)} {SER['counts'][0]}, "
          f"{q10_span(len(SER['counts']) - 1)} {SER['counts'][-1]}")
    print(f"b: {SIZE['records']:,} wild-type records with Km and a one-piece substrate structure, {SIZE['papers']:,} papers, "
          f"{SIZE['enzymes']:,} enzymes; per size (records, papers): "
          + '; '.join(f"{size_label(b)} {b['n']:,} ({b['papers']:,})" for b in SIZE['bins']))
    print(f"b: {PAN['panels']:,} substrate series ({PAN['records']:,} records, {PAN['papers']:,} papers, {PAN['enzymes']:,} enzymes); "
          f"Km falls with size in {PAN['falls']:,} ({pct(PAN['falls'], PAN['panels'])}), rises in {PAN['rises']:,} "
          f"({pct(PAN['rises'], PAN['panels'])}), rho 0 in {PAN['panels'] - PAN['falls'] - PAN['rises']}; median rho {PAN['median_rho']}")
    if TYPICAL:                                # the typical wild-type enzyme, drawn only then
        for k in ('kcat', 'km', 'kcat_over_km'):
            t = TYP[k]
            print(f"c: {NAME[k]}: median {t['median']} (middle 80% {t['p10']}-{t['p90']}) {STORED[k]}; {t['n']:,} records, "
                  f"{t['papers']:,} papers, {t['enzymes']:,} enzymes")
        if BAR_EVEN_SHAPE:                     # drawn only then; the figures hold CatLog's own numbers
            print(f"c: Bar-Even et al.'s average enzyme, kcat/Km 10^{BAR_EVEN_LOG_M} M-1 s-1 = {BAR_EVEN_MM} mM-1 s-1; CatLog's median "
                  f"{TYP['kcat_over_km']['median']} mM-1 s-1 = {TYP['kcat_over_km']['median'] * 1000:,.0f} M-1 s-1, "
                  f"{BAR_EVEN_MM / TYP['kcat_over_km']['median']:.1f}-fold below it")
    total = converted = 0
    for k in ('kcat', 'km', 'kcat_over_km'):
        u = UNITS[k]
        drawn, other = ROWS_U[k]
        stored = dict(u['units'])[STORED[k]]
        total += u['values']
        converted += u['values'] - stored
        few = ''.join(f"; {x.replace('u', 'µ')} {n:,} of them" for kk, x, n in FOLDED if kk == k)
        print(f"{U}: {NAME[k]}: {u['values']:,} values; " + '; '.join(f"{x.replace('u', 'µ')} {n:,} ({pct(n, u['values'])})" for x, n in drawn)
              + f"; Other {other:,} ({pct(other, u['values'])}{few}); outside the row of the stored {STORED[k]}: "
              f"{u['values'] - stored:,} ({pct(u['values'] - stored, u['values'])})")
    print(f"{U}: all {total:,} values; outside the stored units' rows: {converted:,} ({pct(converted, total)})")
    f = freeze_totals()
    same('units: the values drawn and those over a mass concentration make the catalogue', total + f['mass_km'] + f['mass_kk'], f['values'])
    print(f"{U} beside Fig. 2: {total:,} of the catalogue's {f['values']:,} values; the {f['mass_km'] + f['mass_kk']:,} printed over "
          f"a mass concentration ({f['mass_km']:,} Km, {f['mass_kk']:,} kcat/Km) are left out, and with them the "
          f"{f['records'] - D['selection_counts']['records']:,} records that hold no other value and the "
          f"{f['papers'] - D['selection_counts']['papers_with_records']} papers that hold no other record: "
          f"{D['selection_counts']['records']:,} of {f['records']:,} records, "
          f"{D['selection_counts']['papers_with_records']:,} of {f['papers']:,} papers")


if __name__ == '__main__':
    if '--report' in sys.argv:
        report()
    else:
        build()
        numbers()
