"""Record a products-only pass: papers already in the catalog, read once more only for what the paper says its enzyme
makes from each stored substrate.

    python3 catlog.py products-record work/<pass folder> [--dry]

The folder holds, per paper, <PMID>.read.json (reader), <PMID>.verify.json (checker) and maps/<PMID>.groups.json (the
catalog row ids each enzyme-substrate group and variant stands for), plus
- pass.json: {"model": the model the pass ran on, "read": the reader's instructions, "check": the checker's (file names
  in the folder)};
- left_out.tsv, optional: what the pass's audit found wrong, one line per pmid, group, variant ('' = every variant),
  product, why, under that header. It is not recorded;
- audit/, optional: the audit's verdicts, whose kind says what a product is made from (converted).
A product goes to paper_products.jsonl (catlog.append_products) when the checker confirmed or corrected it, code finds
its quote in the paper's text and both agents ran on the pass's model. What only the checker found is not recorded:
nobody checked it. A correction that widens the reader's row to more groups or variants is recorded as corrected: what it
adds stands on the checker, and on the audit where that covers the paper, so record a pass after its audit. log.tsv gets
one line per paper, also when nothing is new. --dry writes nothing and takes no lock."""
import json, re, sys
from collections import Counter
from contextlib import nullcontext
from pathlib import Path

FIXED = ('groups', 'variants', 'product', 'product_full_name', 'product_quote', 'quote_location', 'substrate_converted')
HEADER = 'pmid\tgroup\tvariant\tproduct\twhy'
# A remark on the text file or the sentence itself in a location's brackets: '(page 533; text layer reads ...)'
REMARK = re.compile(r"(;|\s*\()\s*(?:text layer|text lines? \d|two-column text|sentence(?: reads)?:? ['‘“\"])[^()]*\)")
LOGGED = ('new', 'dup', 'quote_lost', 'left_out', 'rows_gone')
PMID = re.compile(rb'"pmid": "([^"]+)"')


def load(path):
    """An agent's file; one that cannot be read states that as its problem."""
    try:
        d = json.loads(path.read_text())
        return d if isinstance(d, dict) else {'problem': f'{path.name}: not an object'}
    except (OSError, ValueError) as e:
        return {'problem': f'{path.name}: {str(e)[:120]}'}


def rows(C, read, check, groups, text_sq):
    """(rows that count, Counter of the reader's other rows with a product: `emptied` by the checker; `quote_lost`, code
    does not find the quote; `unusable`, no verdict on this product or a group the paper's task does not have)."""
    verdicts = {v.get('n'): v for v in check.get('verdicts') or []}
    kept, n = [], Counter()
    for row in read.get('rows') or []:
        if not C.squash(row.get('product')):
            continue
        v = verdicts.get(row.get('n')) or {}
        verdict = str(v.get('verdict') or '').strip().lower()
        if verdict not in ('confirm', 'fix', 'empty') or C.squash(v.get('product')) != C.squash(row['product']):
            n['unusable'] += 1
            continue
        if verdict == 'fix':
            row = {**row, **{k: x for k, x in (v.get('fixed') or {}).items() if k in FIXED}}
        quote = C.squash(row.get('product_quote'))
        if verdict == 'empty':
            n['emptied'] += 1
        elif not C.squash(row.get('product')) or not row.get('groups') or set(row['groups']) - set(groups):
            n['unusable'] += 1
        elif not quote or not C.quote_found(quote, text_sq):
            n['quote_lost'] += 1
        else:
            kept.append(row)
    return kept, n


def left_out(C, folder):
    """{(pmid, group, variant or '', product): why} of left_out.tsv."""
    p = folder / 'left_out.tsv'
    if not p.exists():
        print(f'{folder.name}: no left_out.tsv: nothing left out for an audit')
        return {}
    head, *lines = p.read_text().splitlines() or ['']
    if head != HEADER:
        sys.exit(f'{folder.name}: nothing recorded: left_out.tsv must start with the line {HEADER!r}')
    return {(pmid, group, variant, C.squash(product)): why
            for pmid, group, variant, product, why in (l.split('\t') for l in lines if l.strip())}


def claim(C, row):
    """A row as the audit's map names it."""
    return json.dumps([row['groups'], row.get('variants', 'all'), C.squash(row['product'])])


def converted(C, folder, pmid):
    """{claim: whether its product is made from the listed substrate}, where the pass's audit says so: its kind. The
    reader's own flag says only whether the substrate is changed at all, true as a rule: 3597357's crotonyl-CoA, listed
    for the electron acceptor, is made from butyryl-CoA."""
    held, said = folder / 'audit' / 'maps' / f'{pmid}.claims.json', folder / 'audit' / f'{pmid}.audit.json'
    if not (held.exists() and said.exists()):
        return {}
    kind = {str(x.get('c')): x.get('kind') for x in load(said).get('claims') or []}
    made = {'from_substrate': True, 'leaving_group': True, 'from_cosubstrate': False}
    return {claim(C, x): made[kind[c]] for c, x in (load(held).get('claims') or {}).items() if kind.get(c) in made}


def prompt(C, path, written, dry):
    """The hash of the instructions the agent that wrote `written` followed, their text saved (catlog.keep_prompt); ''
    when they changed after it wrote."""
    h = C.prompt_hash(path, written)  # an absolute path: not one of prompts/
    return h if dry or not h else C.keep_prompt(h, path.read_bytes)


def record(C, args):
    dry, paths = '--dry' in args, [a for a in args if a != '--dry']
    if len(paths) != 1 or paths[0].startswith('--'):
        sys.exit('usage: catlog.py products-record FOLDER [--dry]')
    folder = Path(paths[0]).resolve()
    about = load(folder / 'pass.json')
    model = C.model_id(about.get('model'))
    if not (model and about.get('read') and about.get('check')):
        sys.exit(f'{folder.name}: nothing recorded: pass.json must name the model the pass ran on, "read" and "check" '
                 f'(the two files of instructions). {about.get("problem", "")}')
    out, used, held, commit = left_out(C, folder), set(), C.locked(), C.git_commit()
    logged = {tuple(f[1:4]) for f in C.events() if f[2] in ('products_pass', 'products_model_off')}
    ready, models, total = [], Counter(), Counter()
    for read_p in sorted(folder.glob('*.read.json')):
        pmid = read_p.name[:-len('.read.json')]
        check_p = folder / f'{pmid}.verify.json'
        read, check = load(read_p), load(check_p)
        problem = 'held out for the test' if pmid in held else read.get('problem') or check.get('problem')
        if problem:
            total['papers not recorded'] += 1
            print(f'{pmid}: not recorded: {problem}')
            continue
        ran = {p.name: C.agent_model(p)[0] or C.model_id(d.get('model')) for p, d in ((read_p, read), (check_p, check))}
        models.update(m or 'none named' for m in ran.values())
        if off := [f'{name}={m or "none named"}' for name, m in ran.items() if m != model]:
            total['papers not recorded'] += 1
            print(f'{pmid}: not recorded: {", ".join(off)} (this pass ran on {model})')
            if not dry and (pmid, 'products_model_off', folder.name) not in logged:
                C.log(pmid, 'products_model_off', folder.name, *off)
            continue
        groups = json.loads((folder / 'maps' / f'{pmid}.groups.json').read_text())
        text_sq = C.squash(C.paper_text(pmid))
        kept, n = rows(C, read, check, groups, text_sq)
        stamp = {'read_by': 'products pass', 'reader_model': ran[read_p.name], 'verifier_model': ran[check_p.name],
                 'read_prompt': prompt(C, folder / about['read'], read_p, dry),
                 'verify_prompt': prompt(C, folder / about['check'], check_p, dry), 'task_prompt': '', 'pipeline_commit': commit}
        audited = converted(C, folder, pmid)
        made = []  # (catalog row id, product, quote, the line's further fields)
        for row in kept:
            more = {'product_full_name': row.get('product_full_name') or '',
                    'quote_location': REMARK.sub(lambda m: ')' if m[1] == ';' else '', row.get('quote_location') or '')}
            # what the audit says, else the reader's false; its true alone does not say what the product is made from
            changed = audited.get(claim(C, row), False if row.get('substrate_converted') is False else None)
            if changed is not None:
                more['substrate_converted'] = changed
            wrong, ids, only = set(), [], row.get('variants', 'all')
            for g in row['groups']:
                for variant, row_ids in groups[g]['rows'].items():
                    if only != 'all' and variant not in (only if isinstance(only, list) else [only]):
                        continue
                    keys = {(pmid, g, v, C.squash(row['product'])) for v in ('', variant)} & set(out)
                    wrong |= keys
                    ids += [] if keys else row_ids
            used |= wrong
            if wrong:
                n['left_out'] += 1
                print(f'{pmid}: {row["product"][:60]}: left out {"in part" if ids else "whole"}: '
                      f'{"; ".join(sorted({out[k] for k in wrong}))[:300]}')
            elif not ids:
                print(f'{pmid}: {row["product"][:60]}: names no variant of its groups: {only}')
            made += [(i, row['product'], row['product_quote'], more) for i in ids]
        n['rows_kept'] = len(kept)
        ready.append((pmid, made, n, stamp, text_sq))
    for k in sorted(set(out) - used):
        if k[0] in {x[0] for x in ready}:
            print(f'left_out.tsv: no row of the pass for {k[0]} {k[1]} {k[3][:60]}')
    with nullcontext() if dry else C.catalog_lock():
        now, papers = {}, {x[0] for x in ready}  # each row of these papers as the catalog names it today
        for piece in C.pieces(C.CATALOG):
            for line in piece.split(b'\n'):
                m = PMID.search(line)
                if m and m.group(1).decode() in papers:
                    r = json.loads(line)
                    now[r['pmid'], r['row_id']] = {k: r.get(k, '') for k in (*C.PRODUCT_OF, 'location')}
        for pmid, made, n, stamp, text_sq in ready:
            n['rows_gone'] = len({i for i, *_ in made if (pmid, i) not in now})
            n['new'], n['dup'] = C.append_products(pmid, [({**now[pmid, i], **stamp}, *x) for i, *x in made
                                                          if (pmid, i) in now], text_sq, dry)
            n['values'] = len({i for i, *_ in made if (pmid, i) in now})
            n['prompts_unknown'] = (not stamp['read_prompt']) + (not stamp['verify_prompt'])
            total.update(n)
            total['papers'] += 1
            total['papers with a new line'] += n['new'] > 0
            if not dry and (n['new'] or (pmid, 'products_pass', folder.name) not in logged):
                C.log(pmid, 'products_pass', folder.name, *(f'{k}={n[k]}' for k in LOGGED), f'model={model}')
    print(f'{folder.name}{" (dry run: nothing written)" if dry else ""}: papers recorded {total["papers"]}, not recorded '
          f'{total["papers not recorded"]}; models of their files: {dict(models)}')
    print(f'rows with a product: kept {total["rows_kept"]}, of them left out by the audit, whole or in part, '
          f'{total["left_out"]}; quote not found {total["quote_lost"]}, emptied by the checker {total["emptied"]}, '
          f'unusable {total["unusable"]}')
    print(f'lines: new {total["new"]} in {total["papers with a new line"]} papers, there already {total["dup"]}; they '
          f'stand for {total["values"]} values; values no longer in the catalog {total["rows_gone"]}; files whose '
          f'instructions changed since {total["prompts_unknown"]}')
