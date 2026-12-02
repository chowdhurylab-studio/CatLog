"""Every value CatLog's own checks removed or corrected by the paper's freeze, with the reason its log gives.

Same function, same frozen inputs, same way as ../data/catlog_errors_freeze.py and ../fig4_checks/split_all.py:
tools/human_review.catlog_errors() of tag paper-catalog-freeze-20261116 run on that tag's files (unpacked with `git
archive` into a temporary folder, deleted at the end; nothing in the repository is written but this folder's two files).
The function's own per-route sets of row_ids are read off its frame as it returns; its counts must equal
../data/catlog_errors_freeze.json.

Writes beside this script:
  removals.tsv   one line per removed value (2,099): row_id, pmid, route (audit or sweep), code_kind, reason
                 code_kind: reprinted / partial constant where the function's own patterns say so for a sweep (1,145
                 and 369), else blank (the 226 of audits and the sweeps' 359 others: sorted by kind in class/)
  corrected.tsv  one line per value corrected and not removed (460): row_id, pmid, how (unit the paper misprints / unit
                 read as the paper prints it / cell misread / organism label)

    python3 -I -B removals.py [TEMP_PARENT]
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent                       # writing/figures/site_derived/fig4_errors
MAIN = HERE.parents[3]                                       # the CatLog folder
DATA = HERE.parent / 'data'
TAG = 'paper-catalog-freeze-20261116'
FROZEN = json.loads((DATA / 'catlog_errors_freeze.json').read_text())
WANT = dict(line.split()[::-1] for line in (DATA / 'inputs.sha256').read_text().splitlines() if line.strip())
PATHS = ['catlog.py', 'config.json', 'tools', 'sources', 'catalog.jsonl', 'rejected.jsonl', 'log.tsv', 'papers.tsv',
         'human_review', 'prompts', '.claude']


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def flat(text):
    return re.sub(r'\s+', ' ', text).strip()


def main(parent=None):
    tmp = Path(tempfile.mkdtemp(prefix='fig4_errors_', dir=parent))
    try:
        tar = subprocess.Popen(['git', '-C', str(MAIN), 'archive', '--format=tar', TAG, *PATHS], stdout=subprocess.PIPE)
        subprocess.run(['tar', '-x', '-C', str(tmp)], stdin=tar.stdout, check=True)
        if tar.wait() != 0:
            raise SystemExit('git archive failed')
        (tmp / 'work').mkdir(exist_ok=True)
        shutil.copy2(MAIN / 'work' / 'audit_priority.txt', tmp / 'work' / 'audit_priority.txt')
        for f in ('catalog.jsonl', 'rejected.jsonl', 'log.tsv', 'sources/database_corrections.tsv', 'work/audit_priority.txt'):
            if sha(tmp / f) != WANT[f] or WANT[f] != FROZEN['inputs_sha256'][f]:
                raise SystemExit(f'{f}: not the frozen input')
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
    seen, target = {}, human_review.catlog_errors.__code__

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
        raise SystemExit('catlog_errors() differs from catlog_errors_freeze.json')
    audit, sweep, unit, label = seen['audit'], seen['sweep'], seen['unit'], seen['label']
    misread, fixed, every, incat = seen['misread'], seen['audit_fixed'], seen['every'], seen['incat']
    # the reason the function itself sorts by: a sweep's first drop line that counts, an audit's last verdict line
    why = {}
    for f in seen['evs']:
        if f[2] == 'drop' and len(f) > 4 and f[3] in sweep and f[3] not in why:
            why[f[3]] = flat(' '.join(f[4:]))
        elif f[2] == 'audit_drop' and len(f) > 4 and f[3] in audit:
            why[f[3]] = flat(' '.join(f[4:]))
    removed = {**audit, **sweep}
    if set(audit) & set(sweep) or len(removed) != 2099 or set(removed) - set(why):
        raise SystemExit('removed values do not match')
    kinds = {'reprinted': 0, 'partial constant': 0}
    with open(HERE / 'removals.tsv', 'w', encoding='utf-8') as out:
        out.write('row_id\tpmid\troute\tcode_kind\treason\n')
        for r in sorted(removed, key=lambda r: (removed[r], r)):
            route = 'audit' if r in audit else 'sweep'
            kind = ''
            if route == 'sweep':   # tools/human_review.catlog_errors: the same two patterns
                kind = 'reprinted' if re.search(r'(?i)reprint', why[r]) else \
                    'partial constant' if re.match(r'(?i)partial constant', why[r]) else ''
            if kind:
                kinds[kind] += 1
            out.write('\t'.join((r, removed[r], route, kind, why[r])) + '\n')
    want = FROZEN['catlog_errors']['sweep']
    if (kinds['reprinted'], kinds['partial constant']) != (want['reprinted'], want['partial_constant']):
        raise SystemExit(f'sweep kinds {kinds} are not {want}')
    corrected = {r: p for r, p in every.items() if r not in removed}
    how = {}
    for r in corrected:
        how[r] = 'organism label' if r in label else 'unit the paper misprints' if r in unit else \
            'cell misread' if r in misread else 'unit read as the paper prints it' if r in fixed else '?'
    if len(corrected) != 460 or '?' in how.values():
        raise SystemExit('corrected values do not match')
    with open(HERE / 'corrected.tsv', 'w', encoding='utf-8') as out:
        out.write('row_id\tpmid\thow\n')
        for r in sorted(corrected, key=lambda r: (corrected[r], r)):
            out.write('\t'.join((r, corrected[r], how[r])) + '\n')
    print('removed', len(removed), 'in', len(set(removed.values())), 'papers; by code', kinds,
          '; to sort', sum(1 for r in removed) - sum(kinds.values()))
    print('corrected', len(corrected), 'in', len(set(corrected.values())), 'papers;',
          {h: sum(1 for x in how.values() if x == h) for h in sorted(set(how.values()))})


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
