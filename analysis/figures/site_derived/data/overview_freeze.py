"""The Stats page's overview keys for the paper's site-derived figures, counted on the catalogue frozen for the paper.

Input: the bundles the site's exporter wrote from site_rows_freeze.py's rows (one per selection, catalogue/ and site/,
under ROWS_DIR; README.md has the commands) and catlog_errors_freeze.json. The overview is the website's own:
build_overview() of cloudflare/site_base/scripts/build-catlog-followup-summary.py (the tag's copy, the same bytes as the
one the live site was staged with), over the bundle's Full data (catlog-enriched.*.jsonl.gz), without the human-review
marks (they feed no key used here). summary.database_comparison is site_release.database_stats() as the exporter put it
in the bundle's manifest; the version, retrieval date and file hash of each compared database are not in the worktree
(the databases' own files are not in git), so they are taken read-only from the main checkout by the tag's own
compared_sources(), after checking that its sources/db_values.tsv is the frozen one.

Each figure's numbers as the page draws them (figures) are worked out here from those keys the way
cloudflare/app/catlog-static.js does (statsErrorsFigure, statsDatabaseSourcesFigure, statsDatabasePairedFigure,
statsCauseDatabaseFigure, statsDatabaseValues): sums of the counts, nothing recounted.

  python3 -B overview_freeze.py WORKTREE ROWS_DIR MAIN_CHECKOUT OUT_DIR
"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

FROZEN_DB_VALUES = '23d3fe3abce8ffc40a5ada3215c9a48ff43fd893111878f77800e5363f892d4a'
FIGURE_KEYS = {  # the figure, the overview key it reads (cloudflare/app/catlog-static.js, the Stats page's calls)
    'Figure 3 (Errors caught by CatLog’s checks)': 'quality.catlog_errors',
    'Figure 7 (Between papers)': 'from_paper_insights.between_papers',
    'Figure 9 (Substrate specificity)': 'from_paper_insights.substrate_range',
    'Figure 10 (Variants against their wild type)': 'from_paper_insights.mutations',
    'Figure S9 (Single substitutions)': 'from_paper_insights.substitutions',
    'Figure S11 (The typical wild-type enzyme)': 'from_paper_insights.typical',
    'Figure S13 (kcat and assay temperature)': 'from_paper_insights.temperature',
    'Figure S14 (Km and substrate size)': 'from_paper_insights.km_by_size',
    'Figure S15 (Units as printed)': 'from_paper_insights.printed_units',
    'Figure S18 (Results by database)': 'database_comparison.values_by_database (+ sources)',
    'Figure S19 (Paired values by database)': 'database_comparison.values_by_database and values (+ sources)',
    'Figure S20 (Corrections by cause and database)': 'database_comparison.corrections (+ values_by_database, sources)',
}
INSIGHTS = ('between_papers', 'substrate_range', 'mutations', 'substitutions', 'typical', 'temperature', 'km_by_size',
            'printed_units')
FACTOR_ONLY = ['differs_factor_only', 'differs_exact_factor']  # FACTOR_ONLY_STATUSES
KINDS = [('same', 'Same number', ['same', 'same_rounded']),  # STATS_DATABASE_KINDS, in segment order
         ('other_label', 'Same, other label', ['same_number_other_label']),
         ('corrects', 'Corrects a value', ['corrected']),
         ('differs', 'Different number', ['differs', *FACTOR_ONLY, 'other_number', 'another_measurement']),
         ('other_values_only', 'Lists other values only', ['other_values_only']),
         ('parameter_absent', 'Lists none of this parameter', ['parameter_absent']),
         ('value_absent', 'Value in no database', ['value_absent'])]
RESULTS = [('same', ['confirmed']), ('other_label', ['same_number_other_label']), ('corrects', ['corrected']),  # STATS_DATABASE_RESULTS
           ('differs', ['differs', *FACTOR_ONLY]), ('not_listed', ['new', 'new_ratio_only', 'new_paper_not_in_databases'])]
PARAMETERS = [('kcat', ['kcat']), ('km', ['Km', 'km']), ('kcatkm', ['kcat/Km', 'kcat_over_km'])]  # STATS_DATABASE_PARAMETERS
FAMILIES = [('unit', 'Unit or scale', ['unit_not_converted', 'header_scale_inverted', 'header_scale_ignored', 'uM_entered_as_mM',
                                       'mM_entered_as_uM', 'time_unit', 'power_of_ten', 'printed_number_unit_not_applied',
                                       'time_factor']),  # DATABASE_CAUSE_FAMILIES
            ('decimal', 'Decimal slip', ['decimal_or_exponent_slip']),
            ('elsewhere', 'Another number', ['value_from_other_row', 'value_not_in_paper', 'recomputed_ratio']),
            ('misprint', 'Misprint copied', ['paper_unit_misprint'])]
RATE_BASE = 1000  # STATS_RATE_BASE: shares only on 1,000 values or more


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for block in iter(lambda: fh.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def share(n, d):
    return round(100 * n / d, 2) if d else None


def factor_only(dc):
    """comparisonFactorOnly: (count, among corrections)."""
    all_ = dc['values'].get('all') or {}
    own = next((all_[k] for k in FACTOR_ONLY if k in all_), None)
    if own is not None:
        return own, False
    exact = ((dc.get('differences') or {}).get('by_cause') or {}).get('exact_factor')
    if exact is not None:
        return exact, False
    nested = (dc.get('corrections') or {}).get('by_cause_found_by') or {}
    found = [v.get('factor_only') for v in nested.values() if isinstance(v, dict) and v.get('factor_only') is not None]
    if found:
        return sum(found), True
    by = ((dc.get('corrections') or {}).get('by') or {}).get('factor_only')
    return (by, True) if by is not None else (None, False)


def entry(m, s):  # statsDatabaseEntry
    return next((m[k] for k in (s['name'], s['display'], s['key']) if m is not None and k in m), None)


def database_figures(dc, overview):
    count, among = factor_only(dc)
    if among:  # an older comparison: the page moves them (statsFactorOnlyMoved); not this one
        raise SystemExit(f'factor-only values counted among corrections ({count}): mirror statsFactorOnlyMoved first')
    sources = [{'key': s['key'], 'name': s['name'], 'display': s['display']} for s in dc['sources']]
    vbd = dc['values_by_database']
    none = [s for s in sources if (c := entry(vbd, s)) and c.get('paper_absent', 0) > 0
            and all(k == 'paper_absent' or not n for k, n in c.items())]  # statsDatabasesListingNone
    # statsDatabaseValues: per parameter and all, by result; all must be the parameters' sum
    values, rows = dc['values'], []
    for key, names in PARAMETERS:
        found = next((values[n] for n in names if n in values), None)
        if found is not None:
            rows.append((key, {r: sum(found.get(s, 0) for s in st) for r, st in RESULTS}))
    all_ = values['all']
    assert all(all_.get(s, 0) == sum(next(values[n] for n in names if n in values).get(s, 0) for _, names in PARAMETERS)
               for s in set(all_) | {s for _, n in PARAMETERS for s in values[n[0]]}), 'values.all is not the sum of the parameters'
    all_parts = {r: sum(all_.get(s, 0) for s in st) for r, st in RESULTS}
    s18 = []
    for s in sources:
        c = entry(vbd, s)
        if c is None:
            continue
        parts = {k: sum(c.get(x, 0) for x in kinds) for k, _, kinds in KINDS}
        total = sum(parts.values())
        if not total:
            continue
        s18.append({'database': s['display'], 'values_from_papers_it_lists': total, 'parts': parts,
                    'shares_percent': {k: share(n, total) for k, n in parts.items()},
                    'values_from_papers_it_does_not_list': c.get('paper_absent', 0)})
    s19 = []
    for s in sources:
        c = entry(vbd, s)
        if c is None:
            continue
        same = sum(c.get(x, 0) for x in KINDS[0][2])
        corrects = sum(c.get(x, 0) for x in KINDS[2][2])
        differs = sum(c.get(x, 0) for x in KINDS[3][2])
        paired = same + corrects + differs
        if paired:
            s19.append({'database': s['display'], 'paired': paired, 'same': same, 'corrects': corrects, 'differs': differs,
                        **({'same_percent': share(same, paired), 'corrects_percent': share(corrects, paired),
                            'differs_percent': share(differs, paired)} if paired >= RATE_BASE else {})})
    paired = all_parts['same'] + all_parts['corrects'] + all_parts['differs']
    s19.append({'database': 'All, each value once', 'paired': paired, 'same': all_parts['same'],
                'corrects': all_parts['corrects'], 'differs': all_parts['differs'],
                'same_percent': share(all_parts['same'], paired), 'corrects_percent': share(all_parts['corrects'], paired),
                'differs_percent': share(all_parts['differs'], paired)})
    corr = dc['corrections']
    fam_of = {c: k for k, _, cs in FAMILIES for c in cs}
    families = {k: sum(corr['by_cause'].get(c, 0) for c in cs) for k, _, cs in FAMILIES}
    unnamed = sum(n for c, n in corr['by_cause'].items() if c not in fam_of)
    assert sum(families.values()) + unnamed == corr['values'], 'cause families do not add up'
    s20 = []
    for s in sources:
        if s in none:
            continue
        fams = {k: sum(entry(m, s) or 0 for c, m in corr['by_cause_database'].items() if fam_of.get(c) == k) for k, _, _ in FAMILIES}
        total = entry(corr['by_database'], s)
        s20.append({'database': s['display'], **fams, 'all_causes': total if total is not None else sum(fams.values())})
    s20.append({'database': 'All, each value once', **families, 'all_causes': corr['values'], 'unnamed_causes': unnamed})
    return {
        'compared_databases': [s['display'] for s in sources],
        'databases_listing_none_of_the_papers': [s['display'] for s in none],
        'factor_only_values': {'count': count, 'counted_among_corrections': among},
        'values_by_result': {'parameters': dict(rows), 'all': all_parts, 'compared': sum(all_parts.values()),
                             'calculated_not_compared': all_.get('not_compared', 0)},
        'S18_results_by_database': s18,
        'S19_paired_values_by_database': s19,
        'S20_corrections_by_cause_and_database': {'families': {k: label for k, label, _ in FAMILIES}, 'rows': s20,
                                                  'highest_cell': max(r[k] for r in s20[:-1] for k, _, _ in FAMILIES)},
        'corrections_checked_from_factor': dc.get('checked_from_factor'),
    }


def one(selection, errors):
    folder = ROWS / selection
    bundle = folder / 'bundle'
    text = (bundle / 'data' / 'manifest.js').read_text()
    manifest = sr._manifest(text)
    download = bundle / manifest['enriched_download']['path']
    overview = summary.build_overview(manifest, download)  # checks the download's hash and status counts
    dc = manifest['summary']['database_comparison']
    stats = json.loads((folder / 'database_stats.json').read_text())
    assert dc == stats, 'the manifest does not carry database_stats.json as written'
    main_db_values = MAIN / 'sources' / 'db_values.tsv'
    assert sha(main_db_values) == FROZEN_DB_VALUES, 'the main checkout db_values.tsv is not the frozen one'
    filled = {e['name']: e for e in sr.compared_sources(root=MAIN)}
    for e in dc['sources']:
        got = filled[e['name']]
        assert (got['rows'], got['papers']) == (e['rows'], e['papers']), e['name']
        e.update({k: got[k] for k in ('version', 'retrieved', 'sha256') if k in got})
    insights = overview.get('from_paper_insights') or {}
    # The live site recounts these figures over every accepted record with cloudflare/overview.py's edits of the same
    # builder (the earlier version's accepted records included). With only CatLog's records in the bundle that builder
    # must give the same numbers: checked here, so the CatLog-only numbers are also what the served page's code gives.
    spec = importlib.util.spec_from_file_location('cf_overview', WT / 'cloudflare' / 'overview.py')
    cf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cf)
    served = cf.builder(WT / 'cloudflare' / 'site_base').build_overview(manifest, download).get('from_paper_insights') or {}
    differ = sorted(k for k in INSIGHTS if served.get(k) != insights.get(k))
    statuses = {x['label']: x['count'] for x in manifest['summary']['distributions']['verification_status']}
    picked = {
        'from_paper': overview.get('from_paper'),
        'from_paper_insights': {k: insights[k] for k in INSIGHTS if k in insights},
        'quality': {'catlog_errors': errors['catlog_errors_as_site_keeps_it']},
        **({'database_factor_only': overview['database_factor_only']} if 'database_factor_only' in overview else {}),
    }
    keep = ('definition', 'values', 'corrections', 'differences', 'values_by_database', 'sources', 'checked_from_factor',
            'papers_read', 'papers_compared', 'papers_finished', 'inputs')
    return {
        'overview': picked,
        'database_comparison': {k: dc[k] for k in keep if k in dc},
        'figures': {'Figure 3': errors['figure_rows'], **database_figures(dc, picked)},
        'bundle': {'records': manifest['total_rows'], 'verification_status': statuses,
                   'download_sha256': overview['download_sha256'],
                   'source_sha256': overview['source_sha256'], 'v2_rows_sha256': sha(folder / 'v2_rows.jsonl'),
                   'database_stats_sha256': sha(folder / 'database_stats.json')},
        'served_builder_check': {'builder': 'cloudflare/overview.py builder() at 45487e4 (the accepted-records edits)',
                                 'same_insights': not differ, 'differing_keys': differ},
    }


def main():
    global WT, ROWS, MAIN, OUT, sr, summary
    WT, ROWS, MAIN, OUT = (Path(p).resolve() for p in sys.argv[1:5])
    sys.path[:0] = [str(WT), str(WT / 'tools')]
    import site_release as sr  # noqa: E402  (the tag's)
    spec = importlib.util.spec_from_file_location('summary', WT / 'cloudflare/site_base/scripts/build-catlog-followup-summary.py')
    summary = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(summary)
    errors = json.loads((OUT / 'catlog_errors_freeze.json').read_text())
    selections = json.loads((ROWS / 'selections.json').read_text())
    frozen = {f: sha(WT / f) for f in ('catlog_wide.jsonl', 'papers.tsv', 'work/database_compare.json', 'sources/db_values.tsv')}
    head = {
        'what': 'The Stats page keys of the paper’s site-derived figures, counted on the catalogue frozen for the paper '
                '(tag paper-catalog-freeze-20261116, commit 45487e4)',
        'figures_and_keys': FIGURE_KEYS,
        'inputs_sha256': frozen,
        'code': {'rows': 'tools/site_release.py v2_row, condition_notes, garbled_notes, database_stats at 45487e4',
                 'exporter': 'tools/export_site.py at 45487e4 around realkcat .agents/realkcat/build-public-static-snapshot.py',
                 'overview': 'cloudflare/site_base/scripts/build-catlog-followup-summary.py build_overview at 45487e4 '
                             '(unchanged since 63ce2845, the copy the live site was staged with)',
                 'catlog_errors': 'tools/human_review.py catlog_errors at 45487e4'},
    }
    for selection, name in (('catalogue', 'overview_freeze.json'), ('site', 'overview_freeze_site_selection.json')):
        out = {**head, 'selection': selection, 'selection_counts': selections[selection], **one(selection, errors)}
        out['selection_note'] = (
            'Every record of the frozen export with a kcat, Km or kcat/Km in catalog units: the catalogue the paper counts '
            '(140,147 records; the 203 left out hold only values printed over a mass concentration, which these figures '
            'never use).' if selection == 'catalogue' else
            'Only the records the site build would show (papers done in papers.tsv), for the comparison with the live site; '
            'the paper counts the catalogue selection (overview_freeze.json).')
        (OUT / name).write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
        fp = out['overview']['from_paper']
        print(selection, name, fp['records'], 'records', fp['papers'], 'papers')


if __name__ == '__main__':
    main()
