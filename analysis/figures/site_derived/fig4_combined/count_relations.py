"""The counts of Fig. 4a's right group that ../data/overview_freeze.json does not hold, and how its total relates to the
paper's other figures (README.md). Writes relations.json beside this script. Nothing here is typed by hand.

  papers       the papers behind each database's corrected values and behind all of them (drawn)
  found_by     the corrected values by how they were settled: an agent's check of the paper, or code alone
  fig2g        Fig. 2g's points (one line per checked database number) against the corrected values
  fig2f        the corrected and the different numbers against Fig. 2f's category table: the ten values the two count
               differently, split into corrected and not (the tag's own comparison rerun on the 14 papers of the 23 values
               whose line carries no pairing; the ten are among the 23, in 7 of the papers)
  left         the left group's last row split into removed and corrected (recounted; must equal
               ../fig4_checks/all_split.json), and the values and papers that stand in both groups (units the paper misprinted
               against misprint copied: the values in both and their papers, and the papers holding a value of each, which
               may be different values)

Inputs, all frozen (tag paper-catalog-freeze-20261116) and checked by sha256 against ../data/inputs.sha256: the export
work/paper_freeze_20261116/catlog_wide.jsonl.gz, db_values.tsv.gz beside it, and from git the tag's catalog.jsonl,
rejected.jsonl, log.tsv, sources/database_corrections.tsv; work/audit_priority.txt of the main checkout. A corrected
value is one the export's own database_check calls corrected (Km and kcat/Km over a mass concentration left out), and it
counts for each database its line names (sources), as tools/site_release.py database_stats counts
overview_freeze.json's corrections.by_database; the script stops unless every count it shares with that file is equal.
The tag's files are unpacked with `git archive` into a temporary folder, deleted at the end; no worktree, no network
(blocked), no paper text is opened (the temporary folder has none).

    python3 -I -B writing/figures/site_derived/fig4_combined/count_relations.py [TEMP_PARENT]      (half a minute)
"""
import csv
import gzip
import hashlib
import json
import shutil
import socket
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent                       # writing/figures/site_derived/fig4_combined
DATA = HERE.parent / 'data'
MAIN = HERE.parents[3]                                       # the CatLog folder
TAG = 'paper-catalog-freeze-20261116'
FROZEN = MAIN / 'work' / 'paper_freeze_20261116'
OVERVIEW = json.loads((DATA / 'overview_freeze.json').read_text())
ERRORS = json.loads((DATA / 'catlog_errors_freeze.json').read_text())
WANT = dict(line.split()[::-1] for line in (DATA / 'inputs.sha256').read_text().splitlines() if line.strip())
CORR = OVERVIEW['database_comparison']['corrections']
UNIT = ('unit_not_converted', 'header_scale_inverted', 'header_scale_ignored', 'uM_entered_as_mM', 'mM_entered_as_uM',
        'time_unit', 'power_of_ten', 'printed_number_unit_not_applied', 'time_factor')
FAMILIES = {'unit': UNIT, 'decimal': ('decimal_or_exponent_slip',),
            'elsewhere': ('value_from_other_row', 'value_not_in_paper', 'recomputed_ratio'),
            'misprint': ('paper_unit_misprint',)}             # the website's DATABASE_CAUSE_FAMILIES
FAMILY = {c: k for k, cs in FAMILIES.items() for c in cs}
ROUTES = ('audit', 'sweep', 'unit_fix', 'difference_check', 'misread_cell', 'label_fix')


def same(what, a, b):
    if a != b:
        raise SystemExit(f'{what}: {a!r} != {b!r}')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def most(counts):
    """A count per key, the largest first (the same order in every run)."""
    return dict(sorted(Counter(counts).items(), key=lambda kv: (-kv[1], kv[0])))


def blocked(*_, **__):
    raise OSError('network blocked')


socket.socket.connect = blocked
socket.create_connection = blocked
socket.getaddrinfo = blocked


def traced(function, call, names):
    """call(), and the named local variables of `function` as it returns (its code neither copied nor changed)."""
    seen, target = {}, function.__code__

    def tracer(frame, event, arg):
        if event == 'call' and frame.f_code is target:
            frame.f_trace_lines = False

            def on_return(frame, event, arg):
                if event == 'return':
                    seen.update({k: frame.f_locals[k] for k in names})
                return on_return
            return on_return
        return None

    sys.settrace(tracer)
    try:
        result = call()
    finally:
        sys.settrace(None)
    return result, seen


# ============================================================================================ the frozen export
def read_export():
    """Every compared value of the frozen export: row_id -> (status, metric, paper, its comparison)."""
    digest, values = hashlib.sha256(), {}
    with gzip.open(FROZEN / 'catlog_wide.jsonl.gz', 'rb') as fh:
        for raw in fh:
            digest.update(raw)
            if not raw.strip():
                continue
            w = json.loads(raw)
            mass = {m for m, f in (('Km', 'km_mg_per_ml'), ('kcat/Km', 'kcat_over_km_ml_per_mg_s')) if w.get(f) is not None}
            for m, c in (w.get('database_check') or {}).items():
                if m in mass or c.get('reason') == 'calculated':
                    continue
                rid = w['evidence'][m]['row_id']
                same(f'{rid}: one value, one line', rid in values, False)
                values[rid] = (c['status'], m, str(w['pubmed_id']), c)
    same('the frozen export', digest.hexdigest(), WANT['catlog_wide.jsonl'])
    same('the export the website code counted', digest.hexdigest(), OVERVIEW['inputs_sha256']['catlog_wide.jsonl'])
    return values


def right_group(values):
    corrected = {r: v for r, v in values.items() if v[0] == 'corrected'}
    same('corrected values', len(corrected), CORR['values'])
    cause = lambda c: c.get('cause') or c.get('relation')
    same('corrected values by cause', dict(Counter(cause(v[3]) for v in corrected.values())), CORR['by_cause'])
    vals, papers = Counter(), defaultdict(set)
    for _, _, p, c in corrected.values():
        for s in c.get('sources') or ():
            vals[s] += 1
            papers[s].add(p)
    same('corrected values by database', dict(vals), CORR['by_database'])
    by = {r: ('code' if (v[3].get('cause_by') or 'code') == 'code' else 'an agent') for r, v in corrected.items()}
    n_by = Counter(by.values())
    same('corrected values, by an agent and by code', (n_by['an agent'], n_by['code']), (CORR['by']['paper_check'], CORR['by']['code']))
    p_by = {k: {corrected[r][2] for r in by if by[r] == k} for k in n_by}
    fam = {k: {w: sum(1 for r, v in corrected.items() if FAMILY[cause(v[3])] == k and by[r] == w) for w in ('an agent', 'code')}
           for k in FAMILIES}
    everyone = {v[2] for v in corrected.values()}
    out = {'papers': {'by_database': {s['name']: len(papers[s['name']]) for s in OVERVIEW['database_comparison']['sources']},
                      'all_databases': len(everyone)},
           'found_by': {'values': dict(n_by), 'papers': {k: len(v) for k, v in p_by.items()},
                        'papers_in_both': len(p_by['an agent'] & p_by['code']),
                        'values_by_cause': fam,
                        'papers_by_cause': {k: len({v[2] for v in corrected.values() if FAMILY[cause(v[3])] == k}) for k in FAMILIES}}}
    return out, corrected, by


# ================================================================================================= Fig. 2g
def fig2g(root, values, corrected, by):
    lines = list(csv.DictReader(open(root / 'sources' / 'database_corrections.tsv', encoding='utf-8'), delimiter='\t',
                                quoting=csv.QUOTE_NONE))
    latest = {}                                               # the line in effect per value and database field
    for i, r in sorted(enumerate(lines), key=lambda x: (x[1]['date'], x[0])):
        latest[(r['row_id'], r['database'])] = r
    points = list(latest.values())
    drawn = json.loads((MAIN / 'paper/figures/database_errors/factor_counts.json').read_text())
    kind = lambda r: ("database copied the paper's own misprint" if r['cause'] == 'paper_unit_misprint' else
                      'database misread the paper') if r['verdict'] == 'corrected' else \
        {'catlog_wrong': 'CatLog was wrong', 'different_measurement': 'both right, different measurements',
         'ambiguous': 'the paper does not decide'}[r['verdict']]
    same("Fig. 2g's points", (len(points), len({r['pmid'] for r in points})), (drawn['database_values'], drawn['papers']))
    same("Fig. 2g's verdicts", dict(Counter(kind(r) for r in points)), drawn['kinds'])
    wrong = [r for r in points if r['verdict'] == 'corrected']                  # the database's error, as the agent judged
    papers = lambda rows: {r['pmid'] for r in rows}
    misread = [r for r in wrong if r['cause'] != 'paper_unit_misprint']
    copied = [r for r in wrong if r['cause'] == 'paper_unit_misprint']
    per_value = Counter(r['row_id'] for r in wrong)
    status = most(values[r][0] if r in values else 'not in the export' for r in per_value)
    agents = {r for r in by if by[r] == 'an agent'}
    same('every value an agent settled has its line among the points', agents <= set(per_value), True)
    same('no value code settled has one', {r for r in by if by[r] == 'code'} & {r['row_id'] for r in points}, set())
    same("the points' values in the group are the ones an agent settled", {r for r in per_value if r in corrected}, agents)
    return {'points': len(points), 'papers': len(papers(points)), 'verdicts': most(kind(r) for r in points),
            'database_error_points': len(wrong), 'database_error_papers': len(papers(wrong)),
            'misread_papers': len(papers(misread)), 'copied_misprint_papers': len(papers(copied)),
            'papers_with_both': len(papers(misread) & papers(copied)),
            'catlog_values_behind_the_error_points': len(per_value),
            'points_per_value': dict(sorted(Counter(per_value.values()).items())),
            'those_values_by_status_in_the_export': status,
            'papers_of_the_group_not_among_fig2g_papers': len({v[2] for v in corrected.values()} - papers(points))}


# ================================================================================================= Fig. 2f
def fig2f(root, values, corrected):
    """The ten values Fig. 2f's table and the export's own comparison count differently. A value whose line came from a
    recorded check alone carries no pairing; the tag's comparison is rerun on those values' papers, and its category for
    each is read off. Every comparison it gives must equal the frozen export's."""
    maybe = {r for r, v in values.items() if v[0] in ('corrected', 'differs') and 'pairing' not in v[3]}
    pmids = {values[r][2] for r in maybe}
    (root / 'enrich').mkdir(exist_ok=True)
    (root / 'sources' / 'ref').symlink_to(MAIN / 'sources' / 'ref')          # read only
    (root / 'sources' / 'skid').symlink_to(MAIN / 'sources' / 'skid')
    digest = hashlib.sha256()
    with gzip.open(FROZEN / 'db_values.tsv.gz', 'rb') as fh, open(root / 'sources' / 'db_values.tsv', 'wb') as out:
        for i, line in enumerate(fh):
            digest.update(line)
            if i == 0 or line.split(b'\t')[1].decode() in pmids:
                out.write(line)
    same('the frozen database table', digest.hexdigest(), WANT['sources/db_values.tsv'])
    wide = []
    with gzip.open(FROZEN / 'catlog_wide.jsonl.gz', 'rt', encoding='utf-8') as fh:
        for line in fh:
            w = json.loads(line)
            if str(w['pubmed_id']) in pmids:
                wide.append(w)
    cat = []
    with open(root / 'catalog.jsonl', encoding='utf-8') as fh:
        for line in fh:
            r = json.loads(line)
            if r['pmid'] in pmids:
                cat.append(r)
    frozen = {(w['measurement_id'], m): c for w in wide for m, c in (w.get('database_check') or {}).items()}
    for w in wide:
        w.pop('database_check', None)
        w.pop('database_note', None)
    sys.path[:0] = [str(root), str(root / 'tools')]
    import dbcompare                                          # the tag's
    same('dbcompare is the tag\'s', Path(dbcompare.__file__).resolve().is_relative_to(root.resolve()), True)
    structures = json.loads((MAIN / 'enrich' / 'structures.json').read_text())
    _, seen = traced(dbcompare.compare, lambda: dbcompare.compare(wide, cat, root, sm=structures), ('cats', 'checks'))
    now = {(w['measurement_id'], m): c for w in wide for m, c in (w.get('database_check') or {}).items()}
    plain = lambda d: json.loads(json.dumps({'|'.join(k): v for k, v in d.items()}))
    same("the rerun gives the frozen export's comparisons", plain(now), plain(frozen))
    cats, checks = seen['cats'], seen['checks']
    ten = {r: checks[r]['status'] for r in checks if checks[r]['status'] in ('corrected', 'differs') and cats[r]['cat'] != 'DIFFERS'}
    same('no value of the table\'s different numbers has another status there',
         [r for r in checks if cats[r]['cat'] == 'DIFFERS' and checks[r]['status'] not in ('corrected', 'differs')], [])
    same('the ten are in the table as listed papers without the value', {cats[r]['cat'] for r in ten}, {'NEW_b'})
    snap = json.loads((HERE.parents[1] / 'fig3/v2/data/snapshot.json').read_text())
    same('ten of them', len(ten), snap['checks_against_database_compare']['NEW_b_minus_status_new_listed'])
    same('the ten are among the values whose line carries no pairing', set(ten) <= maybe, True)
    n = Counter(ten.values())
    table = snap['c']['different_number']
    all_ = OVERVIEW['database_comparison']['values']['all']
    same('the export: corrected and differs', (len(corrected), all_['differs']), (all_['corrected'], 1163))
    same('the table and the export, ten apart', len(corrected) + all_['differs'] - table, len(ten))
    return {'table_different_number': table, 'values': snap['export']['values'],
            'export_corrected': len(corrected), 'export_differs': all_['differs'],
            'ten': {'corrected': n['corrected'], 'differs': n['differs'], 'papers': sorted({values[r][2] for r in ten})},
            'table_different_number_corrected': len(corrected) - n['corrected'],
            'table_different_number_not_corrected': all_['differs'] - n['differs'],
            'table_in_no_database_but_corrected_here': n['corrected'],
            'values_without_a_pairing': len(maybe), 'papers_rerun': len(pmids), 'comparisons_rerun_and_equal': len(frozen)}


# ================================================================================================= the left group
def left_group(root, values, corrected):
    import catlog                                             # the tag's (sys.path set in fig2f)
    import human_review
    for m in (catlog, human_review):
        same(f'{m.__name__} is the tag\'s', Path(m.__file__).resolve().is_relative_to(root.resolve()), True)
    errors, seen = traced(human_review.catlog_errors, human_review.catlog_errors,
                          ('audit', 'audit_fixed', 'sweep', 'unit', 'wrong', 'misread', 'label', 'incat', 'every', 'fixed'))
    same('catlog_errors() is catlog_errors_freeze.json\'s', errors, ERRORS['catlog_errors'])
    by_route = {'audit': {**seen['audit'], **seen['audit_fixed']}, 'sweep': seen['sweep'], 'unit_fix': seen['unit'],
                'difference_check': seen['wrong'], 'misread_cell': seen['misread'], 'label_fix': seen['label']}
    incat, every = seen['incat'], seen['every']
    same('no database-difference value waits for an audit', [r for r in seen['wrong'] if r in incat and r not in seen['fixed']], [])
    removing = set(seen['audit']) | set(seen['sweep']) | {r for r in seen['wrong'] if r not in incat}
    removed = {r: p for r, p in every.items() if r in removing}
    fixed = {r: p for r, p in every.items() if r not in removing}
    papers = lambda d: {p for p in d.values() if p}
    split = {'values': len(every), 'papers': len(papers(every)), 'removed': len(removed), 'removed_papers': len(papers(removed)),
             'corrected': len(fixed), 'corrected_papers': len(papers(fixed))}
    checked = HERE.parent / 'fig4_checks' / 'all_split.json'
    if checked.exists():
        same('the split of the checked panel (fig4_checks/all_split.json)', split, json.loads(checked.read_text())['all'])
    both = set(every) & set(corrected)
    cause = lambda r: corrected[r][3].get('cause') or corrected[r][3].get('relation')
    misprints = {r for r in corrected if FAMILY[cause(r)] == 'misprint'}
    units = set(by_route['unit_fix'])
    shared = units & misprints
    return {'all': split, 'in_both_groups': {
        'values': len(both), 'papers': len({corrected[r][2] for r in both}),
        'left_rows': {k: len(set(by_route[k]) & both) for k in ROUTES if set(by_route[k]) & both},
        'removed': len(both & set(removed)), 'corrected': len(both & set(fixed)),
        'right_causes': most(FAMILY[cause(r)] for r in both),
        'papers_with_a_value_in_each_group': len(papers(every) & {v[2] for v in corrected.values()})},
        'units_the_paper_misprinted': {
            'values': len(units), 'papers': len(papers(by_route['unit_fix'])),
            'by_comparison_status': most(values[r][0] if r in values else 'not in the export' for r in units),
            'misprint_copied_values': len(misprints), 'misprint_copied_papers': len({corrected[r][2] for r in misprints}),
            'in_both': {'values': len(shared), 'papers': len({corrected[r][2] for r in shared}),
                        'values_by_paper': most(corrected[r][2] for r in shared)},
            'papers_holding_a_value_of_each': len(papers(by_route['unit_fix']) & {corrected[r][2] for r in misprints})}}


def main(parent=None):
    same('the freeze names the same inputs', {k: v for k, v in ERRORS['inputs_sha256'].items()},
         {k: WANT[k] for k in ERRORS['inputs_sha256']})
    values = read_export()
    out, corrected, by = right_group(values)
    tmp = Path(tempfile.mkdtemp(prefix='fig4_combined_', dir=parent))
    try:
        tar = subprocess.Popen(['git', '-C', str(MAIN), 'archive', '--format=tar', TAG, 'catlog.py', 'config.json', 'tools',
                                'sources', 'catalog.jsonl', 'rejected.jsonl', 'log.tsv', 'papers.tsv', 'human_review', 'prompts',
                                '.claude'], stdout=subprocess.PIPE)
        subprocess.run(['tar', '-x', '-C', str(tmp)], stdin=tar.stdout, check=True)
        same('git archive', tar.wait(), 0)
        (tmp / 'work').mkdir(exist_ok=True)
        shutil.copy2(MAIN / 'work' / 'audit_priority.txt', tmp / 'work' / 'audit_priority.txt')
        for f in ('catalog.jsonl', 'rejected.jsonl', 'log.tsv', 'sources/database_corrections.tsv', 'work/audit_priority.txt'):
            same(f'{f}: the frozen input', sha(tmp / f), WANT[f])
        out['fig2g'] = fig2g(tmp, values, corrected, by)
        out['fig2f'] = fig2f(tmp, values, corrected)
        out['left'] = left_group(tmp, values, corrected)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out = {'what': "Fig. 4a: counts behind the right group and its relation to Figs 2f, 2g, 3d and the left group",
           'script': 'writing/figures/site_derived/fig4_combined/count_relations.py',
           'inputs': f'tag {TAG} and work/paper_freeze_20261116 (sha256 checked against ../data/inputs.sha256)', **out}
    (HERE / 'relations.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
