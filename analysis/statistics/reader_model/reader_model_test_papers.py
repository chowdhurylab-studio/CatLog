#!/usr/bin/env python3
"""Recount, for the Methods (editor B of the rebuild, 29 November 2026), the critic's "my count" of REBUILD_PLAN.md
"Found by the critic" E2: the reader model of CatLog's stored values on the test's 1,155 analysed papers.

Reads only: the test's scorer output (writing/research/three_way_test_20261118/run/results_set.json, the papers of
rules["printed_here (primary)"].catlog_vs_plain.all.per_paper) and the frozen export
(work/paper_freeze_20261116/catlog_wide.jsonl.gz, its sha256 checked against
paper/evidence/catalog_freeze_20261116/FREEZE.md as paper/evidence/catalog_coverage_20261118/coverage.py checks it).
Each stored value is an `evidence` entry of a record (a computed kcat/Km has none); its model is
provenance[metric].reader_model, classed as coverage.py's model_class does. No paper text is opened.
"""
import gzip, hashlib, json, sys
from collections import Counter
from pathlib import Path

ROOT = Path('<the CatLog folder>')
RS = ROOT / 'writing/research/three_way_test_20261118/run/results_set.json'
EXPORT = ROOT / 'work/paper_freeze_20261116/catlog_wide.jsonl.gz'
SHA = 'e544a0d626682dcc20e34937be6148ef9bafb0e0052fc9936e1b131356553acf'  # FREEZE.md, uncompressed catlog_wide.jsonl


def model_class(m):
    """coverage.py's model_class, copied: 'A>B' is an agent that switched model during its run."""
    parts = [x.strip() for x in (m or '').split('>') if x.strip()]
    if not parts:
        return 'no model named'
    if 'claude-opus-5' in parts:
        return 'Opus 5 in whole or part'
    if set(parts) == {'claude-opus-5-5'}:
        return 'Opus 5.5 alone'
    if set(parts) == {'claude-sonnet-5-5'}:
        return 'Sonnet 5.5 alone'
    return 'other: ' + m


def main():
    rs = json.load(open(RS))
    papers = {p['pmid'] for p in rs['rules']['printed_here (primary)']['catlog_vs_plain']['all']['per_paper']}
    assert len(papers) == rs['papers_scored'] == 1155, len(papers)
    h, c, seen_papers = hashlib.sha256(), Counter(), set()
    with gzip.open(EXPORT, 'rb') as f:
        for line in f:
            h.update(line)
            rec = json.loads(line)
            if rec['pubmed_id'] not in papers:
                continue
            seen_papers.add(rec['pubmed_id'])
            prov = rec.get('provenance') or {}
            for metric in (rec.get('evidence') or {}):
                c[model_class(prov[metric].get('reader_model', '')) if metric in prov else 'no stamp'] += 1
    if h.hexdigest() != SHA:
        sys.exit('the export is not the frozen one')
    total = sum(c.values())
    out = {'papers': len(papers), 'papers_with_a_stored_value_in_the_export': len(seen_papers), 'values': total,
           'by_model': {k: {'n': v, 'pct': round(100 * v / total, 1)} for k, v in c.most_common()}}
    print(json.dumps(out, indent=1))
    json.dump(out, open(Path(__file__).with_suffix('.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
