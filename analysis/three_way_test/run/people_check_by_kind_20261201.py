"""People's check of the judges' wrong-number calls, by the kind of wrong number the judge called (added after the
result, 1 December 2026, for Fig. 3d).

The people's check is registered in PLAN.md ("People's check of the judges' wrong-number calls", 27 November 2026): two
people, told neither the source nor the judges' verdicts, looked up sampled numbers in their papers and copied whether
the paper prints each one, with the label, unit and any citation printed beside it; a rule fixed before any answer came
back classes each answer. run/people_check_score_20261127.py applied that rule and wrote people_check/result.json, which
reports the answers per source. This file groups the same answers by the kind of wrong number the judge had called.
Nothing is scored again and no rule is new: it only counts rows of people_check/result.json.

What is counted:
- every row of result.json whose role is 'judged wrong (drawn)'. A row is one person's answer on one number, for one
  value of a source that holds the number as a judged wrong number (people_check/key_owner_only.json lists every such
  value), as the registered score counts them: a number a source gives for several records gives a row for each value
  (N051 is three values of Opus 5.5), and a number on a paper both people read gives a row for each person. In these
  rows no number is held by two sources. Answers the rule could not read ('cannot tell') are not rows of result.json
  and so are not counted, as in the registered score;
- grouped by the row's 'judge' (the judge's verdict): not_found_in_paper (not in the paper), measured_here_other_scale
  (another scale), not_this_metric (another kind of value);
- a row counts as also found wrong when its 'person_class' is one of the three wrong-number classes (the registered
  rule: "A wrong number is one of the first three");
- the 95% Wilson interval of each share, with build.py's wilson() formula (z = 1.959964), checked here against the
  intervals result.json gives for each source, and written rounded to 12 decimals (so a share of 1 ends at 1, not at
  1 + 2e-16 from floating point).

Written beside the counts, to read them: the distinct numbers behind each kind's rows, the people's classes for each
kind, the rows by source, and the same counts without the rows of Opus 5.5 with CatLog's rules (Fig. 3 does not draw
that reading). The script stops if its rows do not add up, per source, to the 'checked' and 'person_says_wrong' counts
of result.json, or if its Wilson intervals differ from result.json's.

Reads only people_check/result.json (no paper, no answer sheet). Deterministic: two runs write the same bytes.
    python3 -I -B writing/research/three_way_test_20261118/run/people_check_by_kind_20261201.py
        -> writing/research/three_way_test_20261118/people_check/result_by_kind.json
"""
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]            # writing/research/three_way_test_20261118
SRC = HERE / 'people_check' / 'result.json'
OUT = HERE / 'people_check' / 'result_by_kind.json'

WRONG = ('not_found_in_paper', 'measured_here_other_scale', 'not_this_metric')   # the registered wrong-number classes
KINDS = {                                              # the judge's verdict -> the words Fig. 3 uses
    'not_found_in_paper': 'Not in the paper',
    'measured_here_other_scale': 'Another scale',
    'not_this_metric': 'Another kind of value',
}
DRAWN_ROLE = 'judged wrong (drawn)'
NOT_DRAWN_IN_FIG3 = 'Opus 5.5 with CatLog rules'      # the source name result.json uses for that reading


def wilson(k, n, z=1.959964):
    """build.py wilson(): the Wilson score interval, z = 1.959964."""
    if n == 0:
        return None
    ph = k / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def stop(what, ok):
    if not ok:
        sys.exit('stopped: ' + what)


def count(rows):
    """Per kind: rows, rows also found wrong, the share with its Wilson interval, the distinct numbers, the people's
    classes and the rows by source."""
    out = {}
    for kind, words in KINDS.items():
        rs = [r for r in rows if r['judge'] == kind]
        k = sum(r['person_class'] in WRONG for r in rs)
        by_source = {}
        for s in sorted({r['source'] for r in rs}):
            ss = [r for r in rs if r['source'] == s]
            by_source[s] = {'rows': len(ss), 'found_wrong': sum(r['person_class'] in WRONG for r in ss)}
        out[kind] = {
            'words': words,
            'rows': len(rs),
            'found_wrong': k,
            'share': k / len(rs) if rs else None,
            'wilson95': [round(v, 12) for v in wilson(k, len(rs))] if rs else None,
            'distinct_numbers': len({r['id'] for r in rs}),
            'distinct_numbers_some_person_found_wrong': len({r['id'] for r in rs if r['person_class'] in WRONG}),
            'person_class': dict(sorted(Counter(r['person_class'] for r in rs).items())),
            'by_source': by_source,
        }
    return out


raw = SRC.read_bytes()
R = json.loads(raw)
rows = [r for r in R['rows'] if r['role'] == DRAWN_ROLE]
stop('every drawn row has a judge verdict that is a wrong number', all(r['judge'] in KINDS for r in rows))

# the rows add up to the registered score's per-source counts, and the Wilson formula is the registered one
for s, c in R['by_source'].items():
    rs = [r for r in rows if r['source'] == s]
    stop(f'{s}: rows equal result.json by_source.checked', len(rs) == c['checked'])
    stop(f'{s}: rows found wrong equal result.json by_source.person_says_wrong',
         sum(r['person_class'] in WRONG for r in rs) == c['person_says_wrong'])
    stop(f'{s}: the Wilson interval equals result.json by_source.wilson95',
         [round(v, 12) for v in wilson(c['person_says_wrong'], c['checked'])] == [round(v, 12) for v in c['wilson95']])
stop('no drawn row of a source result.json does not list', {r['source'] for r in rows} <= set(R['by_source']))

kinds = count(rows)
stop('the kinds add up to every drawn row', sum(v['rows'] for v in kinds.values()) == len(rows))
without = count([r for r in rows if r['source'] != NOT_DRAWN_IN_FIG3])

res = {
    'note': ("Added after the result (1 December 2026), for Fig. 3d: the registered people's check (PLAN.md, People's "
             "check of the judges' wrong-number calls, 27 November 2026) grouped by the kind of wrong number the judge "
             "called. Counts are rows of people_check/result.json: one person's answer on one number, for one value "
             "of a source holding it as a judged wrong number. Nothing is scored again."),
    'input': {'path': 'people_check/result.json', 'sha256': hashlib.sha256(raw).hexdigest(),
              'written_by': 'run/people_check_score_20261127.py (the registered score)'},
    'rule': {'rows': f"role == '{DRAWN_ROLE}'", 'grouped_by': 'judge (the judge\'s verdict)',
             'found_wrong': 'person_class in ' + ', '.join(WRONG), 'interval': 'Wilson 95%, z = 1.959964 (build.py wilson)'},
    'kinds': kinds,
    'all_kinds': {'rows': len(rows), 'found_wrong': sum(r['person_class'] in WRONG for r in rows)},
    'without_opus_5_5_with_catlog_rules': {
        'note': 'the same counts without the rows of Opus 5.5 with CatLog\'s rules, a reading Fig. 3 does not draw',
        'kinds': without,
    },
    'checks': {
        'rows_equal_result_json_by_source_checked': True,
        'found_wrong_equal_result_json_by_source_person_says_wrong': True,
        'wilson_equals_result_json_by_source_wilson95': True,
        'kinds_add_up_to_all_drawn_rows': True,
    },
}
OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
for kind, v in kinds.items():
    lo, hi = v['wilson95']
    print(f"{v['words']}: {v['found_wrong']} of {v['rows']} rows ({v['distinct_numbers']} numbers), "
          f"{100 * v['share']:.1f}% (95% {100 * lo:.1f} to {100 * hi:.1f})")
print('wrote', OUT.relative_to(HERE.parents[2]))
