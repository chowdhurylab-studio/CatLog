#!/usr/bin/env python3
"""The basic-prompt arm of the three-way test (PLAN.md, "The basic-prompt arm", registered 24 November 2026).

  python3 -I -B build_basic.py jobs <keydir> [--pilot | --left-out]   lay down the census papers (or the 5 pilot papers, or
      the 102 papers left out of the census) and write <keydir>/basic_jobs.json
  python3 -I -B build_basic.py values <keydir>      the kept raw outputs (<keydir>/plain_raw/) to values (<keydir>/plain/)
  python3 -I -B build_basic.py decide <keydir>      decide each value (PLAN.md), write the Opus judges' tasks and jobs_opus.json
  python3 -I -B build_basic.py score <keydir>       the basic arm's endpoints -> <keydir>/results_basic.json

The papers and folders are the first plain arm's (build.lay_down with plain=True); only the prompt changes. The rows-to-
values reader is the registered one: long rows (one metric each) and wide rows (kcat, Km and kcat/Km columns) are both
read, metric and key names by the synonyms below, a number is the row's number or the leading number of a string (a ±
part dropped), a stated unit other than the one asked is converted when CatLog's unit code knows it (tools/units.py),
else the number is taken as written; rows with no positive number are left out and counted, and a Km over a mass
concentration is left out, as in the first plain arm."""
import hashlib, json, math, re, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_sessions as RS  # noqa: E402

T = RS.build()
PROMPT = HERE / 'basic_prompt.txt'
PROMPT_SHA = '0dea74f294789ade3ca8116bc49a0b51397d9f33ceeb9ed213457f174630cadb'
RUNB = hashlib.sha256(b'three_way_test_20261118:basic').hexdigest()[:6]
ASKED = {'kcat': 's^-1', 'Km': 'mM', 'kcat/Km': 'mM^-1 s^-1'}


def census():
    """The 1,155 papers with a first plain reading, in arms.json order (PLAN.md)."""
    return [p for p in T.SET['papers'] if (HERE / 'run' / 'plain' / f'{p}.json').exists()]


def left_out():
    """The 102 papers of the set with no first plain reading (refused): one try each after the census, reported apart
    from the score (the owner, 27 November: "ok finish the 1155 first then try the 102")."""
    c = set(census())
    return [p for p in T.SET['papers'] if p not in c]


def cmd_jobs(keydir, pilot=False, left=False):
    keydir = Path(keydir).resolve()
    RS.use_roots(keydir)
    assert hashlib.sha256(PROMPT.read_bytes()).hexdigest() == PROMPT_SHA, 'basic_prompt.txt is not the registered prompt'
    pmids = list(T.ARMS['pilot']['papers']) if pilot else (left_out() if left else census())   # the pilot: the 5 papers outside the set
    T.no_locked(pmids)
    root = RS.PLAIN_ROOT
    if keydir.is_relative_to(root.resolve()):
        sys.exit("the jobs must not sit under the sessions' folder")
    lib, prompt = T.library(), PROMPT.read_text()
    jf = keydir / 'basic_jobs.json'
    jobs = json.loads(jf.read_text())['jobs'] if jf.exists() else []
    have = {j['pmid'] for j in jobs}
    for p in pmids:
        d = root / 'papers' / p
        T.lay_down(d, p, lib, plain=True)
        if p in have:
            continue
        o = d / f'{p}.json'            # in its own folder: no shared output folder (the pilot, 24 November)
        text = prompt.replace('{OUT}', str(o))
        assert '{' not in text, 'a placeholder left unfilled'
        jobs.append({'pmid': p, 'label': f'basic:{p}', 'cwd': str(d), 'out': str(o), 'run': RUNB, 'prompt': text})
    keydir.mkdir(parents=True, exist_ok=True)
    jf.write_text(json.dumps({'root': str(root), 'run': RUNB, 'jobs': jobs}, indent=1, ensure_ascii=False))
    print(len(jobs), 'basic jobs in', jf)


# ----------------------------------------------------------------------------------------------- rows to values
LABELS = {'enzyme': ('enzyme', 'enzyme_name', 'enzymename', 'protein', 'protein_name', 'enzyme_or_protein'),
          'organism': ('organism', 'species', 'source_organism', 'organism_name', 'source'),
          'variant': ('variant', 'mutant', 'mutation', 'mutations', 'enzyme_variant', 'form', 'variant_or_mutant'),
          'substrate': ('substrate', 'substrate_name', 'substrates'),
          'pH': ('ph', 'p_h'),
          'temperature_C': ('temperature', 'temperature_c', 'temperature_celsius', 'temp', 'temp_c', 'temperature_degc', 't_c')}
METRIC_KEYS = ('metric', 'parameter', 'kinetic_parameter', 'constant', 'type', 'name', 'quantity', 'kinetic_constant', 'measure')
VALUE_KEYS = ('value', 'val', 'number', 'magnitude', 'value_converted', 'converted_value')
UNIT_KEYS = ('unit', 'units', 'value_unit')


def canon(s):
    return re.sub(r'[^a-z0-9/]', '', str(s).lower().replace('µ', 'u').replace('μ', 'u'))


NOT_A_VALUE = {'error', 'err', 'errors', 'se', 'sd', 'sem', 'std', 'stdev', 'stddev', 'stderr', 'uncertainty', 'ci', 'ci95',
               'pm', 'plusminus', 'sigma', 'confidence', 'lower', 'upper', 'lo', 'hi', 'note', 'notes', 'source', 'raw', 'text',
               'reported', 'as', 'printed', 'original', 'comment', 'unit', 'units', 'flag', 'type'}


def metric_of(name):
    """kcat, Km or kcat/Km from a metric or column name, else None. An error, note or unit column is no value (24
    November: the pilot's outputs put kcat_SE_s-1 and km_error_mM beside the values)."""
    c = canon(name)
    if not c:
        return None
    if set(re.split(r'[^a-z0-9]+', str(name).lower())) & NOT_A_VALUE:
        return None
    if re.search(r'plus[\s_\-]*minus|\bstd[\s_\-]*dev', str(name), re.I):     # 'km_plus_minus_mM' (25 November); not 's_minus_1'
        return None
    if ('kcat' in c and 'km' in c.split('kcat', 1)[1]) or 'specificityconstant' in c or 'catalyticefficiency' in c:
        return 'kcat/Km'
    if c.startswith('kcat') or 'turnover' in c:
        return 'kcat'
    if c.startswith('km') or 'michaelis' in c:
        return 'Km'
    return None


MARK_TOKENS = {'calculated', 'calc', 'calculation', 'computed', 'derived', 'estimated', 'estimate', 'relative', 'ratio', 'fold',
               'normalized', 'normalised', 'max'}
BOUND_KEYS = {'relation', 'qualifier', 'sign', 'operator', 'bound', 'limit', 'modifier', 'inequality', 'prefix', 'comparator'}
BOUNDS = {'<', '>', '<=', '>=', '\u2264', '\u2265', 'less than', 'greater than', 'upper limit', 'lower limit'}
SAID_KEYS = {'basis', 'origin', 'derivation', 'provenance', 'source', 'reported'}
SAID = re.compile(r'(?<!not )(?<!not_)(calculat(?!ed with)|comput|deriv|estimat|from[_ ](?:reported[_ ])?v_?max|\bratio|relative)|^not[_ ]reported', re.I)


def tokens(name):
    return set(re.findall(r'[a-z]+', re.sub(r'([a-z])([A-Z])', r'\1_\2', str(name)).lower()))


def metric_base(name):
    """The metric a column belongs to, value column or not ('kcat_km_origin' belongs to kcat/Km)."""
    c = canon(name)
    if ('kcat' in c and 'km' in c.split('kcat', 1)[1]) or 'specificityconstant' in c or 'catalyticefficiency' in c:
        return 'kcat/Km'
    return 'kcat' if c.startswith('kcat') or 'turnover' in c else ('Km' if c.startswith('km') or 'michaelis' in c else None)


def mark_of(r, key, m, inner=None):
    """Why the reading itself marks this number as not a printed value (PLAN.md, 25 November), else ''. 'Apparent' is no
    mark: papers print apparent constants."""
    if tokens(key) & MARK_TOKENS:
        return 'named'
    for k, v in [(k, v) for k, v in r.items() if k != key and metric_base(k) == m] + list((inner or {}).items()):
        tk = tokens(k)
        if v is True and tk & MARK_TOKENS:
            return 'flagged'
        if v is False and tk & {'reported', 'printed', 'stated'}:
            return 'flagged'
        if isinstance(v, str):
            s = v.strip()
            if s.lower() in BOUNDS and tk & BOUND_KEYS:
                return 'bound'
            if tk & SAID_KEYS and SAID.search(s):
                return 'said'
    return ''


METRIC_HEAD = re.compile(r'^\s*(k[\s_]*cat[\s_]*(?:/|_over_|_per_|_)?[\s_]*k[\s_]*m(?![a-z])|k[\s_]*cat|k[\s_]*m(?![a-z]))', re.I)


def unit_in(name):
    """A unit written into a column name ('Km_uM', 'kcat (min-1)', 'kcat_per_s', 'kcat_km_per_mM_per_s'), else ''."""
    rest = METRIC_HEAD.sub('', str(name), count=1)
    rest = re.sub(r'(?i)(?:^|[_\s])per[_\s]+([a-zµμ]+)', r' \1^-1', rest)
    rest = re.sub(r'[\(\)\[\]]', ' ', rest).replace('_', ' ').strip(' -_')
    return rest if re.search(r'[a-zA-Zµμ]', rest) and metric_of(rest) is None else ''


NOT_PREFIX = NOT_A_VALUE | {'vmax', 'v', 'relative', 'rel', 'log', 'ln', 'hill', 'percent', 'pct', 'fold', 'delta', 'single',
                            'wt', 'wild', 'ref', 'reference', 'control'}   # another row's value, or another quantity


def prefixed(name):
    """A metric name after leading words ('b_kcat_per_s', 'derived_kcat_app_per_s'): (metric, the name from the metric
    on), else (None, None). Not when a leading word makes it the printed form of a value or another quantity
    ('reported_kcat', 'printed_Km_uM', 'Vmax_over_Km', 'relative_kcat_percent'). Added 27 November, before any value
    was decided: the lists missed these names (PLAN.md)."""
    parts = [x for x in re.split(r'[_\s]+', str(name)) if x]
    for i in range(1, len(parts)):
        m = metric_of('_'.join(parts[i:]))
        if m:
            return (None, None) if {x.lower() for x in parts[:i]} & NOT_PREFIX else (m, '_'.join(parts[i:]))
    return None, None


NUM_RX = re.compile(r'^\s*([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)(?:\s*(?:[x×]|\*)\s*10\s*\^?\s*\(?\s*([-+−]?\d+)\s*\)?)?')


def number(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v) if math.isfinite(v) else None
    m = NUM_RX.match(str(v).replace(',', ''))
    if not m:
        return None
    x = float(m.group(1))
    if m.group(2):
        x *= 10 ** int(m.group(2).replace('−', '-'))
    return x


def rows_of(d):
    if isinstance(d, list):
        return d
    if isinstance(d, dict):
        return next((v for v in d.values() if isinstance(v, list)), [])
    return []


def get(r, keys):
    low = {canon(k).replace('/', ''): k for k in r}
    for k in keys:
        if canon(k).replace('/', '') in low:
            return r[low[canon(k).replace('/', '')]]
    return None


def values_of(d, units):
    """Raw output -> rows in the first plain arm's shape, and the counts of what was left out and why."""
    out, left, keys_seen = [], Counter(), Counter()
    for r in rows_of(d):
        if not isinstance(r, dict):
            left['not an object'] += 1
            continue
        keys_seen.update(r.keys())
        labels = {f: get(r, ks) for f, ks in LABELS.items()}
        cand = []
        mk = get(r, METRIC_KEYS)
        if mk is not None and metric_of(mk):                       # a long row
            cand.append((metric_of(mk), get(r, VALUE_KEYS), str(get(r, UNIT_KEYS) or ''), mark_of(r, str(mk), metric_of(mk), {k: v for k, v in r.items() if tokens(k) & (MARK_TOKENS | BOUND_KEYS)})))
        else:                                                      # a wide row
            for k, v in r.items():
                m, rest = metric_of(k), k
                if not m:
                    m, rest = prefixed(k)
                if m and not isinstance(v, (dict, list)):
                    unit_key = next((kk for kk in r if canon(kk) in (canon(k) + 'unit', canon(k) + 'units')), None)
                    cand.append((m, v, str(r[unit_key]) if unit_key else unit_in(rest), mark_of(r, k, m)))
                elif m and isinstance(v, dict):                    # {"kcat": {"value": .., "unit": ..}}
                    cand.append((m, get(v, VALUE_KEYS), str(get(v, UNIT_KEYS) or ''), mark_of(r, k, m, v)))
        if not cand:
            left['no metric'] += 1
            continue
        for m, v, unit, mark in cand:
            x = number(v)
            if x is None or x <= 0:
                left['no usable value'] += 1
                continue
            raw_unit = unit.strip() or ASKED[m]
            val = x
            if unit.strip() and canon(unit) != canon(ASKED[m]):
                try:
                    conv, u, _ = units.normalize(m, str(v if isinstance(v, str) else x), unit)
                    if u in units.MASS_UNIT.values():
                        left['printed over a mass concentration'] += 1
                        continue
                    if conv is not None and math.isfinite(conv) and conv > 0:
                        val = float(conv)
                except Exception:  # noqa: BLE001   an unknown unit: the number as written
                    pass
            row = {'metric': m, 'value': val, 'raw_value': str(v), 'raw_unit': raw_unit, 'cosubstrate': '', 'conditions': '', 'location': '', 'self_marked': mark}
            for f in LABELS:
                lv = labels[f]
                row[f] = (number(lv) if f in ('pH', 'temperature_C') else str(lv or '')) if lv is not None else (None if f in ('pH', 'temperature_C') else '')
            out.append(row)
    return out, left, keys_seen


def cmd_values(keydir):
    keydir = Path(keydir).resolve()
    sys.path.insert(0, str(T.REPO / 'tools'))
    import units
    raw, dst = keydir / 'plain_raw', keydir / 'plain'
    dst.mkdir(exist_ok=True)
    tot, keys = Counter(), Counter()
    for f in sorted(raw.glob('*.json')):
        rows, left, seen = values_of(json.loads(f.read_text()), units)
        keys.update(seen)
        tot['papers'] += 1
        tot['rows kept'] += len(rows)
        tot.update(f"self-marked: {r['self_marked']}" for r in rows if r['self_marked'])
        tot.update({f'left out: {k}': v for k, v in left.items()})
        (dst / f.name).write_text(json.dumps({'pmid': f.stem, 'rows': rows, 'left_out': dict(left)}, indent=1, ensure_ascii=False))
    (keydir / 'values_report.json').write_text(json.dumps({'counts': dict(tot), 'keys_seen': dict(keys.most_common())}, indent=1) + '\n')
    print(dict(tot))
    print('keys seen:', dict(keys.most_common(40)))



# ----------------------------------------------------------------------------------------------- deciding each value
NOT_CARRIED = ('repeat_of_one_printed_value', 'cannot_decide')


def first_dir(keydir):
    """The first run a basic run carries verdicts from: the census's, or the pilot's for the pilot."""
    return HERE / ('pilot' if 'pilot' in Path(keydir).name else 'run')


def papers_of(keydir):
    keydir = Path(keydir)
    base = list(T.ARMS['pilot']['papers']) if 'pilot' in keydir.name else census()
    return [p for p in base if (keydir / 'plain' / f'{p}.json').exists()]


def first_run(p, allv, K1, fdir):
    """The first run's readings, flags and verdicts for one paper."""
    R1, _ = T.readings(p, allv, fdir)
    k1 = K1[p]
    V = T.read_checks(fdir / 'judged' / p, k1['parts']) if k1['parts'] else {}
    flag1 = {s: set(v) for s, v in k1['flags'].items()}
    J1 = {s: {} for s in R1}
    for i, (s, k) in k1['index'].items():
        if k in flag1[s]:
            J1[s][k] = ((V or {}).get(i) or {}).get('verdict', 'cannot_decide')
    return R1, k1, flag1, J1


def cmd_decide(keydir):
    """PLAN.md, "Deciding each value": 1 agreement, 2 a person's verdict, 3 a verdict carried from the first run, 4 an
    Opus judge; and the seeded 300 person-decided values put to the Opus judges unmarked. Writes key_basic.json, the
    judges' tasks and jobs_opus.json."""
    import random
    keydir = Path(keydir).resolve()
    RS.use_roots(keydir)
    T.check_prompts()
    fdir = first_dir(keydir)
    allv, lib = T.values(), T.library()
    K1 = json.loads((fdir / 'key.json').read_text())
    papers = papers_of(keydir)
    decided, _ = T.people(papers, allv)
    per, known_right, known_wrong, steps = {}, [], [], Counter()
    for p in papers:
        R1, k1, flag1, J1 = first_run(p, allv, K1, fdir)
        R2 = {'catlog': R1['catlog'], 'plain': T.readings(p, allv, keydir)[0]['plain'], 'enzyextract': R1['enzyextract']}
        x2 = T.compare(R2['catlog'], R2['plain'], [], None, False)
        fl = {s: set(x2['flags'][s]) for s in ('catlog', 'plain')}
        D = {}
        for (s, k), (verdict, _) in T.person_of(p, R2, decided).items():          # 2. a person decided it
            if s in fl and k in fl[s]:
                D[(s, k)] = (T.PERSON_AS[verdict], 'person')
        known_right += [(p, 'catlog', k) for (s, k), _ in T.person_of(p, R1, decided).items()     # check 1: people confirmed, Fable judged
                        if s == 'catlog' and k in flag1['catlog'] and J1['catlog'].get(k) not in NOT_CARRIED]
        rows = json.loads((keydir / 'plain' / f'{p}.json').read_text())['rows']
        marked = {k for k, v in enumerate(R2['plain']) if rows[int(v['id'][1:])].get('self_marked')}
        for k, v in enumerate(R2['plain']):      # a number the reading marks < or > is a limit it reports, no value: left out (the owner, 25 November)
            if k in fl['plain'] and ('plain', k) not in D and rows[int(v['id'][1:])].get('self_marked') == 'bound':
                D[('plain', k)] = ('cannot_decide', 'a limit (< or >): left out')
        agreed1 = {a for a, _ in k1['pairs_cp']}
        for k in sorted(fl['catlog']):                                            # 3. carried: CatLog's own value
            if ('catlog', k) in D:
                continue
            if k in flag1['catlog']:
                D[('catlog', k)] = (J1['catlog'][k], 'carried: its own verdict in the first run')
            elif k in agreed1:
                D[('catlog', k)] = (T.RIGHT, 'carried: agreed with the first plain reading')
        pool = [(R1[s][k]['metric'], R1[s][k]['value'], J1[s][k]) for s in R1 for k in sorted(flag1.get(s, ()))
                if J1[s].get(k) not in NOT_CARRIED]
        rest = [k for k in sorted(fl['plain']) if ('plain', k) not in D]           # 3. carried: a basic value judged before
        M = [k for k in rest if k in marked]                                       # the reading marks these itself (the score beside)
        for i, j in T.held_pairs([(m, v) for m, v, _ in pool], [(R2['plain'][k]['metric'], R2['plain'][k]['value']) for k in rest]):
            D[('plain', rest[j])] = (pool[i][2], 'carried: a value judged in the first run')
        known_wrong += [(p, 'plain', k) for (s, k), (v, how) in D.items() if s == 'plain' and how.startswith('carried') and v in T.WRONG_NUMBER]
        judge = sorted((s, k) for s in fl for k in fl[s] if (s, k) not in D)    # 4. the Opus judge
        per[p] = (R2, x2, fl, D, judge, M)
        steps['agreed pairs'] += len(x2['pairs_cp'])
        steps.update(how for _, how in D.values())
        steps['to the Opus judge'] += len(judge)
    quiz = lambda pool, seed: set(random.Random(seed).sample(sorted(set(pool)), min(150, len(set(pool)))))  # noqa: E731
    chk_right, chk_wrong = quiz(known_right, 'basic:known-right'), quiz(known_wrong, 'basic:known-wrong')
    cal = chk_right | chk_wrong                  # 300 values with a known answer, unmarked among the judges' values
    prompt = (HERE / 'judge_prompt_two.md').read_text()
    key, jobs = {}, []
    for p in papers:
        R2, x2, fl, D, judge, M = per[p]
        ask = set(judge) | {(s, k) for (pp, s, k) in cal if pp == p}
        srcs = ['catlog', 'plain']
        random.Random(f'basic:{p}').shuffle(srcs)
        lists, index = {}, {}
        for L, s in zip('AB', srcs):
            lists[L] = [{'id': f'{L}{k}', 'judge': (s, k) in ask, **T.shown(v, s)} for k, v in enumerate(R2[s])]
            index.update({f'{L}{k}': [s, k] for k in range(len(R2[s]))})
        to_judge = [y['id'] for L in 'AB' for y in lists[L] if y['judge']]
        parts = [to_judge[i:i + T.CHUNK] for i in range(0, len(to_judge), T.CHUNK)]
        names = [('task.json', 'check1.json')] if len(parts) <= 1 else [(f'task_{n}.json', f'check1_{n}.json') for n in range(1, len(parts) + 1)]
        key[p] = {'order': dict(zip('AB', srcs)), 'index': index, 'pairs_cp': x2['pairs_cp'], 'flags': {s: sorted(fl[s]) for s in fl},
                  'decided': {f'{s}:{k}': list(v) for (s, k), v in sorted(D.items())},
                  'marked': [f'plain:{k}' for k in M], 'known_right': sorted(f'{s}:{k}' for (pp, s, k) in chk_right if pp == p),
                  'known_wrong': sorted(f'{s}:{k}' for (pp, s, k) in chk_wrong if pp == p),
                  'parts': [list(n) for n in names] if to_judge else []}
        if not to_judge:
            continue
        dd = RS.JUDGE_ROOT / p
        T.lay_down(dd, p, lib, plain=False)
        for (tname, cname), part in zip(names, parts):
            want = set(part)
            task = {'pmid': p, 'units': 'kcat s^-1, Km mM, kcat/Km mM^-1 s^-1',
                    **{f'reading_{L}': [{**y, 'judge': y['id'] in want} for y in lists[L]] for L in 'AB'}}
            (dd / tname).write_text(json.dumps(task, indent=1, ensure_ascii=False))
            jobs.append({'pmid': p, 'label': f'check:{p}' + (f'#{tname[5:-5]}' if tname != 'task.json' else ''), 'check': cname,
                         'prompt': prompt.replace('{D}', str(RS.JUDGE_ROOT)).replace('{P}', p).replace('task.json', tname).replace('check1.json', cname)})
    (keydir / 'key_basic.json').write_text(json.dumps(key, indent=1))
    (keydir / 'jobs_opus.json').write_text(json.dumps({'outdir': str(RS.JUDGE_ROOT), 'jobs': jobs}, indent=1, ensure_ascii=False))
    rep = {'papers': len(papers), 'steps': dict(steps), 'known_right': len(chk_right), 'known_wrong': len(chk_wrong), 'judge_sessions': len(jobs),
           'papers_with_a_judge': len({j['pmid'] for j in jobs})}
    (keydir / 'decide_report.json').write_text(json.dumps(rep, indent=1) + '\n')
    print(json.dumps(rep, indent=1))


# ----------------------------------------------------------------------------------------------- score
def cmd_score(keydir):
    """PLAN.md, the basic arm's endpoints B1-B4 and the secondary ones, with the registered scorer's functions."""
    keydir = Path(keydir).resolve()
    key = json.loads((keydir / 'key_basic.json').read_text())
    allv = T.values()
    P, PL, missing, how_n, tally, quiz = {}, {}, {}, Counter(), Counter(), Counter()
    right = T.RULES[T.PRIMARY][0]
    for p, k in key.items():
        R2 = {'catlog': allv[p]['catlog'], 'plain': T.readings(p, allv, keydir)[0]['plain'], 'enzyextract': allv[p]['enzyextract']}
        V = T.read_checks(keydir / 'judged' / p, k['parts']) if k['parts'] else {}
        if V is None:
            missing[p] = 'no verdict file'
            continue
        J = {'catlog': {}, 'plain': {}, 'enzyextract': {}}
        for sk, (v, how) in k['decided'].items():
            s, kk = sk.split(':')
            J[s][int(kk)] = v
            how_n[how] += 1
        flags = {s: set(v) for s, v in k['flags'].items()}
        for i, (s, kk) in k['index'].items():
            if kk in flags[s] and f'{s}:{kk}' not in k['decided']:
                J[s][kk] = (V.get(i) or {}).get('verdict', 'cannot_decide')
                how_n['Opus judge'] += 1
                tally[(s, J[s][kk])] += 1
        inv = {(s, kk): i for i, (s, kk) in k['index'].items()}
        opus = lambda sk: (V.get(inv[(sk.split(':')[0], int(sk.split(':')[1]))]) or {}).get('verdict', 'cannot_decide')  # noqa: E731
        for name, want in (('known_right', right), ('known_wrong', T.WRONG_NUMBER)):      # the quiz: values with a known answer
            for sk in k[name]:
                v = opus(sk)
                quiz[name] += 1
                quiz[name + '_no_verdict'] += v in NOT_CARRIED
                quiz[name + '_opus_agrees'] += v in want
        JL = {s: dict(d) for s, d in J.items()}                   # beside the main score: self-marked numbers left out
        for sk in k['marked']:
            JL['plain'][int(sk.split(':')[1])] = 'cannot_decide'
        x = {'covered': False, 'pairs_cp': k['pairs_cp'], 'pairs_ce': [], 'out_e': set(), 'flagset': {**flags, 'enzyextract': set()}}
        P[p], PL[p] = (R2, x, J), (R2, x, JL)
    papers = [p for p in T.SET['papers'] if p in P] or list(P)
    page = {p: T.SET['page'].get(p) for p in papers}
    comp = 'catlog_vs_plain'
    res = {'papers': len(papers), 'missing': missing, 'how_decided': dict(how_n),
           'opus_verdicts': {f'{s}: {v}': n for (s, v), n in sorted(tally.items())}, 'rules': {}}
    for rule in T.RULES:
        res['rules'][rule] = T.endpoints(comp, P, papers, rule)
    res['by_page'] = {pg: T.endpoints(comp, P, [p for p in papers if page[p] == pg], metrics=('all',)) for pg in ('present', 'older')}
    res['beside: self_marked_left_out'] = T.endpoints(comp, PL, papers)
    wm = {r['pmid']: r['y_wrong_numbers'] for r in res['rules'][T.PRIMARY]['all']['per_paper']}
    wl = {r['pmid']: r['y_wrong_numbers'] for r in res['beside: self_marked_left_out']['all']['per_paper']}
    res['papers_wrong_only_by_self_marked_numbers'] = sum(wm[p] > 0 and not wl[p] for p in wm)
    tf = keydir / 'text_only_try.json'           # beside, too: the papers read in the text-only try left out (27 November)
    text_only = {x['pmid'] for rec in (json.loads(tf.read_text()) if tf.exists() else []) for x in rec['papers']} & set(papers)
    res['text_only_papers'] = len(text_only)
    if text_only:
        res['beside: text_only_left_out'] = T.endpoints(comp, P, [p for p in papers if p not in text_only])
    res['B4_judge_quiz'] = {n: {'values': quiz[n], 'no_verdict': quiz[n + '_no_verdict'], 'opus_agrees': quiz[n + '_opus_agrees'],
                                'wilson95': T.wilson(quiz[n + '_opus_agrees'], quiz[n])} for n in ('known_right', 'known_wrong')}
    decided, has_kcat = T.people(papers, allv)
    res['B3_older_page_shares'] = T.older_page_shares(P, decided, has_kcat, [p for p in papers if page[p] == 'older'])
    pres = []                                   # the present page, one-sided: people confirmed CatLog's own records there
    for p in papers:
        if page[p] != 'present':
            continue
        conf = [x for x in decided.get(p, []) if x[3] == 'present' and x[2] == 'confirmed']
        if conf:
            R = P[p][0]
            pres.append({s: len(T.held_pairs(conf, [(v['metric'], v['value']) for v in R[s]])) for s in ('catlog', 'plain')} | {'n': len(conf)})
    tn = sum(r['n'] for r in pres)
    res['B3_present_page_shares_one_sided'] = {'papers': len(pres), 'confirmed_values': tn,
                                               **({f'{s}_share': sum(r[s] for r in pres) / tn for s in ('catlog', 'plain')} if tn else {})}
    first = json.loads((first_dir(keydir) / 'results_set.json').read_text()) if (first_dir(keydir) / 'results_set.json').exists() else None
    if first:                                   # secondary: the basic reading against the first plain reading
        fw = {r['pmid']: r['y_wrong_numbers'] for r in first['rules'][T.PRIMARY]['catlog_vs_plain']['all']['per_paper']}
        bw = {r['pmid']: r['y_wrong_numbers'] for r in res['rules'][T.PRIMARY]['all']['per_paper']}
        both = [p for p in papers if p in fw]
        a = sum(bw[p] > 0 and not fw[p] for p in both)
        b = sum(fw[p] > 0 and not bw[p] for p in both)
        res['basic_vs_first_plain_papers_with_a_wrong_number'] = {'papers': len(both), 'basic': sum(bw[p] > 0 for p in both),
                                                                  'first_plain': sum(fw[p] > 0 for p in both), 'only_basic': a,
                                                                  'only_first_plain': b, 'sign_test_p': T.sign_p(a, b)}
    (keydir / 'results_basic.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    e = res['rules'][T.PRIMARY]['all']
    w = e['papers_with_a_wrong_number']
    print(f"papers {e['papers']}: wrong-number papers CatLog {w['catlog']} vs basic {w['plain']} (only CatLog {w['only_catlog']}, "
          f"only basic {w['only_plain']}, P {w['sign_test_p']:.2g})")
    for m in ('recall', 'precision'):
        if m in e:
            print(f"{m}: CatLog {e[m]['x']:.3f} basic {e[m]['y']:.3f} diff {e[m]['diff']:+.3f} ({e[m]['lo']:+.3f} to {e[m]['hi']:+.3f})")
    print('quiz', res['B4_judge_quiz'], '| how decided', res['how_decided'])

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) in (2, 3) and a[0] == 'jobs':
        cmd_jobs(a[1], pilot='--pilot' in a, left='--left-out' in a)
    elif len(a) == 2 and a[0] == 'values':
        cmd_values(a[1])
    elif len(a) == 2 and a[0] == 'decide':
        cmd_decide(a[1])
    elif len(a) == 2 and a[0] == 'score':
        cmd_score(a[1])
    else:
        sys.exit(__doc__)
