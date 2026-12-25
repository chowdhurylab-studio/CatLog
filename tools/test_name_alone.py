"""A substrate that has only its name (22 Dec 2026): the reaction of a record with no structure.

- structures.find_smiles(name_only=True): a name with no paper behind it is looked up offline (never PubChem, never
  SKiD), an abbreviation only among the participants of its enzyme's Rhea reactions, and a hit the name itself says is
  another compound is refused (lone_refutes, spelling).
- products.named_find: a record with no structure is matched by its printed name, as spelled, to BRENDA's entries and
  then to SABIO-RK's entries for its own paper.
- site_release.base_record / base_products: an earlier-version record without a SMILES: a structure looked up for its
  name (used to find the reaction, never published), a trailing assay condition cut, a substrate list read compound by
  compound, the cofactor rule by the compound found, a UniProt field of one protein read as its accession.

ChEBI and Rhea from sources/ref, OPSIN's jar; the small Rhea, BRENDA and SABIO-RK tables of tools/test_products.py.
Offline: any request fails the test.

    python3 tools/test_name_alone.py"""
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import products  # noqa: E402
import site_release  # noqa: E402
import structures as S  # noqa: E402
import test_products as TP  # noqa: E402


def _no_request(*a, **k):
    raise AssertionError('a request was made: a name alone is looked up offline')


S.get = S.pubchem = _no_request
BRENDA = [  # EC, equation, the papers its entries cite, BRENDA's reversibility mark
    ('3.2.1.26', 'sucrose + H2O = D-fructose + D-glucose', '1 2', ''),
    ('3.2.1.26', 'raffinose + H2O = D-fructose + melibiose', '3', ''),
    ('3.2.1.26', 'raffinose + H2O = alpha-D-galactose + sucrose', '4', 'ir'),
    ('1.1.1.27', '(S)-lactate + NAD+ = pyruvate + NADH + H+', '9', 'r'),
    ('1.21.99.4', "3,3',5-triiodothyronine + iodide + acceptor = L-thyroxine + reduced acceptor", '90', ''),
    ('1.4.1.4', 'L-glutamate + NADP+ + H2O = 2-oxoglutarate + NADPH + NH3', '91', ''),
    ('3.6.1.11', 'phosphate(3-) + ADP = ATP + H2O', '92', ''),
    ('3.1.1.2', 'phenylacetate + H2O = phenol + acetate', '93', ''),
    ('1.21.99.5', 'trichloroethene + chloride + methyl viologen = tetrachloroethene + reduced methyl viologen', '94', 'r'),
    ('1.1.99.1', 'choline + 2,6-dichlorophenolindophenol = betaine aldehyde + reduced 2,6-dichlorophenolindophenol', '95', ''),
    ('3.4.21.4', '5 + H2O = 6 + 7', '96', ''),
    ('2.4.1.129', 'lipid II + H2O = undecaprenyl diphosphate + peptidoglycan unit', '97', ''),
    ('4.2.1.2', 'fumarate + H2O = (S)-malate', '98', ''),
    ('4.2.1.2', 'fumarate + NH3 = L-aspartate', '99', ''),
    ('6.3.1.2', 'ATP + L-glutamate + NH3 = ADP + phosphate + L-glutamine', '100', ''),
    ('1.15.1.1', 'O2- + H+ = O2 + H2O2', '101', ''),
    # under a number of its own (base_cases reads it as an old number of 2.7.1.11), so no other case meets it
    ('2.7.1.902', 'ATP + D-fructose 6-phosphate = ADP + D-fructose 2,6-bisphosphate', '102', ''),
]


def brenda_table():
    d = Path(tempfile.mkdtemp())
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n' + ''.join(
        f'{ec}\t{eq}\t{pm}\t{rev}\n' for ec, eq, pm, rev in BRENDA))
    b = products.brenda(d / 'brenda_reactions.tsv')
    b['opsin'] = {}  # no Java for BRENDA's names here
    return b


def named(name, ec='', pm='1', **kw):
    return TP.record(**{'substrate_name': name, 'ec_number': ec, 'pubmed_id': pm, 'smiles': '',
                        'smiles_how': 'no structure source matched', **kw})


def lookup_cases():
    """structures.find_smiles(name_only=True), spelling, lone_refutes."""
    fails = []
    info = S.chebi()[0]
    nerol, geraniol = info['CHEBI:29452'][2], info['CHEBI:17447'][2]
    hit = S.find_smiles(['Nerol'], ec='1.1.1.183', name_only=True)
    if S.key(hit['smiles']) != S.key(nerol) or S.key(hit['smiles']) == S.key(geraniol):
        fails.append(f"Nerol under geraniol dehydrogenase is nerol, not geraniol's synonym '(E)-nerol': {hit}")
    if S.key(S.find_smiles(['Nerol'], ec='1.1.1.183', text=' ')['smiles']) != S.key(geraniol):
        fails.append('the test no longer tests: the lookup of a record with a paper takes geraniol for Nerol no more')
    if not S.chebi_isomer('Nerol', geraniol) or S.chebi_isomer('geraniol', geraniol) or S.chebi_isomer('Nerol', nerol):
        fails.append("chebi_isomer: ChEBI's own nerol is another stereoisomer than geraniol")
    hit = S.find_smiles(["3,3',5'-triiodothyronine"], ec='1.21.99.4', name_only=True)  # reverse T3; the enzyme's is T3
    if hit['id'] != 'CHEBI:28774':
        fails.append(f"reverse T3 (3,3',5'-) is not the deiodinase's participant T3 (3,3',5-): {hit}")
    for name, ec in (('(phosphate)3', '3.6.1.11'), ('NAD(P)+', '1.4.1.3'), ('2-mercaptoethanol glutathione disulfide', '1.8.1.7'),
                     ('11beta,17alpha,21-trihydroxypregn-4-ene-3,20-dione acetate', '1.3.99.4')):
        hit = S.find_smiles([name], ec=ec, name_only=True)
        if hit['smiles']:
            fails.append(f'{name!r} names no one compound a lookup can give: {hit}')
    # an abbreviation: only among the participants of its enzyme's own Rhea reactions
    for ec, want in (('1.1.1.205', 'CHEBI:58053'), ('3.1.3.25', '')):  # IMP dehydrogenase; inositol monophosphatase
        hit = S.find_smiles(['IMP'], ec=ec, name_only=True)
        if hit['id'] != want:
            fails.append(f"'IMP' under EC {ec}: {hit}")
    if not S.find_smiles(['hexadecane'], ec='1.14.14.28', name_only=True)['smiles']:
        fails.append("'hexadecane' is found without any request (ChEBI's own name)")
    skid, S.skid_hit = S.skid_hit, _no_request
    try:
        if S.find_smiles(['no such compound name at all'], ec='1.1.1.1', name_only=True)['smiles']:
            fails.append('a name nothing knows has no structure')
    except AssertionError as e:
        fails.append(f'a name alone is not asked of SKiD or PubChem: {e}')
    S.skid_hit = skid
    same = (('H(2)O(2)', 'H2O2'), ('NAD(+)', 'NAD+'), ('(indol-3-yl)acetaldehyde', 'indol-3-ylacetaldehyde'), ('D(-)-lactate', 'D-lactate'),
            ('(R)-lactate', 'R-lactate'), ('O(3)-acetyl-L-serine', 'O3-acetyl-L-serine'), ('UDPglucose', 'UDP-glucose'),
            ('O2(-)', 'O2-'), ('O2.-', 'O2-'), ('(O2)(.-)', 'O2-'), ('O2\u2022\u2212', 'O2-'), ('HCO3(-)', 'HCO3-'), ('ATP(4-)', 'ATP4-'))
    other = (("3,3',5'-triiodothyronine", "3,3',5-triiodothyronine"), ('NAD(P)+', 'NADP(+)'), ('(phosphate)3', 'phosphate(3-)'),
             ('NAD(P)H', 'NADPH'), ("2'-deoxyuridine", '2-deoxyuridine'), ('O2-', 'O2'), ('O2.-', 'O(2)'))
    for a, c in same:
        if S.spelling(a) != S.spelling(c):
            fails.append(f'spelling: {a!r} and {c!r} are one spelling')
    for a, c in other:
        if S.spelling(a) == S.spelling(c) or S.norm(a) != S.norm(c):
            fails.append(f'spelling: {a!r} and {c!r} are two, under one norm key')
    if S.spelling('beta-D-glucopyranose 6-phosphate', True) != S.spelling('glucose 6-phosphate', True):
        fails.append('spelling, loose: descriptors and ring-form words aside')
    # a minus at the end of a name is its charge: 'O2-' is superoxide, not the O2 of superoxide dismutase's reaction, the hit
    # norm's key gave it; a name filed with a charge the name leaves out is still the name's ('Gln' is ChEBI's 'gln(-)')
    for name, want in (('O2-', ''), ('O2.-', ''), ('O2', 'CHEBI:15379'), ('superoxide', 'CHEBI:18421')):
        hit = S.find_smiles([name], ec='1.15.1.1', name_only=True)
        if hit['id'] != want:
            fails.append(f"{name!r} under superoxide dismutase: {hit['id'] or hit['how'][:160]}, expected {want or 'no structure'}")
    if not S.find_smiles(['Gln'], ec='3.5.1.2', name_only=True)['smiles'] or not S.find_smiles(['HCO3-'], ec='4.2.1.1', name_only=True)['smiles']:
        fails.append("'Gln' (filed as 'gln(-)') and 'HCO3-' (filed as 'HCO3(-)') keep their structures")
    if products.spellings('O2-') != ['O2-', 'superoxide'] or products.spellings('O2') != ['O2'] or 'hydrogencarbonate' not in products.spellings('HCO3-'):
        fails.append(f"products.spellings: 'O2-' is superoxide, 'O2' is O2, 'HCO3-' hydrogencarbonate: {products.spellings('O2-')}")
    # lone_refutes: for a hydrolase a hit filed with the '-yl' group joined to the acid is the acid, not the ester the name
    # writes with a space; a Rhea participant may be the name without its descriptors (the reaction supplies the stereo)
    acid = {'smiles': 'O=C(O)Cc1ccccc1', 'id': 'SABIO compound 9203', 'how': 'SABIO-RK compound 9203 "Phenylacetate" (InChI)'}
    if not S.lone_refutes(acid, 'sabio_name', 'phenyl acetate', '3.1.1.2') or S.lone_refutes(acid, 'sabio_name', 'phenyl acetate', '1.2.1.39') \
            or S.lone_refutes(acid, 'sabio_name', 'phenylacetate', '3.1.1.2'):
        fails.append("lone_refutes: an esterase's 'phenyl acetate' is not SABIO-RK's 'Phenylacetate', a dehydrogenase's is")
    hit = S.find_smiles(['lactate'], ec='1.1.1.27', name_only=True)
    if hit['id'] != 'CHEBI:16651' or hit['route'] != 'rhea':
        fails.append(f"'lactate' under L-lactate dehydrogenase is its reaction's (S)-lactate: {hit['id']} {hit['route']}")
    return fails


def by_name_cases(t, b, s):
    """products.find for a record with no structure: named_find."""
    fails = []
    lipid = ('no structure source matched: "lipid II" (given name); refused, the printed full name says another compound: '
             'CHEBI:60033 for "lipid II" (the full name names the residue A2pm, the hit Lys)')
    cases = (
        ("BRENDA's entry of the record's own paper, by the printed name", named('Raffinose', '3.2.1.26', '3'),
         {'products_source': 'brenda', 'brenda_found_by': 'paper', 'reaction': 'raffinose + H2O → D-fructose + melibiose'}),
        ("BRENDA's entry of the EC number", named('sucrose', '3.2.1.26', '77'),
         {'products_source': 'brenda', 'brenda_found_by': 'ec', 'reaction': 'sucrose + H2O → D-fructose + D-glucose'}),
        ('two product sets under the name: none', named('raffinose', '3.2.1.26', '77'), {'products_reason': 'several_reactions'}),
        ('no EC number: the entries that cite the paper', named('raffinose', '', '3'),
         {'products_source': 'brenda', 'brenda_found_by': 'paper', 'brenda_ec': '3.2.1.26'}),
        ("SABIO-RK's entry of the paper, after BRENDA", named('4-nitrophenyl butanoate', '3.1.1.1', '30'),
         {'products_source': 'sabio', 'sabio_entry': '513'}),
        ("... also where BRENDA's entries give two product sets", named('fumarate', '4.2.1.2', '40'),
         {'products_source': 'sabio', 'sabio_entry': '501'}),
        ('... which stand where the paper has no SABIO-RK entry', named('fumarate', '4.2.1.2', '77'),
         {'products_reason': 'several_reactions'}),
        ('the cosubstrate on that side', named('(S)-lactate', '1.1.1.27', '9', cosubstrate='NADP+'),
         {'products_reason': 'no_substrate_structure'}),
        ('a name no entry writes', named('melezitose', '3.2.1.26', '3'), {'products_reason': 'no_substrate_structure'}),
        ("primes: reverse T3 is not the entry's T3", named("3,3',5'-triiodothyronine", '1.21.99.4', '90'),
         {'products_reason': 'no_substrate_structure'}),
        ("... which its own name is", named("3,3',5-Triiodothyronine", '1.21.99.4', '90'), {'products_source': 'brenda'}),
        ("'NAD(P)+' is not the entry's NADP+", named('NAD(P)+', '1.4.1.4', '91'), {'products_reason': 'no_substrate_structure'}),
        ("... which 'NADP(+)' is", named('NADP(+)', '1.4.1.4', '91'), {'products_source': 'brenda'}),
        ("'(phosphate)3' is not 'phosphate(3-)'", named('(phosphate)3', '3.6.1.11', '92'), {'products_reason': 'no_substrate_structure'}),
        ("an esterase's 'phenyl acetate' is not the acid 'phenylacetate'", named('phenyl acetate', '3.1.1.2', '93'),
         {'products_reason': 'no_substrate_structure'}),
        ('a viologen named bare, reduced on the other side: which state?', named('methyl viologen', '1.21.99.5', '94'),
         {'products_reason': 'no_substrate_structure'}),
        ('... named with its state', named('reduced methyl viologen', '1.21.99.5', '94'),
         {'products_source': 'brenda', 'reaction': 'tetrachloroethene + reduced methyl viologen → trichloroethene + chloride + methyl viologen'}),
        ('another dye is the acceptor', named('2,6-dichlorophenolindophenol', '1.1.99.1', '95'), {'products_source': 'brenda'}),
        ("a paper's number for a compound names nothing", named('5', '3.4.21.4', '96'), {'products_reason': 'no_substrate_structure'}),
        ('a name the structure lookup refused for its full name', named('lipid II', '2.4.1.129', '97', substrate_full_name='meso-A2pm lipid II',
                                                                        smiles_how=lipid), {'products_reason': 'no_substrate_structure'}),
        ('... the same name not refused', named('lipid II', '2.4.1.129', '97'), {'products_source': 'brenda'}),
        # 'O2-' is the entry's 'O2-' and not its 'O2', which norm's key reads alike: superoxide on the left only
        ("superoxide written 'O2-'", named('O2-', '1.15.1.1', '77'), {'products_source': 'brenda', 'reaction': 'O2- + H+ → O2 + H2O2'}),
        ("... which 'O2' is not", named('O2', '1.15.1.1', '77'), {'products_reason': 'no_substrate_structure'}),
        ('a macromolecule keeps its own route', TP.record(substrate_name='casein', ec_number='3.2.1.26', pubmed_id='3',
                                                         smiles_how='macromolecule or generic name ("casein")'),
         {'products_reason': 'generic_substrate'}),
    )
    for what, w, want in cases:
        got = products.find(dict(w), t, None, b, s)
        if any(got.get(k) != v for k, v in want.items()):
            fails.append(f"by name, {what}: { {k: got.get(k) for k in want} } ({got['products_how'][-220:]})")
    for name, smi, want in (('MgATP2-', '', 'ATP'), ('dioxygen', '', 'O2'), ('CO(2)', '', 'CO2'), ('acetyl-coenzyme A', '', 'acetyl-CoA'),
                            ('PPi', '', 'diphosphate'), ('NADH', '', 'NADH'), ('pyruvate', '', ''), ('some name', TP.SMILES[TP.ATP], 'ATP'),
                            ('adenosine triphosphate', TP.SMILES[TP.ADP], 'ADP'), ('some name', 'CC(=O)C(=O)O', '')):
        if products.cofactor_of(name, smi, t) != want:
            fails.append(f'cofactor_of({name!r}, {smi[:20]!r}) is {products.cofactor_of(name, smi, t)!r}, not {want!r}')
    return fails


def base_cases(t, b, s):
    """site_release.base_record and base_products for rows without a SMILES."""
    fails = []
    d = Path(tempfile.mkdtemp())
    lactate = {'smiles': 'C[C@H](O)C(=O)O', 'id': 'CHEBI:422', 'route': 'chebi', 'how': 'ChEBI CHEBI:422 "(S)-lactic acid"'}
    f6p = {'smiles': S.finish(TP.SMILES[TP.FRU6P_B])[0], 'id': TP.FRU6P_B, 'route': 'rhea', 'how': 'Rhea'}
    atp = {'smiles': S.finish(TP.SMILES[TP.ATP])[0], 'id': TP.ATP, 'route': 'rhea', 'how': 'Rhea'}
    none = {'smiles': '', 'id': '', 'route': 'none', 'how': 'no structure source matched'}
    nad = {'smiles': S.finish(S.chebi()[0][TP.NAD][2])[0], 'id': TP.NAD, 'route': 'rhea', 'how': 'Rhea'}
    # a hit whose drawing no participant is, so that only its ChEBI ID can match: (S)-lactic acid's ID on ethanol
    by_id = {'smiles': 'CCO', 'id': 'CHEBI:422', 'route': 'chebi', 'how': 'ChEBI CHEBI:422'}
    # 4-nitrophenyl xyloside: the beta anomer, as SABIO-RK draws its 'p-Nitrophenol alpha-D-xylopyranoside' too; and a glucoside
    # drawn with no configuration, as SABIO-RK draws its 'p-Nitrophenol alpha-D-glucopyranoside'
    xyloside = {'smiles': 'O=[N+]([O-])c1ccc(O[C@@H]2OC[C@@H](O)[C@H](O)[C@H]2O)cc1', 'id': 'SABIO compound 18852', 'route': 'sabio_name',
                'how': 'SABIO-RK compound 18852'}
    flat = {'smiles': 'O=[N+]([O-])c1ccc(OC2OC(CO)C(O)C(O)C2O)cc1', 'id': 'SABIO compound 18851', 'route': 'sabio_name', 'how': 'SABIO-RK compound 18851'}
    cache = {'#rules': site_release.BASE_LOOKUP_RULES, '1.1.1.27||L-lactate': lactate, '1.1.1.27|P00338|L-lactate': lactate,
             '2.7.1.11||D-Fructose 6-phosphate': f6p, '2.7.1.11||ATP': atp, "2.7.1.11||adenosine 5'-triphosphate": atp,
             '3.2.1.26||raffinose': none, '3.2.1.26||sucrose': none, '1.1.1.27||pyruvate': none, '5.3.1.9||ATP': none,
             '5.3.1.9||D-Fructose 6-phosphate': f6p, '3.2.1.26||X': none, '3.2.1.26||Y': none, '6.3.1.2||L-Glutamate': none,
             '6.3.1.2||ATP': atp, '6.3.1.2||NH3': none, '1.4.1.4||L-Glutamate': none, '1.4.1.4||NADP+': none,
             '1.1.1.27||NAD+': nad, '1.1.1.27||compound L': by_id, '2.7.1.902||D-Fructose 6-phosphate': f6p, '2.7.1.902||ATP': atp,
             '1.1.1.27||NAD+ (at pH 7 and 30 degrees Celsius)': none,
             '3.2.1.177||p-Nitrophenol alpha-D-xylopyranoside': xyloside, '3.2.1.177||p-Nitrophenol beta-D-xylopyranoside': xyloside,
             '3.2.1.177||p-Nitrophenol alpha-D-glucopyranoside': flat}
    (d / 'lookups.json').write_text(json.dumps(cache))
    base = [  # a row of the earlier version, what its record gets: (source, reaction, reason)
        ({'pubmed_id': '70', 'ec_number': '1.1.1.27', 'substrate_name': 'L-lactate (with NAD+ as cosubstrate)', 'smiles': ''},
         ('rhea', '(S)-lactate + NAD(+) → pyruvate + NADH + H(+)', '')),
        ({'pubmed_id': '70', 'ec_number': '1.1.1.27', 'substrate_name': 'L-lactate (at 25 degrees Celsius)', 'smiles': ''},
         ('', '', 'several_reactions')),  # NAD+ or NADP+: the looked-up structure is in two reactions
        ({'pubmed_id': '70', 'ec_number': '1.1.1.27', 'uniprot_id': '(P00338)*4', 'substrate_name': 'L-lactate', 'smiles': ''},
         ('rhea', '(S)-lactate + NAD(+) → pyruvate + NADH + H(+)', '')),  # the homotetramer's one accession: its entry's reaction
        ({'pubmed_id': '71', 'ec_number': '2.7.1.11', 'substrate_name': 'D-Fructose 6-phosphate; ATP', 'smiles': ''},
         ('rhea', 'beta-D-fructose 6-phosphate + ATP → beta-D-fructose 1,6-bisphosphate + ADP + H(+)', '')),
        ({'pubmed_id': '71', 'ec_number': '5.3.1.9', 'substrate_name': 'D-Fructose 6-phosphate; ATP', 'smiles': ''},
         ('', '', 'cosubstrate_not_in_reaction')),  # the isomerase's reaction holds no ATP: not all of the list on one side,
        # the reason the turn that was found in a reaction met
        # a list that leaves out a compound its reaction needs is another activity's (products.unnamed); water is no such one,
        # and a line of the record's own paper stands: there the list left the compound out
        ({'pubmed_id': '77', 'ec_number': '6.3.1.2', 'substrate_name': 'L-Glutamate; ATP', 'smiles': ''},
         ('', '', 'substrate_not_in_reactions')),
        ({'pubmed_id': '100', 'ec_number': '6.3.1.2', 'substrate_name': 'L-Glutamate; ATP', 'smiles': ''},
         ('brenda', 'ATP + L-glutamate + NH3 → ADP + phosphate + L-glutamine', '')),
        # ... of another paper's line too: every compound is named where a turn's cosubstrate names it, and water needs no name
        ({'pubmed_id': '77', 'ec_number': '6.3.1.2', 'substrate_name': 'L-Glutamate; ATP; NH3', 'smiles': ''},
         ('brenda', 'ATP + L-glutamate + NH3 → ADP + phosphate + L-glutamine', '')),
        ({'pubmed_id': '77', 'ec_number': '1.4.1.4', 'substrate_name': 'L-Glutamate; NADP+', 'smiles': ''},
         ('brenda', 'L-glutamate + NADP+ + H2O → 2-oxoglutarate + NADPH + NH3', '')),
        # the compounds a turn matched are named, however the list writes them: a condition after a name is no other compound
        ({'pubmed_id': '70', 'ec_number': '1.1.1.27', 'substrate_name': 'NAD+ (at pH 7 and 30 degrees Celsius); L-lactate (at pH 7 and 30 degrees Celsius)',
          'smiles': ''}, ('rhea', '(S)-lactate + NAD(+) → pyruvate + NADH + H(+)', '')),
        ({'pubmed_id': '100', 'ec_number': '6.3.1.2', 'substrate_name': 'L-Glutamate; ATP; NH3', 'smiles': ''},
         ('brenda', 'ATP + L-glutamate + NH3 → ADP + phosphate + L-glutamine', '')),
        ({'pubmed_id': '91', 'ec_number': '1.4.1.4', 'substrate_name': 'L-Glutamate; NADP+', 'smiles': ''},
         ('brenda', 'L-glutamate + NADP+ + H2O → 2-oxoglutarate + NADPH + NH3', '')),
        ({'pubmed_id': '1', 'ec_number': '3.2.1.26', 'substrate_name': 'H2O; sucrose', 'smiles': ''},
         ('brenda', 'sucrose + H2O → D-fructose + D-glucose', '')),
        ({'pubmed_id': '9', 'ec_number': '1.1.1.27', 'substrate_name': 'pyruvate; H2O', 'smiles': ''},
         ('', '', 'no_substrate_structure')),  # read from the right the entry holds no water on pyruvate's side
        ({'pubmed_id': '9', 'ec_number': '1.1.1.27', 'substrate_name': 'pyruvate', 'smiles': ''},
         ('brenda', 'pyruvate + NADH + H+ → (S)-lactate + NAD+', '')),
        ({'pubmed_id': '72', 'ec_number': '2.7.1.11', 'substrate_name': "adenosine 5'-triphosphate", 'smiles': ''},
         ('', '', 'cofactor_substrate')),  # ATP by the compound found, whatever its spelling
        ({'pubmed_id': '3', 'ec_number': '3.2.1.26', 'substrate_name': 'raffinose (at 30 degrees Celsius)', 'smiles': ''},
         ('brenda', 'raffinose + H2O → D-fructose + melibiose', '')),
        ({'pubmed_id': '3', 'ec_number': '3.2.1.26', 'substrate_name': 'X; Y', 'smiles': ''}, ('', '', 'no_substrate_structure')),
        # H+ in a list is neither a substrate nor a cosubstrate: as a cosubstrate it would have to be on lactate's side
        ({'pubmed_id': '70', 'ec_number': '1.1.1.27', 'substrate_name': 'L-lactate; NAD+; H+', 'smiles': ''},
         ('rhea', '(S)-lactate + NAD(+) → pyruvate + NADH + H(+)', '')),
        # a cofactor whose condition names its partner is held to no paper's entry: the partner chooses the reaction
        ({'pubmed_id': '70', 'ec_number': '1.1.1.27', 'substrate_name': 'NAD+ (with L-lactate as cosubstrate)', 'smiles': ''},
         ('rhea', '(S)-lactate + NAD(+) → pyruvate + NADH + H(+)', '')),
        ({'pubmed_id': '70', 'ec_number': '1.1.1.27', 'substrate_name': 'NAD+', 'smiles': ''}, ('', '', 'cofactor_substrate')),
        # the ChEBI ID a lookup gives is the record's: a participant is matched by it
        ({'pubmed_id': '70', 'ec_number': '1.1.1.27', 'substrate_name': 'compound L (with NAD+ as cosubstrate)', 'smiles': ''},
         ('rhea', '(S)-lactate + NAD(+) → pyruvate + NADH + H(+)', '')),
        # a name that itself says it measured a partial activity gets none, with the earlier version's SMILES or without
        ({'pubmed_id': '70', 'ec_number': '1.1.1.27', 'uniprot_id': 'P00338', 'substrate_name': 'L-lactate (ATP-PPi exchange at 37 degrees Celsius)',
          'smiles': 'C[C@H](O)C(=O)O'}, ('', '', 'partial_reaction')),
        ({'pubmed_id': '70', 'ec_number': '1.1.1.27', 'uniprot_id': '(P00338)*4', 'substrate_name': 'L-lactate (for the half-reaction)',
          'smiles': ''}, ('', '', 'partial_reaction')),
        # the hydrolase cut on a structure looked up for the name: not where the sugar it draws is the other anomer than
        # the name states, nor where it is drawn with no configuration (products.released_find)
        ({'pubmed_id': '3', 'ec_number': '3.2.1.177', 'substrate_name': 'p-Nitrophenol beta-D-xylopyranoside; H2O', 'smiles': ''},
         ('structure', 'p-Nitrophenol beta-D-xylopyranoside + H2O → beta-D-xylose + 4-nitrophenol', '')),
        ({'pubmed_id': '3', 'ec_number': '3.2.1.177', 'substrate_name': 'p-Nitrophenol alpha-D-xylopyranoside; H2O', 'smiles': ''},
         ('', '', 'no_rhea_reaction')),
        ({'pubmed_id': '3', 'ec_number': '3.2.1.177', 'substrate_name': 'p-Nitrophenol alpha-D-glucopyranoside', 'smiles': ''},
         ('', '', 'no_rhea_reaction')),
        ({'pubmed_id': '3', 'ec_number': '3.2.1.26', 'substrate_name': 'casein', 'smiles': ''}, ('', '', 'generic_substrate')),
        ({'pubmed_id': '3', 'ec_number': '3.2.1.26', 'substrate_name': None, 'smiles': ''}, ('', '', 'no_substrate_structure')),
    ]
    (d / 'base.jsonl').write_text(''.join(json.dumps(r) + '\n' for r, _ in base))
    asked, S.find_smiles = S.find_smiles, _no_request  # every name here is in the file of lookups
    try:
        found = site_release.base_products(d / 'base.jsonl', d / 'out.json', t, b, s, lookups=d / 'lookups.json')
    finally:
        S.find_smiles = asked
    for row, want in base:
        got = found[site_release.base_identity(row)]
        if (got.get('products_source', ''), got.get('reaction', ''), got.get('products_reason', '')) != want:
            fails.append(f"base record {row['substrate_name']!r} (EC {row['ec_number']}): {got}")
        if set(got) - set(site_release.REACTION_FIELDS):
            fails.append(f"base record {row['substrate_name']!r}: more than the reaction fields is given ({sorted(got)})")
    # without the lookups: the names alone
    plain = site_release.base_products(d / 'base.jsonl', d / 'out.json', t, b, s, lookups=False)
    got = [plain[site_release.base_identity(r)].get('products_source', '') for r, _ in base]
    if got != ['', '', '', '', '', '', 'brenda', 'brenda', 'brenda', '', 'brenda', 'brenda', 'brenda', '', 'brenda', '', 'brenda', '', 'brenda',
               'brenda', '', '', '', '', '', '', '', '', '']:
        fails.append(f'base_products without lookups, by name alone: {got}')
    # a list's turns must give the same products: Rhea's reaction for one compound and a BRENDA line with another product
    # for the other are two reactions (the BRENDA line is under a number read as an old one of 2.7.1.11's)
    two = site_release.base_record({'pubmed_id': '102', 'ec_number': '2.7.1.902', 'substrate_name': 'D-Fructose 6-phosphate; ATP', 'smiles': ''},
                                   {**t, 'moved': {'2.7.1.902': ['2.7.1.11']}}, b, s, dict(cache))[1]
    if two['products_reason'] != 'several_reactions' or 'D-Fructose 6-phosphate: rhea; ATP: brenda' not in two['products_how']:
        fails.append(f"a list whose turns give different products: {two['reaction'] or two['products_reason']} ({two['products_how'][:200]})")
    # the lookups are kept: a name asked once is not asked again, and a file of other rules is asked anew
    (d / 'one.jsonl').write_text(json.dumps({'pubmed_id': '80', 'ec_number': '1.1.1.27', 'substrate_name': '(S)-lactate (with NAD+ as cosubstrate)',
                                             'smiles': ''}) + '\n')
    first = site_release.base_products(d / 'one.jsonl', d / 'one.json', t, b, s, lookups=d / 'kept.json')
    kept = json.loads((d / 'kept.json').read_text())
    if [v.get('rhea_id') for v in first.values()] != ['RHEA:10000'] or kept.get('#rules') != site_release.BASE_LOOKUP_RULES \
            or not kept.get('1.1.1.27||(S)-lactate', {}).get('smiles'):
        fails.append(f'base_products: a real lookup and the file it is kept in: {first} {kept}')
    S.find_smiles = _no_request
    try:
        again = site_release.base_products(d / 'one.jsonl', d / 'one.json', t, b, s, lookups=d / 'kept.json')
    except AssertionError:
        again = None
    finally:
        S.find_smiles = asked
    if again != first:
        fails.append('base_products: a kept lookup is not asked again')
    (d / 'kept.json').write_text(json.dumps({**kept, '#rules': 0, '1.1.1.27||(S)-lactate': none}))
    if site_release.base_products(d / 'one.jsonl', d / 'one.json', t, b, s, lookups=d / 'kept.json') != first:
        fails.append('base_products: lookups made by other rules are asked again')
    # ... and so are lookups kept from before a table they read was rebuilt (ChEBI's, Rhea's, SABIO-RK's compounds)
    tables = [products.REF / x for x in site_release.BASE_LOOKUP_TABLES if (products.REF / x).exists()]
    if tables:
        (d / 'kept.json').write_text(json.dumps({**kept, '1.1.1.27||(S)-lactate': none}))
        if site_release.base_products(d / 'one.jsonl', d / 'one.json', t, b, s, lookups=d / 'kept.json') == first:
            fails.append('the test no longer tests: a kept lookup of the current rules is asked again')
        os.utime(d / 'kept.json', (0, min(x.stat().st_mtime for x in tables) - 1))
        if site_release.base_products(d / 'one.jsonl', d / 'one.json', t, b, s, lookups=d / 'kept.json') != first:
            fails.append('base_products: lookups older than the reference tables are asked again')
    for name, want in (('L-erythrulose (at 25 degrees Celsius)', ('L-erythrulose', '')), ('ATP (for adenylate kinase activity)', ('ATP', '')),
                       ('nicotinamide riboside (with 1 mM ATP as cosubstrate)', ('nicotinamide riboside', 'ATP')),
                       ('iron(III)', ('iron(III)', '')), ('glutathione (oxidized)', ('glutathione (oxidized)', '')),
                       # the partner a condition names as such, however it is worded; a cofactor is no partner
                       ('AMP (with ATP as phosphate donor)', ('AMP', 'ATP')), ('NAD (with 5 mM ATP as phosphoryl donor at pH 7)', ('NAD', 'ATP')),
                       ('X (in the presence of sulfide as cosubstrate)', ('X', 'sulfide')), ('X (with Y as an acceptor)', ('X', 'Y')),
                       ('X (using glutathione as electron donor)', ('X', 'glutathione')), ('X (with Y as sugar donor)', ('X', 'Y')),
                       ('alanine (with recombinant enzyme and with glyoxylate as cosubstrate)', ('alanine', 'glyoxylate')),
                       ('IMP (with manganese ions as cofactor and at pH 9)', ('IMP', '')),
                       ('apigenin (in the presence of S-adenosyl-L-methionine)', ('apigenin', ''))):
        if site_release.base_condition(name) != want:
            fails.append(f'base_condition({name!r}): {site_release.base_condition(name)}')
    # a condition that names the partner with no such word is listed (NAMED_PARTNER): the reaction must hold that partner
    row = {'pubmed_id': '70', 'ec_number': '1.1.1.27', 'substrate_name': 'L-lactate (with NADP at pH 8)', 'smiles': ''}
    for listed, want in ((False, ('', 'several_reactions')), (True, ('RHEA:10004', ''))):
        if listed:
            site_release.NAMED_PARTNER['70', row['substrate_name']] = 'NADP+'
        try:
            got = site_release.base_record(row, t, b, s, dict(cache))[1]
        finally:
            site_release.NAMED_PARTNER.pop(('70', row['substrate_name']), None)
        if (got['rhea_id'], got['products_reason']) != want:
            fails.append(f"a condition that names the partner{'' if listed else ', not listed'}: {got['reaction'] or got['products_reason']}")
    # ... each listed one is asked with its partner, the condition cut
    asked_with, find = [], products.find
    products.find = lambda w, *a, **k: asked_with.append((w['substrate_name'], w['cosubstrate'])) or products.none('no_rhea_reaction', '')
    try:
        for (pm, name), partner in site_release.NAMED_PARTNER.items():
            site_release.base_record({'pubmed_id': pm, 'ec_number': '', 'substrate_name': name, 'smiles': ''}, t, b, s, None)
    finally:
        products.find = find
    if asked_with != [('oleoyl-CoA', '1-palmitoyl-2-lysophosphatidylcholine'), ('arachidonoyl-CoA', '1-palmitoyl-2-lysophosphatidylcholine'),
                      ('deoxyguanosine', 'UTP'), ('deoxyadenosine', 'GTP'), ('isoleucine', '4-methylsulfanyl-2-oxobutanoate'),
                      ('AdoMet', 'N,N-dimethylglycine'), ('(5R)-5-hydroxy-L-lysine', 'ATP'), ('serine', 'phosphatidylcholine'),
                      ('homogentisate', 'farnesyl diphosphate')]:
        fails.append(f'NAMED_PARTNER: {asked_with}')
    for acc, want in (('(P52489)*4', 'P52489'), ('P52489', 'P52489'), ('((Q6WG30)(Q5J0E4))', '((Q6WG30)(Q5J0E4))'), ('P14408-1', 'P14408-1'),
                      ('AKQ74236', 'AKQ74236'), ('AAP12345', 'AAP12345'), ('CAQ51234.1', 'CAQ51234.1'),  # GenBank's, not Q74236
                      ('(P14408-1)*4', 'P14408'), (None, ''), ('AM180355', 'AM180355')):
        if site_release.base_accession(acc) != want:
            fails.append(f'base_accession({acc!r}): {site_release.base_accession(acc)!r}')
    return fails


def viologen_cases(t, b):
    """products.other_state against SABIO-RK's entries (sabio_match): a viologen named bare takes no line that holds it reduced
    on the other side, by its name alone or by a structure looked up for the name (base_record's looked_up); a record with
    a structure of its own is the dye that structure draws."""
    fails = []
    dye, reduced = 'C[n+]1ccc(-c2cc[n+](C)cc2)cc1', 'CN1C=CC(=C2C=CN(C)C=C2)C=C1'
    compounds = [('140', 'Methyl viologen', dye, ''), ('141', 'Reduced methyl viologen', reduced, '')]
    entries = [('530', '110', '1.12.98.900', [], 'Methyl viologen = Reduced methyl viologen', [('Substrate', '140', '1'), ('Product', '141', '1')], False)]
    TP.SABIO_COMPOUNDS.extend(compounds); TP.SABIO_ENTRIES.extend(entries)
    try:
        s = TP.sabio_table()
    finally:
        del TP.SABIO_COMPOUNDS[-len(compounds):]; del TP.SABIO_ENTRIES[-len(entries):]
    got = products.find(named('methyl viologen', '1.12.98.900', '110'), t, None, b, s)
    if got['products'] or 'other_redox_state' not in got['products_how']:
        fails.append(f"a bare viologen by name, SABIO-RK's entry with it reduced on the other side: {got['reaction'] or got['products_how'][-200:]}")
    own = products.find(TP.record(substrate_name='methyl viologen', smiles=dye, ec_number='1.12.98.900', pubmed_id='110'), t, None, b, s)
    if own['sabio_entry'] != '530':
        fails.append(f"a viologen with a structure of its own keeps SABIO-RK's line: {own['reaction'] or own['products_how'][-200:]}")
    row = {'pubmed_id': '110', 'ec_number': '1.12.98.900', 'substrate_name': 'methyl viologen', 'smiles': ''}
    looked_up = {'1.12.98.900||methyl viologen': {'smiles': dye, 'id': '', 'route': 'chebi', 'how': 'ChEBI'}}
    w, got = site_release.base_record(row, t, b, s, looked_up)
    if got['products'] or not w.get('looked_up') or 'other_redox_state' not in got['products_how']:
        fails.append(f"a bare viologen, its structure looked up, against SABIO-RK's entry: {got['reaction'] or got['products_how'][-200:]}")
    return fails


def main():
    t, b, s = TP.tables(), brenda_table(), TP.sabio_table()
    fails = lookup_cases() + by_name_cases(t, b, s) + base_cases(t, b, s) + viologen_cases(t, b)
    if fails:
        print('\n'.join(fails))
        sys.exit(f'{len(fails)} failed')
    print('ok: a name alone looked up, matched as spelled and read from a list, every case as expected')


if __name__ == '__main__':
    main()
