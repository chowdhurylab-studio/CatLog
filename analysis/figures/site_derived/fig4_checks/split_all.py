"""The last row of the checks panel ('All checks', each value counted once; the website's 'All, each value once': 2,559
values in 187 papers) split into values removed and values corrected, a number ../data/catlog_errors_freeze.json does
not hold.

Same function, same frozen inputs, same way as ../data/catlog_errors_freeze.py: tools/human_review.catlog_errors() of
tag paper-catalog-freeze-20261116 run on that tag's catalog.jsonl, rejected.jsonl, log.tsv and
sources/database_corrections.tsv, with work/audit_priority.txt of the main checkout (its hash checked against
../data/inputs.sha256). The tag's files are unpacked with `git archive` into a temporary folder (deleted at the end;
nothing in the repository is written, no worktree is made). The function's code is neither copied nor changed: its own
per-check sets of row_ids are read off its frame as it returns (sys.settrace), and every count it returns must equal
catlog_errors_freeze.json's.

A value of 'all' counts as removed when a check that removes found it (an audit's drop, a follow-up search's drop, or a
database-difference check whose value is no longer in the catalogue), else as corrected. A value two checks found is
counted once; when one removed it and the other corrected it, it counts as removed (all_split.json lists such values).

    python3 -I -B split_all.py [TEMP_PARENT]      writes all_split.json beside this script (seconds; unpacks about
                                                  700 MB into a temporary folder under TEMP_PARENT, then deletes it)
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent                       # writing/figures/site_derived/fig4_checks
MAIN = HERE.parents[3]                                       # the CatLog folder
DATA = HERE.parent / 'data'
TAG = 'paper-catalog-freeze-20261116'
FROZEN = json.loads((DATA / 'catlog_errors_freeze.json').read_text())
WANT = dict(line.split()[::-1] for line in (DATA / 'inputs.sha256').read_text().splitlines() if line.strip())
PATHS = ['catlog.py', 'config.json', 'tools', 'sources', 'catalog.jsonl', 'rejected.jsonl', 'log.tsv', 'papers.tsv',
         'human_review', 'prompts', '.claude']
ROUTES = ('audit', 'sweep', 'unit_fix', 'difference_check', 'misread_cell', 'label_fix')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def main(parent=None):
    tmp = Path(tempfile.mkdtemp(prefix='fig4_checks_split_', dir=parent))
    try:
        tar = subprocess.Popen(['git', '-C', str(MAIN), 'archive', '--format=tar', TAG, *PATHS], stdout=subprocess.PIPE)
        subprocess.run(['tar', '-x', '-C', str(tmp)], stdin=tar.stdout, check=True)
        if tar.wait() != 0:
            raise SystemExit('git archive failed')
        (tmp / 'work').mkdir(exist_ok=True)
        shutil.copy2(MAIN / 'work' / 'audit_priority.txt', tmp / 'work' / 'audit_priority.txt')
        for f in ('catalog.jsonl', 'rejected.jsonl', 'log.tsv', 'sources/database_corrections.tsv', 'work/audit_priority.txt'):
            got = sha(tmp / f)
            if got != WANT[f] or got != FROZEN['inputs_sha256'][f]:
                raise SystemExit(f'{f}: sha256 {got} is not the frozen input')
        return count(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def count(root):
    sys.path[:0] = [str(root), str(root / 'tools')]
    import catlog        # noqa: E402  (the tag's)
    import human_review  # noqa: E402
    for m in (catlog, human_review):
        if not Path(m.__file__).resolve().is_relative_to(root.resolve()):
            raise SystemExit(f'{m.__name__} imported from {m.__file__}, not the tag')
    seen = {}
    target = human_review.catlog_errors.__code__

    def tracer(frame, event, arg):
        if event == 'call' and frame.f_code is target:
            frame.f_trace_lines = False

            def on_return(frame, event, arg):
                if event == 'return':
                    seen.update(frame.f_locals)
                return on_return
            return on_return
        return None

    sys.settrace(tracer)
    try:
        errors = human_review.catlog_errors()
    finally:
        sys.settrace(None)
    if errors != FROZEN['catlog_errors']:
        raise SystemExit(f'catlog_errors() differs from catlog_errors_freeze.json: {errors}')
    audit, fixed_by_audit, sweep, unit = seen['audit'], seen['audit_fixed'], seen['sweep'], seen['unit']
    wrong, misread, label, incat, every = seen['wrong'], seen['misread'], seen['label'], seen['incat'], seen['every']
    by_route = {'audit': {**audit, **fixed_by_audit}, 'sweep': sweep, 'unit_fix': unit, 'difference_check': wrong,
                'misread_cell': misread, 'label_fix': label}
    for k in ROUTES:   # the sets read off the frame give the function's own counts
        got = {'values': len(by_route[k]), 'papers': len({p for p in by_route[k].values() if p})}
        want = {x: FROZEN['catlog_errors'][k][x] for x in ('values', 'papers')}
        if got != want:
            raise SystemExit(f'{k}: {got} != {want}')
    waiting = {r for r in wrong if r in incat and r not in seen['fixed']}    # neither removed nor corrected yet
    if waiting:
        raise SystemExit(f'{len(waiting)} database-difference values wait for an audit: neither removed nor corrected')
    removing = set(audit) | set(sweep) | {r for r in wrong if r not in incat}
    correcting = set(fixed_by_audit) | set(unit) | set(misread) | set(label) | {r for r in wrong if r in incat}
    if set(every) != removing | correcting:
        raise SystemExit('the removing and correcting checks do not cover every value')
    removed = {r: p for r, p in every.items() if r in removing}
    corrected = {r: p for r, p in every.items() if r not in removing}
    both = sorted(removing & correcting)
    papers = lambda d: len({p for p in d.values() if p})
    if (len(removed) + len(corrected), papers(every)) != (FROZEN['catlog_errors']['all']['values'],
                                                          FROZEN['catlog_errors']['all']['papers']):
        raise SystemExit('removed and corrected do not add up to all')
    pairs = Counter()
    for r in every:
        found = [k for k in ROUTES if r in by_route[k]]
        if len(found) > 1:
            pairs[' + '.join(found)] += 1
    out = {
        'what': "The last row of Fig. 4's checks panel, 'All checks' (each value counted once), split into values removed "
                "and corrected",
        'computed_by': {'function': 'tools/human_review.py catlog_errors() of the tag, its own sets read as it returns',
                        'code_commit': '45487e4ee93167fcc2a30e12b75217cb19d52c77 (tag paper-catalog-freeze-20261116)',
                        'script': 'writing/figures/site_derived/fig4_checks/split_all.py'},
        'inputs_sha256': FROZEN['inputs_sha256'],
        'rule': 'removed: found by a check that removes (an audit drop, a follow-up search drop, a database-difference '
                'check whose value is no longer in the catalogue); corrected: every other value',
        'all': {'values': len(every), 'papers': papers(every), 'removed': len(removed), 'removed_papers': papers(removed),
                'corrected': len(corrected), 'corrected_papers': papers(corrected)},
        'sum_of_rows': sum(len(by_route[k]) for k in ROUTES),
        'found_by_a_removing_check': len(removing),
        'found_by_a_correcting_check': len(correcting),
        'sum_of_removing_rows': len(audit) + len(sweep) + sum(1 for r in wrong if r not in incat),
        'sum_of_correcting_rows': len(fixed_by_audit) + len(unit) + len(misread) + len(label) + sum(1 for r in wrong if r in incat),
        'found_by_two_checks': dict(sorted(pairs.items())),
        'removed_and_corrected': {'values': len(both), 'row_ids': both},
        'removed_still_in_catalogue': sorted(r for r in removed if r in incat),
        'corrected_not_in_catalogue': {k: sum(1 for r in corrected if r in by_route[k] and r not in incat)
                                       for k in ROUTES},
    }
    (HERE / 'all_split.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: out[k] for k in ('all', 'sum_of_rows', 'found_by_two_checks', 'corrected_not_in_catalogue')},
                     indent=1))
    print('removed and corrected:', len(both), '; removed but still in the catalogue:', len(out['removed_still_in_catalogue']))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
