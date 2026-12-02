"""The kind of error behind every value of Fig. 4a's three bars, counted on the catalogue frozen for the paper.

  removed     the 2,099 values CatLog's own checks removed (removals.tsv, written by removals.py): the 1,145 reprinted and
              369 one-product constants that code names (removals.tsv `code_kind`: the two patterns of the tag's
              tools/human_review.catlog_errors), except 44 whose logged reason gives another kind, listed below by row
              (LISTED: 37 values the same paper prints twice, 4 one-product constants, 3 rows printing another
              compound's cells; CHECK3.md); the other 585 (226 of audits, 359 of searches) by two blind sortings of
              their logged reasons (class/kinds_A.tsv, class/kinds_B.tsv), where the two agree, and by class/decided.tsv
              where they differ (60 rows, all of paper 16431280)
  corrected   the 460 values CatLog's checks corrected and kept (corrected.tsv): organism label = L, unit the paper
              misprints = M, unit read as the paper prints it = U, cell misread = U (3624267: an exponent's 5 read as 6)
  databases   the 4,128 values whose number, as CatLog read it, corrects a database's (../data/overview_freeze.json,
              the website's Figure S20): misprint copied 410 = M, unit or scale 2,622 + decimal slip 450 = U, another
              number 646 = N. Their papers per kind are counted on the frozen export (work/paper_freeze_20261116/
              catlog_wide.jsonl.gz, its sha256 checked against ../data/inputs.sha256) as ../fig4_combined/
              count_relations.py counts them, and must equal its relations.json (984 papers; 491, 226, 323, 77 by cause)

Writes beside this script:
  kinds.tsv   one line per removed value (2,099): row_id, pmid, route (audit or sweep), kind (R P Q L M U N), how (code,
              listed, both sortings, decided)
  kinds.json  values and papers per kind for the three bars, the removed values by route, and the two sortings'
              agreement (rows equal of 585, Cohen's kappa)
Nothing is typed by hand but the kinds' words, the sorted counts the coordinating agent gave and the 44 listed rows,
which are asserted.
The script stops when a count is not its source's.

    python3 -I -B writing/figures/site_derived/fig4_errors/kinds.py      (about 5 s: the export is read once)
"""
import csv
import gzip
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent                       # writing/figures/site_derived/fig4_errors
DATA = HERE.parent / 'data'
MAIN = HERE.parents[3]                                       # the CatLog folder
EXPORT = MAIN / 'work' / 'paper_freeze_20261116' / 'catlog_wide.jsonl.gz'
ERRORS = json.loads((DATA / 'catlog_errors_freeze.json').read_text())
OVERVIEW = json.loads((DATA / 'overview_freeze.json').read_text())
REL = json.loads((HERE.parent / 'fig4_combined' / 'relations.json').read_text())
WANT = dict(line.split()[::-1] for line in (DATA / 'inputs.sha256').read_text().splitlines() if line.strip())

# the kinds, in the bars' order: (words on the art, what the kind means)
KINDS = {
    'R': ('Reprinted from an earlier paper',
          "the value is an earlier paper's measurement printed again (or credited to earlier work), not measured in this "
          "paper"),
    'P': ('One product’s constant',
          "a partial constant, for one product, one cleavage site, one pathway or one metabolite of the reaction, stored "
          "as the enzyme's kcat or kcat/Km"),
    'Q': ('Not kcat, Km or kcat/Km',
          'the printed number is another quantity (Kd, Ki, a half-maximal or Hill constant, an activator constant, Vmax '
          'or an activity, a rate that is not a kcat, a constant of a different kind)'),
    'L': ('Wrong substrate, variant or organism',
          'the number and the constant are right but were stored under a wrong or incomplete label (substrate, variant, '
          'enzyme form, organism, assay)'),
    'M': ('Misprint in the paper',
          'what the paper prints is wrong by its own evidence (a misprinted header or unit, a lone cell slip, a row or '
          'line printed twice or repeating another row, a column the authors worked out wrongly), so the value as '
          'printed cannot stand'),
    'U': ('Unit, scale or decimal point',
          "the paper's print is right and the number was stored (by CatLog, or by a database) at the wrong unit, power "
          "of ten or decimal point"),
    'N': ('Another number',
          'the number stored is from another cell, row or column, is not printed or not measured in the paper (and is '
          'not a reprint), carries a plus-minus the cell does not print, or repeats a value the same paper prints '
          'elsewhere and another record keeps'),
}
FAMILY = {'R': 'right', 'P': 'right', 'Q': 'right', 'L': 'right', 'M': 'wrong', 'U': 'wrong', 'N': 'wrong'}
FAMILIES = {'right': 'the number was right, what it was stored as was not',
            'wrong': "the number stored was wrong, or another record's"}
CODE = {'reprinted': 'R', 'partial constant': 'P'}           # removals.tsv code_kind
# Code's two patterns read 'reprint' anywhere in the logged reason and 'partial constant' at its start. For 44 of the
# 1,514 values they name, the reason gives another kind: each is listed here by paper and row_id, with the words its
# reason opens with and why (CHECK3.md). The script stops when a listed row is not a reprint as code names it, when its
# reason does not open with those words, or when such a reason is not listed.
LISTED = (   # (kind, the reason's opening words, why, {pmid: row_ids})
    ('N', r'reprint of [0-9a-f]{16}\b',
     "a value the same paper prints twice (a sentence restating a table cell, or one table repeating another), removed "
     "as a copy of the record that keeps it: not an earlier paper's, and the two sortings put such copies ('copy of "
     "row ...') under Another number",
     {'10712619': '07d701b8c4992570 0a1ee58c4d5fc9f1 0ad8ecb7ca69291c 305961977d299816 713caf9ec8b8c7fe '
                  '8c6723d55e018726 ad931a02438c5714 e1ea57fde8e578ac',
      '15863831': '0ebeb8ded947f561 50749230e886234a 725354c4d0c8c55a b4b9801dfa3f91c1 b4e424ddee21dc6d '
                  'b999332f82fcd430 d52e97429b2ca339 e69490d58f57dfed f6f6d20efb937d6a f873564836ae5848',
      '17914902': '1d27a221e6a5ba35 20d50f82b2cf2253 7344bdabe7c850ce 88d15efe15d57408 ad7031c1e5874ffb '
                  'cac056522e020849',
      '28516954': '5e66fadb6a1a569b 9faca13bd1fb112a bb0313d39e86d7a7 be7fa819a49a35dd',
      '9880800': '00e9f3cfd62a8a3c 0b7d70389d591bd3 2ff9a81972a368e2 3ca18dbf691c8353 698988fd27e16128 '
                 '70a357ba20f423bb 8b0c3092f6559433 d815cb6245e1a720 fa0b23388d56f53c'}),
    ('P', r'partial constant',
     "a one-product constant: 'reprinted' in its reason says only that Tables 3 and 4 print its table again",
     {'15056909': '130dc2bdee7eebac 1582011ff84c4742 2c09da46c02c37d3 8b71f192ed578a07'}),
    ('M', r"not this compound's value",
     "the paper prints another compound's cells in this row, as its own numbers show (a row repeating another, which "
     "both sortings put under Misprint for 18563901 and 30392152); 'reprint' is only in a file name",
     {'22302521': '12aca703cf8a3d78 1f1a0c8dda2f8e9b 65f58ebecca6df55'}),
)
CORRECTED = {'organism label': 'L', 'unit the paper misprints': 'M', 'unit read as the paper prints it': 'U',
             'cell misread': 'U'}                            # corrected.tsv how
DB_CAUSES = {'unit': 'U', 'decimal': 'U', 'elsewhere': 'N', 'misprint': 'M'}   # the website's four cause families
DB_FAMILY = {c: k for k, cs in {
    'unit': ('unit_not_converted', 'header_scale_inverted', 'header_scale_ignored', 'uM_entered_as_mM', 'mM_entered_as_uM',
             'time_unit', 'power_of_ten', 'printed_number_unit_not_applied', 'time_factor'),
    'decimal': ('decimal_or_exponent_slip',),
    'elsewhere': ('value_from_other_row', 'value_not_in_paper', 'recomputed_ratio'),
    'misprint': ('paper_unit_misprint',)}.items() for c in cs}   # the website's DATABASE_CAUSE_FAMILIES
SORTED_GIVEN = {'R': 165, 'P': 75, 'Q': 118, 'L': 90, 'M': 129, 'U': 1, 'N': 7}   # the 585, as the coordinating agent counted
HOW = ('code', 'listed', 'both sortings', 'decided')


def same(what, a, b):
    if a != b:
        raise SystemExit(f'{what}: {a!r} != {b!r}')


def rows(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def per_kind(pairs):
    """{kind: {'values', 'papers'}} in the bars' order, from (kind, paper) pairs; kinds with no value left out."""
    vals, papers = Counter(), defaultdict(set)
    for kind, paper in pairs:
        vals[kind] += 1
        papers[kind].add(paper)
    return {k: {'values': vals[k], 'papers': len(papers[k])} for k in KINDS if vals[k]}


def kappa(a, b):
    """Cohen's kappa of two sortings of the same rows ({row: kind})."""
    n = len(a)
    po = sum(a[r] == b[r] for r in a) / n
    ca, cb = Counter(a.values()), Counter(b.values())
    pe = sum(ca[k] * cb[k] for k in KINDS) / n / n
    return po, pe, (po - pe) / (1 - pe)


def removed():
    E = ERRORS['catlog_errors']
    rem = rows(HERE / 'removals.tsv')
    same('removed values', len(rem), E['audit']['removed'] + E['sweep']['values'])
    same('one line per value', len({r['row_id'] for r in rem}), len(rem))
    same('removed values, papers (relations.json)', (len(rem), len({r['pmid'] for r in rem})),
         (REL['left']['all']['removed'], REL['left']['all']['removed_papers']))
    same('removed by route', dict(Counter(r['route'] for r in rem)), {'sweep': E['sweep']['values'], 'audit': E['audit']['removed']})
    same('kinds code names', dict(Counter(r['code_kind'] for r in rem if r['code_kind'])),
         {'reprinted': E['sweep']['reprinted'], 'partial constant': E['sweep']['partial_constant']})
    same('code names kinds in searches only', {r['route'] for r in rem if r['code_kind']}, {'sweep'})
    rest = {r['row_id']: r for r in rem if not r['code_kind']}
    same('values left to sort: the audits\' and the searches\' others', len(rest), E['audit']['removed'] + E['sweep']['other'])

    A = {r['row_id']: r for r in rows(HERE / 'class' / 'kinds_A.tsv')}
    B = {r['row_id']: r for r in rows(HERE / 'class' / 'kinds_B.tsv')}
    D = {r['row_id']: r for r in rows(HERE / 'class' / 'decided.tsv')}
    for name, s in (('A', A), ('B', B)):
        same(f'sorting {name}: the rows to sort', set(s), set(rest))
        same(f'sorting {name}: papers as removals.tsv', all(s[r]['pmid'] == rest[r]['pmid'] for r in s), True)
        same(f'sorting {name}: kinds', set(x['kind'] for x in s.values()) <= set(KINDS), True)
    differ = {r for r in A if A[r]['kind'] != B[r]['kind']}
    same('decided.tsv: the rows the sortings differ on', set(D), differ)
    for r, d in D.items():
        same(f'decided.tsv {r}: the sortings as filed', (d['pmid'], d['kind_A'], d['kind_B']),
             (A[r]['pmid'], A[r]['kind'], B[r]['kind']))
        same(f'decided.tsv {r}: one of the two sortings', d['decided'] in (d['kind_A'], d['kind_B']), True)
    by_id, listed = {r['row_id']: r for r in rem}, {}
    for kind, opening, why, ids in LISTED:
        mine = {rid: pmid for pmid, rids in ids.items() for rid in rids.split()}
        for rid, pmid in mine.items():
            r = by_id[rid]
            same(f'listed {rid}: its paper', r['pmid'], pmid)
            same(f'listed {rid}: a reprint as code names it', r['code_kind'], 'reprinted')
            same(f'listed {rid}: its reason opens with the listed words', bool(re.match(opening, r['reason'])), True)
            same(f'listed {rid}: listed once', rid in listed, False)
            listed[rid] = kind
        same(f'listed {kind}: every reprint code names whose reason opens with {opening!r}',
             {r['row_id'] for r in rem if r['code_kind'] == 'reprinted' and re.match(opening, r['reason'])}, set(mine))
    same('listed: 37 values printed twice in one paper, 4 one-product constants, 3 rows of another compound',
         dict(Counter(listed.values())), {'N': 37, 'P': 4, 'M': 3})
    out = []
    for r in rem:
        rid = r['row_id']
        if rid in listed:
            kind, how = listed[rid], 'listed'
        elif r['code_kind']:
            kind, how = CODE[r['code_kind']], 'code'
        elif rid in D:
            kind, how = D[rid]['decided'], 'decided'
        else:
            kind, how = A[rid]['kind'], 'both sortings'
        out.append((rid, r['pmid'], r['route'], kind, how))
    sorted_kinds = Counter(k for rid, _, _, k, how in out if how not in ('code', 'listed'))
    same('the 585 by kind, as the coordinating agent counted them', {k: sorted_kinds[k] for k in KINDS}, SORTED_GIVEN)
    a, b = {r: A[r]['kind'] for r in A}, {r: B[r]['kind'] for r in B}
    po, pe, k = kappa(a, b)
    same('rows equal in the two sortings', len(a) - len(differ), 525)
    with open(HERE / 'kinds.tsv', 'w', encoding='utf-8', newline='') as f:
        f.write('row_id\tpmid\troute\tkind\thow\n')
        for line in out:
            f.write('\t'.join(line) + '\n')
    bar = {'label': 'Removed from CatLog', 'values': len(out), 'papers': len({p for _, p, _, _, _ in out}),
           'by_kind': per_kind((kind, p) for _, p, _, kind, _ in out),
           'by_route': {route: per_kind((kind, p) for _, p, rt, kind, _ in out if rt == route) for route in ('audit', 'sweep')},
           'how': {h: sum(1 for x in out if x[4] == h) for h in HOW},
           'how_by_kind': {h: {k: v['values'] for k, v in per_kind((kind, p) for _, p, _, kind, hw in out if hw == h).items()}
                           for h in HOW},
           'listed': [{'kind': kind, 'code_named': 'R', 'values': sum(len(x.split()) for x in ids.values()),
                       'papers': sorted(ids), 'reason_opens': opening, 'why': why} for kind, opening, why, ids in LISTED]}
    same('removed: 2,099 values in 158 papers', (bar['values'], bar['papers']), (2099, 158))
    same('removed: kinds add up', sum(v['values'] for v in bar['by_kind'].values()), 2099)
    sortings = {'rows': len(a), 'equal': len(a) - len(differ), 'share_equal': round(po, 4), 'chance_agreement': round(pe, 4),
                'cohen_kappa': round(k, 4),
                'A': {x: n for x, n in sorted(Counter(a.values()).items(), key=lambda t: list(KINDS).index(t[0]))},
                'B': {x: n for x, n in sorted(Counter(b.values()).items(), key=lambda t: list(KINDS).index(t[0]))},
                'differ': {'values': len(differ), 'papers': dict(Counter(A[r]['pmid'] for r in differ)),
                           'pairs': {f'A {x} / B {y}': n for (x, y), n in Counter((a[r], b[r]) for r in differ).items()},
                           'reasons': sorted({next(x['reason'] for x in rem if x['row_id'] == r) for r in differ}),
                           'decided': dict(Counter(D[r]['decided'] for r in D)),
                           'why': sorted({D[r]['reason'] for r in D})},
                'after_decision': {x: sorted_kinds[x] for x in KINDS}}
    return bar, sortings


def corrected():
    cor = rows(HERE / 'corrected.tsv')
    same('corrected values, papers (relations.json)', (len(cor), len({r['pmid'] for r in cor})),
         (REL['left']['all']['corrected'], REL['left']['all']['corrected_papers']))
    same('every correction has a kind', {r['how'] for r in cor} <= set(CORRECTED), True)
    E = ERRORS['catlog_errors']
    how = Counter(r['how'] for r in cor)
    same('organism labels: all of the label check', (how['organism label'], len({r['pmid'] for r in cor if r['how'] == 'organism label'})),
         (E['label_fix']['values'], E['label_fix']['papers']))
    same('cells misread: all of that check', how['cell misread'], E['misread_cell']['values'])
    bar = {'label': 'Corrected in CatLog', 'values': len(cor), 'papers': len({r['pmid'] for r in cor}),
           'by_kind': per_kind((CORRECTED[r['how']], r['pmid']) for r in cor),
           'from': {h: {'kind': CORRECTED[h], 'values': how[h]} for h in CORRECTED}}
    same('corrected: 460 values in 32 papers', (bar['values'], bar['papers']), (460, 32))
    return bar


def databases():
    fig = OVERVIEW['figures']['S20_corrections_by_cause_and_database']
    whole = fig['rows'][-1]
    same('S20: its last row counts each value once', whole['database'], 'All, each value once')
    corr = OVERVIEW['database_comparison']['corrections']
    same('every cause of the website belongs to one family', set(corr['by_cause']) <= set(DB_FAMILY), True)
    # the papers per kind: the frozen export, read as count_relations.py reads it
    digest, seen, papers, values = hashlib.sha256(), set(), defaultdict(set), Counter()
    by_family = defaultdict(set)
    with gzip.open(EXPORT, 'rb') as fh:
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
                same(f'{rid}: one value, one line', rid in seen, False)
                seen.add(rid)
                if c['status'] != 'corrected':
                    continue
                fam = DB_FAMILY[c.get('cause') or c.get('relation')]
                values[fam] += 1
                by_family[fam].add(str(w['pubmed_id']))
                papers[DB_CAUSES[fam]].add(str(w['pubmed_id']))
    same('the frozen export', digest.hexdigest(), WANT['catlog_wide.jsonl'])
    same('values by cause: export and S20', dict(values), {f: whole[f] for f in DB_CAUSES})
    same('papers by cause: export and relations.json', {f: len(s) for f, s in by_family.items()},
         REL['found_by']['papers_by_cause'])
    every = set().union(*papers.values())
    same('papers: export and relations.json', len(every), REL['papers']['all_databases'])
    kinds = Counter()
    for f, k in DB_CAUSES.items():
        kinds[k] += whole[f]
    bar = {'label': 'In the databases', 'values': whole['all_causes'], 'papers': len(every),
           'by_kind': {k: {'values': kinds[k], 'papers': len(papers[k])} for k in KINDS if kinds[k]},
           'from': {f: {'kind': DB_CAUSES[f], 'values': whole[f], 'papers': len(by_family[f])} for f in DB_CAUSES}}
    same('databases: 4,128 values in 984 papers', (bar['values'], bar['papers']), (4128, 984))
    same('databases: misprint copied 410 = M, unit or scale and decimal slip 3,072 = U, another number 646 = N',
         {k: v['values'] for k, v in bar['by_kind'].items()}, {'M': 410, 'U': 3072, 'N': 646})
    return bar


def main():
    rem, sortings = removed()
    cor = corrected()
    db = databases()
    out = {'what': "Fig. 4a: the kind of error behind each value of its three bars (the catalogue frozen for the paper)",
           'script': 'writing/figures/site_derived/fig4_errors/kinds.py',
           'kinds': {k: {'words': w, 'definition': d, 'family': FAMILIES[FAMILY[k]]} for k, (w, d) in KINDS.items()},
           'bars': {'removed': rem, 'corrected': cor, 'databases': db},
           'sortings': sortings,
           'checked_in_catlog_values_only': ['R', 'P', 'Q', 'L']}
    for name, bar in out['bars'].items():
        same(f'{name}: kinds add up', sum(v['values'] for v in bar['by_kind'].values()), bar['values'])
    (HERE / 'kinds.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    for name, bar in out['bars'].items():
        print(f"{name}: {bar['values']:,} values in {bar['papers']:,} papers;",
              ', '.join(f"{k} {v['values']:,} ({v['papers']:,})" for k, v in bar['by_kind'].items()))
    s = sortings
    print(f"sortings: {s['equal']} of {s['rows']} rows equal ({100 * s['share_equal']:.1f}%), Cohen's kappa {s['cohen_kappa']:.3f}"
          f" (chance {s['chance_agreement']:.3f}); differ: {s['differ']['papers']} {s['differ']['pairs']}, decided"
          f" {s['differ']['decided']}")


if __name__ == '__main__':
    main()
