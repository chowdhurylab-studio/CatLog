"""Fig. 2f, one bar per database: every number of the panel and of its reconciliation (README.md) recounted from the
frozen export itself, written to recount.json beside this file. build_fig2f.py reads recount.json and stops unless it
equals the website code's counts (../data/overview_freeze.json) and Fig. 2's own (../../fig3/v2/data/snapshot.json), so
the drawn numbers rest on two separate counts.

Reads only (the catalogue frozen for the paper, tag paper-catalog-freeze-20261116; FREEZE.md), each checked against its
sha256 there:
  work/paper_freeze_20261116/catlog_wide.jsonl.gz       the export: one record per line, each value's `database_check`
  work/paper_freeze_20261116/database_compare.json.gz   the comparison's table (values_by_category), the pooled counts
                                                        of Fig. 2f and the Results
  work/paper_freeze_20261116/db_values.tsv.gz           the databases' values: which database lists which paper, for
                                                        the values that are not compared, and the numbers it lists where
                                                        it lists other values only

Per database, a compared value is one of the parts below by what that database lists for it (`kind`, the rules of
tools/site_release.py database_kind at the freeze tag, written again here). Pooled, a value has one result over the six
databases (tools/dbcompare.py: the first that applies of same number; a different number; same number under another
name; in no database).

The panel draws other_values_only and none_of_this_constant as one part, In another database only. The keys above stay
as they were (two parts); `in_another_database` counts the one part: per database, by pooled result, and each value
once (a value in one of the two parts of one bar and in the other of another bar is one value there, two in the
two parts' own counts).

A differing number is not always in the part Different number of its database's bar: tools/dbcompare.py sets one such
number against a value, and none where a database lists CatLog's; a database's other differing number is in that part
only when it pairs with this value alone at an exact unit factor, or equals the one set against the value within 2% or to
two figures, and else counts as Lists other values only. `other_values_only` bounds how many values that can be.

Run:  python3 -I -B writing/figures/site_derived/fig2f_databases/recount.py        (about 10 s)
"""
import gzip
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent            # writing/figures/site_derived/fig2f_databases
ROOT = HERE.parents[3]                            # the CatLog folder
FREEZE = ROOT / 'work' / 'paper_freeze_20261116'
SHA = {  # of the uncompressed files (FREEZE.md; ../data/inputs.sha256)
    'catlog_wide.jsonl': 'e544a0d626682dcc20e34937be6148ef9bafb0e0052fc9936e1b131356553acf',
    'database_compare.json': 'c2f22dacbf219a960c07355dea92ecc4f7776650b1769e30ed3a381aac6e3ed4',
    'db_values.tsv': '23d3fe3abce8ffc40a5ada3215c9a48ff43fd893111878f77800e5363f892d4a',
}
DATABASES = ('BRENDA', 'SABIO-RK', 'OED', 'SKiD', 'STRENDA', 'UniProt')      # the export's names, the paper's order
# kinds of listing -> the panel's parts
PART = {'same': 'same', 'same_rounded': 'same', 'same_number_other_label': 'other_name',
        'corrected': 'different', 'differs': 'different', 'other_number': 'different', 'another_measurement': 'different',
        'other_values_only': 'other_values_only', 'parameter_absent': 'none_of_this_constant', 'value_absent': 'in_no_database'}
PARTS = ('same', 'other_name', 'different', 'other_values_only', 'none_of_this_constant', 'in_no_database')
ANOTHER = ('other_values_only', 'none_of_this_constant')                    # one part on the art: In another database only
# a value's own result over the six databases (its `status`), in the art's words
RESULT = {'confirmed': 'same', 'same_number_other_label': 'other_name', 'corrected': 'different', 'differs': 'different',
          'new': 'in_no_database'}
FIELD = {'kcat': 'kcat', 'Km': 'km', 'kcat/Km': 'kcat_over_km'}              # the export's column of a constant (s^-1, mM, mM^-1 s^-1)


def stop(what):
    raise SystemExit(f'recount.py: {what}')


def lines(name):
    """The lines of a frozen file (bytes), its sha256 checked at the end."""
    digest = hashlib.sha256()
    with gzip.open(FREEZE / f'{name}.gz', 'rb') as fh:
        for raw in fh:
            digest.update(raw)
            yield raw
    if digest.hexdigest() != SHA[name]:
        stop(f'{name} is not the frozen file')


def kind(c, s):
    """How database s lists a compared value (its database_check c)."""
    status = c['status']
    if c.get('paper_not_in_databases') or s not in (c.get('paper_sources') or [s]):
        return 'paper_absent'                     # the database lists nothing from the paper
    if status == 'new':
        return 'value_absent'                     # no database lists the value
    if s in (c.get('rounded') or {}):
        return 'same_rounded'                     # the same number, rounded to one or two figures
    if s in (c.get('sources') or []):
        return 'same' if status == 'confirmed' else status
    if any(s in g['sources'] for g in c.get('other_labels') or []):
        return 'same_number_other_label'
    if s in (c.get('other_values') or {}):
        return 'other_number'                     # another number for this value
    if s in (c.get('other_measurement') or {}):
        return 'another_measurement'              # its number, a check of the paper found, is another record's
    if s in (c.get('no_metric') or []):
        return 'parameter_absent'                 # none of this constant from the paper
    if s in (c.get('other_numbers') or []):
        return 'other_values_only'                # other values of this constant from the paper, not this one
    stop(f'a listing with no kind: {s} {c}')


def main():
    per_kind = {s: Counter() for s in DATABASES}             # every kind, paper_absent included
    per_part = {s: Counter() for s in DATABASES}
    by_result = {s: {p: Counter() for p in PARTS} for s in DATABASES}        # a part's values by their pooled result
    status, results, listed_by, same_in = Counter(), Counter(), Counter(), Counter()
    once = {p: Counter() for p in PARTS}                     # each value once: in this part of one bar or more, by result
    once_another = Counter()                                 # the same for the panel's part In another database only
    papers_of = {s: set() for s in DATABASES}
    papers = {'all': set(), 'compared': set(), 'no_database': set()}
    not_compared = []                                        # the paper of each value over a mass concentration
    held = defaultdict(list)                                 # (paper, constant) -> CatLog's compared values
    only = Counter()                                         # (paper, constant, database) -> its values in Lists other values only
    records = values = 0
    for raw in lines('catlog_wide.jsonl'):
        if not raw.strip():
            continue
        w = json.loads(raw)
        records += 1
        pmid = str(w['pubmed_id'])
        mass = {m for m, field in (('Km', 'km_mg_per_ml'), ('kcat/Km', 'kcat_over_km_ml_per_mg_s')) if w.get(field) is not None}
        for m, c in (w.get('database_check') or {}).items():
            if c.get('reason') == 'calculated':              # a kcat/Km the export works out: not a value of the paper's
                continue
            values += 1
            papers['all'].add(pmid)
            if m in mass:
                if c['status'] != 'not_compared':
                    stop('a value over a mass concentration was compared')
                not_compared.append(pmid)
                continue
            if c['status'] not in RESULT:
                stop(f"a status this script does not know: {c['status']}")
            status[c['status']] += 1
            papers['compared'].add(pmid)
            if not w[FIELD[m]] > 0:
                stop('a compared value that is not positive')
            held[pmid, m].append(w[FIELD[m]])
            result = RESULT[c['status']]
            if c.get('paper_not_in_databases'):
                result = 'paper_in_no_database'
                papers['no_database'].add(pmid)
            results[result] += 1
            seen, n, n_same = set(), 0, 0
            for s in DATABASES:
                k = kind(c, s)
                per_kind[s][k] += 1
                if k == 'paper_absent':
                    continue
                p = PART[k]
                n += 1
                per_part[s][p] += 1
                by_result[s][p][result] += 1
                papers_of[s].add(pmid)
                if p == 'other_values_only':
                    only[pmid, m, s] += 1
                seen.add(p)
                n_same += p == 'same'
            listed_by[n] += 1
            if n_same:
                same_in[n_same] += 1
            for p in seen:
                once[p][result] += 1
            if seen & set(ANOTHER):
                once_another[result] += 1

    table = json.loads(b''.join(lines('database_compare.json')))['values_by_category']
    lists = defaultdict(set)                                 # paper -> the databases with a value from it
    numbers = defaultdict(list)                              # (paper, constant, database) -> the numbers it lists
    mass_papers = set(not_compared)
    for i, raw in enumerate(lines('db_values.tsv')):
        f = raw.decode().rstrip('\n').split('\t')
        if i == 0:
            if f[:5] != ['source', 'pmid', 'ec', 'metric', 'value']:
                stop('db_values.tsv has other columns')
            continue
        try:
            x = float(f[4])
        except ValueError:
            continue
        if not x > 0 or f[0] not in DATABASES:
            continue
        if f[1] in mass_papers:
            lists[f[1]].add(f[0])
        if (f[1], f[3], f[0]) in only:
            numbers[f[1], f[3], f[0]].append(x)
    # which database lists a paper, from the table and from the values compared: the same for the papers that have both
    for p in mass_papers & papers['compared']:
        if {s for s in DATABASES if p in papers_of[s]} != lists[p]:
            stop(f'{p}: the databases that list it')
    none_lists = papers['no_database'] | {p for p in mass_papers - papers['compared'] if not lists[p]}
    # Lists other values only: the database's numbers there that no CatLog value of the paper is within 2% of. Only such a
    # number can differ from a value, and it is compared with one value only, so at most this many of the part's values
    # (the smaller of the two, per paper and constant) have one
    differing = {s: {'values': 0, 'numbers_no_catlog_value_is_near': 0, 'values_with_a_differing_number_at_most': 0} for s in DATABASES}
    for (pmid, m, s), n in only.items():
        if not numbers[pmid, m, s]:
            stop(f'{pmid} {m}: {s} lists other values only, but none')
        far = [x for x in numbers[pmid, m, s] if not any(abs(x - y) <= 0.02 * max(x, y) for y in held[pmid, m])]
        differing[s]['values'] += n
        differing[s]['numbers_no_catlog_value_is_near'] += len(far)
        differing[s]['values_with_a_differing_number_at_most'] += min(n, len(far))
        if differing[s]['values'] > per_part[s]['other_values_only']:
            stop('more values than the part holds')

    out = {
        'what': 'Fig. 2f per database, recounted from the frozen export by recount.py (README.md, "The reconciliation")',
        'inputs_sha256': SHA,
        'records': records, 'values': values, 'papers': len(papers['all']),
        'status': dict(sorted(status.items())),
        'pooled_results_from_the_export': dict(sorted(results.items())),
        'pooled_results_from_the_table': dict(sorted(table.items())),
        'per_database_kinds': {s: dict(sorted(per_kind[s].items())) for s in DATABASES},
        'per_database_parts': {s: {p: per_part[s][p] for p in PARTS} for s in DATABASES},
        'per_database_values': {s: sum(per_part[s].values()) for s in DATABASES},
        'papers_with_a_compared_value': len(papers['compared']),
        'per_database_papers': {s: len(papers_of[s]) for s in DATABASES},
        'papers_in_no_database': len(papers['no_database']),
        'the_same_over_every_paper': {            # with the papers whose every value is printed over a mass concentration
            'papers': len(papers['all']),
            'per_database_papers': {s: len(papers_of[s] | {p for p in mass_papers if s in lists[p]}) for s in DATABASES},
            'papers_in_no_database': len(none_lists)},
        'per_database_parts_by_pooled_result': {s: {p: dict(sorted(by_result[s][p].items())) for p in PARTS} for s in DATABASES},
        'each_value_once_by_part_and_pooled_result': {p: {**dict(sorted(once[p].items())), 'all': sum(once[p].values())}
                                                      for p in PARTS},
        'values_by_number_of_databases_listing_their_paper': {str(k): v for k, v in sorted(listed_by.items())},
        'same_number_values_by_number_of_databases_listing_it': {str(k): v for k, v in sorted(same_in.items())},
        'other_values_only': differing,
        'not_compared': {
            'values': len(not_compared),
            'from_papers_no_database_lists': sum(not lists[p] for p in not_compared),
            'from_papers_a_database_lists': sum(bool(lists[p]) for p in not_compared),
            'from_papers_this_database_lists': {s: sum(s in lists[p] for p in not_compared) for s in DATABASES}},
        'in_another_database': {
            'what': "the panel's part In another database only: other_values_only and none_of_this_constant together",
            'per_database': {s: sum(per_part[s][p] for p in ANOTHER) for s in DATABASES},
            'per_database_by_pooled_result': {s: dict(sorted(sum((by_result[s][p] for p in ANOTHER), Counter()).items()))
                                              for s in DATABASES},
            'each_value_once_by_pooled_result': {**dict(sorted(once_another.items())), 'all': sum(once_another.values())}},
    }
    (HERE / 'recount.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    print(f'wrote {(HERE / "recount.json").relative_to(ROOT)}: {records:,} records, {values:,} values, {len(papers["all"]):,} papers')


if __name__ == '__main__':
    main()
