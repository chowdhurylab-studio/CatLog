"""What a paper says its enzyme makes (paper_products.jsonl: catlog.append_products, tools/products_pass.py) on the
export's records, and its comparison with the products of the reaction a database gives them (tools/products.py).
catlog.py export runs attach() before it looks the reactions up and check() after. A paper's product changes no reaction
and is no evidence for a value."""
import functools, json, re

DIFFERS = ('pubmed_id', 'measurement_id', 'enzyme_name', 'substrate_name', 'cosubstrate', 'paper_product', 'paper_product_quote',
           'reaction', 'products_source', 'brenda_ec', 'rhea_id', 'conditions')  # columns of work/paper_product_check.tsv
FIELDS = ('paper_product', 'paper_product_full_name', 'paper_product_quote', 'paper_product_location', 'paper_product_from',
          'paper_product_model', 'paper_product_check')
# How papers print the group a test substrate releases (products.RELEASED_NAMES), as structures.norm reads it, where ChEBI
# has no such name, or has it for a class ('pNA', 'nitroaniline') or another compound ('MCA', 'methylumbelliferone')
RELEASED = {name: groups for groups, spellings in (
    (('4-nitrophenol',), '4np'), (('2-nitrophenol',), 'onp 2np'),
    (('4-nitrophenol', '2-nitrophenol'), 'nitrophenol nitrophenolate'),
    (('4-nitroaniline',), 'pna 4na pnitroanilide 4nitroanilide nitroaniline nitroanilide'),
    (('7-amino-4-methylcoumarin',), 'amc 7amc mca nh2mec aminomethylcoumarin 7amido4methylcoumarin'),
    (('4-methylumbelliferone',), 'mu methylumbelliferone'), (('7-amino-4-methylcoumarin', '4-methylumbelliferone'), 'methylcoumarin'),
    (('1-naphthol', '2-naphthol'), 'naphthol'), (('1-naphthylamine', '2-naphthylamine'), 'naphthylamine'),
    (('1-naphthylamine',), '1na alphana'), (('2-naphthylamine',), '2na betana')) for name in spellings.split()}


# (PMID, name) whose written-out form in the paper is not what its enzyme makes, so the name stands alone (the review of
# 2026-12-23): a slip (DFF is 2,5-diformylfuran), a standard it bought, one of two isomers it names, an amide for the amine
NOT_WRITTEN_OUT = {('38953370', 'DFF'): '2,5-dimethylfuran', ('25447140', 'MMA'): 'disodium methylarsonate',
                   ('11553627', 'Abz'): '3-aminobenzoic acid', ('31177613', 'βNA'): 'β‐napthylamide'}


def names(text):
    """The names of a list as a product is written: 'p-nitrophenol; acetate'."""
    return [x.strip() for x in (text or '').split(';') if x.strip()]


def written_out(line):
    """A line's products, each with the name the paper writes out for it (product_full_name, in the same order): its own
    name where the paper writes none out (or NOT_WRITTEN_OUT), or where the two lists do not line up."""
    short = names(line.get('product'))
    full = [x.strip() for x in (line.get('product_full_name') or '').split(';')]
    if len(full) != len(short):  # 'putrescine; ' has a blank for a name not written out; else the blanks may be left out
        full = [x for x in full if x]
    return [(a, a if NOT_WRITTEN_OUT.get((line.get('pmid'), a)) == b else b or a)
            for a, b in zip(short, full if len(full) == len(short) else short)]


def read_by(line):
    """The model that read a line's product, and the one that checked it where that is another."""
    read, checked = (line.get(k) or 'model not recorded' for k in ('reader_model', 'verifier_model'))
    return read if read == checked else f'{read}, checked by {checked}'


def attach(C, out, groups):
    """Set each record's paper_product fields (all but the check) from the lines of paper_products.jsonl that carry the
    names of one of its catalog rows. The rows' own names (`groups`: catlog.measurements', in the order of `out`), under
    which the line was written, not the record's, which shows a natural form or an organism otherwise. Lines on what the
    substrate becomes, or that do not say, go before those on the cosubstrate's product only; paper_product_from is ''
    where no line says. paper_product_full_name has one name for each name of paper_product, in its order: the name the
    paper writes out for it, else the same name (a page prints 'spermidine (SPD)'); '' where the paper writes none out.
    A record that measured a partial activity of its enzyme gets none where another record of its enzyme, substrate and
    cosubstrate, of any variant, did not: lines go by names, not by assay. Where all did, the line is on that assay (an
    exchange's aminoacyl-adenylate, a partial ATPase's ADP; the owner, 2026-12-23: "Show them"), but an ATP-PPi exchange
    makes no aminoacyl-tRNA (2647492), and the labelled ATP it counts, the cosubstrate again, is no product (29240815)."""
    import products
    path, lines = C.ROOT / C.PRODUCTS, {}
    key = lambda x: (x['pmid'], *(C.squash(x.get(k)) for k in C.PRODUCT_OF))  # the PMID as it is: squash lower-cases 'NP...'
    for n, line in enumerate(path.read_text().split('\n') if path.exists() else []):
        if line.strip():
            x = json.loads(line)
            lines.setdefault(key(x), []).append((n, x))
    papers = {k[0] for k in lines}

    def join(texts, by):  # each once, in the file's order
        once = {}
        for x in filter(None, texts):
            once.setdefault(C.squash(x), x)
        return by.join(once.values())
    assay = lambda x: (x['pmid'], *(C.squash(x.get(k)) for k in ('enzyme', 'substrate', 'cosubstrate')))
    whole = {assay(r) for w, rows in zip(out, groups.values(), strict=True)
             if rows[0]['pmid'] in papers and not products.partial_activity(w) for r in rows}
    for w, rows in zip(out, groups.values(), strict=True):
        w.update(dict.fromkeys(FIELDS, ''))
        if rows[0]['pmid'] not in papers:
            continue
        got = [x for _, x in sorted((x for k in {key(r) for r in rows} for x in lines.get(k, ())), key=lambda x: x[0])]
        part = products.partial_activity(w).lower()
        if part:
            got = [x for x in got if whole.isdisjoint(map(assay, rows))
                   and not ('exchange' in part and ('trna' in C.squash(x['product']) or x.get('substrate_converted') is False))]
        if not got:
            continue
        made = [x for x in got if x.get('substrate_converted') is not False]
        of = lambda k: [x.get(k) or '' for x in made or got]
        places = {}  # each quote once -> where it stands
        for x in made or got:
            places.setdefault(C.squash(x['quote']), []).append(x.get('quote_location') or '')
        places = [next(filter(None, p), '') for p in places.values()]
        named = {}  # each name once, in the file's order -> [the name, the name the paper writes out for it]
        for x in made or got:
            for name, full in written_out(x):
                held = named.setdefault(C.squash(name), [name, full])
                if C.squash(held[1]) == C.squash(held[0]):  # none written out yet: another line may do so
                    held[1] = full
        if not named:
            continue
        w.update({'paper_product': '; '.join(a for a, _ in named.values()),
                  'paper_product_full_name': '; '.join(b for _, b in named.values())
                  if any(C.squash(a) != C.squash(b) for a, b in named.values()) else '',
                  'paper_product_quote': join(of('quote'), ' // '),  # ' | ' stands inside a table's quote
                  # one per quote, '' where its line has none, as the batch loop's
                  'paper_product_location': ' // '.join(places) if any(places) else '',
                  'paper_product_from': 'cosubstrate' if not made else
                  'substrate' if any(x.get('substrate_converted') for x in made) else '',
                  'paper_product_model': join([read_by(x) for x in made or got], '; ')})


def compounds(name, t):
    """The compounds a paper's product name can mean, as products.product_id gives them: the group a test substrate
    releases (RELEASED), else the one ChEBI gives the name or its fixed spelling ('P_i'), read as a BRENDA product's is."""
    import products, structures
    name = re.sub(r'[_^{}]', '', name)
    n = structures.norm(name)
    out = []
    for x in RELEASED.get(n) or (products.ALIAS.get(n, name),):
        p = {'name': x}
        p['chebi'], p['smiles'] = products.name_compound(products.asked(x), t)
        out.append(products.product_id(products.own_compound(p, t), t))
    return out


def check(out, t=None):
    """Set paper_product_check on each record with a reaction and a paper's product: 'agrees' when a compound the paper
    names is one of the reaction's products (BRENDA's 'NAD(P)H' is NADH and NADPH); 'differs' when none is and one of them is surely another: drawn by ChEBI, of
    other heavy atoms than every product, and written out or named exactly as Rhea names it ('O2', 'NADH'), since ChEBI
    reads many a paper's abbreviation as another compound ('NA', 'PaB'); where a product of the reaction has no structure,
    only the latter. '' otherwise. Returns the records that differ as a table, sorted by paper."""
    import products, structures
    t = t or products.tables()
    rhea = {n.strip() for n in t['rname'].values()}
    read = functools.cache(lambda name: compounds(name, t))
    # equal names: norm reads NAD(P)H as NADPH and drops primes and spaces
    plain = lambda n: ' '.join(re.sub(r'[_^{}]', '', structures.greek(n)).replace('′', "'").lower().split())
    made = functools.cache(lambda *p: products.product_id(dict(zip(('name', 'chebi', 'smiles'), p)), t))
    atoms = functools.cache(structures.formula)
    differ = []
    for w in out:
        w['paper_product_check'] = ''
        if not (w['paper_product'] and w['products']):
            continue
        said = names(w['paper_product']) + names(w['paper_product_full_name'])
        right = [made(p['name'], p.get('chebi') or '', p.get('smiles') or '') for p in w['products']]
        # BRENDA's 'NAD(P)H' and 'NAD(P)+' stand for either cofactor (products.brenda_written): a paper's NADH is its 'NAD(P)H'
        either = {plain(p['name'].replace('(P)', y)) for p in w['products'] if p['name'] in ('NAD(P)H', 'NAD(P)+') for y in ('', 'P')}
        if ({plain(n) for n in said} & ({plain(p['name']) for p in w['products']} | either)
                or any(products.one_compound(x, y) for n in said for x in read(n) for y in right)):
            w['paper_product_check'] = 'agrees'
            continue
        drawn = {atoms(p['smiles']) for p in w['products'] if p.get('smiles')}
        whole = all(p.get('smiles') for p in w['products'])
        for n in said:
            exact = re.sub(r'[_^{}]', '', n) in rhea
            if (exact or whole and not structures.is_abbrev(n)) and all(
                    x[0] and x[1] and atoms(x[2]) not in drawn for x in read(n)):
                w['paper_product_check'] = 'differs'
                differ.append(w)
                break
    row = lambda w: '\t'.join(re.sub(r'\s+', ' ', str(w.get(k) or '')) for k in DIFFERS)
    return '\n'.join(['\t'.join(DIFFERS), *map(row, sorted(differ, key=lambda w: w['pubmed_id']))]) + '\n'


def problem(w):
    """What is wrong with an exported record's paper_product fields, or '' (tools/recheck.py)."""
    has = bool(w.get('paper_product'))
    if (w.get('paper_product_from') or '') not in (('substrate', 'cosubstrate', '') if has else ('',)):
        return 'paper_product_from is not what the product is made from'
    if any(bool(w.get(k)) != has for k in ('paper_product_quote', 'paper_product_model')):
        return 'a paper product without its quote or model, or the reverse'
    if (w.get('paper_product_check') or '') not in (('', 'agrees', 'differs') if has and w.get('reaction') else ('',)):
        return 'paper_product_check without a reaction and a paper product, or unknown'
    return ''
