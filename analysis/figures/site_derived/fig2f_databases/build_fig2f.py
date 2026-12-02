"""Fig. 2, panel f, one bar per database: CatLog's values against BRENDA, SABIO-RK, OED, SKiD, STRENDA DB and UniProt, and
every value of the catalogue in a last bar (PNG, for the owner; README.md).

A database's bar holds the compared values from the papers that database lists (the count at the right), in five parts by
what it lists for the value: the same number; the same number under another name; a different number (the values whose
number corrects the database's included); no number for the value, which another database has (In another database
only); none, and no database has one (In no database). The last bar, All values, holds every value of the catalogue
once, in the parts Fig. 2f draws today, with the values no database lists split in two: from papers a database lists
(green, as in the bars above) and from papers none of the six lists (open). Its percentages are those of Fig. 2f today,
36% over the two green parts together.

Data, the catalogue frozen for the paper (tag paper-catalog-freeze-20261116), read only:
  ../data/overview_freeze.json          per database: the website's own code (database_comparison.values_by_database)
  recount.json                          per database: recount.py's count of the frozen export; must equal the above
  ../../fig3/v2/data/snapshot.json      every value: the numbers of the bar Fig. 2f draws today
The build stops when a drawn number is not its file's, when the counts of the three files differ, when a step from the
six bars to the last one fails, when a text overlaps a text or a mark or comes within 1 mm of the page's edge, when the
numbers written on the art are not those of NUMBERS (the rows of numbers.tsv), and when a part of a bar, read back off
the PNG's pixels, is not where its number puts it. Nothing is typed by hand.

Look: as Fig. 2 (writing/figures/fig3/v2/build_fig3_v2.py; writing/figures/lean.py, imported): Arial, 6.5 pt labels,
key, ticks and counts, 7 pt bold title, 8 pt bold letter; palette fills at 0.6 with a 0.4 pt white edge, as today's f
strip (e's bars have 0.2 pt); the grey of Not compared opaque; text and lines opaque.

Run:  python3 -I -B writing/figures/site_derived/fig2f_databases/build_fig2f.py     (seconds): fig2f_panel.png
      ... --numbers   also prints every drawn number
build_fig2_preview.py then draws the same panel (`draw`) in the whole of Fig. 2 and writes numbers.tsv.
"""
import io
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True               # lean.py lives outside this folder: leave no __pycache__ beside it
HERE = Path(__file__).resolve().parent        # writing/figures/site_derived/fig2f_databases
FIGS = HERE.parents[1]                        # writing/figures
ROOT = FIGS.parents[1]                        # the CatLog folder
sys.path.insert(0, str(FIGS))
import lean  # noqa: E402
from lean import BROWN, GREEN, INK, MINT, NAVY, PALE, SLATE, W, Page, same  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

PT = 25.4 / 72                                # mm per point
PX = 25.4 / lean.DPI                          # mm per pixel
TEXT, TITLE, LETTER = 6.5, 7.0, 8.0           # pt: labels, key, ticks and counts; the panel's title and letter (bold)

# ======================================================================================================== data
OVERVIEW_FILE = 'writing/figures/site_derived/data/overview_freeze.json'
SNAPSHOT_FILE = 'writing/figures/fig3/v2/data/snapshot.json'
RECOUNT_FILE = 'writing/figures/site_derived/fig2f_databases/recount.json'
OVERVIEW, SNAP, RECOUNT = (json.loads((ROOT / f).read_text()) for f in (OVERVIEW_FILE, SNAPSHOT_FILE, RECOUNT_FILE))
DC, C = OVERVIEW['database_comparison'], SNAP['c']
VALUES = SNAP['export']['values']
same('one frozen export behind the three files', (OVERVIEW['inputs_sha256']['catlog_wide.jsonl'], RECOUNT['inputs_sha256']['catlog_wide.jsonl']),
     (SNAP['export']['sha256'],) * 2)
same('its records and values', (RECOUNT['records'], RECOUNT['values']), (SNAP['export']['records'], VALUES))
_frozen = dict(reversed(line.split()) for line in (HERE.parent / 'data' / 'inputs.sha256').read_text().splitlines())
for _name in ('db_values.tsv', 'database_corrections.tsv'):
    same(f'the website code compared the frozen {_name}', DC['inputs'][_name], _frozen[f'sources/{_name}'])
for _name, _file in (('catlog_wide.jsonl',) * 2, ('database_compare.json', 'work/database_compare.json'), ('db_values.tsv', 'sources/db_values.tsv')):
    same(f'the recount read the frozen {_name}', RECOUNT['inputs_sha256'][_name], _frozen[_file])

# The parts of a bar, left to right: (key, words on the art, colour, the kinds of listing of values_by_database, the keys
# of the last bar in snapshot.json#c). A colour with OPEN is a white part with an outline of that colour.
OPEN = 'open '
PARTS = [
    ('same', 'Same number', NAVY, ['same', 'same_rounded'], ['same_number']),
    ('other_name', 'Same number, other name', SLATE, ['same_number_other_label'], ['same_number_other_label']),
    ('different', 'Different number', BROWN, ['corrected', 'differs', 'other_number', 'another_measurement'], ['different_number']),
    ('in_another_database', 'In another database only', MINT, ['other_values_only', 'parameter_absent'], None),
    ('in_no_database', 'In no database', GREEN, ['value_absent'], ['none_paper_listed_without_this_value']),
    ('paper_in_no_database', 'Paper in no database', OPEN + GREEN, None, ['none_paper_in_no_database']),
    ('not_compared', 'Not compared', PALE, None, ['not_compared']),
]
WORDS = {k: words for k, words, *_ in PARTS}
KEY_ROWS = [PARTS[:4], PARTS[4:]]             # the key's two lines, in the order of the bars' parts
ALL = 'All values'
KNOWN = {k for *_, kinds, _ in PARTS for k in kinds or ()} | {'paper_absent'}
# the percentages over the last bar, and the parts each one stands over: 36%, as Fig. 2f prints it, over the two green
# parts together, centred on the line between them so that it stands over both
LABELS = [('same',), ('other_name',), ('different',), ('in_no_database', 'paper_in_no_database'), ('not_compared',)]
# recount.json's parts for the drawn ones: In another database only is its two parts other_values_only and
# none_of_this_constant (recount.json#in_another_database counts them as one)
FROM_RECOUNT = {'same': ('same',), 'other_name': ('other_name',), 'different': ('different',),
                'in_another_database': ('other_values_only', 'none_of_this_constant'), 'in_no_database': ('in_no_database',)}

NUMBERS = []                                  # (panel, label, value as printed or drawn, source): the rows of numbers.tsv


def number(label, value, source):
    NUMBERS.append(('f', label, value, source))


# The six databases, in the paper's order: counted by the website's code, and again by recount.py
SOURCES = DC['sources']
same('six databases, in the order of the paper', [s['display'] for s in SOURCES],
     ['BRENDA', 'SABIO-RK', 'OED', 'SKiD', 'STRENDA DB', 'UniProt'])
COMPARED = VALUES - C['not_compared']
ANOTHER = RECOUNT['in_another_database']
ROWS = []                                     # (name, {part: values}, values in the bar, {part: source})
for s, drawn in zip(SOURCES, OVERVIEW['figures']['S18_results_by_database']):
    name, kinds = s['display'], DC['values_by_database'][s['name']]
    same(f'{name}: the website figure draws this database in this row', drawn['database'], name)
    same(f'{name}: no kind of listing this build does not name', sorted(set(kinds) - KNOWN), [])
    parts = {k: sum(kinds.get(x, 0) for x in xs) for k, _, _, xs, _ in PARTS if xs}
    total = sum(parts.values())
    counted = RECOUNT['per_database_parts'][s['name']]
    same(f'{name}: the recount of the frozen export', parts, {k: sum(counted[x] for x in xs) for k, xs in FROM_RECOUNT.items()})
    same(f'{name}: In another database only, counted as one part', parts['in_another_database'], ANOTHER['per_database'][s['name']])
    same(f'{name}: the values in its bar', (total, drawn['values_from_papers_it_lists']), (RECOUNT['per_database_values'][s['name']],) * 2)
    same(f"{name}: with the values from papers it does not list, every value compared", total + kinds['paper_absent'], COMPARED)
    site = drawn['parts']                     # the website's figure S18: the corrections and the two kinds of In another database apart
    same(f"{name}: the website figure's parts put together",
         {'same': site['same'], 'other_name': site['other_label'], 'different': site['corrects'] + site['differs'],
          'in_another_database': site['other_values_only'] + site['parameter_absent'], 'in_no_database': site['value_absent']}, parts)
    ROWS.append((name, parts, total, {
        k: f"{OVERVIEW_FILE}#database_comparison.values_by_database.{s['name']}: {' + '.join(x for x in xs if x in kinds) or xs[0]}"
           f" (= recount.json#{'in_another_database.per_database' if k == 'in_another_database' else 'per_database_parts'})"
        for k, _, _, xs, _ in PARTS if xs}))

# All values: the bar of Fig. 2f today, from its own file, with the values no database lists in its two parts
LAST = {k: sum(C[x] for x in xs) for k, *_, xs in PARTS if xs}
same('all values: each once', sum(LAST.values()), VALUES)
_table = RECOUNT['pooled_results_from_the_table']
same("all values: the comparison's table, in the recount", LAST,
     {'same': _table['CONFIRMED'], 'other_name': _table['SAME_NUMBER_LABEL_DIFFERS'], 'different': _table['DIFFERS'],
      'in_no_database': _table['NEW_b'], 'paper_in_no_database': _table['NEW_a'], 'not_compared': _table['NO_VALUE']})
same('all values: the two green parts are the one part of Fig. 2f today', LAST['in_no_database'] + LAST['paper_in_no_database'], C['none'])
ROWS.append((ALL, LAST, VALUES, {k: f"{SNAPSHOT_FILE}#c.{' + c.'.join(xs)} (= the bar of Fig. 2f today)" for k, *_, xs in PARTS if xs}))


def percent(n, of):
    """A share as Fig. 2f prints it today: whole per cents from 10, one decimal below."""
    p = 100 * n / of
    return f'{p:.0f}%' if p >= 10 else f'{p:.1f}%'


PERCENTS = [percent(sum(LAST[k] for k in ks), VALUES) for ks in LABELS]
same('all values: the percentages Fig. 2f prints today', PERCENTS, ['58%', '3.6%', '1.7%', '36%', '0.5%'])

# From the six bars to the last one (README.md, "From the six bars to the last bar"). ONCE: the values in a part of one
# bar or more, each counted once, by what the last bar counts them as (recount.json; In another database only as one part)
ONCE = dict(RECOUNT['each_value_once_by_part_and_pooled_result'])
ONCE['in_another_database'] = ANOTHER['each_value_once_by_pooled_result']
LISTED = RECOUNT['values_by_number_of_databases_listing_their_paper']
IN_BARS = {k: sum(r[1].get(k, 0) for r in ROWS[:-1]) for k, *_ in PARTS}
TEN = LAST['in_no_database'] - ONCE['in_no_database']['all']     # in the table in no database, in the export a different number
same('same number: each value once, the last bar', ONCE['same'], {'same': LAST['same'], 'all': LAST['same']})
same('same number: the bars together', sum(int(n) * v for n, v in RECOUNT['same_number_values_by_number_of_databases_listing_it'].items()),
     IN_BARS['same'])
same('same number, other name: each value once, less those another database lists the same or different', ONCE['other_name']['other_name'],
     LAST['other_name'])
same('different number: each value once, less those another database lists the same or under another name, less ten',
     ONCE['different']['different'] - TEN, LAST['different'])
same('the ten values of FREEZE.md', TEN, 10)
same('in another database only: the bars together, its two parts in the recount',
     IN_BARS['in_another_database'], sum(sum(RECOUNT['per_database_parts'][s][p] for p in FROM_RECOUNT['in_another_database'])
                                         for s in RECOUNT['per_database_parts']))
same('in another database only: each value once, every one counted by what another database lists',
     (sorted(set(ONCE['in_another_database']) - {'all'}), sum(v for k, v in ONCE['in_another_database'].items() if k != 'all')),
     (['different', 'other_name', 'same'], ONCE['in_another_database']['all']))
same('in no database: each value once is the last bar less the ten', ONCE['in_no_database'], {'in_no_database': LAST['in_no_database'] - TEN,
                                                                                               'all': LAST['in_no_database'] - TEN})
same('papers no database lists', LISTED['0'], LAST['paper_in_no_database'])
same('the six bars together', sum(int(n) * v for n, v in LISTED.items()), sum(r[2] for r in ROWS[:-1]))
same('each value once, the papers no database lists, and the values not compared: every value', sum(LISTED.values()) + LAST['not_compared'], VALUES)
same('the parts of the six bars together', sum(IN_BARS.values()), sum(r[2] for r in ROWS[:-1]))

# ===================================================================================================== layout, mm
X_LETTER, X_TITLE = 4.0, 8.5                  # the letter and the title, as every left panel of Fig. 2
LEFT, BAR_R, RIGHT = 241 * PX, 1949 * PX, W - 4.0      # the bars' left and right ends (20.4 and 165.0), the counts' right end
NAMES_R = LEFT - 1.5                          # the row names' right end
SQ, SQ_GAP, KEY_GAP = 18 * PX, 0.6, 3.0       # a key's square (1.5 mm, as b's), its gap to the words, the gap to the next column
EDGE, OUTLINE = 0.4, 0.72                     # pt: the white edge of a fill, as today's f strip's; an open part's outline (3 pixels)
KEY_PITCH = 33 * PX                           # from the key's first line, on the title's baseline, to its second (2.8 mm)
FIRST = 71 * PX                               # the middle of the first row, below the title's (6.0 mm)
PITCH, BAR = 37 * PX, 26 * PX                 # a row's pitch (3.13 mm) and a bar's height (2.20 mm, white edge included)
GAP_ALL = 34 * PX                             # more above the last row (2.88 mm): the thin rule and the percentages
OVER = 0.75                                   # from the last bar's top up to the baseline of its percentages
AXES_H = 7 * PITCH + GAP_ALL
TOP = FIRST - PITCH / 2                       # the top of the bars' axes, below the title's middle
TICK_GAP = 3.5                                # pt from the axis line to the top of its tick labels (tick 2 + pad 1.5), as Fig. 2's
HEIGHT = TOP + AXES_H + (TICK_GAP + 0.716 * TEXT) * PT     # from the title's middle to the tick labels' baseline (32.1 mm)


def width(page, text, size=TEXT, weight='normal'):
    """A line's width in mm, as drawn."""
    prop = FontProperties(family='Arial', size=size, weight=weight)
    return page.fig.canvas.get_renderer().get_text_width_height_descent(text, prop, ismath=False)[0] / page.fig.dpi * 25.4


def caps(y, size=TEXT):
    """The baseline of a line whose capitals are centred at y (mm from the page's top)."""
    return y + 0.358 * size * PT


def put(page, texts, x, y, text, size=TEXT, weight='normal', ha='left', base=None):
    """A line of text, its capitals centred at y (or its baseline at base); kept in `texts` for the checks."""
    t = page.fig.text(x / W, 1 - (caps(y, size) if base is None else base) / page.h, text, fontsize=size, fontweight=weight, ha=ha,
                      va='baseline', color=INK)
    texts.append(t)
    return t


def box(ax, x, y, w, h, colour, per_mm=1.0, edge=EDGE):
    """A part of a bar or a key's square: x and w in ax's units across (per_mm of them in a mm), y (its top) and h in mm. A
    fill at 0.6 (the grey of Not compared opaque) inside a white edge; an OPEN colour as a white part whose outline lies
    where the fill of the others ends."""
    if colour.startswith(OPEN):
        inset = (edge / 2 + OUTLINE / 2) * PT
        ax.add_patch(Rectangle((x + inset * per_mm, y + inset), w - 2 * inset * per_mm, h - 2 * inset, facecolor='white',
                               edgecolor=colour[len(OPEN):], linewidth=OUTLINE, joinstyle='miter', zorder=2))
    else:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=colour if colour == PALE else colour + '99', edgecolor='white' if edge else 'none',
                               linewidth=edge, zorder=2))


def percent_places(page, spans):
    """Where the percentages over the last bar stand: each centred over its part (or the line between its two parts), two
    that would meet moved apart as little as it takes to keep 1.2 mm between them. spans = [(text, x0, x1)]; returns the
    centres (mm)."""
    w = [width(page, t, weight='bold') for t, _, _ in spans]
    at = [(a + b) / 2 for _, a, b in spans]
    for _ in range(50):
        moved = False
        for i in range(len(at) - 1):
            need = (w[i] + w[i + 1]) / 2 + 1.2 - (at[i + 1] - at[i])
            if need > 1e-9:
                at[i], at[i + 1], moved = at[i] - need / 2, at[i + 1] + need / 2, True
        if not moved:
            break
    for (t, a, b), c, half in zip(spans, at, (x / 2 for x in w)):
        same(f'f: {t} stands over its own part', c + half > a and c - half < b, True)
    return at


def draw(page, title_y):
    """Panel f on a page 180 mm wide, its title's capitals centred at title_y (mm from the page's top). Returns the texts
    drawn, the marks' boxes (name, x0, y0, x1, y1 in mm on the page) and the parts' places for the read-back
    ({row: (y middle, {part: (x0, x1)})}, mm)."""
    NUMBERS.clear()
    texts, marks, places = [], [], {}
    base = caps(title_y, TITLE)
    put(page, texts, X_LETTER, 0, 'f', LETTER, 'bold', base=base)
    title = 'CatLog’s values against six databases'
    put(page, texts, X_TITLE, 0, title, TITLE, 'bold', base=base)

    # the key: two lines, the first on the title's baseline, in columns, ending where the bars end
    up = 3.0
    ink = page.canvas(0, title_y - up, W, 9.0)
    cols = [max(width(page, row[c][1]) for row in KEY_ROWS if c < len(row)) for c in range(max(map(len, KEY_ROWS)))]
    key_x = BAR_R - (sum(SQ + SQ_GAP + w for w in cols) + KEY_GAP * (len(cols) - 1))
    same('f: the key stands clear of the title', key_x >= X_TITLE + width(page, title, TITLE, 'bold') + 4.0, True)
    for r, items in enumerate(KEY_ROWS):
        line = base + r * KEY_PITCH                            # the line's baseline on the page
        x = key_x
        for (_, words, colour, _, _), w in zip(items, cols):
            top = line - 0.358 * TEXT * PT - SQ / 2           # the square centred on the capitals
            box(ink, x, top - (title_y - up), SQ, SQ, colour, edge=0)
            marks.append((f'key square {words}', x, top, x + SQ, top + SQ))
            put(page, texts, x + SQ + SQ_GAP, 0, words, base=line)
            x += SQ + SQ_GAP + w + KEY_GAP
    put(page, texts, RIGHT, 0, 'Values', ha='right', base=base + KEY_PITCH)

    top = title_y + TOP
    ax = page.box(LEFT, top, BAR_R - LEFT, AXES_H)
    ax.set_xlim(0, 100)
    ax.set_ylim(AXES_H, 0)
    ax.set_yticks([])
    ticks = [0, 25, 50, 75, 100]
    ax.set_xticks(ticks)
    ax.set_xticklabels([f'{t}%' for t in ticks])
    for t in ticks:
        number('axis tick (printed)', f'{t}%', 'the axis scale (not data)')
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis='x', pad=1.5)
    ax.patch.set_visible(False)
    marks.append(('axis line', LEFT, top + AXES_H - 0.1, BAR_R, top + AXES_H + 0.1 + 2 * PT))
    mm = (BAR_R - LEFT) / 100                                  # mm per per cent
    same('f: seven rows', len(ROWS), 7)
    for i, (name, parts, total, where) in enumerate(ROWS):
        y = (i + 0.5) * PITCH + (GAP_ALL if name == ALL else 0.0)
        weight = 'bold' if name == ALL else 'normal'           # the last row in bold under a thin rule
        put(page, texts, NAMES_R, top + y, name, weight=weight, ha='right')
        put(page, texts, RIGHT, top + y, f'{total:,}', weight=weight, ha='right')
        number(f'{name}: every value (printed)' if name == ALL else f'{name}: compared values from the papers it lists (printed)', f'{total:,}',
               f'{SNAPSHOT_FILE}#export.values' if name == ALL else
               f"{OVERVIEW_FILE}#figures.S18_results_by_database[{name}].values_from_papers_it_lists (= recount.json#per_database_values)")
        x, edges = 0.0, {}
        for key, words, colour, _, _ in PARTS:
            if key not in parts:                               # a part this bar cannot have
                continue
            w = 100.0 * parts[key] / total
            if parts[key]:
                box(ax, x, y - BAR / 2, w, BAR, colour, per_mm=1 / mm)
            number(f'{name}: {words} (bar part, {w:.2f}%)', parts[key], where[key])
            edges[key] = (LEFT + x * mm, LEFT + (x + w) * mm)
            x += w
        same(f'f: {name}, the bar ends at 100%', round(x, 9), 100.0)
        marks.append((f'bar {name}', LEFT, top + y - BAR / 2, BAR_R, top + y + BAR / 2))
        places[name] = (top + y, edges)
        if name == ALL:                                        # its percentages, over its parts
            bar_top = top + y - BAR / 2
            line = bar_top - OVER
            spans = [(t, edges[ks[0]][0], edges[ks[0]][1]) if len(ks) == 1 else (t, edges[ks[0]][1], edges[ks[1]][0])
                     for t, ks in zip(PERCENTS, LABELS)]                # one part: its span; two: the line between them
            for at, (t, _, _), ks in zip(percent_places(page, spans), spans, LABELS):
                put(page, texts, at, 0, t, weight=weight, ha='center', base=line)
                number(f"{name}: {' + '.join(WORDS[k] for k in ks)}, the percentage over it (printed)", t,
                       f"{SNAPSHOT_FILE}#c.{' + c.'.join(x for p in PARTS if p[0] in ks for x in p[4])} of export.values (as Fig. 2f today)")
            above = top + y - GAP_ALL - PITCH + BAR / 2                         # the bottom of the bar above
            rule = (above + line - 0.716 * TEXT * PT) / 2                       # midway to the top of the percentages
            page.fig.add_artist(Line2D([X_LETTER / W, RIGHT / W], [1 - rule / page.h] * 2, color=PALE, linewidth=0.5, solid_capstyle='butt'))
            marks.append(('rule', X_LETTER, rule - 0.1, RIGHT, rule + 0.1))
    return texts, ax, marks, places


def check(page, texts, ax, marks, frame=None, margin=1.0):
    """Stop when two of the panel's texts overlap, when a text meets a mark, when one comes within `margin` mm of `frame`
    (the page; x0, y0, x1, y1 in mm), and when the numbers written on the art are not NUMBERS' printed ones. Returns the
    texts' extreme edges (mm)."""
    fig = page.fig
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fw, fh = fig.bbox.width, fig.bbox.height
    every = list(texts) + [t for t in ax.get_xticklabels() if t.get_text()]
    x0, y0, x1, y1 = frame or (0.0, 0.0, W, page.h)
    boxes = []
    for t in every:
        b = t.get_window_extent(renderer)
        boxes.append((t.get_text(), b.x0 / fw * W, (1 - b.y1 / fh) * page.h, b.x1 / fw * W, (1 - b.y0 / fh) * page.h))
    apart = lambda a, b, gap=0.0: a[3] + gap <= b[1] or b[3] + gap <= a[1] or a[4] + gap <= b[2] or b[4] + gap <= a[2]
    for text, a0, b0, a1, b1 in boxes:
        same(f'f: {text!r} inside the page', (a0 >= x0 + margin, b0 >= y0 + margin, a1 <= x1 - margin, b1 <= y1 - margin), (True,) * 4)
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            same(f'f: {a[0]!r} and {b[0]!r} apart', apart(a, b), True)
        for m in marks:
            same(f'f: {a[0]!r} clear of the {m[0]}', apart(a, m), True)
    drawn = sorted(t.get_text() for t in every if t.get_text().replace(',', '').replace('.', '', 1).rstrip('%').isdigit())
    rows = sorted(v if isinstance(v, str) else f'{v:,}' for _, label, v, _ in NUMBERS if label.endswith('(printed)'))
    same('f: the numbers written on the art are the printed rows of numbers.tsv, and the other way round', drawn, rows)
    return min(b[1] for b in boxes), min(b[2] for b in boxes), max(b[3] for b in boxes), max(b[4] for b in boxes)


def rgb(colour, alpha=0.6):
    """A palette colour as it lands on white, filled at alpha."""
    c = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], float)
    return alpha * c + (1 - alpha) * 255


def read_back(png, places, page_h, tolerance=1.5):
    """Read every part of every bar back off the PNG: along the row through a bar's middle, the first and last column of the
    part's colour (an open part: of its outline). Stops when one is more than `tolerance` pixels from where its number puts
    it, white edge included (0.2 pt on each side, 0.83 pixel). Returns the largest miss, in pixels."""
    a = np.asarray(Image.open(png).convert('RGB')).astype(float)
    off = a.shape[0] - page_h / PX                              # rows from the page's top: mm / PX + off
    colours = {k: rgb(GREEN, 1.0) if c.startswith(OPEN) else rgb(c, 1.0 if c == PALE else 0.6) for k, _, c, _, _ in PARTS}
    worst = 0.0
    span = slice(int(LEFT / PX) - 4, int(BAR_R / PX) + 5)        # the bars' columns, and a few beyond: no text stands there
    for name, (y, edges) in places.items():
        row = a[int(np.floor(y / PX + off)), span]
        near = {k: np.sqrt(((row - colours[k]) ** 2).sum(axis=1)) for k in edges}
        white = np.sqrt(((row - 255.0) ** 2).sum(axis=1))
        for k, (x0, x1) in edges.items():
            if x1 - x0 < 1e-9:
                continue
            rival = np.min([white] + [near[o] for o in edges if o != k], axis=0)      # white, or another part's colour
            hit = np.flatnonzero((near[k] < 12) & (near[k] < rival)) + span.start
            same(f'read back: {name}, {WORDS[k]} shows', len(hit) > 0, True)
            first, last = hit[0], hit[-1] + 1                        # pixel edges: the part's colour from first to last
            edge = EDGE / 2 * PT / PX
            miss = max(abs(first - (x0 / PX + edge)), abs(last - (x1 / PX - edge)))
            same(f'read back: {name}, {WORDS[k]} from {first} to {last} px, its number puts it at {x0 / PX:.1f} to {x1 / PX:.1f}',
                 miss <= tolerance, True)
            worst = max(worst, miss)
    return worst


def save_rgb(page, path):
    """The page as an RGB PNG, 300 dpi, as Fig. 2's."""
    buf = io.BytesIO()
    page.fig.savefig(buf, dpi=lean.DPI, facecolor='white', format='png')
    plt.close(page.fig)
    with Image.open(buf) as im:
        im.convert('RGB').save(path, dpi=(lean.DPI, lean.DPI))


# The panel alone stands on the pixel grid of the preview (build_fig2_preview.py), so that both draw it alike: its page
# has the fraction of a pixel Fig. 2's 170 mm page has, and its title stands a whole number of pixels higher than there
FIG2_TITLE_Y, FIG2_HEIGHT = 96.4, 170.0       # f's title and the page's height in Fig. 2, mm (checked by the preview)
TITLE_Y = FIG2_TITLE_Y - round((FIG2_TITLE_Y - 3.6) / PX) * PX
PAGE_H = (round((TITLE_Y + HEIGHT + 1.6) / PX) + (FIG2_HEIGHT / PX) % 1) * PX


def build(out=HERE / 'fig2f_panel.png'):
    page = Page(PAGE_H, HERE, ROOT)
    texts, ax, marks, places = draw(page, TITLE_Y)
    edges = check(page, texts, ax, marks)
    save_rgb(page, out)
    worst = read_back(out, places, PAGE_H)
    print(f'wrote {out.relative_to(ROOT)} ({W:.0f} x {PAGE_H:.1f} mm, {lean.DPI} dpi; text from {edges[0]:.1f} to {edges[2]:.1f} mm across'
          f' and {edges[1]:.1f} to {edges[3]:.1f} mm down; every part read back within {worst:.2f} px)')


if __name__ == '__main__':
    build()
    if '--numbers' in sys.argv:
        for _, label, value, source in NUMBERS:
            print(f'  {label}: {value}   [{source}]')
