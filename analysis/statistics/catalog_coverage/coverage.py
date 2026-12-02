#!/usr/bin/env python3
"""Recount, from the catalogue frozen for the paper, three counts an audit of the paper made itself
(writing/research/missing_audit_20261117/REPORT.md, gaps 2 and 6), and check its quote of the random audits by model.

1. Values stored with the code's line check waived because the verifier read the cell on the page image
   (`quote_check` on the row in the tag's catalog.jsonl).
2. The reader model of each value (`provenance.reader_model` in the frozen export), over the catalogue and over the
   random test's 147 analysed papers.
3. Values from papers first added after 4 November 2026 (each paper's first `add` line with kept > 0 in the tag's
   log.tsv), and their reader model.
4. The random audits by reader model as Fig. 4's evidence gives them, with the Fisher P values computed again here.

Reads only: the tag's catalog.jsonl and log.tsv (git show), the frozen export in work/paper_freeze_20261116/, the
random test's results.json and Fig. 4's evidence files. Writes results.json next to this file.

Run from anywhere: python3 -I -B paper/evidence/catalog_coverage_20261118/coverage.py (about a minute).
"""
import csv, gzip, hashlib, json, re, subprocess, sys
from collections import Counter
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TAG, COMMIT = 'paper-catalog-freeze-20261116', '45487e4ee93167fcc2a30e12b75217cb19d52c77'
EXPORT = ROOT / 'work' / 'paper_freeze_20261116' / 'catlog_wide.jsonl.gz'
RANDOM = ROOT / 'paper' / 'evidence' / 'random_papers_20261104' / 'full_record' / 'results.json'
FIG4 = ROOT / 'writing' / 'figures' / 'fig4' / 'v2' / 'evidence' / 'learning'
# sha256 of the uncompressed files, as paper/evidence/catalog_freeze_20261116/FREEZE.md gives them
SHA = {'catalog.jsonl': '7281ae4c78bfddf5a39393e0f938a91aae753b4db62fe7ec60852abb369fb961',
       'log.tsv': 'edea03aad11faac9a4bdc12f2ca9a65f4e3a3bcd8f62ae1036a081074395abc9',
       'catlog_wide.jsonl': 'e544a0d626682dcc20e34937be6148ef9bafb0e0052fc9936e1b131356553acf'}
# the note judge() in catlog.py writes on a row whose line check it waived; the first wording (9 Oct 2026, 05:34 to
# 07:13, commit db34453) differs from the later one (commit e7788ea)
WAIVER = ('the verifier read this cell on the page image (the text layer is a scan)',
          'quote not in the text layer; the verifier read this cell on the page image')
AFTER = '2026-11-05'  # log.tsv times are local (UTC-6 in November): "after 4 November" = from 5 November 00:00


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], check=True, capture_output=True, text=True).stdout.strip()


def tag_file(name):
    """The file at the tag, line by line, with its sha256 checked against FREEZE.md once read to the end."""
    h = hashlib.sha256()
    p = subprocess.Popen(['git', '-C', str(ROOT), 'show', f'{TAG}:{name}'], stdout=subprocess.PIPE)
    for line in p.stdout:
        h.update(line)
        yield line.decode()
    if p.wait() != 0 or h.hexdigest() != SHA[name]:
        sys.exit(f'{name} at {TAG} is not the frozen file')


def pct(n, of):
    return round(100 * n / of, 1)


def model_class(m):
    """One reader_model stamp in words. 'A>B' is an agent that switched model during its run."""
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


def fisher_p(a, n1, b, n2):
    """Two-sided Fisher exact P for a of n1 against b of n2: the probability of every table with these margins that is
    no more likely than the one seen. Exact integers, so no rounding decides a tie."""
    k = a + b
    w = [comb(n1, x) * comb(n2, k - x) for x in range(max(0, k - n2), min(k, n1) + 1)]
    seen = comb(n1, a) * comb(n2, b)
    return sum(v for v in w if v <= seen) / comb(n1 + n2, k)


def p_pair(evidence, here):
    """The evidence's P beside the one computed here, and whether they agree at the evidence's two figures."""
    return {'evidence': evidence, 'here': float(f'{here:.4g}'), 'same_to_two_figures': float(f'{here:.2g}') == evidence}


def main():
    if git('rev-parse', f'{TAG}^{{commit}}') != COMMIT:
        sys.exit(f'{TAG} does not point at {COMMIT}')

    # 1. The catalogue at the tag: every value's paper, and the line-check waiver.
    paper_of, waived, wording, other_note = {}, {}, Counter(), 0
    for line in tag_file('catalog.jsonl'):
        if not line.strip():
            continue
        r = json.loads(line)
        paper_of[r['row_id']] = r['pmid']
        note = r.get('quote_check')
        if note:
            if any(w in note for w in WAIVER):
                waived[r['row_id']] = r['pmid']
                wording[note.split(':')[0] if note.endswith(WAIVER[0]) else 'first wording (9 October)'] += 1
            else:
                other_note += 1
    values, papers = len(paper_of), len(set(paper_of.values()))
    assert len(paper_of) == 313609, len(paper_of)  # the freeze's count (FREEZE.md)

    # 2. The frozen export: each value's reader model, found through its evidence row_id.
    h, model, export_rows, export_waiver = hashlib.sha256(), {}, set(), Counter()
    with gzip.open(EXPORT, 'rb') as f:
        for line in f:
            h.update(line)
            rec = json.loads(line)
            ev, prov = rec.get('evidence') or {}, rec.get('provenance') or {}
            assert {e['row_id'] for e in ev.values()} == set(rec['row_ids']), rec['measurement_id']
            export_rows.update(rec['row_ids'])
            for metric, e in ev.items():
                if metric in prov:  # a value with no provenance entry has no stamp
                    model[e['row_id']] = prov[metric].get('reader_model', '')
                note = e.get('quote_check') or ''
                if note:
                    export_waiver['page image (as in the catalogue)' if any(w in note for w in WAIVER)
                                  else 'cell corrected from the page image (cellfix)' if 'cellfix' in note else 'other'] += 1
    if h.hexdigest() != SHA['catlog_wide.jsonl']:
        sys.exit('the export is not the frozen one')
    assert export_rows == set(paper_of), 'the export and the tag catalogue hold different values'
    cls = {rid: model_class(model[rid]) if rid in model else 'no stamp' for rid in paper_of}

    def by_model(rids):
        c = Counter(cls[r] for r in rids)
        return {k: {'n': v, 'pct': pct(v, len(rids))} for k, v in c.most_common()}

    random_papers = set(json.load(open(RANDOM))['per_paper'])
    assert len(random_papers) == 147
    random_rows = [r for r, p in paper_of.items() if p in random_papers]

    # 3. Each paper's first add with kept > 0 in the tag's log.tsv (and first recover with kept > 0, for papers with
    # values that never had such an add).
    first, recovered = {}, {}
    for line in tag_file('log.tsv'):
        f = line.rstrip('\n').split('\t')
        if len(f) > 3 and f[2] in ('add', 'recover'):
            m = re.search(r'\bkept=(\d+)', '\t'.join(f[3:]))
            seen = first if f[2] == 'add' else recovered
            if m and int(m.group(1)) > 0 and (f[1] not in seen or f[0] < seen[f[1]]):
                seen[f[1]] = f[0]
    no_add = {p for p in set(paper_of.values()) if p not in first}
    late = [r for r, p in paper_of.items() if p in first and first[p] >= AFTER]
    on_4 = [r for r, p in paper_of.items() if p in first and first[p].startswith('2026-11-04')]
    late_papers = {paper_of[r] for r in late}

    # 4. Fig. 4's evidence on the random audits by model, and the Fisher P values computed again.
    t = json.load(open(FIG4 / 'tests.json'))
    rm = t['reader_model']['a = Opus 5 in all or part of the read; b = Opus 5.5 alone']
    a, b = rm['a'], rm['b']
    drops = Counter(r['reader_model'] for r in csv.DictReader(open(FIG4 / 'drops.csv')))
    readme = (FIG4 / 'README.md').read_text()
    sec5 = readme[readme.index('## 5.'):readme.index('## 6.')]
    quoted = ['30 of 3,333', '35 of 8,863', 'Fisher p = 0.0012 for values and 0.0035 for papers']
    by = t['reader_model']['by model']

    out = {
        'made_by': 'paper/evidence/catalog_coverage_20261118/coverage.py',
        'inputs': {
            'tag': f'{TAG} (commit {COMMIT[:7]})',
            'catalog.jsonl and log.tsv': f'git show {TAG}:<file>; sha256 equal to FREEZE.md',
            'export': 'work/paper_freeze_20261116/catlog_wide.jsonl.gz; sha256 of the uncompressed file equal to '
                      'FREEZE.md; it holds the same 313,609 values as the tag catalogue (checked by row_id)',
            'random test papers': 'paper/evidence/random_papers_20261104/full_record/results.json, per_paper (147)',
            'Fig. 4 evidence': 'writing/figures/fig4/v2/evidence/learning/: tests.json, drops.csv, README.md section 5',
        },
        'catalogue': {
            'values': {'n': values, 'definition': 'rows of catalog.jsonl at the tag: each one kcat, Km or kcat/Km'},
            'papers_with_values': {'n': papers, 'definition': 'distinct pmid among those rows'},
        },
        'page_image_waiver': {
            'values': {'n': len(waived), 'of': values, 'pct': pct(len(waived), values),
                       'definition': 'values whose row carries quote_check: judge() in catlog.py sets it when the '
                                     "code's line check fails only on the quote (quote_not_in_paper, value_not_in_quote "
                                     'or marker_not_in_quote) and the verifier, with verdict confirm or fix, says it '
                                     'read the cell on the page image (on_page_image true); the value is then stored '
                                     "instead of refused. The note's words 'the text layer is a scan' are fixed: the "
                                     'code does not test that the paper is a scan'},
            'papers': {'n': len(set(waived.values())), 'of': papers,
                       'pct': pct(len(set(waived.values())), papers),
                       'definition': 'distinct papers of those values'},
            'values_by_failed_check': {'definition': 'the check the note names; the first wording (9 October 2026, '
                                                     'before commit e7788ea) names none', **dict(wording.most_common())},
            'other_quote_check_notes': {'n': other_note, 'definition': 'catalogue rows with a quote_check of any other '
                                                                       'wording'},
            'export_values_with_the_note': {'n': sum(export_waiver.values()), **dict(export_waiver),
                                            'definition': "evidence.quote_check in the frozen export; the export adds "
                                                          "the note to the one cell cmd_cellfix corrected before cellfix "
                                                          "wrote it on the row"},
        },
        'reader_model': {
            'catalogue': {'of': values, **by_model(list(paper_of)),
                          'definition': "each value's provenance.reader_model in the frozen export, found through "
                                        'its evidence row_id. "Opus 5 in whole or part" is claude-opus-5, or a switch '
                                        "'A>B' with claude-opus-5 as one part; \"no stamp\" is a value with no "
                                        'provenance entry; "no model named" an entry whose reader_model is empty'},
            'catalogue_stamps': {**dict(Counter(model[r] if r in model else '(no stamp)' for r in paper_of).most_common()),
                                 'definition': 'the same values by the reader_model string itself'},
            'values_without_a_model': {k: {'values': sum(1 for r in paper_of if cls[r] == k),
                                           'papers': len({p for r, p in paper_of.items() if cls[r] == k})}
                                       for k in ('no stamp', 'no model named')},
            'random_test_papers': {'papers': len(random_papers),
                                   'papers_with_values': len({paper_of[r] for r in random_rows}),
                                   'of': len(random_rows), **by_model(random_rows),
                                   'definition': "the same, over the values the frozen catalogue holds for the random "
                                                 "test's 147 analysed papers"},
        },
        'first_added_after_4_november': {
            'values': {'n': len(late), 'of': values, 'pct': pct(len(late), values),
                       'definition': 'values of papers whose first add line with kept > 0 in the tag\'s log.tsv is '
                                     'dated 5 November 2026 or later (log time, UTC-6)'},
            'papers': {'n': len(late_papers), 'of': papers, 'pct': pct(len(late_papers), papers),
                       'definition': 'those papers'},
            'by_model': {'of': len(late), **by_model(late), 'definition': 'reader model of those values, as above'},
            'first_added_on_4_november': {'n': len(on_4), 'pct': pct(len(on_4), values),
                                          'papers': len({paper_of[r] for r in on_4}),
                                          'definition': 'values of papers first added on 4 November itself, the day '
                                                        'the random test drew its papers; not in the count above'},
            'papers_without_an_add_kept': {'n': len(no_add),
                                           'values': sum(1 for p in paper_of.values() if p in no_add),
                                           'all_recovered_before_4_november': all(
                                               recovered.get(p, '9') < '2026-11-04' for p in no_add),
                                           'definition': 'papers with values and no add line with kept > 0: their '
                                                         'values came in by a recover line with kept > 0, and so '
                                                         'are left out of the count above'},
        },
        'random_audit_by_model_fig4': {
            'definition': "Fig. 4's evidence (log.tsv to its line 124,753, Fig. 4's cut of 15 November 00:30; 12,502 "
                          "randomly audited values). Counts as tests.json gives them; P values computed again here",
            'opus5_in_whole_or_part': {'values': a['values'], 'wrong': a['wrong'], 'papers': a['papers'],
                                       'papers_with_wrong': a['papers_with_wrong']},
            'opus55_alone': {'values': b['values'], 'wrong': b['wrong'], 'papers': b['papers'],
                             'papers_with_wrong': b['papers_with_wrong']},
            'fisher_p_values': p_pair(rm['fisher_p_values'], fisher_p(a['wrong'], a['values'], b['wrong'], b['values'])),
            'fisher_p_papers': p_pair(rm['fisher_p_papers'],
                                      fisher_p(a['papers_with_wrong'], a['papers'], b['papers_with_wrong'], b['papers'])),
            'wrong_values_in_drops_csv': {'Opus 5.5 alone': drops['Opus 5.5'],
                                          'Opus 5 in whole or part': drops['Opus 5'] + drops['Opus 5.5 then Opus 5'],
                                          'definition': 'the 69 wrong values listed one by one in drops.csv, by its '
                                                        'reader_model column'},
            'audited_values_by_model_sum': {'n': sum(v['values'] for v in by.values()),
                                            'equals_audited_values': sum(v['values'] for v in by.values()) == t['snapshot']['values_audited']},
            'readme_section_5_says': {q: q in sec5 for q in quoted},
        },
    }
    # The audit's figures (REPORT.md, gaps 2 and 6), each beside the recount at the audit's own rounding.
    wv, rc = out['page_image_waiver'], out['reader_model']
    late_m, f4, o5 = out['first_added_after_4_november'], out['random_audit_by_model_fig4'], 'Opus 5 in whole or part'
    said = [('waived values', '9,347', f"{wv['values']['n']:,}"),
            ('waived share of values', '3.0%', f"{wv['values']['pct']}%"),
            ('papers with a waived value', '430', f"{wv['papers']['n']}"),
            ("random test papers' values, Opus 5.5 alone", '95.1%', f"{rc['random_test_papers']['Opus 5.5 alone']['pct']}%"),
            ('catalogue values, Opus 5.5 alone', '72.1%', f"{rc['catalogue']['Opus 5.5 alone']['pct']}%"),
            ('catalogue values, Opus 5 in whole or part', '80,571', f"{rc['catalogue'][o5]['n']:,}"),
            ('share of catalogue, Opus 5 in whole or part', '25.7%', f"{rc['catalogue'][o5]['pct']}%"),
            ('values of papers first added after 4 November', '66,683', f"{late_m['values']['n']:,}"),
            ('their share of values', '21.3%', f"{late_m['values']['pct']}%"),
            ('their share read by Opus 5 in whole or part', '55.8%', f"{late_m['by_model'][o5]['pct']}%"),
            ('random audits, Opus 5 in whole or part', '30 of 3,333',
             f"{f4['opus5_in_whole_or_part']['wrong']} of {f4['opus5_in_whole_or_part']['values']:,}"),
            ('random audits, Opus 5.5 alone', '35 of 8,863',
             f"{f4['opus55_alone']['wrong']} of {f4['opus55_alone']['values']:,}"),
            ('Fisher P, values', '0.0012', f"{f4['fisher_p_values']['here']:.2g}"),
            ('Fisher P, papers', '0.0035', f"{f4['fisher_p_papers']['here']:.2g}")]
    out['audit_report_said'] = {
        'source': 'writing/research/missing_audit_20261117/REPORT.md, gaps 2 and 6',
        'figures': [{'what': what, 'audit': text, 'here': here, 'agrees': here == text} for what, text, here in said]}
    (HERE / 'results.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    for x in out['audit_report_said']['figures']:
        print(f"{'agrees ' if x['agrees'] else 'DIFFERS'}  {x['what']}: audit {x['audit']}, here {x['here']}")


if __name__ == '__main__':
    main()
