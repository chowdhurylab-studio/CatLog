"""The website's CatLog rows and its counts against the databases, built from the export frozen for the paper.

Runs in a git worktree of tag paper-catalog-freeze-20261116 whose frozen export copies are unpacked in place
(catlog_wide.jsonl at the top, work/database_compare.json, sources/db_values.tsv; README.md says how), with the tag's
tools/site_release.py: each record through v2_row, then condition_notes and garbled_notes and the unique record keys,
exactly as `catlog.py site build` does before it hands the rows to the exporter (site_release.build), and
database_stats(rows, papers), which the build passes to the exporter as the manifest's summary.database_comparison
(Stats S17-S20 and the Compared-with-databases part read it).

Two selections, each in its own folder under OUTDIR:
  catalogue/  every record of the frozen export with a kcat, Km or kcat/Km in catalog units (139,944 of its 140,147;
              the other 203 hold only values printed over a mass concentration, which the site never shows): the
              catalogue the paper counts
  site/       only the records `site build` would show (site_release._v2_done: papers whose papers.tsv status is
              done), to compare with the live site, which keeps the earlier version's rows for every other paper

Two differences from `site build`, both outside the keys the figures read:
  - site_release._canonical (a record's canonical UniProt sequence, tools/sequences.py, which fetches from UniProt
    when its local files lack the accession; those files are not in the worktree) is replaced by '' so nothing goes
    online: canonical_sequence is empty. The figures never read it, and the exporter's primary_uniprot_id does not
    depend on it (realkcat data_store._identity_resolution_state reads accessions and sequence_resolved only).
  - urllib.request.urlopen is blocked, so any other lookup would stop the run instead of going online (none did).

  python3 -B site_rows_freeze.py WORKTREE OUTDIR
"""
import csv
import gc
import json
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

WT = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
sys.path[:0] = [str(WT), str(WT / 'tools')]
import site_release as sr  # noqa: E402  (the tag's)

assert Path(sr.__file__).resolve() == WT / 'tools' / 'site_release.py', sr.__file__
assert sr.ROOT == WT, sr.ROOT


def _blocked(*args, **kwargs):
    raise RuntimeError(f'network call blocked: {str(args[0])[:200]}')


urllib.request.urlopen = _blocked
sr._canonical = lambda acc: ''

WIDE = WT / 'catlog_wide.jsonl'
queue = list(csv.DictReader(open(WT / 'papers.tsv'), delimiter='\t'))
done = {r['pmid'] for r in queue if r['status'] == 'done'}
empty = {r['pmid'] for r in queue if r['status'] == 'done' and (r.get('kept') or '0') == '0'}
MOLAR = ('kcat', 'km', 'kcat_over_km')


def selected(w, which):
    """site_release._v2_done's rows (which='site'), or every record with a value in catalog units ('catalogue')."""
    if not any(w.get(k) is not None for k in MOLAR):
        return False
    return which == 'catalogue' or str(w['pubmed_id']) in done


# 1. database_stats over each selection (the whole export in memory once, as _v2_done reads it)
wide = [json.loads(line) for line in open(WIDE) if line.strip()]
papers_all = {str(w['pubmed_id']) for w in wide}
counts = {}
for which in ('catalogue', 'site'):
    rows = [w for w in wide if selected(w, which)]
    # _v2_done: the papers of the selected records' export rows, and done papers that gave no value;
    # catalogue: every paper of the export, and done papers that gave no value
    papers = ({str(w['pubmed_id']) for w in wide if str(w['pubmed_id']) in done} | empty) if which == 'site' \
        else papers_all | empty
    (OUT / which).mkdir(parents=True, exist_ok=True)
    stats = sr.database_stats(rows, papers)
    (OUT / which / 'database_stats.json').write_text(json.dumps(stats, indent=1, ensure_ascii=False))
    counts[which] = {'records': len(rows), 'papers_with_records': len({str(w['pubmed_id']) for w in rows}),
                     'papers_passed': len(papers)}
    del rows
del wide
gc.collect()

# 2. the rows, paper by paper (condition_notes and garbled_notes work within a paper), written in the export's order
offsets = defaultdict(list)  # paper -> [(line number, byte offset)]
with open(WIDE, 'rb') as fh:
    number, at = 0, 0
    for line in fh:
        if line.strip():
            pid = json.loads(line)['pubmed_id']
            offsets[str(pid)].append((number, at))
            number += 1
        at += len(line)
built = {}  # line number -> (selected for site, row dict)
with open(WIDE, 'rb') as fh:
    for pid, places in offsets.items():
        pairs, numbers = [], []
        for number, at in places:
            fh.seek(at)
            w = json.loads(fh.readline())
            if selected(w, 'catalogue'):
                pairs.append((w, sr.v2_row(w)))
                numbers.append(number)
        sr.condition_notes(pairs)
        sr.garbled_notes(pairs)
        for number, (w, r) in zip(numbers, pairs):  # kept as text: a dict per record would hold gigabytes
            built[number] = (selected(w, 'site'), r['measurement_key'], (w.get('row_ids') or ['x'])[0],
                             json.dumps(r, ensure_ascii=False, sort_keys=True))
for which in ('catalogue', 'site'):
    seen, n = set(), 0
    with open(OUT / which / 'v2_rows.jsonl', 'w') as out:
        for number in sorted(built):
            site, key, first_row, text = built[number]
            if which == 'site' and not site:
                continue
            if key in seen:  # site_release.build: the viewer index needs unique record keys
                r = json.loads(text)
                r['measurement_key'] = r['review_key'] = f"{key}-{first_row}"
                key, text = r['measurement_key'], json.dumps(r, ensure_ascii=False, sort_keys=True)
                counts[which]['keys_made_unique'] = counts[which].get('keys_made_unique', 0) + 1
            seen.add(key)
            out.write(text + '\n')
            n += 1
    counts[which]['v2_rows'] = n
(OUT / 'selections.json').write_text(json.dumps(counts, indent=1) + '\n')
print(json.dumps(counts, indent=1))
