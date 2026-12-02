"""Score the people's check (PLAN.md, "People's check of the judges' wrong-number calls", 27 November 2026): apply the
registered rule to each person's answers and compare with the judges' verdicts in people_check/key_owner_only.json.
  python3 -I -B run/people_check_score_20261127.py <test folder> <answers.tsv of Reviewer C> <answers.tsv of Reviewer A> <out json>
(an answers.tsv comes from run/people_check_build_20261127.py --read <returned workbook>; give '-' for one not back yet)

The rule, as registered: not printed in any of the hinted forms: not in the paper; printed with another label (Ki,
Kd, K0.5 or S0.5 with a Hill fit, Vmax, a specific activity): not this metric; printed with a unit that makes it
another number: another scale; printed with a citation beside it: credited to earlier work; otherwise: measured here.
A wrong number is one of the first three. An answer the rule cannot read (no label, a unit the unit code does not
know) is 'cannot tell' and listed, never guessed."""
import csv, json, math, re, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(HERE))
import build_basic as BB  # noqa: E402
T = BB.T
sys.path.insert(0, str(T.REPO / 'tools'))
import units  # noqa: E402

WRONG = {'not_found_in_paper', 'not_this_metric', 'measured_here_other_scale'}
RIGHT_PRIMARY = set(T.RULES[T.PRIMARY][0])
OTHER_LABEL = re.compile(r'^(k_?i|k_?d|k_?0\.?5|k_?1/2|khalf|s_?0\.?5|s_?1/2|v_?max|v\b|vm|specific|activity|rate|k_?obs|k_?app?$|ic50|ec50|k_?s\b)', re.I)


def label_metric(label):
    """The metric a printed label names: 'kcat', 'Km', 'kcat/Km', 'other', or None when blank or unreadable."""
    c = re.sub(r'[\s_,()\[\]{}]', '', str(label or '').lower()).replace('ₘ', 'm').replace('ᴍ', 'm').replace('κ', 'k')
    if not c:
        return None
    if ('kcat' in c and 'km' in c.split('kcat', 1)[1]) or 'specificityconstant' in c or 'catalyticefficiency' in c or 'kcat/k' in c:
        return 'kcat/Km'
    if c.startswith(('kcat', 'turnover')):
        return 'kcat'
    if c.startswith(('km', 'michaelis')):
        return 'Km'
    if OTHER_LABEL.match(c) or c.startswith(('vmax', 'ki', 'kd', 'k0.5', 's0.5', 'hill')):
        return 'other'
    return None


def tidy_unit(u):
    """A typed unit in a form the unit code reads: a small-capital molar M, and litres per mole per second."""
    u = str(u or '').replace('ᴍ', 'M').replace('μ', 'µ')
    u = re.sub(r'(?i)\b(?:lit(?:er|re)s?|l)\s*/\s*mol(?:e)?s?\s*/\s*s(?:ec(?:ond)?)?\b', 'M-1 s-1', u)
    u = re.sub(r'(?i)\b(?:lit(?:er|re)s?|l)\s*mol(?:e)?s?\s*(?:-1|⁻¹)\s*s(?:ec)?\s*(?:-1|⁻¹)', 'M-1 s-1', u)
    return u.strip()


def person_class(n, a):
    """The registered rule on one answer row."""
    found = str(a.get('found') or '').strip().lower()
    if found == 'no':
        return 'not_found_in_paper', ''
    if found != 'yes':
        return 'cannot_tell', 'no Yes or No'
    lm = label_metric(a.get('label'))
    if lm is None:
        return 'cannot_tell', 'label not readable: ' + str(a.get('label'))[:40]
    if lm != n['metric']:
        return 'not_this_metric', f"printed as {a.get('label')}"
    x = BB.number(str(a.get('printed_as') or '').replace('−', '-'))
    unit = tidy_unit(a.get('unit'))
    if x is None or not unit:
        return 'cannot_tell', 'no number or unit copied'
    try:
        conv, u, _ = units.normalize(n['metric'], str(a.get('printed_as')), unit)
    except Exception as e:  # noqa: BLE001
        return 'cannot_tell', f'unit not known: {unit} ({type(e).__name__})'
    if conv is None or not math.isfinite(conv):
        return 'cannot_tell', f'unit not known: {unit}'
    if abs(conv - n['value']) > 0.015 * max(abs(conv), abs(n['value'])):
        return 'measured_here_other_scale', f'{conv:g} in catalogue units'
    if str(a.get('citation') or '').strip().lower() == 'yes':
        return 'credited_to_earlier_work', ''
    return 'measured_here_at_this_scale', ''


def wilson(k, n):
    return T.wilson(k, n) if n else None


def read(path):
    if path == '-':
        return {}
    with open(path, encoding='utf-8', newline='') as f:
        return {r['id']: r for r in csv.DictReader(f, delimiter='\t')}


S = json.loads((HERE / 'people_check' / 'sample.json').read_text())
K = json.loads((HERE / 'people_check' / 'key_owner_only.json').read_text())
nums = {n['id']: n for n in S['numbers']}
person_of = {p['pmid']: p['person'] for p in S['papers']}
answers = {'Reviewer C': read(sys.argv[2]), 'Reviewer A': read(sys.argv[3])}
res = {'rule': __doc__.split('The rule, as registered: ')[1].split(' A wrong')[0], 'people': {}, 'by_source': {}, 'controls': {},
       'catlog_values_for_the_same_thing': {}, 'papers': {}, 'agreement_on_shared_papers': {}, 'cannot_tell': [], 'rows': []}
cls = defaultdict(dict)                       # number id -> person -> class
for who, A in answers.items():
    res['people'][who] = {'answered': sum(1 for a in A.values() if str(a.get('found') or '').strip())}
    for nid, a in A.items():
        if nid not in nums or not str(a.get('found') or '').strip():
            continue
        c, why = person_class(nums[nid], a)
        cls[nid][who] = c
        if c == 'cannot_tell':
            res['cannot_tell'].append({'id': nid, 'person': who, 'why': why})
by_src, ctrl, conf, pap = defaultdict(Counter), Counter(), Counter(), defaultdict(Counter)
for nid, holders in K['key'].items():
    for who, c in cls.get(nid, {}).items():
        if c == 'cannot_tell':
            continue
        for h in holders:
            judge_wrong, person_wrong = h['verdict'] in WRONG, c in WRONG
            res['rows'].append({'id': nid, 'person': who, 'source': h['source'], 'role': h['role'], 'judge': h['verdict'], 'person_class': c})
            if h['role'] == 'judged wrong (drawn)':
                by_src[h['source']]['checked'] += 1
                by_src[h['source']]['person_says_wrong'] += person_wrong
                by_src[h['source']]['same_class'] += c == h['verdict']
                pap[(nums[nid]['pmid'], h['source'])][who] |= 0
                if person_wrong:
                    pap[(nums[nid]['pmid'], h['source'])][who] = 1
            elif h['role'] == 'control: judged right':
                ctrl['checked'] += 1
                ctrl['person_says_right'] += c in RIGHT_PRIMARY
            else:
                conf['checked'] += 1
                conf['person_says_right'] += c in RIGHT_PRIMARY
for s, c in by_src.items():
    res['by_source'][s] = {**c, 'share': c['person_says_wrong'] / c['checked'], 'wilson95': wilson(c['person_says_wrong'], c['checked'])}
res['controls'] = {**ctrl, 'wilson95': wilson(ctrl['person_says_right'], ctrl['checked'])} if ctrl['checked'] else {}
res['catlog_values_for_the_same_thing'] = dict(conf)
for (p, s), d in pap.items():
    res['papers'].setdefault(s, {'drawn_and_answered': 0, 'hold_a_wrong_number_by_the_answers': 0})
    res['papers'][s]['drawn_and_answered'] += 1
    res['papers'][s]['hold_a_wrong_number_by_the_answers'] += any(d.values())
both = [nid for nid in cls if len(cls[nid]) == 2]
res['agreement_on_shared_papers'] = {'numbers_both_answered': len(both), 'same_class': sum(cls[n]['Reviewer C'] == cls[n]['Reviewer A'] for n in both),
                                     'same_wrong_or_not': sum((cls[n]['Reviewer C'] in WRONG) == (cls[n]['Reviewer A'] in WRONG) for n in both)}
Path(sys.argv[4]).write_text(json.dumps(res, indent=1, default=str) + '\n')
print(json.dumps({k: v for k, v in res.items() if k not in ('rows',)}, indent=1, default=str))
