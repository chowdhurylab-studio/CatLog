"""Supplementary figure: how each value of the test on the papers people reviewed was decided, what the judges said,
and how the judges were checked (27 November 2026).

The owner, 27 November 2026, in the test's session: "keep a supplementary fig of this approach". Names as in Fig. 3:
"Opus 5.5 with CatLog's rules" and "Opus 5.5", never "plain".

- a, the order each value goes through: a value every source compared on its paper holds counts right (the two
  sides in the comparison with Opus 5.5; in the other two, all three sources wherever EnzyExtract's scope covers
  the value); in the comparison with Opus 5.5 only, a person's verdict, then the outcome the other two comparisons
  had reached for the value or an equal one; every other value goes to an agent judge with the paper, not told
  whose value it is. (Steps 1 and 3 reworded on 30 November 2026, as the legend and README.md were.)
- b, what the judges decided, per source, the test's verdicts in four groups.
- c, how the judges were checked: a second judge, people's confirmed values, and values with a known answer hidden
  among the values the Opus 5.5 judges saw. An earlier test's verdicts are checked and written to judging_numbers.tsv
  for the Methods, not drawn (30 November 2026).

Every number is read from the test's files at commit COMMIT (as build_fig3.py beside this file) and checked against the
result notes' text; the build stops (lean.same) otherwise. Two intervals the files do not give (the second judge and
the earlier test's verdicts) are Wilson intervals the build works out from the files' counts, with the formula that
reproduces the files' own Wilson intervals (checked here). PNG only until the owner's word on the art.

    python3 -I -B writing/figures/comparisons/reviewed/build_judging.py   (writes judging.png and judging_numbers.tsv)
"""
import csv
import io
import json
import math
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
FIGS = HERE.parents[1]
ROOT = HERE.parents[3]
sys.path.insert(0, str(FIGS))
import lean  # noqa: E402
from lean import AXIS, BLUE, INK, MINT, PALE, RED, same  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

COMMIT = '38860765'
FOLDER = 'writing/research/three_way_test_20261118'
# 30 Nov 2026, colour code: AGENT (Fig. 1's agents, #C8E8E0 / #4E9C8B) and PERSON (Fig. 1's people, #DFD7CE / #8A7660)
# removed, as a's four steps are all NEUTRAL: b's colours keep one meaning each (Right is mint).
NEUTRAL = ('#FFFFFF', '#666666')


def blob(rel):
    return subprocess.run(['git', '-C', str(ROOT), 'show', f'{COMMIT}:{FOLDER}/{rel}'], capture_output=True, text=True,
                          check=True, env=dict(os.environ, GIT_OPTIONAL_LOCKS='0')).stdout


def wilson(k, n, z=1.959964):                 # the test's own z (build.py, wilson), so its intervals come out exactly
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [centre - half, centre + half]


# ===================================================================================================== data
SET = json.loads(blob('run/results_set.json'))
BASIC = json.loads(blob('run_basic/results_basic.json'))
RES_MD, BASIC_MD = blob('RESULTS.md'), blob('RESULTS_BASIC.md')
RES_FLAT, BASIC_FLAT = ' '.join(RES_MD.split()), ' '.join(BASIC_MD.split())

# b: the judges' verdicts per source, in four groups (how the rules count each is in the legend)
# 30 Nov 2026, the key in plain words (the owner asked for plain labels, with no in-house terms): the labels were
# 'Misprint not corrected', 'Credited to earlier work', 'Repeat' and 'Cannot decide'.
# The same night, four groups instead of six (the owner asked again for plain words, with all the studies treated as the
# paper's own): 'Quoted from an earlier study' (tan), 'Listed twice' (slate) and 'Undecided' are one group, 'Other', in
# Undecided's pale grey; Right, Misprint kept as printed and Wrong number keep their verdicts and colours, Wrong number
# now before Other.
GROUPS = [   # (label, colour, the verdicts it holds)
    ('Right', MINT, ('measured_here_at_this_scale', 'corrected_misprint')),
    ('Misprint kept as printed', BLUE, ('as_printed_but_misprint',)),
    ('Wrong number', RED, ('measured_here_other_scale', 'not_this_metric', 'not_found_in_paper')),
    ('Other', PALE, ('credited_to_earlier_work', 'repeat_of_one_printed_value', 'cannot_decide')),
]
KNOWN = {v for _, _, vs in GROUPS for v in vs}
same('no verdict is in two groups', len(KNOWN), sum(len(vs) for _, _, vs in GROUPS))
OPUS_V = {k.split(': ', 1)[1]: v for k, v in BASIC['opus_verdicts'].items()}
same('the Opus 5.5 judges judged the Opus 5.5 reading only', all(k.startswith('plain: ') for k in BASIC['opus_verdicts']), True)
SOURCES = [   # (row label, judges, its verdicts)
    ('CatLog', 'Fable 5.2 judges', SET['verdicts']['catlog']),
    ('Opus 5.5 with CatLog’s rules', 'Fable 5.2 judges', SET['verdicts']['plain']),
    ('EnzyExtract', 'Fable 5.2 judges', SET['verdicts']['enzyextract']),
    ('Opus 5.5', 'Opus 5.5 judges', OPUS_V),
]
for name, _, v in SOURCES:
    same(f'{name}: every verdict is one the groups know', set(v) <= KNOWN, True)
same("the Opus 5.5 judges' values: their verdicts add up to the how-decided count", sum(OPUS_V.values()),
     BASIC['how_decided']['Opus judge'])
# RESULTS.md's table "Verdicts by source" prints the Fable 5.2 judges' counts; RESULTS_BASIC.md the Opus 5.5 judges'
# (under the test's own verdict names, which these checks read; the key draws the plain words of GROUPS)
NAMES = {'measured_here_at_this_scale': 'Measured here at this scale', 'measured_here_other_scale':
         'Measured here at another scale', 'not_this_metric': 'Not this metric', 'not_found_in_paper':
         'Not found in the paper', 'credited_to_earlier_work': 'Credited to earlier work', 'repeat_of_one_printed_value':
         'Repeat of one printed value', 'as_printed_but_misprint': 'As printed, but a misprint', 'corrected_misprint':
         'Misprint corrected', 'cannot_decide': 'Cannot decide'}
for verdict, label in NAMES.items():
    cells = [c.strip() for c in next(ln for ln in RES_MD.splitlines() if ln.startswith(f'| {label} |')).strip('|').split('|')]
    same(f'RESULTS.md verdicts by source: {label}', cells[1:4],
         [f"{SET['verdicts'][s].get(verdict, 0):,}" for s in ('catlog', 'plain', 'enzyextract')])
same('the four groups hold the nine verdicts RESULTS.md prints', KNOWN, set(NAMES))
same("RESULTS_BASIC.md: the Opus 5.5 judges' verdicts", f"The Opus judges' verdicts on the basic values they decided: "
     f"{OPUS_V['measured_here_at_this_scale']} measured here at this scale, {OPUS_V['credited_to_earlier_work']:,} credited "
     f"to earlier work, {OPUS_V['repeat_of_one_printed_value']:,} repeats of one printed value, "
     f"{OPUS_V['as_printed_but_misprint'] + OPUS_V['corrected_misprint']} misprints, {OPUS_V['not_found_in_paper']:,} not in "
     f"the paper, {OPUS_V['not_this_metric']} not this metric, {OPUS_V['measured_here_other_scale']} at another scale"
     in BASIC_FLAT, True)
BARS = []
for name, judges, v in SOURCES:
    parts = [sum(v.get(x, 0) for x in vs) for _, _, vs in GROUPS]
    same(f'{name}: the groups add up to its judged values', sum(parts), sum(v.values()))
    BARS.append((name, judges, parts, sum(parts)))

# c: the checks on the judges
SECOND, BROAD = SET['second_agent'], SET['broad_test_agreement']
JP, QUIZ = SET['judge_and_person']['both'], BASIC['B4_judge_quiz']
for k, n, ci in ((JP['agree'], JP['of'], JP['wilson95']), (QUIZ['known_right']['opus_agrees'], QUIZ['known_right']['values'],
                 QUIZ['known_right']['wilson95']), (QUIZ['known_wrong']['opus_agrees'], QUIZ['known_wrong']['values'],
                 QUIZ['known_wrong']['wilson95'])):
    same(f'the Wilson interval reproduces the file\'s for {k} of {n}', [round(v, 12) for v in wilson(k, n)],
         [round(v, 12) for v in ci])
CHECKS = [   # (row label, its judges, agreeing, of, interval, where the files give the interval)
    ('A second judge, same verdict', 'Fable 5.2', SECOND['same_verdict'], SECOND['values'],
     wilson(SECOND['same_verdict'], SECOND['values']), 'worked out (Wilson)'),
    ('Values people confirmed', 'Fable 5.2', JP['agree'], JP['of'], JP['wilson95'], 'judge_and_person.both.wilson95'),
    ('Values known to be right', 'Opus 5.5', QUIZ['known_right']['opus_agrees'], QUIZ['known_right']['values'],
     QUIZ['known_right']['wilson95'], 'B4_judge_quiz.known_right.wilson95'),
    ('Numbers known to be wrong', 'Opus 5.5', QUIZ['known_wrong']['opus_agrees'], QUIZ['known_wrong']['values'],
     QUIZ['known_wrong']['wilson95'], 'B4_judge_quiz.known_wrong.wilson95'),
]
# 30 Nov 2026, c no longer draws the earlier test's verdicts (the owner: all the studies are the paper's own): checked
# against RESULTS.md below and written to judging_numbers.tsv for the Methods, as before
EARLIER = ('An earlier test’s verdicts', 'Fable 5.2', BROAD['same_verdict'], BROAD['values'],
           wilson(BROAD['same_verdict'], BROAD['values']), 'worked out (Wilson)')
for text in (f"The second judge gave the same verdict on {SECOND['same_verdict']:,} of {SECOND['values']:,} values",
             f"the judges gave the broad test's verdict on {BROAD['same_verdict']} of {BROAD['values']} values",
             f"| Both | {JP['agree']:,} of {JP['of']:,} | {100 * JP['share']:.1f}% ({100 * JP['wilson95'][0]:.1f} to "
             f"{100 * JP['wilson95'][1]:.1f}) |"):
    same(f'RESULTS.md prints {text!r}', text in RES_FLAT, True)
for q in ('known_right', 'known_wrong'):
    d = QUIZ[q]
    text = (f"| {d['opus_agrees']} of {d['values']} | {100 * d['opus_agrees'] / d['values']:.1f}% "
            f"({100 * d['wilson95'][0]:.1f} to {100 * d['wilson95'][1]:.1f}) |")
    same(f'RESULTS_BASIC.md prints {text!r}', text in BASIC_FLAT, True)

# ===================================================================================================== the page, mm
H = 84.0
pg = lean.Page(H, HERE, ROOT)

# a: four steps in the order they apply
pg.title('a', 1.5, 3.6, 'How each value was decided')
# Steps 1 and 3 reworded in the final read of 30 November 2026 to match the legend after the rebuild's numbers check
# (writing/manuscript/results/test_rebuild.check.md, findings 1 and 2): every source compared on a paper must hold the
# value (all three where EnzyExtract's scope covers it), and 82 of the 3,481 carried values were agreements, not verdicts.
STEPS = [('Every source holds it', 'counted right', NEUTRAL),
         ('A person decided it', 'Opus 5.5 only', NEUTRAL),                      # 30 Nov 2026, colour code: was PERSON
         ('Already decided', 'Opus 5.5 only', NEUTRAL),
         ('A judge reads the paper', 'an agent not told the source', NEUTRAL)]   # 30 Nov 2026, colour code: was AGENT
AX0, AX1, AGAP, AY, AH = 2.0, 178.0, 7.0, 8.0, 9.0
BW = (AX1 - AX0 - AGAP * (len(STEPS) - 1)) / len(STEPS)
cv = pg.canvas(0, AY - 1.0, lean.W, AH + 2.0)
for i, (name, sub, (fill, edge)) in enumerate(STEPS):
    x = AX0 + i * (BW + AGAP)
    cv.add_patch(FancyBboxPatch((x, 1.0), BW, AH, boxstyle='round,pad=0,rounding_size=0.56', facecolor=fill,
                                edgecolor=edge, linewidth=0.5))
    pg.text(x + BW / 2, AY + AH / 2 - 1.55, name, ha='center', fontsize=6.5, fontweight='bold')
    pg.text(x + BW / 2, AY + AH / 2 + 1.85, sub, ha='center', fontsize=6.0)
    if i:
        cv.annotate('', xy=(x - 0.4, 1.0 + AH / 2), xytext=(x - AGAP + 0.4, 1.0 + AH / 2),
                    arrowprops=dict(arrowstyle='-|>', color=INK, linewidth=0.6, mutation_scale=6, shrinkA=0, shrinkB=0))

# b: what the judges decided, per source
BT, BROW = 36.0, 9.5
LAB_B, BX0, BW_B, BLIM = 33.0, 35.0, 52.0, (0, 7000)
pg.title('b', 1.5, 24.5, 'What the judges decided')
KX, KY = 2.0, 29.5
# 30 Nov 2026, four groups: the key is one row (it was three columns of two), spanning the bars' width from KX to the x
# axis's right end with equal gaps between its entries (checked in check_texts).
KFONT = FontProperties(family='Arial', size=6.0)
KENT = [3.6 + pg.fig.canvas.get_renderer().get_text_width_height_descent(g[0], KFONT, ismath=False)[0] / lean.DPI * 25.4
        for g in GROUPS]     # swatch and space, then the label
KGAP = (BX0 + BW_B - KX - sum(KENT)) / (len(GROUPS) - 1)
same(f'the key fits one row ({KGAP:.2f} mm between entries)', KGAP >= 3.0, True)
kv = pg.canvas(0, KY - 1.2, 100.0, 3.0)
for j, (label, colour, _) in enumerate(GROUPS):
    x = KX + sum(KENT[:j]) + j * KGAP
    kv.add_patch(Rectangle((x, 0.1), 2.6, 2.0, facecolor=colour + '99', edgecolor=colour, linewidth=0.5))
    pg.text(x + 3.6, KY, label, fontsize=6.0)
ax_b = pg.rows(BX0, BT, BW_B, BROW * len(BARS), len(BARS), BLIM, [0, 2000, 4000, 6000], xlabel='Values judged',
               labels=['0', '2,000', '4,000', '6,000'])
# 30 Nov 2026, no vertical gridlines (the owner): lean.rows draws a light line at every x tick (0, 2,000, 4,000, 6,000);
# turned off here, not in lean.py, which other builds use. The x axis line and its ticks stay; the bars' own left edges
# mark zero, as the panel has no left axis line.
ax_b.grid(False, axis='x')
# 30 Nov 2026, the art names no judging model (the owner asked that the judging models be named once, in the Methods,
# not in the art): the line under each row label naming its judges went, in b and in c, and each label is one line
# centred on its row; the judges stay in judging_numbers.tsv.
for i, (name, _, parts, total) in enumerate(BARS):
    left = 0
    for (label, colour, _), v in zip(GROUPS, parts):
        if v:
            ax_b.barh(i, v, left=left, height=3.6 / BROW, color=colour + '99', edgecolor=colour, linewidth=0.5, zorder=2)
        left += v
    ax_b.text(total + 120, i, f'{total:,}', va='center', ha='left', fontsize=6.5, color=INK)
    pg.text(LAB_B, BT + BROW * (i + 0.5), name, ha='right', fontsize=6.5)

# c: checks on the judges
# 30 Nov 2026, four rows (the earlier test's verdicts are not drawn) in the panel's height of five rows, 38 mm, so the
# rows are 9.5 mm apart and level with b's bars; the axis is unchanged
CT, CH = 36.0, 38.0
CROW = CH / len(CHECKS)
pg.title('c', 103.0, 24.5, 'Checks on the judges')
LAB_C, CX0, CW, CLIM = 140.0, 142.0, 20.0, (0.75, 1.0)
ax_c = pg.rows(CX0, CT, CW, CH, len(CHECKS), CLIM, [0.8, 0.9, 1.0], xlabel='Share agreeing',
               labels=['0.8', '0.9', '1.0'])
ax_c.grid(False, axis='x')   # 30 Nov 2026, no vertical gridlines (the owner): the lines at 0.8, 0.9 and 1.0 go, as in b
for i, (name, _, k, n, ci, _) in enumerate(CHECKS):
    lean.mark(ax_c, k / n, i, dict(color=INK, marker='o', size=3.6), lo=ci[0], hi=ci[1])
    yc = CT + CROW * (i + 0.5)
    pg.text(LAB_C, yc, name, ha='right', fontsize=6.5)     # one line, no judging model (as in b)
    pg.text(CX0 + CW + 1.6, yc, f'{k:,} of {n:,}', fontsize=6.0)


# ===================================================================================================== checks, outputs
def check_texts(page):
    page.fig.canvas.draw()
    rend = page.fig.canvas.get_renderer()
    px = lean.DPI / 25.4
    texts = [t for t in page.fig.findobj(lean.plt.Text) if t.get_text().strip() and t.get_visible()
             and (t.axes is None or t.axes.axison)]
    boxes = [(t.get_text(), t.get_window_extent(rend)) for t in texts]
    banned = [s for s, _ in boxes for w in ('plain', 'held', 'basic', 'arm ', 'registered', 'first run', 'ultracode',
                                            'fable', 'opus 5.5 judges', 'earlier', 'quoted', 'listed') if w in s.lower()]
    same('no drawn text uses a word the owner ruled out (plain, held-out, basic, arm, registered, first run; since 30 '
         'November 2026 earlier, quoted, listed) or names a judging model', banned, [])
    for s, b in boxes:
        if b.x0 < px or b.y0 < px or b.x1 > page.fig.bbox.x1 - px or b.y1 > page.fig.bbox.y1 - px:
            raise SystemExit(f'text leaves the page: {s!r}')
    for i, (s, a) in enumerate(boxes):
        for t, b in boxes[i + 1:]:
            if a.x0 < b.x1 and b.x0 < a.x1 and a.y0 < b.y1 and b.y0 < a.y1:
                raise SystemExit(f'texts overlap: {s!r} and {t!r}')
    for name, *_ in STEPS:                     # a step's name fits in its box
        t = next(x for x in texts if x.get_text() == name)
        same(f'"{name}" fits its box', t.get_window_extent(rend).width / px < BW - 2.0, True)
    # b's key as drawn, one row: the gaps between its entries (a label's end to the next swatch) are equal, and the
    # last label ends at the x axis's right end
    keys = [next(x for x in texts if x.get_text() == g[0]).get_window_extent(rend) for g in GROUPS]
    gaps = [keys[j + 1].x0 / px - 3.6 - keys[j].x1 / px for j in range(len(keys) - 1)]
    same(f'the key: equal gaps between its entries ({", ".join(f"{g:.2f}" for g in gaps)} mm)',
         max(gaps) - min(gaps) < 0.05, True)
    same(f"the key: it ends at the x axis's right end ({keys[-1].x1 / px:.2f} and {BX0 + BW_B:.2f} mm)",
         abs(keys[-1].x1 / px - (BX0 + BW_B)) < 0.05, True)
    same('the key: one row', len({round(b.y0, 2) for b in keys}), 1)


check_texts(pg)
buf = io.StringIO()
out = csv.writer(buf, delimiter='\t', lineterminator='\n')
out.writerow(['panel', 'row', 'what', 'value', 'source'])
for name, judges, parts, total in BARS:
    src = 'run_basic/results_basic.json#opus_verdicts' if judges.startswith('Opus') else 'run/results_set.json#verdicts'
    for (label, _, vs), v in zip(GROUPS, parts):
        out.writerow(['b', name, f'{label} ({" + ".join(vs)})', v, src])
    out.writerow(['b', name, f'values judged, {judges}', total, src])
for panel, (name, judges, k, n, ci, where) in [('c', c) for c in CHECKS] + [('methods (not drawn)', EARLIER)]:
    out.writerow([panel, name, f'{judges}: agreeing, of, share, 95% interval ({where})', f'{k} of {n}',
                  f'{k / n:.4f} ({ci[0]:.4f} to {ci[1]:.4f})'])
for step, v in BASIC['how_decided'].items():
    out.writerow(['legend', 'Opus 5.5', f'how decided: {step}', v, 'run_basic/results_basic.json#how_decided'])
(HERE / 'judging_numbers.tsv').write_text(buf.getvalue())
pg.save('judging.png')
