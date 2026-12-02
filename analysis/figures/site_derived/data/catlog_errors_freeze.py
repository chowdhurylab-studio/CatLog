"""Stats Figure 3 (errors caught by CatLog's own checks) at the paper's freeze.

Runs tools/human_review.catlog_errors() of a git worktree of tag paper-catalog-freeze-20261116, so every catalogue file
it reads (catalog.jsonl, rejected.jsonl, log.tsv, sources/database_corrections.tsv) is the tag's. One input is not in
git: work/audit_priority.txt (the values a database check found wrong that wait for an audit, dbcheck.audit_first);
the copy in the main checkout was last written 12 Nov 21:39, before the freeze, so it is the freeze's file.

The site copies catlog_errors() into overview.quality.catlog_errors through marks_quality(), which keeps whole counts
only (build-catlog-followup-summary.py whole_counts); this writes both, and the rows Figure 3 draws (STATS_ERROR_ROUTES
of cloudflare/app/catlog-static.js, with statsErrorsFigure's notes and bar parts).

  python3 -B catlog_errors_freeze.py WORKTREE OUT.json
"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

WT = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2])
sys.path[:0] = [str(WT), str(WT / 'tools')]
import catlog  # noqa: E402  (the worktree's)
import human_review  # noqa: E402

assert Path(catlog.__file__).resolve().parent == WT, catlog.__file__
spec = importlib.util.spec_from_file_location('summary', WT / 'cloudflare/site_base/scripts/build-catlog-followup-summary.py')
summary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(summary)

# (route key, the name Figure 3 prints), cloudflare/app/catlog-static.js STATS_ERROR_ROUTES
ROUTES = [('audit', 'AI audits'), ('sweep', 'Follow-up searches for the same kind of error'),
          ('difference_check', 'Paper checks of database differences'), ('unit_fix', 'Units the paper misprinted'),
          ('misread_cell', 'Cells misread'), ('label_fix', 'Wrong organism labels')]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rows(errors):
    """The bars statsErrorsFigure draws: per route its values, papers, the note under its name and its bar parts."""
    out = []
    for key, name in ROUTES:
        r = errors.get(key) or {}
        v = r.get('values') or 0
        if not v:
            continue  # the page leaves a route with no values out
        note, parts = '', [['', v]]
        if key == 'audit' and r.get('corrected') is not None and r['removed'] + r['corrected'] == v:
            note = f"{r['removed']:,} removed, {r['corrected']:,} corrected" if r['removed'] else 'all corrected'
            parts = [[k, r[k]] for k in ('removed', 'corrected') if r[k]] if r['corrected'] else parts
        elif key == 'sweep':  # statsErrorKinds / statsErrorParts
            rep, part, other = r.get('reprinted', 0), r.get('partial_constant', 0), r.get('other')
            if rep + part + (other or 0) > v or (other is not None and rep + part + other != v):
                note = 'all removed'
            else:
                kinds = [f'{rep:,} reprinted from an earlier paper' if rep else '',
                         f'{part:,} per-product (partial) rate constants' if part else '',
                         f"{other:,} {'other' if other == 1 else 'others'}" if other and (rep or part) else '']
                kinds = ', '.join(k for k in kinds if k)
                note = f'all removed: {kinds}' if kinds else 'all removed'
            if other is not None and rep + part + other == v:
                parts = [[k, n] for k, n in (('reprinted from an earlier paper', rep),
                                             ('per-product (partial) rate constants', part), ('others', other)) if n]
        elif key in ('unit_fix', 'misread_cell', 'label_fix'):
            note = 'corrected'
        elif key == 'difference_check' and r.get('removed') is not None:
            rest = v - r['removed'] - r['corrected']
            fate = [f"{r['removed']:,} removed" if r['removed'] else '', f"{r['corrected']:,} corrected" if r['corrected'] else '',
                    f'{rest:,} awaiting a further check' if rest else '']
            fate = [x for x in fate if x]
            note = f"all {fate[0].split(' ', 1)[1]}" if len(fate) == 1 and v > 1 else ', '.join(fate)
            parts = [[k, n] for k, n in (('corrected', r['corrected']), ('removed', r['removed']),
                                         ('awaiting a further check', rest)) if n]
        out.append({'key': key, 'name': name, 'values': v, 'papers': r.get('papers'), 'note': note, 'parts': parts})
    a = errors['all']
    out.append({'key': 'all', 'name': 'All, each value once', 'values': a['values'], 'papers': a['papers'], 'note': '',
                'parts': [['', a['values']]]})
    return out


errors = human_review.catlog_errors()
audited, wrong, corrected, labels = catlog.audit_summary(split=True)
t_audited, t_wrong, t_corrected, t_labels = catlog.audit_summary(targeted=True, split=True)
head = (WT / '.git').read_text().strip() if (WT / '.git').is_file() else ''
result = {
    'what': "Stats Figure 3, 'Errors caught by CatLog's checks', counted on the catalogue frozen for the paper",
    'computed_by': {'function': 'tools/human_review.py catlog_errors() (overview.quality.catlog_errors on the site)',
                    'code_commit': '45487e4ee93167fcc2a30e12b75217cb19d52c77 (tag paper-catalog-freeze-20261116)',
                    'script': 'writing/figures/site_derived/data/catlog_errors_freeze.py'},
    'inputs_sha256': {f: sha(WT / f) for f in ('catalog.jsonl', 'rejected.jsonl', 'log.tsv',
                                                'sources/database_corrections.tsv', 'work/audit_priority.txt')},
    'catlog_errors': errors,
    'catlog_errors_as_site_keeps_it': summary.whole_counts(errors),
    'figure_rows': rows(errors),
    'random_audit': {'values': audited, 'wrong': wrong, 'unit_corrected': corrected, 'labels_corrected': labels},
    'targeted_audits': {'values': t_audited, 'wrong': t_wrong, 'unit_corrected': t_corrected, 'labels_corrected': t_labels},
}
assert result['catlog_errors_as_site_keeps_it'] == errors, 'a count is not a whole count'
OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + '\n')
print(json.dumps({k: result[k] for k in ('catlog_errors', 'random_audit', 'targeted_audits')}, indent=1))
