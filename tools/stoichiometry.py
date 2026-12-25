"""The stoichiometry of each record's reaction as data, whether its equation balances, and what its source leaves out
filled in (2026-12-22, a co-author's request: "Catlog should have the stoichiometry of reactions").

`catlog.py export` runs fill() after tools/products.py has given a record its reaction (tools/site_release.py does the
same for the earlier version's records):

  stoichiometry        every compound of the equation, the substrate's side first: its name and ChEBI ID and its signed
                       number, negative for what is used and positive for what is made, as metabolic models write it: the
                       source's own (Rhea's, BRENDA's, SABIO-RK's), 1 where it writes none.
  reaction_balance     whether those numbers balance the atoms and the charge, and if not what is missing (BALANCE).
  reaction_completed   what CatLog filled in where BRENDA or SABIO-RK leave a coefficient, H2O or H+ out, and from what:
                       'H+ from RHEA:16049', 'coefficients, H2O by balancing'. reaction, products and stoichiometry then
                       hold the completed equation, reaction_as_written the source's own line.

The owner agreed to filling in on 2026-12-22 ("Fill them in"), each labelled. complete() does it, from two things only:
  1. Rhea's reaction of the same compounds, H2O and H+ aside: its coefficients, H2O and H+.
  2. the one balance there is: the coefficients and H2O when a single set of them balances the listed compounds. Never H+,
     which depends on the charge each compound is drawn with. Every equation of BRENDA 2026.1 and SABIO-RK this completes
     was read on 2026-12-22: by_balancing() leaves out the kinds that came out wrong, MISNAMED holds the single ones.
What the source writes stays as it is: no written coefficient changes, nothing is taken out. An equation that would need
that is left alone, and reaction_balance says what is wrong with it.

The balance is counted from the compounds' drawings, in the forms they have at pH 7.3, as Rhea balances its reactions:
Rhea's drawing of the ChEBI ID, else ChEBI's, else SABIO-RK's own, else OPSIN's reading of a BRENDA name. The last two
draw acids and amines uncharged, so their groups are charged by rule (ACID, BASE), which gives Rhea's H+ in 97% of the
equations it can check. BRENDA's curators often leave H+ out, so H+ is kept apart: 'balanced except H+' says that
everything else balances. Rhea marks every reaction it approves as balanced (18,612 of 18,612 on 2026-12-22), and the
drawings agree wherever they can be counted, but for three; a Rhea reaction of a protein, a polymer or a class, which no
drawing settles, is taken as balanced.

`python3 tools/stoichiometry.py` counts the export's records by source and balance and lists the equations completed by
balancing, for the new ones to be read after a new BRENDA, SABIO-RK or ChEBI file.
"""
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import products  # noqa: E402

BALANCE = {
    'balanced': 'the same atoms and charge on both sides',
    'balanced except H+': 'only H+ differs: the source leaves it out, or draws a compound in another charge form',
    'balanced except H2O': 'only H2O (and H+) differs: missing, extra or too few',
    'coefficient missing or wrong': 'the listed compounds balance with other numbers, one set of them (H+ aside)',
    'not balanced': 'not settled by other numbers either: mostly a compound is missing, extra or another one',
    'not known': 'a compound has no structure in Rhea or ChEBI, is a salt, a polymer or a class, or its number is n',
}
# what the site says beside a reaction (cloudflare/pages.py, app/catlog-static.js): the rest stays in the downloads
MARKED = ('balanced except H2O', 'coefficient missing or wrong', 'not balanced')
DONE = re.compile(r'(?:coefficients|H2O|H\+)(?:, (?:H2O|H\+))* (?:from RHEA:\d+|by balancing)')  # reaction_completed
WATER, HYDRON, O2, H2O2 = 'CHEBI:15377', 'CHEBI:15378', 'CHEBI:15379', 'CHEBI:16240'
# what may be added to an equation, as BRENDA and SABIO-RK write it
FREE = {acc: {'name': name, 'count': 1, 'chebi': acc, 'smiles': smi, 'sure': True}
        for acc, name, smi in ((WATER, 'H2O', 'O'), (HYDRON, 'H+', '[H+]'))}
# ChEBI draws a polymer as one of its units, so it has no formula to count ('(phosphate)n', 'amylose', 'poly(A)'; a
# chain's count inside a name too: '[GlcNAc-(1->4)-Mur2Ac(...)]n-diphosphoundecaprenol', which ChEBI files with ']n+1-')
POLYMER = re.compile(r'(?i)[)\]]\s?n(?:\s?[-+]\s?[\dm]+)?$|\]n(?:\+\d+)?-(?=\w)|(?<!\d)\(n(?:[-+]\d+)?\)|\bpoly(?!neuridine|datin|poric)|\boligo|starch|'
                     r'\bamylo(?:se|pectin)\b|glycogen|(?<!cyclo)dextr(?:an|in)|cellulose|chitin|chitosan|\binulin\b|\blevan\b|curdlan|'
                     r'pullulan|laminar(?:a|i)n\b|xanthan|\bagar(?:ose)?\b|alginate|\bpect(?:i[cn]|ate)|chondroitin|dermatan|'
                     r'keratan|heparan|heparin|hyaluron|\bfibrin\b|(?:gluc|mann|xyl|galact|fruct|arabin|galacturon)an\b|\b[dr]?t?[DR]NAn?\b')
# a class drawn as one of its members: its equation may balance, but a count that fails says nothing
CLASS = re.compile(r'(?i)(?:^|\b(?:reduced|oxidized|an?) )(?:ubi|mena|plasto|phyllo)quino(?:ne|l)s?$|^NAD\(P\)')
# names OPSIN or SABIO-RK's ChEBI ID (diethyl glutarate) draws as another compound, beside those products.own_compound puts
# right, which put a right equation among MARKED: found by reading every marked one (22 Dec 2026), given no ID or drawing.
# The last is the quinol of 20192260's three quinones, named with two hydrogens more than its ring has
MISDRAWN = re.compile(r"(?i)^(?:cumene hydroxide|\(R\)-phosphopantoate|3'-methoxycyanidin|4-methoxyconiferyl alcohol|"
                      r'5-hydroxy-3-methoxyconiferyl alcohol|ethyl glutarate)$|3,6-dihydroxy-5-methoxy-2-methylcyclohexa-1,4-dien-1-yl')
# the groups charged at pH 7.3, one atom of each: the OH or SH of a carbon, sulfur or phosphorus acid, without its H+
# there, and the N of an aliphatic amine, an amidine or a guanidine, with one more
ACID, BASE = '[O,S;X2H1;$(*[C,S,P]=[O,S])]', '[N;+0;!$(N[!C]);!$(N-[CX3,CX2]);$([NX3]),$([NX2]=C[NX3])]'
# names that state their own H+ otherwise than the form counted (oleate, NH4+, HS-, HCN): 'oleic acid + H+' would count one
# twice, and 'adenosine + H2O → inosine + NH3' is right as it is
OWN_HYDRON = re.compile(r'(?i)\bacids?\b|\w hydrogen phosphate$|^(?:NH3|ammonia|H2S|SH2|H2CO3|dihydrogen carbonate|CN-|cyanide|HSO3-|'
                        r'hydrogensulfite|bisulfite|S2O32-|HCOOH|CH3COOH|H(?:F|Cl|Br|I|X)|hydrogen (?:sulf|fluor|chlor|brom|iod)ide)$')
STEP = re.compile(r'^(?:NAD(?:P|\(P\))?(?:H|\+)|O2)$')  # what an enzyme takes one of at each step
TWICE = re.compile(r'(?i)^(?:folate|(?:cyan|delphin|pelargon)idin)$')  # their enzymes are known to take two NADPH
# equations that balance only with numbers their enzyme does not make, for the source names another compound than it uses
# or releases, or leaves one out: left as written, and 'not balanced'
MISNAMED = {frozenset(x.split(' = ')): why for x, why in {
    'Gly + oxaloacetate + NADH + H+ = N-carboxymethylglycine + NAD+ + H2O': 'the product lacks oxaloacetate\'s carbons',
    'ADP + acetate + CoA = AMP + diphosphate + acetyl-CoA': 'ATP gives diphosphate, ADP would give phosphate',
    'ATP + valproate + CoA = ADP + diphosphate + valproyl-CoA': 'AMP goes with diphosphate',
    'ATP + L-His + 4-aminobutanoate = AMP + phosphate + homocarnosine': 'phosphate goes with ADP',
    'ITP + L-His + 4-aminobutanoate = IMP + phosphate + homocarnosine': 'phosphate goes with IDP',
    "phytoene + quinone = 7,9,9'-tricis-neurosporene + quinol": 'EC 1.3.5.6 takes zeta-carotene there, not phytoene',
    '7-hydroxycholesterol + NADPH + H+ = cholesterol + NADP+': 'EC 1.3.1.21 takes 7-dehydrocholesterol',
    'glycerol + NADH = propane-1,3-diol + NAD+': 'EC 1.1.1.202 takes 3-hydroxypropanal',
    'citrate = itaconate + CO2': 'EC 4.1.1.6 takes cis-aconitate',
    'o-succinylbenzoate + CoA = 1,4-dihydroxy-2-naphthoyl-CoA + H2O': 'EC 4.1.3.36 takes 2-succinylbenzoyl-CoA',
    'myristic acid + 1-tetradecanol = myristyl myristate': 'EC 2.3.1.332 takes the acyl-CoA',
    'palmitic acid + 1-hexadecanol = palmityl palmitate': 'EC 2.3.1.332 takes the acyl-CoA',
    'acetaldehyde + formyl-CoA = lactate + CoA': 'EC 4.1.2.63 makes lactoyl-CoA',
    '4-carboxy-2-hydroxy-cis,cis-muconate 6-semialdehyde + NAD+ = 4-carboxy-2-hydroxy-cis,cis-muconate + NADH':
        'EC 1.1.1.312 makes the lactone',
    '4-carboxy-2-hydroxy-cis,cis-muconate 6-semialdehyde + NADP+ = 4-carboxy-2-hydroxy-cis,cis-muconate + NADPH':
        'EC 1.1.1.312 makes the lactone',
    '4-nitrobenzaldehyde + NADP+ = 4-nitrobenzoate + NADPH': 'EC 1.1.1.231 reduces it to the alcohol',
    'N,N-Dimethyl-4-nitrosoaniline + 1,2-Propanediol = 4-(Hydroxylamino)-N,N-dimethylaniline + Methylglyoxal':
        'hydroxyacetone in SABIO-RK\'s other entry of the paper',
    'NADH + PQQ + H+ = NAD+ + PQQH': 'PQQ takes two electrons: PQQH2',
    'acetyl-CoA + CMP-N-acetylneuraminate = CoA + N-acetyl-9-O-acetylneuraminate + CMP': 'the CMP stays on in its other equations',
    'S-adenosyl-L-methionine + (2,3,9,10)-tetrahydroxyberbine = S-adenosyl-L-homocysteine + (S)-scoulerine':
        'EC 2.1.1.117 adds one methyl in its other equation',
    'ADP-L-glycero-beta-D-manno-heptose + Kdo2-lipid A = ADP + Hep2-Kdo2-lipid A': 'EC 2.4.99.24 adds one heptose',
    'N1,N8-diacetylspermidine + H2O = 2 acetate + spermidine': 'EC 3.5.1.48 leaves the acetyl of N1 on',
    'alpha-1,5-L-arabinotetraose + H2O = alpha-1,5-L-arabinobiose': 'EC 3.2.1.55 takes off one arabinose at a time',
    'lactose + H2O = D-glucose': 'one half is galactose', 'isomaltulose + H2O = D-glucose': 'one half is fructose',
    'L-glyceraldehyde = L-sorbose': 'an aldolase, which joins it to glycerone phosphate',
    "(2-hydroxyethyl)phosphonate + S-adenosyl-L-methionine + methylcobalamin = (S)-2-hydroxypropylphosphonate + L-methionine + "
    "5'-deoxyadenosine + cob(II)alamin": 'the electron it takes is left out',
}.items()}


def number(count):
    """A count as a number ('1/2' and '0.5' too), None for 'n', '(n+1)' and the like."""
    try:
        return Fraction(str(count))
    except (ValueError, ZeroDivisionError):
        return None


def signed(count, sign):
    """A count as a signed number (2, -1, -0.5), as text where it is none ('-n', '(n+1)')."""
    n = number(count)
    if n is None:
        return ('-' if sign < 0 else '') + str(count)
    n *= sign
    return int(n) if n.denominator == 1 else float(n)


# ---------- a record's equation (each table keeps what is worked out from it, as products.opsin_names does) ----------

def equation(w, t=None, b=None, s=None):
    """(left, right) of a record's reaction as its line reads, each a list of {'name', 'count', 'chebi', 'smiles',
    'sure'}: found again from what the record names (its Rhea ID, BRENDA's EC number, SABIO-RK's entry, or its own
    structure for a hydrolase's test substrate); None when that does not give its line."""
    src, line = w.get('products_source'), w.get('reaction_as_written') or w.get('reaction') or ''
    t, sides = t or products.tables(), None
    if src == 'structure':  # products.released_find: '{substrate} + H2O → {rest} + {group}'
        part = lambda name, chebi, smiles: {'name': name, 'count': 1, 'chebi': chebi, 'smiles': drawing(chebi, t) or smiles, 'sure': True}  # noqa: E731
        own = '.'.join(x for x in (w.get('smiles') or '').split('.') if re.search('C(?![a-z])|c', x))  # no counter-ion
        return ([part(line.split(' → ')[0].removesuffix(' + H2O'), w.get('substrate_chebi') or '', own),
                 part('H2O', WATER, 'O')], [part(p['name'], p['chebi'], p['smiles']) for p in w['products']])
    if src == 'rhea':
        sides = t['reactions'].get((w.get('rhea_id') or '').replace('RHEA:', ''))
    elif src == 'brenda':
        b, ec = b or products.brenda(), w.get('brenda_ec')
        products.opsin_names(b, t)
        lines = b.setdefault('lines', {})
        if ec not in lines:
            lines[ec] = {}
            for e in b['ec'].get(ec, ()):
                lines[ec].setdefault(frozenset(products.side_text(x) for x in e['sides']), e['sides'])
        sides = lines[ec].get(frozenset(line.split(' → ')))
    elif src == 'sabio':
        s, entry = s or products.sabio(), str(w.get('sabio_entry'))
        sides = next((e['sides'] for e in s['pm'].get(s['id'].get(entry), ()) if e['id'] == entry), None)
    if sides:
        texts = [products.side_text(x) for x in sides]
        for i in (0, 1):
            if f'{texts[i]} → {texts[1 - i]}' == line:
                return tuple([compound(p, src, t) for p in sides[j]] for j in (i, 1 - i))
    return None


def drawing(acc, t):
    """The drawing of a ChEBI ID: Rhea's, else ChEBI's of one whole compound (not a salt in pieces, no open part), else ''."""
    if 'drawn' not in t:
        t['drawn'] = {q['chebi']: q['smiles'] for sd in t['reactions'].values() if sd for x in sd for q in x if q['smiles']}
    smi = (products.chebi_names()[0].get(acc) or (0, '', ''))[2]
    return t['drawn'].get(acc) or ('' if '.' in smi or '*' in smi else smi)


def read_as(name):
    """OPSIN's own reading of a BRENDA name, as products.opsin_names asked it, with every piece; '' where it is not cached."""
    import structures
    return structures.cache().get('opsin|' + structures.opsin_spelling(products.asked(name)), '')


def compound(p, src, t):
    """One participant of a source's equation with its ChEBI ID, the one its name means as in the record's products
    (products.own_compound), and the drawing its atoms are counted from: 'sure' where Rhea or ChEBI draws it, for OPSIN may
    read a name as another compound and SABIO-RK's own drawings hold slips. A drawing in several pieces is a salt, whose
    counter-ion the equation leaves out ('sodium phosphate') or names again (SABIO-RK's 'Dopamine sulfate' giving dopamine
    and sulfate): not used, nor is that of a MISDRAWN one. products.opsin_names keeps the largest piece of OPSIN's reading:
    used where it leaves out counter-ions or water ('acetylthiocholine iodide'), not where BRENDA ran two names together."""
    if src == 'brenda':
        p = products.own_compound(products.bpart(p, t), t)
    elif src == 'sabio':
        p = products.own_compound(products.sabio_side([p], t)[0], t)
    acc, smi = p['chebi'], p['smiles'] or p.get('opsin') or ''
    read = read_as(p['name']) if p.get('opsin') else ''
    own = drawing(acc, t)
    smi = own or ('' if '.' in smi or ('.' in read and not products.protonation_of(read, smi)) else smi)
    if src in ('brenda', 'sabio') and MISDRAWN.search(p['name']):
        acc = smi = ''
    return {'name': p['name'], 'count': p['count'], 'chebi': acc, 'smiles': smi, 'sure': bool(own)}


# ---------- does it balance ----------

_atoms = {}


def atoms(p):
    """The atoms of a compound's drawing, hydrogens included, and its charge ('q'); a class's open part ('*') counts as an
    atom of its own. A drawing that is not its ChEBI ID's is an uncharged one: its groups are charged as at pH 7.3 (ACID,
    BASE), or an anion would count as its acid and hide a missing H+. None for a polymer and for a compound without a drawing
    RDKit reads."""
    smi, by_rule = p['smiles'], not p['chebi'] or not p['sure'] and '*' not in p['smiles']
    if not smi or POLYMER.search(p['name']):
        return None
    if (smi, by_rule) not in _atoms:
        from rdkit import Chem, RDLogger
        RDLogger.DisableLog('rdApp.*')
        m = Chem.MolFromSmiles(smi)
        c = None if m is None else Counter()
        for a in m.GetAtoms() if m is not None else ():
            c[a.GetSymbol()] += 1
            c['H'] += a.GetTotalNumHs()
            c['q'] += a.GetFormalCharge()
        if by_rule and m is not None:
            acids, bases = (len(m.GetSubstructMatches(Chem.MolFromSmarts(g))) for g in (ACID, BASE))
            c['H'] += bases - acids
            c['q'] += bases - acids
        _atoms[smi, by_rule] = c
    return _atoms[smi, by_rule]


def surplus(left, right):
    """What the right side has over the left, per atom and for the charge: {} when the equation balances, None when a
    compound cannot be counted."""
    total = Counter()
    for sign, side in ((-1, left), (1, right)):
        for p in side:
            a, n = atoms(p), number(p['count'])
            if a is None or n is None:
                return None
            for e, k in a.items():
                total[e] += sign * n * k
    return {e: k for e, k in total.items() if k}


def water_and_hydrons(d):
    """(H2O, H+) to add to the right side (negative: to the left) that settle a surplus; None when they cannot."""
    d = dict(d)
    w = -d.pop('O', 0)
    h = -d.pop('H', 0) - 2 * w
    return (w, h) if d.pop('q', 0) == -h and not d else None


def one_balance(left, right, free=(HYDRON,)):
    """The numbers that balance the listed compounds, H+ aside: ([left], [right], H+), H+ as added to the right (negative:
    to the left); with free=(WATER, HYDRON) H2O aside too: ([left], [right], H2O, H+). None when no numbers do, when more
    than one set does, and when the one set takes no compound once: mostly an accident of the formulas ('19
    17alpha-hydroxyprogesterone + 3 NADPH')."""
    sides = [[p for p in x if p['chebi'] not in free] for x in (left, right)]
    columns = [Counter({e: -k for e, k in atoms(p).items()}) for p in sides[0]] + [atoms(p) for p in sides[1]]
    n = len(columns)
    columns += [atoms(FREE[x]) for x in free]
    rows = [[Fraction(c.get(e, 0)) for c in columns] for e in sorted({e for c in columns for e in c})]
    pivots = []
    for c in range(len(columns)):  # Gauss-Jordan elimination
        at = len(pivots)
        i = next((i for i in range(at, len(rows)) if rows[i][c]), None)
        if i is None:
            continue
        rows[at], rows[i] = rows[i], rows[at]
        rows[at] = [x / rows[at][c] for x in rows[at]]
        rows = [row if j == at or not row[c] else [x - row[c] * y for x, y in zip(row, rows[at])] for j, row in enumerate(rows)]
        pivots.append(c)
    open_ = [c for c in range(len(columns)) if c not in pivots]
    if len(open_) != 1:
        return None
    x = [Fraction(0)] * len(columns)
    x[open_[0]] = Fraction(1)
    for i, c in enumerate(pivots):
        x[c] = -rows[i][open_[0]]
    if x[0] < 0:
        x = [-v for v in x]
    if any(v <= 0 for v in x[:n]):
        return None
    low = min(x[:n])
    x = [v / low for v in x]
    if any(v.denominator != 1 for v in x):
        return None
    x, k = [int(v) for v in x], len(sides[0])
    return x[:k], x[k:n], *x[n:]


def whole(parts):
    """Whether every compound is drawn as one whole compound, no polymer or class, so that a count says something."""
    return all(atoms(p) is not None and '*' not in atoms(p) and not CLASS.search(p['name']) for p in parts)


def sure(parts):
    """And whether Rhea or ChEBI draws each of them."""
    return whole(parts) and all(p['sure'] for p in parts)


def balance(left, right, src=''):
    """One of BALANCE for an equation; src 'rhea': balanced unless its drawings, each a whole compound, say otherwise."""
    d, counts = surplus(left, right), whole(left + right)
    if d == {} or (src == 'rhea' and not (counts and d)):
        return 'balanced'
    if d is None:
        return 'not known'
    free = water_and_hydrons(d)
    if free:
        return 'balanced except H2O' if free[0] else 'balanced except H+'
    if counts and one_balance(left, right):
        return 'coefficient missing or wrong'
    return 'not balanced' if sure(left + right) else 'not known'


# ---------- what BRENDA or SABIO-RK leave out ----------

_skeletons = {}


def same(p, t):
    """What makes two participants one compound, stereo and charge aside: the skeleton of its drawing (the InChIKey's first
    block of its uncharged form), else its ChEBI ID, else its name."""
    import structures
    smi = p['smiles']
    if smi and '*' not in smi and '.' not in smi and not POLYMER.search(p['name']):
        if smi not in _skeletons:
            _skeletons[smi] = (products.inchikey(structures.finish(smi)[0]) or products.inchikey(smi))[:14]
        if _skeletons[smi]:
            return _skeletons[smi]
    return t['ph'].get(p['chebi'], p['chebi']) or structures.norm(p['name'])


def tally(side, t):
    """({compound: number}, {H2O and H+: number}) of one side; None when a number is not whole, or when two participants
    are one compound but for their stereo."""
    listed, free = {}, dict.fromkeys(FREE, 0)
    for p in side:
        n, k = number(p['count']), None if p['chebi'] in FREE else same(p, t)
        if n is None or n.denominator != 1 or k in listed:
            return None
        if k is None:
            free[p['chebi']] += int(n)
        else:
            listed[k] = int(n)
    return listed, free


def nearness(p, q, t):
    """2 where two participants have one ChEBI ID, 1 where one is drawn as the other with stereo left open, else 0."""
    if p['chebi'] and t['ph'].get(p['chebi'], p['chebi']) == q['chebi']:
        return 2
    a, b = p['smiles'], q['smiles']
    return int(bool(a and b and (products.stereo_fits(a, b) or products.stereo_fits(b, a))))


def in_rhea(left, right, t):
    """Rhea's reaction of an equation's compounds, H2O and H+ aside, read from the equation's side: ([its numbers for them],
    {H2O and H+: number, on the right positive, on the left negative}, 'from RHEA:<ID>'). None when it has none, or several
    with other numbers; of several with the same (galactose's beside glucose's) the nearest is named."""
    if 'same' not in t:
        t['same'] = {}
        for rid, sides in t['reactions'].items():
            if sides and not any(products.PLACE.search(p['name']) for x in sides for p in x):
                a, b = (tally(x, t) for x in sides)
                for x, y in ((a, b), (b, a)) if a and b else ():
                    t['same'].setdefault((frozenset(x[0]), frozenset(y[0])), []).append(
                        ((x[0], y[0], {f: y[1][f] - x[1][f] for f in FREE}), rid))
    a, b = tally(left, t), tally(right, t)
    found = t['same'].get((frozenset(a[0]), frozenset(b[0])), []) if a and b and a[0] and b[0] else []
    if not found or any(x != found[0][0] for x, _ in found):
        return None
    (used, made, free), rid = found[0] if len(found) == 1 else max(found, key=lambda x: sum(
        max(nearness(p, q, t) for z in t['reactions'][x[1]] for q in z) for p in left + right))
    return [*map(used.get, a[0]), *map(made.get, b[0])], free, f'from RHEA:{rid}'


def by_balancing(left, right, said):
    """The one balance there is, as in_rhea gives Rhea's reaction, without H+: the coefficients that balance the listed
    compounds, or the H2O that balances them as they are numbered. None when there are several, when Rhea or ChEBI does not
    draw each compound whole, when O2 is listed and no H2O2 (H2O2 may be what is missing), and for the kinds that came
    out wrong when all were read: more than one number above 1, H2O aside ('11 glyoxylate + 6 propionyl-CoA':
    an accident of the formulas); two or more NAD(P)H or O2, but for TWICE: half of those name a product a step further on
    than their enzyme goes ('glyoxal + NAD+ + H2O → oxalate + NADH'); a compound that two or more H2O cut into pieces the
    source does not count ('fumaronitrile + H2O → fumarate + NH3'), for the enzyme may stop after the first."""
    ids = [p['chebi'] for p in left + right]
    if not sure(left + right) or (O2 in ids and H2O2 not in ids):
        return None
    listed = [(sign, p) for sign, x in ((-1, left), (1, right)) for p in x if p['chebi'] != HYDRON]
    if said == 'coefficient missing or wrong':
        one, water = one_balance(left, right), 0
        numbers = one[0] + one[1]
        more = [(sign, p, n) for (sign, p), n in zip(listed, numbers) if n > 1 and p['chebi'] != WATER]
        cuts = {sign for (sign, p), n in zip(listed, numbers) if n > 1 and p['chebi'] == WATER} if H2O2 not in ids else ()
        if len({n for *_, n in more}) > 1 or (any(STEP.search(p['name']) for _, p, _ in more)
                                              and not any(TWICE.search(p['name']) for p in left + right)):
            return None
        if cuts and cuts.isdisjoint(sign for sign, *_ in more):
            return None
    elif said == 'balanced except H2O' and one_balance(left, right, tuple(FREE)):
        numbers, water = [number(p['count']) for _, p in listed], water_and_hydrons(surplus(left, right))[0]
    else:
        return None
    water += sum(sign * n for (sign, p), n in zip(listed, numbers) if p['chebi'] == WATER)
    return [n for (_, p), n in zip(listed, numbers) if p['chebi'] != WATER], {WATER: water}, 'by balancing'


def complete(left, right, src, t):
    """(left, right, reaction_balance, reaction_completed) of an equation, with what BRENDA or SABIO-RK leave out filled in:
    from Rhea's reaction of the same compounds, else by balancing. As it is where that would change a coefficient the
    source writes or take something out, and for the MISNAMED; H+ alone stays as it is written where a name states its own
    (OWN_HYDRON). Rhea is asked of an equation that balances too, where a compound is drawn from its name alone."""
    said, found = balance(left, right, src), None
    if src in ('brenda', 'sabio'):
        if frozenset(map(products.side_text, (left, right))) in MISNAMED:
            return left, right, 'not balanced', ''
        if said != 'balanced' or not sure(left + right):
            found = in_rhea(left, right, t) or by_balancing(left, right, said)
    if not found:
        return left, right, said, ''
    numbers, free, source = found
    sides, done, off = [[dict(p) for p in x] for x in (left, right)], set(), False
    for p, n in zip([p for x in sides for p in x if p['chebi'] not in FREE], numbers):
        if n != number(p['count']):
            if p['count'] != 1:
                return left, right, said, ''
            p['count'] = n
            done.add('coefficients')
    for acc, n in free.items():
        here = [(sign, p) for sign, x in zip((-1, 1), sides) for p in x if p['chebi'] == acc]
        if n == sum(sign * number(p['count']) for sign, p in here):
            continue
        if n.denominator != 1:  # half a molecule beside a written '1/2 O2'
            return left, right, said, ''
        if acc == HYDRON and any(OWN_HYDRON.search(p['name']) for p in left + right):
            off = True
        elif not here:
            sides[n > 0].append({**FREE[acc], 'count': abs(int(n))})
            done.add(FREE[acc]['name'])
        elif len(here) == 1 and here[0][1]['count'] == 1 and here[0][0] * n > 1:
            here[0][1]['count'] = abs(int(n))
            done.add(here[0][1]['name'] if here[0][1]['name'] in ('H2O', 'H+') else 'coefficients')  # 'OH-' has water's ID
        elif acc == HYDRON:
            off = True
        else:
            return left, right, said, ''
    # counted again, but where a compound is a class or drawn from its name alone: Rhea's word
    said = balance(*sides) if sure(sides[0] + sides[1]) else 'balanced except H+' if off else 'balanced'
    return *sides, said, f"{', '.join(x for x in ('coefficients', 'H2O', 'H+') if x in done)} {source}" if done else ''


# ---------- the record's fields ----------

def find(w, t=None, b=None, s=None):
    """{'stoichiometry', 'reaction_balance', 'reaction_completed', 'reaction_as_written'} of one record with its reaction
    (tools/products.py), and for a completed equation its 'reaction' and 'products' too; [] and '' where it has none.
    Records with the same line share one list."""
    if not w.get('reaction'):
        return {'stoichiometry': [], 'reaction_balance': '', 'reaction_completed': '', 'reaction_as_written': ''}
    src, line = w['products_source'], w.get('reaction_as_written') or w['reaction']
    t = t or products.tables()
    table = (b or products.brenda()) if src == 'brenda' else (s or products.sabio()) if src == 'sabio' else t
    seen = table.setdefault('stoichiometry', {})
    k = (src, line, w.get('rhea_id'), w.get('brenda_ec'), w.get('sabio_entry'),
         *((w.get('smiles'), w.get('substrate_chebi')) if src == 'structure' else ()))
    if k not in seen:
        left, right = equation(w, t, b, s) or ([], [])
        left, right, said, done = complete(left, right, src, t) if left else ([], [], '', '')
        seen[k] = {'stoichiometry': [{'name': p['name'], 'chebi': p['chebi'], 'coefficient': signed(p['count'], sign)}
                                     for sign, side in ((-1, left), (1, right)) for p in side],
                   'reaction_balance': said, 'reaction_completed': done, 'reaction_as_written': line if done else ''}, left, right
    got, left, right = seen[k]
    if not got['reaction_completed']:
        return dict(got)
    old = w.get('products') or []  # as tools/products.py gives them, with the numbers, H2O and H+ filled in
    made = [{**{k: v for k, v in (old[i] if i < len(old) else p).items() if k in ('name', 'chebi', 'smiles')},
             **({'count': p['count']} if p['count'] != 1 else {})} for i, p in enumerate(right)]
    return {**got, 'reaction': f'{products.side_text(left)} → {products.side_text(right)}', 'products': made}


def text(items):
    """The stoichiometry in one CSV cell: 'cellobiose [CHEBI:17057] -1; H2O [CHEBI:15377] -1; beta-D-glucose [CHEBI:15903]
    +2', each compound's name, its ChEBI ID in brackets where it has one, and its signed number after the last space (never
    first: a spreadsheet reads a cell that starts with '-' as a formula)."""
    return '; '.join(' '.join([x['name'], *([f"[{x['chebi']}]"] if x['chebi'] else []),
                               ('' if str(x['coefficient']).startswith('-') else '+') + str(x['coefficient'])]) for x in items or [])


def line_of(items):
    """The reaction line a stoichiometry stands for, so that a record's can be checked against its own (tools/recheck.py)."""
    sides = [], []
    for x in items:
        n = str(x['coefficient'])
        sides[not n.startswith('-')].append(f"{n.removeprefix('-')} {x['name']}".removeprefix('1 '))
    return ' → '.join(' + '.join(x) for x in sides)


def added(items, written):
    """What a completed stoichiometry holds beyond the equation as its source writes it (reaction_as_written), as
    reaction_completed names it ('coefficients, H2O'); None where it is not that equation, the same compounds in the same
    order with every number it writes, and only H2O and H+ more (tools/recheck.py)."""
    more = set()
    for made, side in enumerate(written.split(' → ')):
        for x in items:
            n, name = str(x['coefficient']), x['name']
            if n.startswith('-') == bool(made):
                continue
            n, free = n.removeprefix('-'), name in ('H2O', 'H+')
            text = next((y for y in (f'{n} {name}', name) if f'{side} + '.startswith(f'{y} + ')), None)
            if text is None and not free:
                return None
            if text is None or (text == name and n != '1'):
                more.add(name if free else 'coefficients')
            side = side[len(text) + 3:] if text else side
        if side:
            return None
    return ', '.join(x for x in ('coefficients', 'H2O', 'H+') if x in more) if written.count(' → ') == 1 else None


def counted(items, src, t=None):
    """The balance of a stoichiometry as it is published, counted from its ChEBI IDs and numbers alone (tools/recheck.py);
    '' where a compound has no ID, or none that draws one whole compound."""
    if src in ('brenda', 'sabio') and frozenset(line_of(items).split(' → ')) in MISNAMED:
        return 'not balanced'
    t, sides = t or products.tables(), ([], [])
    for x in items:
        n = str(x['coefficient'])
        sides[not n.startswith('-')].append({'name': x['name'], 'count': n.removeprefix('-'), 'chebi': x['chebi'], 'sure': True,
                                             'smiles': drawing(x['chebi'], t)})
    return balance(*sides, src) if whole(sides[0] + sides[1]) else ''


def mark(w):
    """What the site says in grey beside a record's reaction: what CatLog filled in and from what ('H+ added from
    RHEA:16049', where the site writes a linked 'Rhea'; 'H2O added by balancing'), else what is wrong with the equation as
    its source writes it (MARKED), else nothing."""
    done = w.get('reaction_completed')
    return re.sub(r' (?=from |by )', ' added ', done) if done else \
        w['reaction_balance'] if w.get('reaction_balance') in MARKED else ''


def fill(out):
    """Set each record's stoichiometry, what is filled in included (catlog.py export, after products.fill)."""
    for w in out:
        w.update(find(w))


if __name__ == '__main__':
    tab, balanced = {}, Counter()
    with open(Path(__file__).resolve().parent.parent / 'catlog_wide.jsonl') as f:
        for x in f:
            w = json.loads(x)
            if w.get('reaction'):
                tab.setdefault(w['products_source'], Counter())[w.get('reaction_balance') or 'no stoichiometry'] += 1
                if (w.get('reaction_completed') or '').endswith('by balancing'):
                    balanced[f"{w['reaction']}  (written: {w['reaction_as_written']})"] += 1
    for src, c in sorted(tab.items(), key=lambda kv: -sum(kv[1].values())):
        print(f'{src}: {sum(c.values()):,} records; ' + ', '.join(f'{k} {n:,}' for k, n in c.most_common()))
    print('completed by balancing:', *(f'{n}  {x}' for x, n in sorted(balanced.items())), sep='\n')
