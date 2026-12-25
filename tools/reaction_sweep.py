"""The reaction sweep: before every website update, the reactions the build shows for the first time are read against
their records' own fields, and each one flagged is judged from its paper (the owner, 2026-12-24: "Yes, every update";
WEBSITE.md, "The reaction sweep").

  python3 tools/reaction_sweep.py prepare               after `catlog.py site update`: the records whose reaction has not
                                                        been swept as it is now -> work/reaction_sweep/<stamp>/, and the
                                                        arguments of the saved workflow `catlog-reaction-sweep`
  python3 tools/reaction_sweep.py verdicts DIR          after the workflow: what the checkers held; the rows to withhold
  python3 tools/reaction_sweep.py verdicts DIR --apply  ... and append them to sources/reaction_withheld.tsv
                                  (--slips: also the groups whose fault is a source's own line, where no list fits)
  python3 tools/reaction_sweep.py done DIR              mark what was read and settled as swept
  python3 tools/reaction_sweep.py baseline --every-reaction-was-read
                                                        mark every reaction shown as swept, read or not: only when all
                                                        of them were read by other means (done once, 24 Dec 2026)

A record is read when it shows a reaction that sources/reaction_swept.tsv does not hold for it (measurement_id and a key
of the line as its source writes it). The readers see only the export's own fields, never a paper; the checkers, on
claude-opus-5-5, read the paper. A group both hold wrong shows no reaction (sources/reaction_withheld.tsv); a slip in a
source's own line is listed for the chat, which lists the line in tools/products.py (WRONG_BRENDA, WRONG_SABIO, WRONG_RHEA)
so that no other record takes it. Everything acts on the lines that were read (the sweep folder's records.jsonl), never
on whatever the export shows by the time a command runs. Nothing here changes a reaction: it can only take one off.
The held-out papers of the method paper's test (catlog.locked()) are left out. The earlier version's records are not
read; those shown on the site whose reaction changed since the last sweep are listed for the chat (earlier_changed.tsv).
"""
import hashlib
import json
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / 'work' / 'reaction_sweep'  # one folder a sweep
SWEPT = ROOT / 'sources' / 'reaction_swept.tsv'  # measurement_id (or e:<identity>), key of the reaction swept; in git
WIDE = ROOT / 'catlog_wide.jsonl'
WITHHELD = ROOT / 'sources' / 'reaction_withheld.tsv'
BUILD = ROOT / 'site_build' / 'build.json'  # the staged build: the export it was made from, its finished papers
BASE = ROOT / 'site_build' / 'base_products.json'  # the earlier version's records' reactions, by identity
PART = 150  # records a reader reads one by one (about 250 kB of JSON); a part ends with a paper's last record
MODEL = 'claude-opus-5-5'  # = catlog.AGENT_MODEL: only a checker that ran on it is a checker (CLAUDE.md Rules "One model")
# what a reader sees of a record: the export's own fields, cut where they are long
FIELDS = ('measurement_id', 'pubmed_id', 'enzyme_name', 'organism', 'ec_number', 'ec_source', 'uniprot_id', 'substrate_name',
          'substrate_full_name', 'cosubstrate', 'conditions', 'metric_notes', 'reaction', 'reaction_as_written', 'reaction_balance',
          'products_source', 'rhea_id', 'rhea_found_by', 'brenda_ec', 'brenda_found_by', 'sabio_entry', 'sabio_found_by',
          'paper_product', 'paper_product_full_name', 'paper_product_quote', 'paper_product_check', 'smiles', 'smiles_how')
# a flag whose fault is the source's own line: listed in tools/products.py, so that no other record takes the line
SLIP = 'source_slip'
KINDS = ('side_activity', 'another_enzyme', 'site_or_isomer', SLIP, 'partner', 'direction', 'other')
VERDICTS = ('right', 'incomplete', 'wrong', 'cannot_tell')


def line_of(w):
    """A record's reaction as its source writes it ('' when it shows none)."""
    return w.get('reaction_as_written') or w.get('reaction') or ''


def key(line):
    return hashlib.sha1(line.encode()).hexdigest()[:12] if line else ''


def swept(path=None):
    """{measurement_id or e:<identity>: key} of the reactions already swept."""
    path = Path(path or SWEPT)
    if not path.exists():
        return {}
    return dict(line.split('\t')[:2] for line in path.read_text().splitlines() if '\t' in line)


def save(have):
    """Write the swept reactions whole: a cut-off file would read as 'nothing swept'."""
    SWEPT.parent.mkdir(parents=True, exist_ok=True)
    tmp = SWEPT.with_name(SWEPT.name + '.tmp')
    tmp.write_text(''.join(f'{i}\t{k}\n' for i, k in sorted(have.items())))
    os.replace(tmp, SWEPT)


def locked():
    """The method paper's held-out papers: no agent of a chat reads them (CLAUDE.md, The loop)."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import catlog
    return {str(p) for p in catlog.locked()}


def slim(w):
    """A record as a reader sees it."""
    out = {k: w.get(k) for k in FIELDS}
    out['variant'] = 'wild type' if w.get('wild_type') else (w.get('mutation_signature') or '')
    out['locations'] = sorted({(e or {}).get('location') or '' for e in (w.get('evidence') or {}).values()} - {''})
    out['how'] = (w.get('products_how') or '')[-420:]
    out['row_ids'] = list(w.get('row_ids') or ())  # for `verdicts`: the values the line read was shown for
    return out


def to_read(records, done, held=()):
    """The records that show a reaction not yet swept as it is now, each with what was swept before ('new' or 'changed');
    never a record of a held-out paper."""
    for w in records:
        line = line_of(w)
        if line and str(w['pubmed_id']) not in held and done.get(w['measurement_id']) != key(line):
            yield {**slim(w), 'kind': 'changed' if w['measurement_id'] in done else 'new'}


def stream(path=None):
    with open(path or WIDE) as f:
        for line in f:
            yield json.loads(line)


def parts_of(rows):
    """[first, last] line pairs (1-based, both included) over rows sorted by paper: a part ends with a paper's last
    record once it holds PART, so that one reader has all of a paper's records."""
    parts, start = [], 0
    for i in range(len(rows)):
        last = i == len(rows) - 1
        if last or (i + 1 - start >= PART and rows[i + 1]['pubmed_id'] != rows[i]['pubmed_id']):
            parts.append([start + 1, i + 1])
            start = i + 1
    return parts


def unjudged_before(skip=None):
    """{measurement_id: why} of the flags of earlier sweep folders that no checker judged: their records come up again,
    and the next reader is told."""
    out = {}
    for folder in sorted(p for p in WORK.glob('*') if p.is_dir() and p != skip) if WORK.exists() else ():
        try:
            for _, f, v in flags(folder):
                if not v:
                    out.update({i: str(f.get('why') or '') for i in f['ids']})
        except SystemExit:
            pass
    return out


def export_of_build():
    """'' when catlog_wide.jsonl is the export the staged build was made from (site_build/build.json), else why not."""
    if not BUILD.exists():
        return ''
    want = json.loads(BUILD.read_text()).get('catlog_wide_sha256')
    h = hashlib.sha256()
    with open(WIDE, 'rb') as f:
        for block in iter(lambda: f.read(1 << 22), b''):
            h.update(block)
    return '' if not want or h.hexdigest() == want else (
        'catlog_wide.jsonl is not the export the staged build was made from (a build still running, or another chat\'s '
        'export since): `python3 catlog.py site update` first, then `prepare` again')


def earlier(done):
    """The earlier version's records shown on the site (their paper is not one of the build's finished papers) whose
    reaction has not been swept as it is now: [(state id, identity, line, source)]. They are not read by the workflow."""
    if not (BASE.exists() and BUILD.exists()):
        return []
    ours = {str(p) for p in json.loads(BUILD.read_text()).get('v2_papers') or ()}
    out = []
    for ident, r in json.loads(BASE.read_text()).items():
        line = line_of(r)
        eid = 'e:' + hashlib.sha1(ident.encode()).hexdigest()[:16]
        if line and ident.split('\t')[0] not in ours and done.get(eid) != key(line):
            out.append((eid, ident, line, r.get('products_source') or ''))
    return out


def prepare(wide=None, out=None, done=None, check=True):
    """Write the records to read and say how to start the workflow. Returns (folder, number of records, parts)."""
    if done is None:
        done = swept()
        if not done:
            print(f'{SWEPT} is missing or empty: every reaction counts as never swept. That is right for a first sweep; '
                  'if the file was lost, get it back from git before going on (`baseline` would mark as swept what nobody read)')
    why_not = export_of_build() if check and wide is None else ''
    if why_not:
        sys.exit(why_not)
    held = locked()
    out = Path(out or WORK / time.strftime('%Y%m%d-%H%M'))
    before = unjudged_before(out)
    rows, skipped = [], 0
    for w in stream(wide):
        if str(w['pubmed_id']) in held:
            skipped += bool(line_of(w)) and done.get(w['measurement_id']) != key(line_of(w))
    for r in to_read(stream(wide), done, held):
        if r['measurement_id'] in before:
            r['flagged_before'] = before[r['measurement_id']]
        rows.append(r)
    rows.sort(key=lambda r: str(r['pubmed_id']))
    changed = earlier(done)
    if skipped:
        print(f'{skipped} records of held-out papers show a reaction not swept: left out (the method paper\'s test set)')
    if not rows and not changed:
        print('reaction sweep: no record shows a reaction that has not been swept')
        return out, 0, []
    (out / 'flags').mkdir(parents=True, exist_ok=True)
    with open(out / 'records.jsonl', 'w') as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
    parts = parts_of(rows)
    (out / 'parts.json').write_text(json.dumps(parts))
    where = out.relative_to(ROOT) if out.is_relative_to(ROOT) else out
    if changed:
        (out / 'earlier_changed.tsv').write_text('id\tidentity\treaction\tsource\n' + ''.join(
            f"{e}\t{i.replace(chr(9), ' | ')}\t{line}\t{src}\n" for e, i, line, src in changed))
        print(f'{len(changed)} records of the earlier version shown on the site have a reaction not swept (a code or list '
              f'change): read {where}/earlier_changed.tsv yourself; the workflow does not')
    if not rows:
        print(f'reaction sweep: no record of ours shows a reaction that has not been swept; then: python3 tools/reaction_sweep.py done {out}')
        return out, 0, []
    kinds = Counter(r['kind'] for r in rows)
    print(f"reaction sweep: {len(rows)} records show a reaction not swept yet ({kinds['new']} new, {kinds['changed']} changed"
          + (f", {sum('flagged_before' in r for r in rows)} flagged before and not judged" if before else '')
          + f"), {len({r['pubmed_id'] for r in rows})} papers -> {where}/records.jsonl")
    print('run the saved workflow catlog-reaction-sweep, once, with args ' + json.dumps({'dir': str(out), 'parts': parts, 'lanes': 6, 'root': str(ROOT)}))
    print(f'then: python3 tools/reaction_sweep.py verdicts {out}')
    return out, len(rows), parts


def checker_model(path, verdict):
    """The model the checker that wrote a verdict file ran on: by its own log where one is found, else as the file says."""
    try:
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        import catlog
        models = catlog.agent_model(path)[0]
    except Exception:
        models = ''
    return models or str(verdict.get('model') or '')


def flags(folder):
    """The flags of a sweep with their verdicts: [(name, flag, verdict or None)], by name. A flag file the tool cannot
    read stops the command; a verdict counts only when it is one of VERDICTS, reports no problem (a checker the model's
    safeguards stopped says so there), is younger than its flag, of the flag's paper, and by a checker on MODEL."""
    out = []
    for path in sorted(Path(folder, 'flags').glob('*.json')):
        if path.name.endswith('.judge.json'):
            continue
        try:
            flag = json.loads(path.read_text())
        except ValueError as e:
            flag = e
        if not (isinstance(flag, dict) and isinstance(flag.get('ids'), list) and flag['ids']
                and all(isinstance(i, str) for i in flag['ids'])):
            sys.exit(f'{path}: not a flag this tool can read ('
                     f'{flag if isinstance(flag, ValueError) else "no list of measurement ids under ids"}): put it right or '
                     'move it out of flags/ and run this again; nothing was changed')
        judge, verdict, why_not = path.with_name(path.stem + '.judge.json'), None, ''
        if judge.exists():
            try:
                verdict = json.loads(judge.read_text())
            except ValueError as e:
                why_not = f'not read ({e})'
            if isinstance(verdict, dict):
                verdict['verdict'] = str(verdict.get('verdict') or '').strip().lower()
                if verdict['verdict'] not in VERDICTS:
                    why_not = f"no verdict this tool knows ({verdict['verdict']!r})"
                elif str(verdict.get('problem') or '').strip():
                    why_not = f"the checker reports a problem ({str(verdict['problem'])[:80]})"
                elif judge.stat().st_mtime < path.stat().st_mtime:
                    why_not = 'older than its flag'
                elif str(verdict.get('pmid', flag.get('pmid'))) != str(flag.get('pmid')):
                    why_not = 'of another paper'
                elif checker_model(judge, verdict) != MODEL:
                    why_not = f'its checker ran on {checker_model(judge, verdict) or "an unnamed model"}, not {MODEL}'
            elif not why_not:
                why_not = 'not a verdict'
            if why_not:
                print(f'{judge.name}: {why_not}: {path.stem} counts as not judged', file=sys.stderr)
                verdict = None
        out.append((path.stem, flag, verdict))
    return out


def sweep_records(folder):
    """{measurement_id: the record as a reader was given it} of a sweep."""
    path = Path(folder) / 'records.jsonl'
    if not path.exists():
        return {}
    with open(path) as f:
        return {r['measurement_id']: r for r in map(json.loads, f)}


def why(flag, stamp, name, folder):
    text = re.sub(r'\s+', ' ', str(flag.get('why') or '')).strip().rstrip('.')
    where = Path(folder).relative_to(ROOT) if Path(folder).is_relative_to(ROOT) else Path(folder)
    return (f"the record's own conditions or name say another reaction than the one found: {text} "
            f"(the reaction sweep of {stamp}, judged from the paper: {where}/flags/{name}.judge.json)")


def verdicts(folder, apply=False, slips=False, wide=None, withheld=None):
    """Print what the checkers held and write the rows to withhold (DIR/withheld_rows.tsv); with apply, append them to
    sources/reaction_withheld.tsv. A record is withheld only where the export still shows the line that was read for
    it, found by its rows (a measurement id can change). A source's own slip is listed in DIR/source_slips.txt and
    withheld here only with slips (where no list of tools/products.py fits)."""
    folder = Path(folder)
    found, read = flags(folder), sweep_records(folder)
    count = Counter((v or {}).get('verdict') or 'not judged' for _, _, v in found)
    print(f"{len(found)} groups flagged, {sum(len(f['ids']) for _, f, _ in found)} records: "
          + ', '.join(f'{n} {k}' for k, n in count.most_common()))
    wrong = [(n, f, v) for n, f, v in found if v and v['verdict'] == 'wrong']
    slipped = [(n, f, v) for n, f, v in wrong if f.get('kind') == SLIP]
    take = {i: (n, f) for n, f, v in wrong if slips or f.get('kind') != SLIP for i in f['ids']}
    for n, f, v in found:
        print(f"  {n} {f.get('pmid')} [{(v or {}).get('verdict') or 'not judged'}] {len(f['ids'])} records, {f.get('kind')}: "
              f"{str(f.get('shown'))[:90]}")
        if v and v['verdict'] == 'wrong':
            seen = f.get('records') if isinstance(f.get('records'), list) else None
            print(f"      holds for: {v.get('records')}"
                  + (f" | the checker was shown {len(seen)} of the {len(f['ids'])} records" if seen is not None and len(seen) < len(f['ids']) else ''))
        strangers = [i for i in f['ids'] if i not in read]
        if strangers:
            print(f"      {len(strangers)} of its ids are not records of this sweep: {', '.join(strangers[:6])}")
    if slipped:
        (folder / 'source_slips.txt').write_text(''.join(
            f"{n}\t{f.get('pmid')}\t{f.get('shown')}\t{f.get('why')}\t{v.get('paper_reaction')}\n" for n, f, v in slipped))
        print(f"{len(slipped)} are slips in a source's own line ({folder / 'source_slips.txt'}): check against the checker's "
              'paper_reaction that the line is wrong for any record, then list it in tools/products.py (WRONG_BRENDA, WRONG_SABIO '
              'or WRONG_RHEA) with a test; where no list fits, withhold the group with --slips')
    rows, stamp, left = [], time.strftime('%Y-%m-%d'), {i for i in take if i in read}
    path = Path(withheld or WITHHELD)
    lines = path.read_text().splitlines() if path.exists() else ['row_id\tpmid\tchecked\twhy']
    have = {line.split('\t')[0] for line in lines[1:]}
    if left:
        by_row = {x: i for i in left for x in read[i].get('row_ids') or ()}  # an id can change; its rows do not
        for w in stream(wide):
            i = next((by_row[x] for x in w.get('row_ids') or () if x in by_row), w['measurement_id'])
            if i not in left:
                continue
            if not have.isdisjoint(w.get('row_ids') or ()):  # withheld already
                left.discard(i)
            elif key(line_of(w)) == key(line_of(read[i])):
                rows += [(r, str(w['pubmed_id']), why(take[i][1], stamp, take[i][0], folder)) for r in w.get('row_ids') or ()]
                left.discard(i)
    new, seen = [], set()
    for r, pm, text in rows:
        if r not in have and r not in seen:
            seen.add(r)
            new.append(f'{r}\t{pm}\t{stamp}\t' + text.replace('\t', ' '))
    (folder / 'withheld_rows.tsv').write_text(''.join(line + '\n' for line in new))
    print(f"{len(take)} records of {len({n for n, _ in take.values()})} groups to withhold, {len(new)} rows not yet listed -> "
          f"{folder / 'withheld_rows.tsv'}")
    if left:
        print(f"{len(left)} of them are not withheld: the export no longer shows the line that was read for them (another "
              f"reaction, none, or the record is gone): {', '.join(sorted(left)[:8])}{' ...' if len(left) > 8 else ''}")
    if apply and new:
        tmp = path.with_name(path.name + '.tmp')
        tmp.write_text('\n'.join(lines + new) + '\n')
        os.replace(tmp, path)
        print(f'{len(new)} rows added to {path.name}; next: `done`, then build again (`catlog.py site update`) and `prepare` again')
    elif new:
        print('add them with --apply; then `done`, build again and `prepare` again')
    return found, new


def read_ids(folder):
    """(the records of a sweep that are settled, the records of groups held wrong). Settled: those of the parts whose
    reader finished (its p<k>.read.json names as many records as the part holds), less the records of a flagged group
    with no verdict, which come up again at the next `prepare`. Says what is left out."""
    folder = Path(folder)
    rows = [json.loads(line)['measurement_id'] for line in open(folder / 'records.jsonl')] if (folder / 'records.jsonl').exists() else []
    parts = json.loads((folder / 'parts.json').read_text()) if (folder / 'parts.json').exists() else []
    ids, unread = set(), []
    for k, (a, b) in enumerate(parts, 1):
        mark = folder / f'p{k}.read.json'
        try:
            n = json.loads(mark.read_text()).get('read') if mark.exists() else None
        except (ValueError, AttributeError):
            n = None
        if n == b - a + 1:
            ids.update(rows[a - 1:b])
        else:
            unread.append(k)
            if n is not None:
                print(f'part {k}: its reader says it read {n} of {b - a + 1} records')
    found = flags(folder)
    open_ = {i for _, f, v in found if not v for i in f['ids']}
    wrong = {i for _, f, v in found if v and v['verdict'] == 'wrong' for i in f['ids']}
    if unread:
        print(f"not marked: part{'s' if len(unread) > 1 else ''} {', '.join(map(str, unread))}, which no reader finished "
              f"({sum(parts[k - 1][1] - parts[k - 1][0] + 1 for k in unread)} records): they come up again at the next `prepare` "
              '(never run the workflow twice on one folder)')
    if open_ & ids:
        print(f'not marked: {len(open_ & ids)} records of flagged groups with no verdict: they come up again at the next `prepare`')
    if wrong & ids:
        print(f'not marked: {len(wrong & ids)} records of groups held wrong: withheld, or their line listed in tools/products.py, '
              'they show that line no more; one that still does comes up again at the next `prepare`')
    return ids - open_ - wrong, wrong


def done(folder):
    """Mark as swept the reactions a sweep settled: the line each reader was given (DIR/records.jsonl), whatever the
    export shows by now; never a record of a group held wrong; and the earlier version's records the folder lists."""
    folder = Path(folder)
    have = swept()
    ids, wrong = read_ids(folder)
    n = 0
    for i, r in sweep_records(folder).items():
        if i in wrong:
            have.pop(i, None)
        elif i in ids:
            have[i] = key(line_of(r))
            n += 1
    e = 0
    if (folder / 'earlier_changed.tsv').exists():
        for line in (folder / 'earlier_changed.tsv').read_text().splitlines()[1:]:
            eid, _, reaction = line.split('\t')[:3]
            have[eid] = key(reaction)
            e += 1
    save(have)
    print(f'{n} reactions marked as swept' + (f', and {e} of the earlier version\'s' if e else '')
          + f' ({len(have)} in {SWEPT.relative_to(ROOT) if SWEPT.is_relative_to(ROOT) else SWEPT})')


def baseline(wide=None):
    """Mark every reaction the export and the site's earlier-version records show as swept, read or not."""
    have = {}
    for w in stream(wide):
        if line_of(w):
            have[w['measurement_id']] = key(line_of(w))
    n = len(have)
    for eid, _, line, _ in earlier({}):
        have[eid] = key(line)
    save(have)
    print(f"{n} reactions of our records and {len(have) - n} of the earlier version's shown on the site marked as swept, "
          'whether anyone read them or not')


def main(argv):
    a = [x for x in argv if not x.startswith('--')]
    if a[:1] == ['prepare'] and len(a) == 1:
        prepare()
    elif a[:1] == ['verdicts'] and len(a) == 2:
        verdicts(a[1], apply='--apply' in argv, slips='--slips' in argv)
    elif a[:1] == ['done'] and len(a) == 2:
        done(a[1])
    elif a == ['baseline'] and '--every-reaction-was-read' in argv:
        baseline()
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
