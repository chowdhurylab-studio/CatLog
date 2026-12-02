"""Fig. 4a, "Errors found": the kinds of error found in CatLog's own values and in the databases, as three 100% stacked
bars on one axis of values (%), one under the other.

  Removed from CatLog   the 2,099 values CatLog's own checks removed, in 158 papers
  Corrected in CatLog   the 460 values its checks corrected and kept, in 32 papers
  In the databases      the 4,128 values whose number, as CatLog read it, corrects the number a database lists for the
                        same paper, in 984 papers (the databases' own numbers are left as they are)

Each bar has the same seven kinds, in the same order and colours (kinds.py, kinds.json). The first four, where the
number was right and what it was stored as was not, are four strengths of the palette's navy (with white, navy itself,
with black: navy at the palette's 60% fill would be b's and e's slate); the last three, where the number stored was
wrong or another record's, are salmon at the palette's 60% (Misprint in the paper), the palette's brown (Unit, scale or decimal point; at
60% it would be tan, People in b and e) and brown and salmon mixed (Another number, a light brown that is not tan).
White edges between the parts. A part's count is printed inside it where it fits with 1 mm free on either side, else
left out (numbers.tsv holds it). The bars' values and papers stand in two columns at the right; the key in two lines
above the bars, the first on the title's line. No grid.

Numbers: kinds.json (kinds.py), recounted here from the per-value files kinds.tsv and corrected.tsv and from
../data/overview_freeze.json, the totals checked against ../data/catlog_errors_freeze.json and
../fig4_combined/relations.json. The build stops when a drawn number is not its source's, when two texts overlap, when
a text other than a part's own count touches a part or a key square, when a count does not fit its part, when a text
comes within 1 mm of the image's edge, when a number written on the art has no row in numbers.tsv, or when a part read
back off the PNG's pixels is not where its count puts it (`read_back`). `draw` places the panel in mm on a Fig. 4 page,
here and in build_fig4_preview.py, so both show the same panel.

    python3 -I -B writing/figures/site_derived/fig4_errors/build_fig4_errors.py      (seconds)
writes fig4_errors_panel.png (the panel alone, 180 mm wide) and numbers.tsv (every number drawn) beside this script.
"""
import csv
import io
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent            # writing/figures/site_derived/fig4_errors
FIGS = HERE.parents[1]                             # writing/figures (lean.py)
DATA = HERE.parent / 'data'                        # writing/figures/site_derived/data
sys.path.insert(0, str(FIGS))
import lean  # noqa: E402
from lean import BROWN, INK, NAVY, Page, same  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

SALMON = '#F39B7F'                                 # the palette colour lean.py does not name

# ================================================================================================== numbers
KJ = json.loads((HERE / 'kinds.json').read_text())
ERRORS = json.loads((DATA / 'catlog_errors_freeze.json').read_text())
OVERVIEW = json.loads((DATA / 'overview_freeze.json').read_text())
REL = json.loads((HERE.parent / 'fig4_combined' / 'relations.json').read_text())
ORDER = ('R', 'P', 'Q', 'L', 'M', 'U', 'N')
same('kinds.json: the kinds, in order', list(KJ['kinds']), list(ORDER))


def rows(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def recount(pairs):
    vals, papers = Counter(), defaultdict(set)
    for kind, paper in pairs:
        vals[kind] += 1
        papers[kind].add(paper)
    return {k: (vals[k], len(papers[k])) for k in ORDER if vals[k]}, sum(vals.values()), len(set().union(*papers.values()))


# each bar recounted from its per-value file, and its totals from the files the paper's other figures use
_rem = rows(HERE / 'kinds.tsv')
_cor = rows(HERE / 'corrected.tsv')
_COR_KIND = {'organism label': 'L', 'unit the paper misprints': 'M', 'unit read as the paper prints it': 'U',
             'cell misread': 'U'}
_S20 = OVERVIEW['figures']['S20_corrections_by_cause_and_database']['rows'][-1]
_E = ERRORS['catlog_errors']
RECOUNT = {
    'removed': recount((r['kind'], r['pmid']) for r in _rem),
    'corrected': recount((_COR_KIND[r['how']], r['pmid']) for r in _cor),
}
same('removed: kinds.tsv against the checks\' counts', RECOUNT['removed'][1:],
     (_E['audit']['removed'] + _E['sweep']['values'], REL['left']['all']['removed_papers']))
same('corrected: corrected.tsv against the checks\' counts', RECOUNT['corrected'][1:],
     (REL['left']['all']['corrected'], REL['left']['all']['corrected_papers']))
same('removed and corrected: all of the checks\' values', RECOUNT['removed'][1] + RECOUNT['corrected'][1], _E['all']['values'])
_db_vals = {'M': _S20['misprint'], 'U': _S20['unit'] + _S20['decimal'], 'N': _S20['elsewhere']}
same('databases: S20 adds up', sum(_db_vals.values()), _S20['all_causes'])
FROM = {  # where kinds.json's numbers come from, and the files they were checked against above
    ('removed', 'values'): 'from removals.tsv; = ../data/catlog_errors_freeze.json audit.removed + sweep.values',
    ('removed', 'papers'): 'from removals.tsv; = ../fig4_combined/relations.json left.all.removed_papers',
    ('removed', 'kind'): 'kinds.tsv recounted',
    ('corrected', 'values'): 'from corrected.tsv; = ../fig4_combined/relations.json left.all.corrected',
    ('corrected', 'papers'): 'from corrected.tsv; = ../fig4_combined/relations.json left.all.corrected_papers',
    ('corrected', 'kind'): 'corrected.tsv recounted',
    ('databases', 'values'): '= ../data/overview_freeze.json S20 all_causes',
    ('databases', 'papers'): '= ../fig4_combined/relations.json papers.all_databases',
    ('databases', 'M'): '= ../data/overview_freeze.json S20 misprint',
    ('databases', 'U'): '= ../data/overview_freeze.json S20 unit + decimal',
    ('databases', 'N'): '= ../data/overview_freeze.json S20 elsewhere',
}


def src(key, field, kind=None):
    path = f'kinds.json bars.{key}.' + (f'by_kind.{kind}.values' if kind else field)
    return f"{path} ({FROM.get((key, kind or field)) or FROM[(key, 'kind')]})"
# (key, label, total values, papers, {kind: values}, sources)
BARS = []
for key in ('removed', 'corrected', 'databases'):
    b = KJ['bars'][key]
    kinds = {k: v['values'] for k, v in b['by_kind'].items()}
    same(f'{key}: kinds in order', list(kinds), [k for k in ORDER if k in kinds])
    same(f'{key}: kinds add up', sum(kinds.values()), b['values'])
    if key in RECOUNT:
        same(f'{key}: kinds.json against its per-value file', ({k: v[0] for k, v in RECOUNT[key][0].items()},
                                                                  RECOUNT[key][1], RECOUNT[key][2]),
             (kinds, b['values'], b['papers']))
    else:
        same('databases: kinds.json against S20', (kinds, b['values']), (_db_vals, _S20['all_causes']))
        same('databases: papers, relations.json', b['papers'], REL['papers']['all_databases'])
    BARS.append((key, b['label'], b['values'], b['papers'], kinds))
same('the bars as the task gives them', [(k, lab, n, p) for k, lab, n, p, _ in BARS],
     [('removed', 'Removed from CatLog', 2099, 158), ('corrected', 'Corrected in CatLog', 460, 32),
      ('databases', 'In the databases', 4128, 984)])


# ================================================================================================== colours
def mix(colour, t):
    """A strength of a palette colour: t > 0 towards white by t, t < 0 towards black by -t (hex)."""
    c = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    c = [v + (255 - v) * t if t >= 0 else v * (1 + t) for v in c]
    return '#' + ''.join(f'{int(round(v)):02X}' for v in c)


def blend(a, b, w=0.5):
    ca, cb = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return '#' + ''.join(f'{int(round(x * (1 - w) + y * w)):02X}' for x, y in zip(ca, cb))


COLOUR = {'R': mix(NAVY, 0.2), 'P': NAVY, 'Q': mix(NAVY, -0.3), 'L': mix(NAVY, -0.6),   # four strengths of navy
          'M': mix(SALMON, 0.4),                       # salmon at the palette's 60% fill, over white
          'U': BROWN,                                  # the palette's brown
          'N': blend(BROWN, SALMON)}                   # a light brown: brown and salmon mixed
same('the colours', COLOUR, {'R': '#6376A0', 'P': '#3C5488', 'Q': '#2A3B5F', 'L': '#182236', 'M': '#F8C3B2',
                             'U': '#7E6148', 'N': '#B87E64'})


def luminance(hex_colour):
    c = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def on(hex_colour):
    """The text colour of a count inside a part: white or ink, whichever stands out more (WCAG contrast)."""
    y = luminance(hex_colour)
    return 'white' if (1.05 / (y + 0.05)) >= ((y + 0.05) / (luminance(INK) + 0.05)) else INK


# ================================================================================================== drawing
SIZE, TITLE, LETTER = 6.5, 7.0, 8.0      # pt: labels, keys, ticks and counts; the bold title; the bold letter
SCRIPT = {'sup': 0.42, 'sub': -0.22}     # rise of a script, in ems of its line (as lean.rich); scripts at 5 pt
BAR_H, BAR_GAP = 3.6, 1.8                # mm: a bar's height; between two bars
KEY_SQ, KEY_WORD, KEY_NEXT = 2.0, 1.0, 2.8   # mm: a key square's side; square to its words; words to the next square
KEY_PITCH = 3.6                          # mm: from the key's first line (the title's) to its second (the columns' heads)
FIRST_BAR = 2.3                          # mm: from the key's second line to the first bar's top
AXIS_GAP = 1.0                           # mm: from the last bar's foot to the axis line
NAMES_GAP, COL_GAP = 2.0, 3.4            # mm: the bars' names to the bars; before a column
ROOM = 1.0                               # mm free on either side of a count inside its part
EDGE = 0.4                               # pt: the white edge between two parts (0.14 mm)
X0, RIGHT_EDGE = 2.0, 178.5              # mm: the letter; the papers column's right edge
TITLE_TEXT, AXIS_TEXT = 'Errors found', 'Values (%)'
TICKS = (0, 25, 50, 75, 100)
K, M = [('k', 'i'), ('cat', 'sub')], [('K', 'i'), ('m', 'sub')]      # kcat and Km: italic, roman subscript
WORDS = {'R': [('Reprinted from an earlier paper', '')], 'P': [('One product’s constant', '')],
         'Q': [('Not ', '')] + K + [(', ', '')] + M + [(' or ', '')] + K + [('/', '')] + M,
         'L': [('Wrong substrate, variant or organism', '')], 'M': [('Misprint in the paper', '')],
         'U': [('Unit, scale or decimal point', '')], 'N': [('Another number', '')]}
same('the key\'s words are kinds.json\'s', {k: ''.join(t for t, _ in v) for k, v in WORDS.items()},
     {k: v['words'] for k, v in KJ['kinds'].items()})
KEY_LINES = (('R', 'P', 'Q', 'L'), ('M', 'U', 'N'))   # the number was right / the number stored was wrong or another record's


def width_mm(fig, s, size=SIZE, weight='normal', style='normal'):
    prop = FontProperties(family='Arial', size=size, weight=weight, style=style)
    return fig.canvas.get_renderer().get_text_width_height_descent(s, prop, ismath=False)[0] / fig.dpi * 25.4


def rich(pg, x, y, parts, size=SIZE, ha='left', weight='normal', color=INK):
    """One line set from runs (text, kind), its capitals centred on y mm: kind '' plain, 'i' italic, 'sub' and 'sup'
    lowered and raised at 5 pt (the figure's `rich`). Returns (the line's text, its artists, its right end in mm)."""
    runs = []
    for text, kind in parts:
        fs = max(5.0, 0.72 * size) if kind in SCRIPT else size
        style = 'italic' if kind == 'i' else 'normal'
        runs.append((text, style, fs, SCRIPT.get(kind, 0.0) * size * 25.4 / 72,
                     width_mm(pg.fig, text, fs, weight, style)))
    at = x - sum(r[4] for r in runs) * {'left': 0.0, 'center': 0.5, 'right': 1.0}[ha]
    base, drawn = lean.baseline(y, size), []
    for text, style, fs, lift, w in runs:
        drawn.append(pg.fig.text(at / lean.W, 1 - (base - lift) / pg.h, text, fontsize=fs, fontstyle=style,
                                 fontweight=weight, color=color, va='baseline', ha='left'))
        at += w
    return ''.join(t for t, _ in parts), drawn, at


def draw(pg, x0=X0, title_y=4.0, letter='a', right=RIGHT_EDGE):
    """The panel on page `pg`: its letter at x0 and its title on the line title_y (mm from the page's top left), the papers
    column ending at `right`. Returns the texts drawn as (line, [artists], role), the parts and key squares as boxes in mm,
    the numbers as (group, label, value, source, how it is on the art), the axes and the bars' geometry."""
    fig = pg.fig
    texts, parts, squares, numbers = [], [], [], []

    def keep(role, line, drawn):
        texts.append((line, drawn, role))

    keep('title', letter, [pg.text(x0, title_y, letter, fontsize=LETTER, fontweight='bold')])
    keep('title', TITLE_TEXT, [pg.text(x0 + 4.5, title_y, TITLE_TEXT, fontsize=TITLE, fontweight='bold')])
    title_end = x0 + 4.5 + width_mm(fig, TITLE_TEXT, TITLE, 'bold')

    # columns from the right: papers, values; then the bars; the bars' names right-aligned to the bars, the widest under
    # the title's first letter
    names_r = x0 + 4.5 + max(width_mm(fig, lab) for _, lab, _, _, _ in BARS)
    bar0 = names_r + NAMES_GAP
    papers_r = right
    values_r = papers_r - max([width_mm(fig, 'Papers')] + [width_mm(fig, f'{p:,}') for *_, p, _ in BARS]) - COL_GAP
    bar1 = values_r - max([width_mm(fig, 'Values')] + [width_mm(fig, f'{n:,}') for _, _, n, _, _ in BARS]) - COL_GAP
    length = bar1 - bar0
    key2_y = title_y + KEY_PITCH
    tops = [key2_y + FIRST_BAR + i * (BAR_H + BAR_GAP) for i in range(len(BARS))]
    axis_y = tops[-1] + BAR_H + AXIS_GAP
    same('the axis line where axis_line puts it', round(axis_y, 9), round(axis_line(title_y), 9))
    canvas = pg.canvas(0, 0, lean.W, pg.h)                    # the key's squares, in page mm

    # the key: the four kinds whose number was right on the title's line, the three whose number was wrong under them,
    # both from the bars' left end; the columns' heads on the second line
    for line, y in zip(KEY_LINES, (title_y, key2_y)):
        x = bar0
        for k in line:
            canvas.add_patch(Rectangle((x, y - KEY_SQ / 2), KEY_SQ, KEY_SQ, facecolor=COLOUR[k], edgecolor='none',
                                       zorder=3))
            squares.append((k, (x, y - KEY_SQ / 2, x + KEY_SQ, y + KEY_SQ / 2)))
            words, drawn, end = rich(pg, x + KEY_SQ + KEY_WORD, y, WORDS[k])
            keep('key', words, drawn)
            x = end + KEY_NEXT
        if x - KEY_NEXT > papers_r:
            raise SystemExit(f'the key line {line} ends at {x - KEY_NEXT:.1f} mm, past {papers_r:.1f}')
    same('the key starts 4 mm or more after the title', bar0 >= title_end + 4.0, True)
    for head, x in (('Values', values_r), ('Papers', papers_r)):
        keep('head', head, [fig.text(x / lean.W, 1 - lean.baseline(key2_y) / pg.h, head, fontsize=SIZE, ha='right',
                                     va='baseline')])

    # the axis: values (%), 0 to 100, under the three bars; y in mm down from the first bar's top
    ax = pg.box(bar0, tops[0], length, axis_y - tops[0])
    ax.set_xlim(0, 100)
    ax.set_ylim(axis_y - tops[0], 0)
    ax.set_xticks(TICKS)
    ax.set_xticklabels([str(t) for t in TICKS])
    ax.set_yticks([])
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis='x', length=2, pad=1.5, labelsize=SIZE)
    ax.set_xlabel(AXIS_TEXT, labelpad=2, fontsize=SIZE)
    numbers.extend(('axis', 'values (%) tick', t, 'the axis scale (not data)', 'tick') for t in TICKS)

    for (key, label, total, papers, kinds), top in zip(BARS, tops):
        mid = top + BAR_H / 2
        _, drawn, _ = rich(pg, names_r, mid, [(label, '')], ha='right')
        keep('name', label, drawn)
        for s, x in ((f'{total:,}', values_r), (f'{papers:,}', papers_r)):
            _, drawn, _ = rich(pg, x, mid, [(s, '')], ha='right')
            keep('column', s, drawn)
        numbers.append((key, f'{label}: values', total, src(key, 'values'), 'printed (Values)'))
        numbers.append((key, f'{label}: papers', papers, src(key, 'papers'), 'printed (Papers)'))
        done, edges = 0, []
        for k in ORDER:
            n = kinds.get(k, 0)
            if not n:
                continue
            a, b = bar0 + length * done / total, bar0 + length * (done + n) / total
            ax.add_patch(Rectangle((100 * done / total, top - tops[0]), 100 * n / total, BAR_H, facecolor=COLOUR[k],
                                   edgecolor='none', zorder=2))
            word = KJ['kinds'][k]['words']
            fits = b - a >= width_mm(fig, f'{n:,}') + 2 * ROOM
            if fits:
                _, drawn, _ = rich(pg, (a + b) / 2, mid, [(f'{n:,}', '')], ha='center', color=on(COLOUR[k]))
                keep(f'count {key} {k}', f'{n:,}', drawn)
            parts.append({'bar': key, 'kind': k, 'value': n, 'x0': a, 'x1': b, 'y0': top, 'y1': top + BAR_H,
                          'colour': COLOUR[k], 'printed': fits})
            thin = b - a < EDGE / 72 * 25.4
            numbers.append((key, f'{label}: {word}', n, src(key, None, k),
                            'printed in its part' if fits else
                            f'its part, {b - a:.2f} mm wide, under the white edges; not printed' if thin else
                            f'its part only, {b - a:.2f} mm wide; not printed'))
            done += n
            if done < total:
                edges.append(100 * done / total)
        same(f'{key}: the parts fill the bar', done, total)
        for x in edges:                                          # white edges between parts, the bar's height
            ax.add_line(Line2D([x, x], [top - tops[0], top - tops[0] + BAR_H], color='white', linewidth=EDGE,
                               solid_capstyle='butt', zorder=3))
    return {'texts': texts, 'parts': parts, 'squares': squares, 'numbers': numbers, 'axis_y': axis_y, 'ax': ax,
            'bars': (bar0, bar1), 'length': length, 'tops': tops, 'columns': (values_r, papers_r), 'names': names_r}


# ================================================================================================== checks
def boxes_mm(pg, texts):
    """Every text's box in mm (x0, y0, x1, y1) from the page's top left: the lines drawn (with their role), the tick
    labels and the axis label of every axes that has its axis on."""
    pg.fig.canvas.draw()
    fw, fh = pg.fig.bbox.width, pg.fig.bbox.height

    def mm(bs):
        return (min(b.x0 for b in bs) / fw * lean.W, (1 - max(b.y1 for b in bs) / fh) * pg.h,
                max(b.x1 for b in bs) / fw * lean.W, (1 - min(b.y0 for b in bs) / fh) * pg.h)

    out = [(line, role, mm([t.get_window_extent() for t in drawn])) for line, drawn, role in texts]
    for ax in (a for a in pg.fig.axes if a.axison):
        for t in ax.get_xticklabels() + ax.get_yticklabels():
            if t.get_visible() and t.get_text():
                out.append((f'tick {t.get_text()}', 'tick', mm([t.get_window_extent()])))
        for lab in (ax.xaxis.label, ax.yaxis.label):
            if lab.get_text():
                out.append((f'axis label {lab.get_text()}', 'axis', mm([lab.get_window_extent()])))
    return out


def grid_lines_mm(pg):
    """Every grid line drawn on the page: (its x, its top, its foot), mm from the page's top left."""
    pg.fig.canvas.draw()
    fw, fh = pg.fig.bbox.width, pg.fig.bbox.height
    lines = []
    for ax in (a for a in pg.fig.axes if a.axison):
        box, (lo, hi) = ax.get_window_extent(), ax.get_xlim()
        for tick in ax.xaxis.get_major_ticks():
            if tick.gridline.get_visible() and lo <= tick.get_loc() <= hi:
                x = ax.transData.transform((tick.get_loc(), ax.get_ylim()[0]))[0]
                lines.append((x / fw * lean.W, (1 - box.y1 / fh) * pg.h, (1 - box.y0 / fh) * pg.h))
    return lines


def check_lines(pg, texts):
    """Stop when a grid line runs through a text (texts as (line, [artists], role)). Returns the grid lines looked at."""
    lines = grid_lines_mm(pg)
    for name, _, (x0, y0, x1, y1) in boxes_mm(pg, texts):
        for x, top, foot in lines:
            if x0 < x < x1 and y0 < foot and top < y1:
                raise SystemExit(f'a grid line at {x:.1f} mm runs through {name!r} ({x0:.1f} to {x1:.1f} mm)')
    return len(lines)


def count_side(x, width, lines, gap=1.4, prefer='right', clear=0.3):
    """The side of its dot (at x mm) on which a count `width` mm wide stands, `gap` mm from the dot's centre: `prefer`, or
    the other side where a grid line (`lines`, mm) would run through it (as ../fig4_combined's)."""
    spans = {'right': (x + gap, x + gap + width), 'left': (x - gap - width, x - gap)}
    for side in (prefer, 'left' if prefer == 'right' else 'right'):
        a, b = spans[side]
        if not any(a - clear < g < b + clear for g in lines):
            return side
    raise SystemExit(f'a grid line runs through the count on either side of the dot at {x:.1f} mm')


def overlaps(a, b, pad=0.0):
    return a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad


def check(pg, got, frame, margin=1.0):
    """Stop when two texts overlap, a text other than a part's own count touches a part or a key square, a count does not
    lie inside its part with ROOM free on either side, or a text comes within `margin` mm of the frame (x0, y0, x1, y1,
    mm). Returns the texts' extremes (mm)."""
    check_lines(pg, got['texts'])
    boxes = boxes_mm(pg, got['texts'])
    part_box = {(p['bar'], p['kind']): (p['x0'], p['y0'], p['x1'], p['y1']) for p in got['parts']}
    for i, (n1, role, a) in enumerate(boxes):
        if a[0] < frame[0] + margin or a[1] < frame[1] + margin or a[2] > frame[2] - margin or a[3] > frame[3] - margin:
            raise SystemExit(f'{n1!r} reaches the edge: {a}')
        for n2, _, b in boxes[i + 1:]:
            if overlaps(a, b):
                raise SystemExit(f'texts overlap: {n1!r} {a} and {n2!r} {b}')
        own = tuple(role.split()[1:]) if role.startswith('count ') else None
        for k, box in part_box.items():
            if k == own:
                if not (box[0] + ROOM - 0.05 <= a[0] and a[2] <= box[2] - ROOM + 0.05 and box[1] < a[1] and a[3] < box[3]):
                    raise SystemExit(f'the count {n1!r} {a} does not fit its part {k} {box}')
            elif overlaps(a, box):
                raise SystemExit(f'{n1!r} {a} touches the part {k} {box}')
        for k, box in got['squares']:
            if overlaps(a, box, pad=0.3):
                raise SystemExit(f'{n1!r} {a} touches the key square of {k} {box}')
    return tuple(f(b[j] for _, _, b in boxes) for j, f in enumerate((min, min, max, max)))


def check_fonts(pg, got):
    """Every text of the panel in Arial at the owner's sizes: the letter 8 pt bold, the title 7 pt bold, the rest 6.5 pt
    and the scripts 5 pt. Returns the sizes found."""
    texts = [t for _, drawn, _ in got['texts'] for t in drawn]
    texts += [t for t in got['ax'].get_xticklabels() if t.get_text()] + [got['ax'].xaxis.label]
    found = set()
    for t in texts:
        size, text, bold = round(t.get_fontsize(), 2), t.get_text(), t.get_fontweight() in ('bold', 700)
        found.add(size)
        ok = {8.0: bold and len(text) == 1, 7.0: bold and text == TITLE_TEXT, 6.5: not bold, 5.0: not bold}.get(size)
        if not ok or t.get_fontfamily() not in (['Arial'], 'Arial'):
            raise SystemExit(f'{text!r}: {size} pt, {t.get_fontfamily()}: not the owner\'s size or font for it')
    return sorted(found)


def written_numbers(pg, got):
    """Every text of the panel that is a number, as drawn (the counts, the columns and the tick labels), and numbers.tsv's
    rows that say they are written on the art."""
    number = lambda t: t.replace(',', '').isdigit()
    drawn = [line for line, _, _ in got['texts'] if number(line)]
    drawn += [t.get_text() for t in got['ax'].get_xticklabels() if t.get_text()]
    written = [f'{v:,}' for _, _, v, _, how in got['numbers'] if how.startswith('printed') or how == 'tick']
    return sorted(drawn), sorted(written)


# ================================================================================================== read back
def read_back(png, got, dpi=lean.DPI, tol_px=1.5):
    """Read each bar's parts back off the PNG: along a row of pixels 0.45 mm under the bar's top (above any count), every
    run of a part's colour, and the white edges between them. A part 1 mm wide or more must run where its count puts it
    (each end within tol_px pixels, the colour exact); narrower parts are reported as read. Returns one line per part."""
    img = Image.open(png).convert('RGB')
    px = img.load()
    s = dpi / 25.4
    rgb = {p['kind']: tuple(int(p['colour'][i:i + 2], 16) for i in (1, 3, 5)) for p in got['parts']}
    report = []
    for key, top in zip([b[0] for b in BARS], got['tops']):
        mine = [p for p in got['parts'] if p['bar'] == key]
        y = int(round((top + 0.45) * s))
        x_a, x_b = int((mine[0]['x0'] - 1.0) * s), int(math.ceil((mine[-1]['x1'] + 1.0) * s))
        runs, cur = [], None
        for x in range(x_a, x_b + 1):
            c = px[x, y]
            k = next((k for k, v in rgb.items() if max(abs(c[i] - v[i]) for i in range(3)) <= 3), None)
            if k is None and min(c) >= 250:
                k = 'white'
            if cur and cur[0] == k:
                cur[2] = x
            else:
                cur = [k, x, x]
                runs.append(cur)
        colour_runs = [r for r in runs if r[0] not in (None, 'white')]
        for p in mine:
            got_runs = [r for r in colour_runs if r[0] == p['kind']]
            want = (p['x0'] * s, p['x1'] * s)
            wide = p['x1'] - p['x0'] >= 1.0
            if not got_runs:
                if wide:
                    raise SystemExit(f'{key} {p["kind"]}: no run of its colour on the PNG')
                report.append((key, p['kind'], p['value'], want, None, 'not resolved: thinner than the white edges'))
                continue
            if len(got_runs) != 1:
                raise SystemExit(f'{key} {p["kind"]}: {len(got_runs)} runs of its colour')
            r = got_runs[0]
            # the run's ends: a part's colour starts and stops at the white edges' outer sides; their centres are the
            # part's ends (EDGE pt wide, half on each side), except at the bar's ends, where no edge is drawn
            half = EDGE / 72 * 25.4 / 2 * s
            lo = r[1] - (half if p['x0'] > mine[0]['x0'] + 1e-9 else 0) - 0.5
            hi = r[2] + (half if p['x1'] < mine[-1]['x1'] - 1e-9 else 0) + 0.5
            dev = max(abs(lo - want[0]), abs(hi - want[1]))
            if wide and dev > tol_px:
                raise SystemExit(f'{key} {p["kind"]}: read {lo:.1f} to {hi:.1f} px, drawn {want[0]:.1f} to {want[1]:.1f}')
            total = next(b[2] for b in BARS if b[0] == key)
            value = (hi - lo) / (got['length'] * s) * total
            report.append((key, p['kind'], p['value'], want, (lo, hi, value, dev), 'read' if wide else 'read (narrow part)'))
    return report


# ================================================================================================== build
AXIS_TO_FOOT = 8.4                                 # mm from the axis line to the panel's foot (its name ends 7 mm under)


def axis_line(title_y=4.0):
    """The axis line's y, mm from the page's top, when the title stands on the line title_y (draw's axis_y)."""
    return title_y + KEY_PITCH + FIRST_BAR + len(BARS) * BAR_H + (len(BARS) - 1) * BAR_GAP + AXIS_GAP


def panel_height(title_y=4.0):
    return axis_line(title_y) + AXIS_TO_FOOT


def write_numbers(got, path=HERE / 'numbers.tsv'):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('panel\tgroup\tlabel\tvalue\tsource\ton the art\n')
        for group, label, value, src, how in got['numbers']:
            f.write(f'a\t{group}\t{label}\t{value}\t{src}\t{how}\n')


def build(out=HERE / 'fig4_errors_panel.png'):
    pg = Page(panel_height(), HERE, HERE)
    got = draw(pg)
    edges = check(pg, got, (0.0, 0.0, lean.W, pg.h))
    sizes = check_fonts(pg, got)
    drawn, written = written_numbers(pg, got)
    same('every number written on the art has its row in numbers.tsv, and every such row is written', drawn, written)
    buf = io.BytesIO()
    pg.fig.savefig(buf, dpi=lean.DPI, facecolor='white', format='png')
    plt.close(pg.fig)
    img = Image.open(buf).convert('RGB')
    img.save(out, dpi=(lean.DPI, lean.DPI))
    report = read_back(out, got)
    write_numbers(got)
    worst = max(r[4][3] for r in report if r[4] and r[5] == 'read')
    print(f'wrote {out.name} ({img.width} x {img.height} px, {img.width / lean.DPI * 25.4:.1f} x {img.height / lean.DPI * 25.4:.1f} mm'
          f' at {lean.DPI} dpi; bars {got["length"]:.1f} mm long, from {got["bars"][0]:.1f} mm; text from {edges[0]:.1f} to'
          f' {edges[2]:.1f} mm across and {edges[1]:.1f} to {edges[3]:.1f} mm down) and numbers.tsv'
          f' ({len(got["numbers"])} numbers); Arial at {sizes} pt; parts read back off the pixels within {worst:.2f} px')
    for key, k, n, want, read, how in report:
        print(f'  {key:9s} {k} {n:>5,}: drawn {want[0]:7.1f} to {want[1]:7.1f} px; '
              + (f'read {read[0]:7.1f} to {read[1]:7.1f} px = {read[2]:7.1f} values ({how})' if read else how))
    return got


if __name__ == '__main__':
    build()
