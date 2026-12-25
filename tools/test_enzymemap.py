"""EnzymeMap's structures of BRENDA's compound names (23 Dec 2026): tools/products.py enzymemap, enzymemap_names,
enzymemap_substrate, brenda_match's second look; tools/ref_structures.py enzymemap.

BRENDA writes many substrates by names neither ChEBI nor OPSIN gives a structure (peptides in codes, short forms). Where
its entries give a record nothing, EnzymeMap's one structure of such a name may be the record's substrate, or the compound
its cosubstrate names, and so find the entry. Held here:
- it matches by the record's own structure, stereo as struct_same has it, and only names ChEBI and OPSIN do not give;
- it only adds: it is asked last of all, of a record no route gave a reaction (a hydrolase's cut and the paper's SABIO-RK
  line stay), never for the substrate where an entry holds it by name, ChEBI or OPSIN, and two product sets found
  through it change nothing;
- it is never a published structure: not a product's, not the substrate's in the stoichiometry; in that last look it
  also counts carbon, which can only turn an entry away;
- a record of the earlier version is asked by the structure CatLog's lookup gave its name, never by that version's SMILES;
- a record whose name marks the bond cut ('AF↓GL') takes no line that cuts the peptide elsewhere, and a looked-up viologen
  named without its state none that holds it reduced on the other side;
- not asked: a record whose structure a database's name gave and another substrate of its paper is drawn with, one listed;
  not used: a name whose EnzymeMap structure is listed as another compound;
- the table: one structure per name or none, a drawing in pieces only as a salt; the file fetched once, by its checksum.

ChEBI's names from sources/ref; the small Rhea tables of tools/test_products.py; no Java, no network.

    python3 tools/test_enzymemap.py"""
import contextlib
import hashlib
import io
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import products  # noqa: E402
import ref_structures  # noqa: E402
import site_release  # noqa: E402
import stoichiometry  # noqa: E402
import test_products as TP  # noqa: E402


def _no_request(*a, **k):
    raise AssertionError('a request was made: the table is given here')


ref_structures.download = _no_request
ZAAL_PNA = 'CC(C)C[C@H](NC(=O)[C@H](C)NC(=O)[C@H](C)NC(=O)OCc1ccccc1)C(=O)Nc1ccc([N+](=O)[O-])cc1'  # Z-Ala-Ala-Leu-pNA
ZAAL_PNA_FLAT = 'CC(C)CC(NC(=O)C(C)NC(=O)C(C)NC(=O)OCc1ccccc1)C(=O)Nc1ccc([N+](=O)[O-])cc1'
ZAAL = 'CC(C)C[C@H](NC(=O)[C@H](C)NC(=O)[C@H](C)NC(=O)OCc1ccccc1)C(=O)O'
KEMPTIDE = ('CC(C)C[C@H](N)C(=O)N[C@@H](CCCNC(=N)N)C(=O)N[C@@H](CCCNC(=N)N)C(=O)N[C@@H](C)C(=O)N[C@@H](CO)C(=O)N[C@@H](CC(C)C)'
            'C(=O)NCC(=O)O')  # Leu-Arg-Arg-Ala-Ser-Leu-Gly
UDP_GLCA = ('O=C(O)[C@H]1O[C@H](OP(=O)(O)OP(=O)(O)OC[C@H]2O[C@@H](n3ccc(=O)[nH]c3=O)[C@H](O)[C@@H]2O)[C@H](O)[C@@H](O)'
            '[C@@H]1O')  # as EnzymeMap writes BRENDA's 'UDP-GlcUA'
MU = 'Cc1cc(=O)oc2cc(O)ccc12'  # 4-methylumbelliferone
AFGL = 'C[C@H](N)C(=O)N[C@@H](Cc1ccccc1)C(=O)NCC(=O)N[C@@H](CC(C)C)C(=O)O'  # Ala-Phe-Gly-Leu
VIOLOGEN = 'C[n+]1ccc(-c2cc[n+](C)cc2)cc1'  # methyl viologen, the oxidized dication
BRENDA = [  # EC, equation, the papers its entries cite, BRENDA's reversibility mark
    ('2.7.11.900', 'ATP + LRRASLG = ADP + LRRApSLG', '82', ''),
    ('2.3.2.900', 'Z-AAL-pNA + H2O = Z-AAL + 4-nitroaniline', '80', ''),  # no hydrolase's number: no cut to fall back on
    ('3.4.21.900', 'Z-AAL-pNA + H2O = Z-AAL + 4-nitroaniline', '81', ''),
    # one paper, two product sets for the name EnzymeMap draws
    ('2.3.2.901', 'Z-AAL-pNA + H2O = Z-AAL + 4-nitroaniline', '85', ''),
    ('2.3.2.901', 'Z-AAL-pNA + H2O = Z-AA + Leu-pNA', '85', ''),
    # two cleavages written as one reaction, and the same line where nobody draws one of the products
    ('2.3.2.902', 'Z-AAL-pNA + H2O = Z-AAL + 4-nitroaniline + Z-AA + Leu-pNA', '94', ''),
    ('2.3.2.903', 'Z-AAL-pNA + H2O = Z-AAL + 4-nitroaniline + Z-AA + undrawn', '95', ''),
    ('2.3.2.904', 'Z-AAL-pNA + H2O = Z-AAL + 4-nitroaniline + Z-AA + Leu-pNA', '96', ''),  # that line beside a sound one
    ('2.3.2.904', 'Z-AAL-pNA + H2O = Z-AAL + 4-nitroaniline', '96', ''),
    # the paper of SABIO-RK entries 501 and 502 (tools/test_products.py), in a name neither ChEBI nor OPSIN gives
    ('4.2.1.2', 'FUM2- + H2O = L-malate', '40 90', ''),
    # a class's line beside the compound's own: EnzymeMap draws 'aromatic acid' as benzoic acid
    ('1.2.1.900', 'benzoate + NADPH + H+ + ATP = benzaldehyde + NADP+ + AMP + diphosphate', '84', ''),
    ('1.2.1.900', 'aromatic acid + NADPH + H+ + ATP = aromatic aldehyde + NADP+ + AMP + diphosphate', '84', ''),
    # the compound's own line turned away (products unknown) beside the class's line
    ('1.2.1.901', 'benzoate + NADPH + H+ + ATP = ?', '86', ''),
    ('1.2.1.901', 'aromatic acid + NADPH + H+ + ATP = aromatic aldehyde + NADP+ + AMP + diphosphate', '86', ''),
    # a cosubstrate written by a name neither ChEBI nor OPSIN gives
    ('2.4.1.900', 'UDP-GlcUA + 4-methylumbelliferone = UDP + 4-methylumbelliferyl beta-D-glucuronide', '87', ''),
    # a name ChEBI gives: EnzymeMap's structure of it is never asked
    ('1.1.1.900', 'ethanol + NAD+ = acetaldehyde + NADH + H+', '83', ''),
    # a name OPSIN reads
    ('2.3.1.900', '4-nitrophenyl-butanoat + H2O = 4-nitrophenol + butanoate', '88', ''),
    # the entries of any EC number that cite the paper of a record with no EC number
    ('2.7.11.901', 'ATP + LRRASLG = ADP + LRRApSLG', '89', ''),
    # one peptide, cut at one bond: a record whose name marks another bond is not this line's
    ('2.3.2.905', 'pep4 + H2O = AF + GL', '97', ''),
    # a dye in a named state: a bare name's looked-up structure is the oxidized one by default
    ('1.12.1.900', 'H2 + oxidized methyl viologen = H+ + reduced methyl viologen', '98', ''),
    # an entry that writes a record's own name beside one of its drawing's compound
    ('1.1.1.901', 'ethanol + NAD+ = acetaldehyde + NADH + H+', '99', ''),
    ('1.1.1.901', 'Z-AAL-pNA + H2O = Z-AAL + 4-nitroaniline', '99', ''),
    # the line its cosubstrate names, beside one that only EnzymeMap's structure of the cosubstrate reaches
    ('2.4.1.901', 'UDP-glucuronate + 4-methylumbelliferone = UDP + 4-methylumbelliferyl beta-D-glucuronide', '101', ''),
    ('2.4.1.901', 'UDP-GlcUA + 4-methylumbelliferone = UDP + undrawn', '101', ''),
    # one paper's two product sets, under two EC numbers
    ('2.3.2.906', 'Z-AAL-pNA + H2O = Z-AAL + 4-nitroaniline', '102', ''),
    ('2.3.2.907', 'Z-AAL-pNA + H2O = Z-AA + Leu-pNA', '102', ''),
    # a record Rhea holds on both sides of its reaction is not asked again
    ('5.1.1.1', 'Ala code + H2O = undrawn', '103', ''),
    # one product under two names that only EnzymeMap draws
    ('2.3.2.908', 'Z-AAL-pNA + H2O = Z-AAL + 4-nitroaniline', '104', ''),
    ('2.3.2.908', 'Z-AAL-pNA + H2O = ZAA-Leu + 4-nitroaniline', '104', ''),
    ('1.2.1.902', 'benzoate + H2O = unknown products', '105', ''),
    # an entry that cites the papers of products.OTHER_REACTION
    ('2.3.2.909', 'Z-AAL-pNA + H2O = Z-AAL + 4-nitroaniline', '2768265 23814051 12627955', ''),
]
EMAP = {'LRRASLG': KEMPTIDE, 'LRRApSLG': KEMPTIDE.replace('[C@@H](CO)', '[C@@H](COP(=O)(O)O)'), 'Z-AAL-pNA': ZAAL_PNA,
        'Z-AAL': ZAAL, 'aromatic acid': 'O=C(O)c1ccccc1', 'aromatic aldehyde': 'O=Cc1ccccc1', 'UDP-GlcUA': UDP_GLCA,
        'FUM2-': 'O=C([O-])/C=C/C(=O)[O-]', 'Z-AA': 'C[C@H](NC(=O)[C@H](C)NC(=O)OCc1ccccc1)C(=O)O',
        'Leu-pNA': 'CC(C)C[C@H](N)C(=O)Nc1ccc([N+](=O)[O-])cc1',
        'Ala code': 'CC(N)C(=O)O', 'ZAA-Leu': ZAAL, 'pep4': AFGL, 'oxidized methyl viologen': VIOLOGEN, 'reduced methyl viologen': 'CN1C=CC(C2C=CN(C)C=C2)C=C1',
        'ethanol': 'CCCO', '4-nitrophenyl-butanoat': 'CCCCCC(=O)Oc1ccc([N+](=O)[O-])cc1'}  # the last two: other compounds
OPSIN = {'4-nitrophenyl-butanoat': 'CCCC(=O)Oc1ccc([N+](=O)[O-])cc1'}


def brenda_table(emap=EMAP):
    d = Path(tempfile.mkdtemp())
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n' + ''.join(
        f'{ec}\t{eq}\t{pm}\t{rev}\n' for ec, eq, pm, rev in BRENDA))
    b = products.brenda(d / 'brenda_reactions.tsv')
    b['opsin'] = dict(OPSIN)  # no Java in the test: OPSIN's readings given
    b['emap'] = emap if emap is None else dict(emap)
    return b


def main():
    fails = []
    t, s = TP.tables(), TP.sabio_table()
    b, without = brenda_table(), brenda_table({})
    for name in ('LRRASLG', 'Z-AAL-pNA', 'aromatic acid', 'UDP-GlcUA', 'FUM2-'):
        if products.name_compound(products.asked(name), t)[0]:
            fails.append(f'the test no longer tests: ChEBI gives {name!r} a compound')

    def find(table=b, **kw):
        return products.find(TP.record(**kw), t, None, table, s)

    def want(what, got, **fields):
        bad = {k: got.get(k) for k, v in fields.items() if got.get(k) != v}
        if bad:
            fails.append(f"{what}: {bad}, wanted {fields} ({got['products_how'][-260:]})")

    # 1. the substrate found by EnzymeMap's structure of BRENDA's name, in an entry that cites the record's paper
    kemptide = dict(substrate_name='Kemptide', smiles=KEMPTIDE, ec_number='2.7.11.900', pubmed_id='82', cosubstrate='ATP')
    got = find(**kemptide)
    want("a peptide BRENDA writes in one-letter codes", got, products_source='brenda', brenda_found_by='paper',
         brenda_ec='2.7.11.900', reaction='ATP + LRRASLG → ADP + LRRApSLG')
    if "EnzymeMap's structure of the name" not in got['products_how']:
        fails.append(f"the trace does not say that EnzymeMap's structure matched: {got['products_how'][-200:]}")
    want('the same record without the table', find(without, **kemptide), products_source='')
    # never published: the product EnzymeMap draws too has no structure, nor has the substrate in the stoichiometry
    made = {p['name']: p for p in got['products']}
    if made.get('LRRApSLG', {}).get('smiles') or made.get('LRRApSLG', {}).get('chebi') or not made.get('ADP', {}).get('chebi'):
        fails.append(f"a product's structure is ChEBI's or none, never EnzymeMap's: {got['products']}")
    sides = stoichiometry.equation({**TP.record(**kemptide), **got}, t, b, s)
    drawn = {p['name']: p['smiles'] for side in sides or () for p in side}
    if not sides or drawn.get('LRRASLG') or drawn.get('LRRApSLG') or not drawn.get('ATP'):
        fails.append(f"the stoichiometry counts no EnzymeMap structure: {drawn}")
    # 2. stereo as for any structure: a record that draws none takes the entry, one that draws another does not
    pna = dict(substrate_name='Cbz-Ala-Ala-Leu-pNA', ec_number='2.3.2.900', pubmed_id='80')
    want('the same compound', find(smiles=ZAAL_PNA, **pna), products_source='brenda',
         reaction='Z-AAL-pNA + H2O → Z-AAL + 4-nitroaniline')
    got = find(smiles=ZAAL_PNA_FLAT, **pna)
    want('a record drawn without stereo', got, products_source='brenda')
    if 'stereo from the reaction' not in got['products_how']:
        fails.append(f"a flat record: the trace says the stereo is the entry's ({got['products_how'][-200:]})")
    want('a record with a D residue', find(smiles=ZAAL_PNA.replace('[C@H](C)NC(=O)OC', '[C@@H](C)NC(=O)OC'), **pna),
         products_source='')
    flat = brenda_table({**EMAP, 'Z-AAL-pNA': ZAAL_PNA_FLAT})
    want("EnzymeMap's structure without stereo, the record's with", find(flat, smiles=ZAAL_PNA, **pna), products_source='')
    # 3. it only adds: asked last of all, of a record no route gave a reaction. A hydrolase's test substrate keeps its cut
    cut = dict(substrate_name='Z-Ala-Ala-Leu-pNA', smiles=ZAAL_PNA, ec_number='3.4.21.900', pubmed_id='81')
    got = find(**cut)
    want('a record that has its cut', got, products_source='structure')
    if got != find(without, **cut):
        fails.append(f"a record that has its cut is the same with the table, its trace too ({got['products_how'][-200:]})")
    # and a record with its paper's SABIO-RK line keeps that
    sabio = dict(substrate_name='fumarate', smiles='O=C(O)/C=C/C(=O)O', ec_number='4.2.1.2', pubmed_id='40')
    want("a record that has its paper's SABIO-RK line", find(**sabio), products_source='sabio', sabio_entry='501')
    want('the same record of a paper without one', find(**{**sabio, 'pubmed_id': '90'}), products_source='brenda',
         reaction='FUM2- + H2O → L-malate')
    # two product sets found through EnzymeMap settle nothing: the record stays as it was, its reason too
    two = dict(substrate_name='Z-Ala-Ala-Leu-pNA', smiles=ZAAL_PNA, ec_number='2.3.2.901', pubmed_id='85')
    got, was = find(**two), find(without, **two)
    want('two product sets through EnzymeMap', got, products_source='', products_reason=was['products_reason'])
    if '2 product sets' not in got['products_how'] or 'EnzymeMap' not in got['products_how'] or 'EnzymeMap' in was['products_how']:
        fails.append(f"two product sets through EnzymeMap: the trace says so ({got['products_how'][-300:]})")
    # a record an entry holds by ChEBI keeps its line, though EnzymeMap draws the class's line as its compound
    benzoate = dict(substrate_name='benzoate', smiles='O=C(O)c1ccccc1', substrate_chebi='CHEBI:16150', pubmed_id='84')
    want("a class's line that EnzymeMap draws as the compound", find(ec_number='1.2.1.900', **benzoate),
         products_source='brenda', reaction='benzoate + NADPH + H+ + ATP → benzaldehyde + NADP+ + AMP + diphosphate')
    # and where that entry is turned away (unknown products), the class's line is not taken in its place
    want("the compound's own entry turned away", find(ec_number='1.2.1.901', **{**benzoate, 'pubmed_id': '86'}),
         products_source='', products_reason=find(without, ec_number='1.2.1.901', **{**benzoate, 'pubmed_id': '86'})['products_reason'])
    # an entry that writes the record's own printed name holds it, though ChEBI draws that name as another compound than the
    # record's structure: which of the two is wrong, EnzymeMap does not settle
    want("the record's own name in another entry of its paper", find(substrate_name='ethanol', smiles=ZAAL_PNA, ec_number='1.1.1.901',
                                                                   pubmed_id='99'), products_source='')
    want('the same drawing under a name of its own', find(**{**pna, 'ec_number': '1.1.1.901', 'pubmed_id': '99'}, smiles=ZAAL_PNA),
         products_source='brenda')
    # a record the look leaves as it was keeps its trace to the letter; so does its reason where the look met a partial
    # activity, or several product sets for a record with no EC number, and its line where it has one
    for what, kw in (('no entry that fits', dict(substrate_name='acetoin', smiles='CC(=O)C(C)O', ec_number='2.3.2.900', pubmed_id='80')),
                     ("a line by the cosubstrate's name", dict(substrate_name='4-methylumbelliferone', smiles=MU, ec_number='2.4.1.901',
                                                              pubmed_id='101', cosubstrate='UDP-glucuronic acid')),
                     ('the substrate on both sides in Rhea', dict(substrate_name='alanine', smiles='CC(N)C(=O)O', ec_number='5.1.1.1', pubmed_id='103'))):
        got, was = find(**kw), find(without, **kw)
        if got != was:
            fails.append(f"it only adds, {what}: {got['reaction'] or got['products_reason']} ({got['products_how'][-160:]}), was "
                         f"{was['reaction'] or was['products_reason']}")
    if not find(substrate_name='4-methylumbelliferone', smiles=MU, ec_number='2.4.1.901', pubmed_id='101', cosubstrate='UDP-glucuronic acid')['products']:
        fails.append("the test no longer tests: a line by the cosubstrate's name")
    for what, kw in (('a partial activity', {**kemptide, 'conditions': 'half-reaction'}),
                     ('a partial activity, no EC number', {**kemptide, 'ec_number': '', 'pubmed_id': '89', 'conditions': 'half-reaction'}),
                     ('two product sets, no EC number', dict(substrate_name='Cbz-Ala-Ala-Leu-pNA', smiles=ZAAL_PNA, pubmed_id='102')),
                     # the products are compared by ChEBI and OPSIN only, so one product under two names no one reads is two
                     ('one product under two names EnzymeMap draws', dict(substrate_name='Cbz-Ala-Ala-Leu-pNA', smiles=ZAAL_PNA,
                                                                          ec_number='2.3.2.908', pubmed_id='104'))):
        want(what, find(**kw), products_source='', products_reason=find(without, **kw)['products_reason'])
    # 4. the cosubstrate by EnzymeMap's structure of BRENDA's name, where the entry fits in no other way
    mu = dict(substrate_name='4-methylumbelliferone', smiles=MU, ec_number='2.4.1.900', pubmed_id='87')
    want('the cosubstrate written otherwise', find(cosubstrate='UDP-glucuronic acid', **mu), products_source='brenda',
         reaction='UDP-GlcUA + 4-methylumbelliferone → UDP + 4-methylumbelliferyl beta-D-glucuronide')
    want('the same without the table', find(without, cosubstrate='UDP-glucuronic acid', **mu), products_source='')
    want('another cosubstrate', find(cosubstrate='UDP-glucose', **mu), products_source='')
    # 5. only names ChEBI does not give and OPSIN does not read: the table's other structures for those are never asked
    want("a name ChEBI gives: not EnzymeMap's propanol", find(substrate_name='1-propanol', smiles='CCCO', ec_number='1.1.1.900',
                                                              pubmed_id='83'), products_source='')
    want("a name OPSIN reads: not EnzymeMap's hexanoate", find(substrate_name='pNP-hexanoate', smiles=EMAP['4-nitrophenyl-butanoat'],
                                                               ec_number='2.3.1.900', pubmed_id='88'), products_source='')
    asked = brenda_table(None)  # the names as products.enzymemap_names takes them from the table
    saved = products._enzymemap
    products._enzymemap = {**EMAP, 'NAD+': 'CCO', '?': 'C', 'unknown products': 'CCC', 'never in BRENDA': 'CC'}
    try:
        names = products.enzymemap_names(asked, t)
    finally:
        products._enzymemap = saved
    if not {'LRRASLG', 'Z-AAL-pNA', 'Z-AAL', 'UDP-GlcUA'} <= set(names) or set(names) & {
            'ethanol', '4-nitrophenyl-butanoat', 'NAD+', '?', 'unknown products', 'never in BRENDA'} or not set(names) <= set(EMAP):
        fails.append(f"enzymemap_names: the table's names that ChEBI and OPSIN do not give, and no other: {sorted(names)}")
    (d := Path(tempfile.mkdtemp()) / 'own.tsv').write_text('ec\tequation\tpapers\treversible\n')
    if products.brenda(d)['emap'] != {}:
        fails.append("a table that is not BRENDA's own brings its own EnzymeMap names or has none")
    # 6. a record with no EC number and no UniProt entry: the entries of any EC number that cite its paper
    want('no EC number', find(substrate_name='Kemptide', smiles=KEMPTIDE, pubmed_id='89', cosubstrate='ATP'),
         products_source='brenda', brenda_ec='2.7.11.901', brenda_found_by='paper')
    want('no EC number, without the table', find(without, substrate_name='Kemptide', smiles=KEMPTIDE, pubmed_id='89',
                                                 cosubstrate='ATP'), products_source='')
    # the carbon rule counts by EnzymeMap's structures in that look, to turn an entry away only: more carbon out than in
    twice = dict(substrate_name='Z-Ala-Ala-Leu-pNA', smiles=ZAAL_PNA, ec_number='2.3.2.902', pubmed_id='94')
    want('two cleavages written as one reaction', find(**twice), products_source='')
    want('the same where nobody draws a product: no count, as for any entry',
         find(**{**twice, 'ec_number': '2.3.2.903', 'pubmed_id': '95'}), products_source='brenda')
    # the count is a last check on the entry taken: it leaves no rival entry as the one product set
    got = find(**{**twice, 'ec_number': '2.3.2.904', 'pubmed_id': '96'})
    want('that line beside a sound one: two product sets, none taken', got, products_source='')
    if '2 product sets' not in got['products_how']:
        fails.append(f"the miscounted line's rival is not taken alone ({got['products_how'][-200:]})")
    # a peptide cut at one bond: the record whose name marks that bond takes the line, one whose name marks another does not
    pep = dict(smiles=AFGL, ec_number='2.3.2.905', pubmed_id='97')
    want('a name that marks the bond the line cuts', find(substrate_name='peptide 4 (AF↓GL)', **pep), products_source='brenda',
         reaction='pep4 + H2O → AF + GL')
    want('a name that marks no bond', find(substrate_name='peptide 4', **pep), products_source='brenda')
    got, was = find(substrate_name='peptide 4 (AFG↓L)', **pep), find(without, substrate_name='peptide 4 (AFG↓L)', **pep)
    want("a name that marks another bond", got, products_source='', products_reason=was['products_reason'])
    if 'cuts another bond' not in got['products_how']:
        fails.append(f"another bond than the name marks: the trace says so ({got['products_how'][-200:]})")
    # a record whose structure is not its own compound's is not asked (products.other_compound): one that a database's
    # name for the paper's values gave, where the paper's records draw another substrate name with it; one listed
    voted = 'peptide written out [name "Z-AAL-pNA" = same-paper database name (BRENDA; 3 of 3 value-matched catalog values)]'
    one = TP.record(substrate_name='Cbz-Ala-Ala-Leu-pNA', smiles=ZAAL_PNA, ec_number='2.3.2.900', pubmed_id='80')
    two = TP.record(substrate_name='Bz-Xaa-Leu-pNA', substrate_full_name='N-benzoyl-Xaa-L-leucine 4-nitroanilide', smiles=ZAAL_PNA,
                    smiles_how=voted, ec_number='2.3.2.900', pubmed_id='80')
    both, alone = products.paper_names([one, two])['80'], products.paper_names([two])['80']
    want("a name the values paired with another substrate's structure", products.find(two, t, both, b, s), products_source='')
    want('that other substrate itself', products.find(one, t, both, b, s), products_source='brenda')
    want("a structure a database's name gave, no other substrate drawn so", products.find(two, t, alone, b, s),
         products_source='brenda')
    want('the same structure under its own printed name, beside another name of it',
         products.find({**two, 'smiles_how': 'ChEBI'}, t, both, b, s), products_source='brenda')
    spelled = TP.record(substrate_name='Bz-Xaa-Leu-pNA (peptide 2)', smiles=ZAAL_PNA, smiles_how=voted, ec_number='2.3.2.900',
                        pubmed_id='80')  # the same substrate written out in another record is no other substrate
    want("a database's name, the other name the record's own written out",
         products.find(two, t, products.paper_names([two, spelled])['80'], b, s), products_source='brenda')
    products.DRAWN_OTHERWISE[('80', 'Polyalanyl-leucine pNA')] = 'test'
    try:
        want('a record listed as drawn otherwise', find(smiles=ZAAL_PNA, **{**pna, 'substrate_name': 'Polyalanyl-leucine pNA'}),
             products_source='')
    finally:
        del products.DRAWN_OTHERWISE[('80', 'Polyalanyl-leucine pNA')]
    want('the same record not listed', find(smiles=ZAAL_PNA, **{**pna, 'substrate_name': 'Polyalanyl-leucine pNA'}),
         products_source='brenda')
    products.OTHER_REACTION[('80', 'Polyalanyl-leucine pNA')] = 'test'  # its paper's line is not the reaction it measured
    try:
        want('a record listed for another reaction', find(smiles=ZAAL_PNA, **{**pna, 'substrate_name': 'Polyalanyl-leucine pNA'}),
             products_source='')
    finally:
        del products.OTHER_REACTION[('80', 'Polyalanyl-leucine pNA')]
    for pm, name in (('2768265', '(3R)-linalyl pyrophosphate'), ('23814051', 'Gsp'), ('12627955', 'Ac2KAA'), ('12627955', 'αAcKAA')):
        want(f'{pm} {name}, listed', find(substrate_name=name, smiles=ZAAL_PNA, ec_number='2.3.2.909', pubmed_id=pm), products_source='')
        want(f'{pm}, another substrate', find(substrate_name='another', smiles=ZAAL_PNA, ec_number='2.3.2.909', pubmed_id=pm), products_source='brenda')
    # a name whose EnzymeMap structure was read and is another compound is not used (products.ENZYMEMAP_MISDRAWN)
    asked = brenda_table(None)
    saved = products._enzymemap, dict(products.ENZYMEMAP_MISDRAWN)
    products._enzymemap = dict(EMAP)
    products.ENZYMEMAP_MISDRAWN['Z-AAL-pNA'] = 'test'
    try:
        names = products.enzymemap_names(asked, t)
    finally:
        products._enzymemap = saved[0]
        products.ENZYMEMAP_MISDRAWN.clear(); products.ENZYMEMAP_MISDRAWN.update(saved[1])
    if 'Z-AAL-pNA' in names or 'Z-AAL' not in names:
        fails.append(f"a name listed as misdrawn is not used: {sorted(names)}")
    # a record of the earlier version: asked where CatLog's own lookup gave its name the structure, not where the
    # structure is the earlier version's own SMILES (site_release.base_record's 'database_smiles')
    row = {'pubmed_id': '82', 'ec_number': '2.7.11.900', 'substrate_name': 'Kemptide (with ATP as cosubstrate)', 'smiles': ''}
    looked_up = {'2.7.11.900||Kemptide': {'smiles': KEMPTIDE, 'id': '', 'route': 'opsin', 'how': 'the peptide builder'}}
    got = site_release.base_record(row, t, b, s, looked_up)[1]
    want("an earlier-version record, its name's structure looked up", got, products_source='brenda',
         reaction='ATP + LRRASLG → ADP + LRRApSLG')
    got = site_release.base_record({**row, 'smiles': KEMPTIDE}, t, b, s, looked_up)[1]
    want("an earlier-version record with that version's own SMILES", got, products_source='')
    if 'EnzymeMap' in got['products_how']:
        fails.append(f"the earlier version's own SMILES: EnzymeMap is not asked ({got['products_how'][-200:]})")
    # a viologen named without its state, its structure looked up: the oxidized dye by default, so no line that holds it
    # reduced on the other side (products.other_state); a record with its own structure and its partner keeps the line
    dye = {'pubmed_id': '98', 'ec_number': '1.12.1.900', 'substrate_name': 'methyl viologen', 'smiles': ''}
    drawn = {'1.12.1.900||methyl viologen': {'smiles': VIOLOGEN, 'id': '', 'route': 'chebi', 'how': 'ChEBI'}}
    got = site_release.base_record(dye, t, b, s, drawn)[1]
    want('a bare viologen, looked up, against an entry that names its states', got, products_source='')
    want("a bare viologen with its own structure and no partner named, its conditions' donor or acceptor not read",
         find(substrate_name='methyl viologen', smiles=VIOLOGEN, ec_number='1.12.1.900', pubmed_id='98',
              conditions='H2 evolution assay; dithionite-reduced methyl viologen as electron donor'), products_source='')
    want('a record with its own structure and H2 as cosubstrate',
         find(substrate_name='methyl viologen', smiles=VIOLOGEN, ec_number='1.12.1.900', pubmed_id='98', cosubstrate='H2'),
         products_source='brenda', reaction='H2 + oxidized methyl viologen → H+ + reduced methyl viologen')
    # Mg2+ or Mn2+ alone is the enzyme's activator, no partner: the bare viologen is asked its state there too
    for co in ('MgCl2', 'Mg2+', 'MgCl2 (5 mM)', 'Mn2+; Mg2+'):
        want(f'a bare viologen with its own structure beside only {co}',
             find(substrate_name='methyl viologen', smiles=VIOLOGEN, ec_number='1.12.1.900', pubmed_id='98', cosubstrate=co),
             products_source='')
    # the earlier version's substrate lists (site_release.base_record: each compound in turn): a turn answered only through
    # EnzymeMap counts where no turn answers without it, so it never sets a second product set against the others
    def turn(name, source, how):
        return {**products.NONE_FIELDS, 'products': [{'name': f'product of {name}', 'chebi': '', 'smiles': '', 'count': 1}],
                'reaction': f'{name} → product of {name}', 'products_source': source, 'products_how': how}
    by_emap = f"EC 1.1.1.1 'X2 = product of X2', one of 1 entries, {products.ENZYMEMAP_READ} of the names neither gives,"
    saved = products.find
    try:
        for answers, wanted in (({'X1': turn('X1', 'rhea', 'Rhea 1'), 'X2': turn('X2', 'brenda', by_emap)}, 'X1 → product of X1'),
                                ({'X2': turn('X2', 'brenda', by_emap)}, 'X2 → product of X2'),
                                ({'X1': turn('X1', 'rhea', 'Rhea 1'), 'X2': turn('X2', 'brenda', 'EC 1.1.1.1, one of 1 entries')}, '')):
            products.find = lambda w, *a, **k: answers.get(w['substrate_name']) or products.none('substrate_not_in_reactions', '')
            got = site_release.base_record({'pubmed_id': '1', 'ec_number': '1.1.1.1', 'substrate_name': 'X1; X2', 'smiles': ''},
                                           t, b, s, None)[1]
            if got['reaction'] != wanted:
                fails.append(f"a list whose turns answer {sorted(answers)}: {got['reaction'] or got['products_reason']!r}, wanted {wanted!r}")
    finally:
        products.find = saved
    # 7. the table: a name with exactly one structure; a drawing in pieces only as a salt of its largest piece
    d = Path(tempfile.mkdtemp())
    (d / 'table.json').write_text(json.dumps({'one': ['CCO'], 'two': ['CCO', 'CCN'], 'none': [], 'empty': ['']}))
    if products.enzymemap(d / 'table.json') != {'one': 'CCO'}:
        fails.append(f"enzymemap: the names with exactly one structure ({products.enzymemap(d / 'table.json')})")
    for smiles, wanted in (('CC(=O)[O-].[Na+]', 'CC(=O)O'), ('CN1c2ccccc2Nc2ccccc21.COS(=O)(=O)O', ''), ('*C(=O)O', ''),
                           ('not a structure', ''), ('C[C@H](N)C(=O)O', 'C[C@H](N)C(=O)O')):
        if products.enzymemap_structure(smiles) != wanted:
            fails.append(f'enzymemap_structure({smiles!r}) = {products.enzymemap_structure(smiles)!r}, wanted {wanted!r}')
    # 8. the file: fetched when missing, kept only as the file of Zenodo's checksum; without it the names are not used
    body = b'{"one": ["CCO"]}'
    fetched = []

    def download(url, dest, refresh=False):
        if dest.exists():
            return False
        fetched.append(url)
        dest.write_bytes(body)
        return True
    saved = ref_structures.download, ref_structures.ENZYMEMAP_MD5
    ref_structures.download = download
    try:
        try:
            ref_structures.enzymemap(d / 'wrong.json')
            fails.append('a file that is not the one of the checksum was kept')
        except RuntimeError:
            if (d / 'wrong.json').exists():
                fails.append('a file that is not the one of the checksum was left on disk')
        ref_structures.ENZYMEMAP_MD5 = hashlib.md5(body).hexdigest()
        if ref_structures.enzymemap(d / 'right.json') != d / 'right.json' or ref_structures.enzymemap(d / 'right.json').read_bytes() != body:
            fails.append('the file of the checksum was not kept')
        if fetched != [ref_structures.ENZYMEMAP] * 2 or '8254726' not in ref_structures.ENZYMEMAP:
            fails.append(f'fetched once per missing file, from Zenodo record 8254726: {fetched}')
    finally:
        ref_structures.download, ref_structures.ENZYMEMAP_MD5 = saved
    saved = products.ENZYMEMAP, products._enzymemap, ref_structures.enzymemap

    def unreachable(dest=None):
        raise RuntimeError('no network')
    products.ENZYMEMAP, products._enzymemap, ref_structures.enzymemap = d / 'missing.json', None, unreachable
    said = io.StringIO()
    try:
        with contextlib.redirect_stderr(said):
            if products.enzymemap() != {}:
                fails.append('a table that cannot be fetched is an empty one')
    finally:
        products.ENZYMEMAP, products._enzymemap, ref_structures.enzymemap = saved
    if 'missing.json' not in said.getvalue() or 'ref_structures.py' not in said.getvalue():
        fails.append(f'a table that cannot be fetched says so on stderr: {said.getvalue()!r}')
    print('\n'.join(fails) or f'ok: {len(BRENDA)} BRENDA entries and {len(EMAP)} EnzymeMap names, every case as expected')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
