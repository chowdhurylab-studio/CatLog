#!/bin/bash
# Recount the inputs of the site-derived figures at the paper's freeze, start to finish (README.md: what each step does).
#
#   bash run_freeze.sh            writes into this folder
#   bash run_freeze.sh check      writes into a folder inside the worktree and says which outputs match this folder's
#
# Needs about 3 GB in /private/tmp for a while; stops under 10 GB free. The worktree is removed at the end, also on a
# failure. Nothing is written to the main checkout outside this folder, nor to ~/Documents/realkcat (read only: the
# site's exporter and its .venv).
set -euo pipefail
MAIN='<the CatLog folder>'
HERE=$(cd "$(dirname "$0")" && pwd)
WT='<the session temp folder>/site_derived_freeze'
TAG=paper-catalog-freeze-20261116
FREEZE=$MAIN/work/paper_freeze_20261116
OLD='<the earlier CatLog folder>'

free=$(df -g /private/tmp | awk 'NR==2 {print $4}')
if [ "$free" -lt 10 ]; then echo "only ${free} GB free in /private/tmp: stopping (the owner's 10 GB floor)"; exit 1; fi

# 1. a worktree of the tag, the frozen export copies unpacked where its code reads them (FREEZE.md, "Counting at the snapshot")
git -C "$MAIN" worktree add --detach "$WT" "$TAG"
trap 'git -C "$MAIN" worktree remove --force "$WT"' EXIT
(cd "$FREEZE" && shasum -a 256 -c SHA256_gz.txt)
mkdir -p "$WT/work/dbcheck_20261012" "$WT/sources/ref"
gzip -dc "$FREEZE/catlog_wide.jsonl.gz" > "$WT/catlog_wide.jsonl"
gzip -dc "$FREEZE/catlog_bounds.jsonl.gz" > "$WT/catlog_bounds.jsonl"
gzip -dc "$FREEZE/database_compare.json.gz" > "$WT/work/database_compare.json"
gzip -dc "$FREEZE/db_unmatched.tsv.gz" > "$WT/work/db_unmatched.tsv"
gzip -dc "$FREEZE/new_to_databases.tsv.gz" > "$WT/work/dbcheck_20261012/new_to_databases.tsv"
gzip -dc "$FREEZE/db_values.tsv.gz" > "$WT/sources/db_values.tsv"
gzip -dc "$FREEZE/pubmed_years.jsonl.gz" > "$WT/sources/ref/pubmed_years.jsonl"
# not in git and not among the copies: the values a database check found wrong that wait for an audit (last written
# 12 Nov 21:39, before the freeze, so the freeze's file); inputs.sha256 holds its hash
cp -p "$MAIN/work/audit_priority.txt" "$WT/work/audit_priority.txt"
(cd "$WT" && shasum -a 256 -c "$HERE/inputs.sha256")

OUT=$HERE
if [ "${1:-}" = check ]; then OUT=$WT/site_build/check; fi
mkdir -p "$OUT"
ROWS=$WT/site_build/freeze_rows

# 2. Figure 3: tools/human_review.catlog_errors() on the tag's catalogue files
python3 -B "$HERE/catlog_errors_freeze.py" "$WT" "$OUT/catlog_errors_freeze.json"
# 3. the site's rows (site_release.v2_row and the build's steps) and its database counts (database_stats), two selections
python3 -B "$HERE/site_rows_freeze.py" "$WT" "$ROWS"
# 4. the site's exporter on each selection (as site_release.build runs it, without --human-marks and
#    --publication-years, which feed no figure here), under realkcat's .venv, no bytecode written
pids=()
for SEL in catalogue site; do
  (cd "$WT" && env PYTHONDONTWRITEBYTECODE=1 "$OLD/.venv/bin/python" -B "$WT/tools/export_site.py" \
      "$OLD/.agents/realkcat/build-public-static-snapshot.py" --database-stats "$ROWS/$SEL/database_stats.json" \
      --source-checkout "$OLD" --verified-path "$ROWS/$SEL/v2_rows.jsonl" --out-dir "$ROWS/$SEL/bundle" \
      > "$ROWS/$SEL/exporter.log" 2>&1) &
  pids+=($!)
done
for p in "${pids[@]}"; do wait "$p"; done
# 5. the Stats overview (build_overview of the site's own builder) and each figure's numbers
python3 -B "$HERE/overview_freeze.py" "$WT" "$ROWS" "$MAIN" "$OUT"
# 6. beside the live site (the build of 17 November): live_comparison.json, and the same as a table on the terminal
python3 -B "$HERE/compare_live.py" "$MAIN" "$OUT"

if [ "$OUT" != "$HERE" ]; then
  for f in catlog_errors_freeze.json overview_freeze.json overview_freeze_site_selection.json live_comparison.json; do
    if cmp -s "$OUT/$f" "$HERE/$f"; then echo "same bytes: $f"; else echo "DIFFERS: $f"; fi
  done
fi
