"""Sanity check: the frozen counts beside the live website's, figure by figure.

The live site (catlog.structf.studio, data ID 8db9c0ae47) is the build of 17 November 07:33 (site_build/build.json,
134,294 records read by CatLog from 9,724 papers, published 17 Nov 12:54). Two overviews of that one build are on disk:
  served       cloudflare/dist/public/data/manifest.edf8ef372220.js: what the site serves and the captures of
               writing/research/site_figures_20261124/captures/ show. cloudflare/overview.py recounted its Figures 7,
               9, 10, S9, S11, S13 and S14 over every accepted record, the earlier version's included.
  catlog_only  site_build/release/tools/catlog-static/data/manifest.e4c9725401ea.js: the same build before that recount
               (the builder as written: CatLog's own records only), the like-for-like comparison for the paper's numbers.
Figure 3 (quality.catlog_errors), S15 and S18-S20 (summary.database_comparison) are the same in both.

  python3 -B compare_live.py MAIN_CHECKOUT OUT_DIR
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from overview_freeze import database_figures  # noqa: E402

MAIN, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
SERVED = MAIN / 'cloudflare/dist/public/data/manifest.edf8ef372220.js'
CATLOG_ONLY = MAIN / 'site_build/release/tools/catlog-static/data/manifest.e4c9725401ea.js'
METRICS = (('kcat', 'kcat'), ('km', 'Km'), ('kcat_over_km', 'kcat/Km'))


def manifest(path):
    first = path.read_text().splitlines()[0]
    return json.loads(first[first.index('{'):first.rindex(';')])


def numbers(ov, dc):
    """The counts that matter per figure, from an overview (overview.from_paper_insights, quality.catlog_errors) and
    a database comparison (summary.database_comparison)."""
    fi, e, n = ov['from_paper_insights'], ov['quality']['catlog_errors'], {}
    for key in ('audit', 'sweep', 'difference_check', 'unit_fix', 'misread_cell', 'label_fix', 'all'):
        if key in e:
            n[f'Fig 3 {key}: values'], n[f'Fig 3 {key}: papers'] = e[key]['values'], e[key]['papers']
    n['Fig 3 sweep: reprinted'] = e['sweep']['reprinted']
    bp = fi['between_papers']
    n.update({f'Fig 7 {k}': bp[k] for k in ('records', 'papers', 'proteins')})
    for m, label in METRICS:
        x = bp['metrics'][m]
        n[f'Fig 7 {label}: pairs'], n[f'Fig 7 {label}: median fold'] = x['pairs'], x['median']
        n[f'Fig 7 {label}: within 2-fold'], n[f'Fig 7 {label}: within 10-fold'] = x['within_2'], x['within_10']
        n[f'Fig 7 {label}: identical left out'] = x['identical_left_out']
        y = bp['same_conditions']['metrics'][m]
        n[f'Fig 7 {label} same T and pH: pairs'], n[f'Fig 7 {label} same T and pH: median fold'] = y['pairs'], y['median']
    sr = fi['substrate_range']
    n.update({f'Fig 9 {k}': sr[k] for k in ('panels', 'records', 'papers', 'enzymes', 'median', 'p25', 'p75',
                                            'at_least_10', 'at_least_1000')})
    mu = fi['mutations']
    n.update({f'Fig 10 {k}': mu[k] for k in ('variants', 'variant_count', 'papers', 'ambiguous', 'no_wild_type', 'no_shared')})
    for m, label in METRICS:
        x = mu['metrics'][m]
        n.update({f'Fig 10 {label}: {k}': x[k] for k in ('n', 'median', 'lower', 'higher', 'tenfold_lower', 'tenfold_higher')})
    su = fi['substitutions']
    n['S9 variants'], n['S9 papers'] = su['variants'], su['papers']
    for m, label in METRICS:
        x = fi['typical'][m]
        n.update({f'S11 {label}: {k}': x[k] for k in ('n', 'papers', 'enzymes', 'median', 'p10', 'p90')})
    te = fi['temperature']
    n.update({f'S13 {k}': te[k] for k in ('records', 'papers', 'enzymes')})
    n.update({f'S13 series: {k}': te['series'][k] for k in ('series', 'records', 'papers', 'median', 'p25', 'p75', 'rising',
                                                           'falling')})
    ks = fi['km_by_size']
    n.update({f'S14 {k}': ks[k] for k in ('records', 'papers', 'enzymes')})
    n.update({f'S14 panels: {k}': ks['panels'][k] for k in ('panels', 'records', 'papers', 'falls', 'rises', 'median_rho')})
    for m, label in METRICS:
        x = fi['printed_units'][m]
        n[f'S15 {label}: values'] = x['values']
        for unit, count in x['units'][:3]:
            n[f'S15 {label}: {unit}'] = count
        n[f'S15 {label}: other'] = x['other']
    f = database_figures(dc, ov)
    for row in f['S18_results_by_database']:
        n[f"S18 {row['database']}: values from papers it lists"] = row['values_from_papers_it_lists']
        n[f"S18 {row['database']}: same number %"] = row['shares_percent']['same']
    for row in f['S19_paired_values_by_database']:
        n[f"S19 {row['database']}: paired"] = row['paired']
        n[f"S19 {row['database']}: corrects"] = row['corrects']
        n[f"S19 {row['database']}: differs"] = row['differs']
    for row in f['S20_corrections_by_cause_and_database']['rows']:
        n[f"S20 {row['database']}: all causes"] = row['all_causes']
        for fam in ('unit', 'decimal', 'elsewhere', 'misprint'):
            n[f"S20 {row['database']}: {fam}"] = row[fam]
    return n


served, catlog_only = manifest(SERVED), manifest(CATLOG_ONLY)
assert served['summary']['database_comparison'] == catlog_only['summary']['database_comparison']
frozen = json.loads((OUT / 'overview_freeze.json').read_text())
frozen_site = json.loads((OUT / 'overview_freeze_site_selection.json').read_text())
columns = {
    'live_served': numbers(served['summary']['overview'], served['summary']['database_comparison']),
    'live_catlog_only': numbers(catlog_only['summary']['overview'], catlog_only['summary']['database_comparison']),
    'freeze_site_selection': numbers(frozen_site['overview'], frozen_site['database_comparison']),
    'freeze_catalogue': numbers(frozen['overview'], frozen['database_comparison']),
}
rows = []
for key in columns['freeze_catalogue']:
    live, cat = columns['live_catlog_only'].get(key), columns['freeze_catalogue'][key]
    rows.append({'count': key, **{c: v.get(key) for c, v in columns.items()},
                 'freeze_catalogue_vs_live_catlog_only_percent':
                     round(100 * (cat - live) / live, 2) if isinstance(live, (int, float)) and live else None})
result = {
    'what': 'The frozen counts beside the live site’s, per figure (compare_live.py)',
    'live_build': {'stamp': '20261117-073340', 'data_id': '8db9c0ae47', 'served_manifest': str(SERVED.relative_to(MAIN)),
                   'catlog_only_manifest': str(CATLOG_ONLY.relative_to(MAIN)),
                   'records_read_by_catlog': catlog_only['summary']['overview']['from_paper']['records'],
                   'papers': catlog_only['summary']['overview']['from_paper']['papers']},
    'columns': {'live_served': 'what the site serves (Figures 7, 9, 10, S9, S11, S13, S14 over every accepted record)',
                'live_catlog_only': 'the same build, CatLog’s own records only',
                'freeze_site_selection': 'the freeze, the records a site build would show (papers done)',
                'freeze_catalogue': 'the freeze, the whole catalogue (overview_freeze.json: what the paper counts)'},
    'rows': rows,
}
(OUT / 'live_comparison.json').write_text(json.dumps(result, indent=1, ensure_ascii=False) + '\n')
fmt = lambda v: '' if v is None else f'{v:,}' if isinstance(v, int) else f'{v:g}'
print('| count | live served | live CatLog only | freeze, site selection | freeze, catalogue | catalogue vs live % |')
print('|---|---:|---:|---:|---:|---:|')
for r in rows:
    print(f"| {r['count']} | {fmt(r['live_served'])} | {fmt(r['live_catlog_only'])} | {fmt(r['freeze_site_selection'])} | "
          f"{fmt(r['freeze_catalogue'])} | {fmt(r['freeze_catalogue_vs_live_catlog_only_percent'])} |")
