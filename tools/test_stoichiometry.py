"""tools/stoichiometry.py: a record's reaction as signed numbers, read from the source's own equation, whether it balances,
and what is filled in where BRENDA or SABIO-RK leave it out, never by changing what they write. Small Rhea, BRENDA and
SABIO-RK tables written here; ChEBI's names and drawings from sources/ref (python3 tools/ref_structures.py). Offline.
Usage: python3 tools/test_stoichiometry.py"""
import gzip
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT), str(ROOT / 'cloudflare')]
import products  # noqa: E402
import stoichiometry as st  # noqa: E402
import structures  # noqa: E402

LACTATE, PYRUVATE, NAD, NADH, H, H2O = 'CHEBI:16651', 'CHEBI:15361', 'CHEBI:57540', 'CHEBI:57945', 'CHEBI:15378', 'CHEBI:15377'
CELLOBIOSE, GLC = 'CHEBI:17057', 'CHEBI:15903'
REACTIONS = [  # Rhea's: ID, equation, EC
    ('10000', '(S)-lactate + NAD(+) = pyruvate + NADH + H(+)', '1.1.1.27'),
    ('10004', '(R)-lactate + NAD(+) = pyruvate + NADH + H(+)', '1.1.1.28'),  # the same but for its stereo
    ('10006', 'lactate + NAD(+) = pyruvate + NADH + H(+)', '1.1.1.27'),  # and with its stereo open
    ('10008', 'D-cellobiose + H2O = 2 beta-D-glucose', '3.2.1.21'),
    ('10012', "DNA(n) + a 2'-deoxyribonucleoside 5'-triphosphate = DNA(n+1) + diphosphate", '2.7.7.7'),
    ('10016', 'fumarate + NADH = succinate + NAD(+)', '1.3.1.6'),  # a slip: no H(+)
    ('10020', '(S)-malate + NAD(+) = oxaloacetate + NADH + H(+)', '1.1.1.37'),
    ('10024', '(S)-malate + NAD(+) = oxaloacetate + NADH', '1.1.1.37'),  # and the same with another number of H(+)
    ('10028', '2 L-glutamate + NADP(+) = L-glutamine + 2-oxoglutarate + NADPH + H(+)', '1.4.1.13'),
    ('10032', '4-nitrophenyl phosphate + H2O = 4-nitrophenol + phosphate + H(+)', '3.1.3.41'),
    ('10036', 'adenosine + H2O + H(+) = inosine + NH4(+)', '3.5.4.4'),
    ('10040', 'benzaldehyde + NAD(+) + H2O = benzoate + NADH + 2 H(+)', '1.2.1.28'),
    ('10044', '1,4-benzoquinone + NADPH + H(+) = hydroquinone + NADP(+)', '1.6.5.5'),
    ('10048', 'hexan-1-ol + O2 = hexanal + H2O2', '1.1.3.13'),
    ('10052', 'alpha,alpha-trehalose + H2O = alpha-D-glucose + beta-D-glucose', '3.2.1.28'),  # its glucoses differ in stereo only
    ('10056', 'GTP + H2O + 3 H(+)(in) = GDP + phosphate + 4 H(+)(out)', '3.6.5.1'),  # moves H(+): no reaction of the same compounds
    ('10060', 'D-mannose + GTP = D-mannose 6-phosphate + GDP + H(+)', '2.7.1.1'), ('10064', 'D-glucose + GTP = D-glucose 6-phosphate + GDP + H(+)', '2.7.1.1'),
    ('10068', 'alpha-D-ribose 1-phosphate + adenine = adenosine + phosphate', '2.4.2.1'),
    ('10072', 'alpha-D-galactose 1-phosphate + UTP + H(+) = UDP-alpha-D-galactose + diphosphate', '2.7.7.10'),
    ('10074', "3'-phosphoadenylyl sulfate + 17beta-estradiol = 17beta-estradiol 3-sulfate + adenosine 3',5'-bisphosphate + H(+)", '2.8.2.4'),
    ('10076', 'fumarate + H2O = (S)-malate', '4.2.1.2'), ('10080', 'fumarate = (S)-malate', '4.2.1.2')]  # a slip: no H2O
QUINONE, QUINOL = (f'N-[(4-azido-{x}-1,4-dien-1-yl)methyl]acetamide' for x in ('5-methoxy-2-methyl-3,6-dioxocyclohexa', '3,6-dihydroxy-5-methoxy-2-methylcyclohexa'))
BRENDA = [  # EC, equation, reaction_balance, the equation filled in ('' where nothing is), reaction_completed
    ('3.2.1.26', 'sucrose + H2O = D-fructose + D-glucose', 'balanced', '', ''),
    # from Rhea: H+, H2O and coefficients, by the compounds, of two alike the nearer one
    ('1.1.1.27', '(S)-lactate + NAD+ = pyruvate + NADH', 'balanced', '(S)-lactate + NAD+ = pyruvate + NADH + H+', 'H+ from RHEA:10000'),
    ('1.1.1.28', '(R)-lactate + NAD+ = pyruvate + NADH', 'balanced', '(R)-lactate + NAD+ = pyruvate + NADH + H+', 'H+ from RHEA:10004'),
    ('1.1.1.27', 'lactate + NAD+ = pyruvate + NADH', 'balanced', 'lactate + NAD+ = pyruvate + NADH + H+', 'H+ from RHEA:10006'),
    ('2.7.1.1', 'GTP + beta-D-glucose = GDP + beta-D-glucose 6-phosphate', 'balanced',
     'GTP + beta-D-glucose = GDP + beta-D-glucose 6-phosphate + H+', 'H+ from RHEA:10064'),
    ('1.2.1.28', 'benzaldehyde + NAD+ + H2O = benzoate + NADH + H+', 'balanced', 'benzaldehyde + NAD+ + H2O = benzoate + NADH + 2 H+',
     'H+ from RHEA:10040'),
    ('3.1.3.41', '4-nitrophenyl phosphate = 4-nitrophenol + phosphate', 'balanced',
     '4-nitrophenyl phosphate + H2O = 4-nitrophenol + phosphate + H+', 'H2O, H+ from RHEA:10032'),
    ('1.4.1.13', 'L-glutamine + 2-oxoglutarate + NADPH = L-glutamate + NADP+', 'balanced',
     'L-glutamine + 2-oxoglutarate + NADPH + H+ = 2 L-glutamate + NADP+', 'coefficients, H+ from RHEA:10028'),
    ('3.2.1.21', 'cellobiose + H2O = beta-D-glucose', 'balanced', 'cellobiose + H2O = 2 beta-D-glucose', 'coefficients from RHEA:10008'),
    ('3.2.1.20', 'maltose + H2O = D-glucose', 'balanced', 'maltose + H2O = 2 D-glucose', 'coefficients from RHEA:10008'),  # its stereoisomer's
    # Rhea has them with several numbers, moving H+, or not at all: H+ is never filled in otherwise
    ('1.1.1.37', '(S)-malate + NAD+ = oxaloacetate + NADH', 'balanced except H+', '', ''),
    ('3.6.5.1', 'GTP + H2O = GDP + phosphate', 'balanced except H+', '', ''),
    ('1.1.1.1', 'benzyl alcohol + NAD+ = benzaldehyde + NADH', 'balanced except H+', '', ''),
    # nothing BRENDA writes is changed or taken out, whatever Rhea has
    ('1.6.5.5', '1,4-benzoquinone + 2 NADPH + H+ = hydroquinone + 2 NADP+', 'coefficient missing or wrong', '', ''),
    ('1.1.3.13', '1-hexanol + O2 + H2O = hexanal + H2O2', 'balanced except H2O', '', ''),
    ('3.1.3.41', '4-nitrophenyl phosphate + H2O = 4-nitrophenol + phosphate + H2O', 'balanced except H2O', '', ''),
    ('3.2.1.20', 'maltotriose + H2O = 3 D-glucose + H2O', 'balanced except H2O', '', ''),
    ('1.2.1.28', 'benzaldehyde + NAD+ = benzoate + NADH + 3 H+', 'balanced except H+', 'benzaldehyde + NAD+ + H2O = benzoate + NADH + 3 H+',
     'H2O from RHEA:10040'),
    # a name that states its own H+ is right without Rhea's: NH3 is NH4+ less H+
    ('3.5.4.4', 'adenosine + H2O = inosine + NH3', 'balanced except H+', '', ''),
    ('3.5.4.4', 'adenosine = inosine + NH3', 'balanced except H+', 'adenosine + H2O = inosine + NH3', 'H2O from RHEA:10036'),
    ('1.2.1.28', 'benzaldehyde + NAD+ + H2O = benzoic acid + NADH + H+', 'balanced except H+', '', ''),
    # the balance is that of the ChEBI IDs it gives: these sugar phosphates have the ID of another charge form than Rhea's
    ('2.4.2.1', 'adenosine + phosphate = adenine + D-ribose 1-phosphate', 'balanced except H+', '', ''),
    ('2.7.7.10', 'UTP + D-galactose 1-phosphate = diphosphate + UDP-galactose', 'balanced except H+',
     'UTP + D-galactose 1-phosphate + H+ = diphosphate + UDP-galactose', 'H+ from RHEA:10072'),
    # a compound drawn from its name alone, uncharged, counts as at pH 7.3: its acids without their H+, its amines and
    # guanidines with one more, not an amide or an aniline
    ('3.1.1.1', 'methyl 3-cyclopentylbutanoate + H2O = methanol + 3-cyclopentylbutanoate', 'balanced except H+', '', ''),
    ('3.1.1.1', 'methyl 3-cyclopentylbutanoate + H2O = methanol + 3-cyclopentylbutanoate + H+', 'balanced', '', ''),
    ('3.5.1.4', 'N-(3-cyclopentylbutyl)acetamide + H2O = 3-cyclopentylbutan-1-amine + acetate', 'balanced', '', ''),
    ('3.5.1.4', 'N-(4-cyclopentylphenyl)acetamide + H2O = 4-cyclopentylaniline + acetate', 'balanced except H+', '', ''),
    ('3.5.3.3', '1-(3-cyclopentylbutyl)guanidine + H2O = 3-cyclopentylbutan-1-amine + urea', 'balanced', '', ''),
    ('3.1.3.1', '3-cyclopentylbutyl phosphate + H2O = 3-cyclopentylbutan-1-ol + phosphate', 'balanced', '', ''),
    # one with a ChEBI ID counts as that ID draws it, here the acid: the numbers balance as given, so nothing is added
    ('2.8.2.4', "3'-phosphoadenylyl sulfate + 17beta-estradiol = adenosine 3',5'-bisphosphate + beta-estradiol 3-sulfate", 'balanced', '', ''),
    # but Rhea's word where it has the reaction, though the count says it balances (no rule charges a nitrophenol)
    ('3.1.3.41', '4-nitrophenyl phosphate + H2O = 4-nitrobenzen-1-ol + phosphate', 'balanced',
     '4-nitrophenyl phosphate + H2O = 4-nitrobenzen-1-ol + phosphate + H+', 'H+ from RHEA:10032'),
    ('3.1.3.41', '4-nitrobenzen-1-yl phosphate + H2O = 4-nitrophenol + phosphate + H+', 'balanced', '', ''),
    ('3.1.3.41', '4-nitrobenzen-1-yl phosphate + H2O = 4-nitrophenol + phosphate', 'balanced',
     '4-nitrobenzen-1-yl phosphate + H2O = 4-nitrophenol + phosphate + H+', 'H+ from RHEA:10032'),
    ('3.1.3.41', '4-nitrobenzen-1-yl phosphate + H2O = 4-nitrophenol + phosphate + 2 H+', 'balanced except H+', '', ''),
    ('1.2.1.28', 'benzaldehyde + NAD+ + H2O = benzene-1-carboxylic acid + NADH', 'balanced except H+', '', ''),
    # by balancing: the one set of numbers there is, or H2O, never H+
    ('3.2.1.20', 'maltotriose + H2O = 3 D-glucose', 'balanced', 'maltotriose + 2 H2O = 3 D-glucose', 'H2O by balancing'),
    ('1.11.1.16', 'anthracene + H2O2 = 9,10-anthraquinone + H2O', 'balanced', 'anthracene + 3 H2O2 = 9,10-anthraquinone + 4 H2O',
     'coefficients, H2O by balancing'),
    ('3.2.1.28', 'alpha,alpha-trehalose + H2O = D-glucose', 'balanced', 'alpha,alpha-trehalose + H2O = 2 D-glucose', 'coefficients by balancing'),
    ('1.11.1.14', 'benzyl alcohol + H2O2 = benzaldehyde + H2O', 'balanced', 'benzyl alcohol + H2O2 = benzaldehyde + 2 H2O', 'H2O by balancing'),
    ('3.1.3.1', 'phenyl phosphate = phenol + phosphate', 'balanced', 'phenyl phosphate + H2O = phenol + phosphate', 'H2O by balancing'),
    ('3.1.1.7', 'acetylcholine = choline + acetate', 'balanced except H+', 'acetylcholine + H2O = choline + acetate', 'H2O by balancing'),
    ('6.3.5.5', 'GTP + NH4+ + HCO3- = GDP + phosphate + carbamoyl phosphate', 'balanced except H+',
     '2 GTP + NH4+ + HCO3- = 2 GDP + phosphate + carbamoyl phosphate', 'coefficients by balancing'),
    ('1.5.1.3', 'folate + NADPH + H+ = 5,6,7,8-tetrahydrofolate + NADP+', 'balanced except H+',
     'folate + 2 NADPH + H+ = 5,6,7,8-tetrahydrofolate + 2 NADP+', 'coefficients by balancing'),
    ('1.17.1.4', 'purine + ferricyanide + H2O = urate + ferrocyanide', 'balanced except H+',
     'purine + 6 ferricyanide + 3 H2O = urate + 6 ferrocyanide', 'coefficients, H2O by balancing'),
    ('1.11.1.5', 'ferrocyanide + H2O2 = ferricyanide + OH-', 'balanced except H+', '2 ferrocyanide + H2O2 = 2 ferricyanide + 2 OH-',
     'coefficients by balancing'),  # 'OH-' has water's ID, its form at pH 7.3
    # but not where that came out wrong: a compound misnamed, so not the numbers (though cellobiose's are its stereoisomer's),
    # H2O2 possibly the missing one, two NAD(P)H or O2, several numbers, a compound cut twice into pieces its line does not count
    ('3.2.1.23', 'lactose + H2O = D-glucose', 'not balanced', '', ''),
    ('3.2.1.20', 'maltotriose + H2O = D-glucose', 'coefficient missing or wrong', '', ''),
    ('3.5.5.7', 'fumaronitrile + H2O = fumarate + NH3', 'coefficient missing or wrong', '', ''),
    ('3.5.1.48', 'N1,N8-diacetylspermidine + H2O = 2 acetate + spermidine', 'not balanced', '', ''),
    ('4.1.1.6', 'citrate = itaconate + CO2', 'not balanced', '', ''),
    ('6.3.2.11', 'ATP + L-His + 4-aminobutanoate = AMP + phosphate + homocarnosine', 'not balanced', '', ''),
    ('1.1.3.18', 'butane-2,3-diol + O2 = diacetyl + H2O2', 'coefficient missing or wrong', '', ''),
    ('2.1.1.308', "(2-hydroxyethyl)phosphonate + S-adenosyl-L-methionine + methylcobalamin = (S)-2-hydroxypropylphosphonate + L-methionine + "
     "5'-deoxyadenosine + cob(II)alamin", 'not balanced', '', ''),  # and its electron left out
    ('1.1.3.7', 'benzyl alcohol + O2 = benzaldehyde + H2O', 'coefficient missing or wrong', '', ''),
    ('1.2.1.3', 'acetate + NADH + H+ = ethanol + NAD+ + H2O', 'coefficient missing or wrong', '', ''),
    ('1.11.1.6', 'ethanol + H2O2 = CO2 + H2O', 'coefficient missing or wrong', '', ''),
    # nor where a compound is drawn by OPSIN alone, for half an H2O, or where several sets of numbers balance
    ('3.1.1.1', 'cyclopentyl hexanoate = cyclopentanol + hexanoate', 'balanced except H2O', '', ''),
    ('3.2.1.4', '1/2 cellobiose = D-glucose', 'balanced except H2O', '', ''),
    ('1.11.1.7', 'ethanol + 3 H2O2 = acetaldehyde + O2', 'balanced except H2O', '', ''),
    # what no numbers settle
    ('3.1.3.1', '4-nitrophenyl phosphate + H2O = 4-nitrophenol + H2O', 'not balanced', '', ''),  # H2O for phosphate
    ('1.14.18.1', 'phenol + O2 = catechol + H2O', 'not balanced', '', ''),  # a reductant: 2 phenol + O2 = 2 catechol leaves out its H2O
    ('1.2.1.3', 'glutaraldehyde + NAD+ = glutaric acid + NADH', 'not balanced', '', ''),  # 2 NAD+, and H2O too
    ('2.7.7.6', 'GTP + RNAn = diphosphate + RNAn+1', 'not known', '', ''),
    ('3.6.1.1', 'n GTP + H2O = n GDP + phosphate', 'not known', '', ''),
    ('1.10.3.2', 'X-17 + O2 = oxidized X-17 + H2O', 'not known', '', ''),
    ('2.7.4.34', 'GMP + (phosphate)n+1 = GDP + (phosphate)n', 'not known', '', ''),  # ChEBI draws one unit of the polymer
    ('3.4.17.20', 'fibrin + H2O = fibrin + Lys', 'not known', '', ''),
    ('1.3.5.1', 'succinate + ubiquinone-2 = fumarate + ubiquinol', 'not known', '', ''),  # and one ubiquinol of the class
    ('1.1.1.2', 'benzaldehyde + NADH = benzyl alcohol + NAD(P)+', 'not known', '', ''),  # and NADP+ for either
    ('3.6.1.1', 'sodium diphosphate + H2O = sodium phosphate + phosphate', 'not known', '', ''),  # with their sodium
    ('3.1.1.1', 'tributyrin + H2O = dibutanoylglycerol + butanoate', 'not known', '', ''),  # drawn with an open part
    ('5.3.99.3', 'cumene hydroperoxide + 2 GSH = cumene hydroxide + GSSG + H2O', 'not known', '', ''),  # right; OPSIN's is cumene
    ('1.6.5.9', f'NADH + H+ + {QUINONE} = NAD+ + {QUINOL}', 'not known', '', ''),  # right; the quinol's name has 2 H too many
    ('1.1.1.1', 'benzaldehyde + NADH + H+ = benzyl alcohol methoxyethane + NAD+', 'not known', '', ''),  # two compounds in one name
    ('3.1.1.7', 'S-butanoylthiocholine iodide + H2O = thiocholine iodide + butanoate', 'balanced except H+', '', ''),  # but a counter-ion
    # each compound is the one its name means: the free amino acid, glycylglycine (products.own_compound)
    ('3.4.13.9', 'Met-Pro + H2O = Met + Pro', 'balanced', '', ''),
    ('3.4.24.75', 'pentaglycine + H2O = diglycine + triglycine', 'balanced', '', ''),
    ('3.4.24.75', 'pentaglycine + H2O = tetraglycine + diglycine', 'not known', '', '')]
COUNTED = {  # what its ChEBI IDs and numbers say of a line above ('': they cannot), as tools/recheck.py asks
    '(S)-lactate + NAD+ → pyruvate + NADH': 'balanced', 'L-glutamine + 2-oxoglutarate + NADPH → L-glutamate + NADP+': 'balanced',
    'UTP + D-galactose 1-phosphate → diphosphate + UDP-galactose': 'balanced except H+', '1-hexanol + O2 + H2O → hexanal + H2O2': 'balanced except H2O',
    'lactose + H2O → D-glucose': 'not balanced', 'maltotriose + H2O → D-glucose': 'coefficient missing or wrong', 'phenol + O2 → catechol + H2O': 'not balanced',
    '4-nitrobenzen-1-yl phosphate + H2O → 4-nitrophenol + phosphate + H+': '', 'pentaglycine + H2O → tetraglycine + diglycine': '',
    'n GTP + H2O → n GDP + phosphate': 'not known', 'GTP + RNAn → diphosphate + RNAn+1': '', 'tributyrin + H2O → dibutanoylglycerol + butanoate': '',
    'succinate + ubiquinone-2 → fumarate + ubiquinol': ''}
COMPOUNDS = [  # SABIO-RK's: ID, name, its own drawing, its ChEBI IDs
    ('40', 'H2O', '[H]O[H]', '15377'), ('41', 'Dopamine', 'NCCc1ccc(O)c(O)c1', '18243 59905'),
    ('42', 'Dopamine sulfate', 'NCCc1ccc(O)c(O)c1.OS(O)(=O)=O', ''), ('43', 'Sulfate', 'OS(O)(=O)=O', '16189'),
    ('44', 'Fumarate', 'OC(=O)C=CC(O)=O', '29806 18012'), ('45', '(S)-Malate', 'OC(CC(O)=O)C(O)=O', '15589 30797'),
    ('46', 'Lost lactone', 'O=C1C=CCO1', ''), ('47', 'Lost acid', 'OC(=O)C=CC(O)O', ''),
    ('48', 'Ethyl glutarate', 'CCOC(=O)CCCC(=O)OCC', '87319'), ('49', 'Ethanol', 'CCO', '16236'),
    ('50', 'Glutarate', 'OC(=O)CCCC(O)=O', '17859 30921'), ('51', 'Di-N-acetylchitotriose', '', '84373'),
    ('52', 'Tri-N-acetylchitotriose', 'CC(=O)NC1C(O)OC(CO)C(C1O)OC1OC(CO)C(C(O)C1NC(C)=O)OC1OC(CO)C(O)C(O)C1NC(C)=O', '')]
ENTRIES = [  # entry ID, EC, equation, [(role, compound ID, count)], reaction_balance, the equation filled in, reaction_completed
    ('501', '4.2.1.2', 'Fumarate + H2O = (S)-Malate', [('Substrate', '44', '1'), ('Substrate', '40', '1'), ('Product', '45', '1')],
     'balanced', '', ''),
    ('502', '4.2.1.2', '2 Fumarate + 2 H2O = 2 (S)-Malate', [('Substrate', '44', '2'), ('Substrate', '40', '2'), ('Product', '45', '2')],
     'balanced', '', ''),
    # its salt drawing already holds the sulfuric acid: not used, so nothing is said of H2O
    ('503', '3.1.6.1', 'Dopamine sulfate + H2O = Dopamine + Sulfate', [
        ('Substrate', '42', '1'), ('Substrate', '40', '1'), ('Product', '41', '1'), ('Product', '43', '1')], 'not known', '', ''),
    # drawings of SABIO-RK's own that do not balance say nothing of the equation
    ('504', '3.1.1.1', 'Lost lactone = Lost acid', [('Substrate', '46', '1'), ('Product', '47', '1')], 'not known', '', ''),
    ('505', '4.2.1.2', 'Fumarate = (S)-Malate', [('Substrate', '44', '1'), ('Product', '45', '1')],
     'balanced', 'Fumarate + H2O = (S)-Malate', 'H2O by balancing'),
    # right; SABIO-RK's ChEBI IDs are another compound's: the diethyl ester's, chitotriose's
    ('506', '3.1.1.1', 'Ethyl glutarate + H2O = Ethanol + Glutarate', [
        ('Substrate', '48', '1'), ('Substrate', '40', '1'), ('Product', '49', '1'), ('Product', '50', '1')], 'not known', '', ''),
    ('507', '3.5.1.41', 'Tri-N-acetylchitotriose = Di-N-acetylchitotriose', [
        ('Substrate', '52', '1'), ('Product', '51', '1')], 'not known', '', '')]


def names():
    """{ChEBI ID: name}, {name: ChEBI ID} as Rhea has them."""
    of = dict(x.rstrip('\n').split('\t')[:2] for x in open(products.REF / 'chebiId_name.tsv'))
    return {a: n.strip() for a, n in of.items()}, {n.strip(): a for a, n in of.items()}


def tables():
    d, (_, ids) = Path(tempfile.mkdtemp()), names()
    of = lambda eq: ';'.join(ids[n] for n in (products.PLACE.sub('', products.COEF.sub('', x)) for y in eq.split(' = ')  # noqa: E731
                                              for x in y.split(' + ')) if n in ids)
    (d / 'rhea_participants.tsv').write_text('Reaction identifier\tEquation\tChEBI identifier\tEC number\n' + ''.join(
        f'RHEA:{r}\t{eq}\t{of(eq)}\tEC:{ec}\n' for r, eq, ec in REACTIONS))
    (d / 'rhea2ec.tsv').write_text('RHEA_ID\tDIRECTION\tMASTER_ID\tID\n')
    (d / 'rhea2uniprot_sprot.tsv').write_text('RHEA_ID\tDIRECTION\tMASTER_ID\tID\n')
    for f in ('rhea-chebi-smiles.tsv', 'chebiId_name.tsv', 'chebi_pH7_3_mapping.tsv', 'chebi_conj.tsv'):  # ChEBI's own
        (d / f).symlink_to(products.REF / f)
    return products.tables(d)


def brenda_table():
    d = Path(tempfile.mkdtemp())
    lines = [(ec, eq) for ec, eq, *_ in BRENDA] + [('9.9.9.9', ' = '.join(sorted(x))) for x in st.MISNAMED]
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n' + ''.join(f'{ec}\t{eq}\t1\t\n' for ec, eq in lines))
    b = products.brenda(d / 'brenda_reactions.tsv')
    # OPSIN's readings of names ChEBI does not have, as products.opsin_names keeps them; no Java in the test
    b['opsin'] = {'cyclopentyl hexanoate': 'CCCCCC(=O)OC1CCCC1', 'benzene-1-carboxylic acid': 'OC(=O)c1ccccc1',
                  '4-nitrobenzen-1-yl phosphate': 'OP(O)(=O)Oc1ccc(cc1)[N+]([O-])=O', '4-nitrobenzen-1-ol': 'Oc1ccc(cc1)[N+]([O-])=O',
                  'methyl 3-cyclopentylbutanoate': 'COC(=O)CC(C)C1CCCC1', '3-cyclopentylbutanoate': 'OC(=O)CC(C)C1CCCC1',
                  'N-(3-cyclopentylbutyl)acetamide': 'CC(=O)NCCC(C)C1CCCC1', '3-cyclopentylbutan-1-amine': 'NCCC(C)C1CCCC1',
                  'N-(4-cyclopentylphenyl)acetamide': 'CC(=O)Nc1ccc(cc1)C1CCCC1', '4-cyclopentylaniline': 'Nc1ccc(cc1)C1CCCC1',
                  '3-cyclopentylbutyl phosphate': 'CC(CCOP(=O)(O)O)C1CCCC1', '3-cyclopentylbutan-1-ol': 'CC(CCO)C1CCCC1',
                  '1-(3-cyclopentylbutyl)guanidine': 'N=C(N)NCCC(C)C1CCCC1', QUINONE: 'CC(=O)NCC1=C(C)C(=O)C(N=[N+]=[N-])=C(OC)C1=O',
                  QUINOL: 'CC(=O)NCC1=C(C)C(O)C(N=[N+]=[N-])=C(OC)C1O', 'benzyl alcohol methoxyethane': 'OCc1ccccc1',
                  'S-butanoylthiocholine iodide': 'CCCC(=O)SCC[N+](C)(C)C', 'thiocholine iodide': 'C[N+](C)(C)CCS'}
    # and as it read them, with every piece (never saved)
    structures.cache().update({'opsin|benzyl alcohol methoxyethane': 'OCc1ccccc1.CCOC', 'opsin|thiocholine iodide': '[I-].C[N+](C)(C)CCS',
                               'opsin|S-butanoylthiocholine iodide': '[I-].CCCC(=O)SCC[N+](C)(C)C'})
    return b


def sabio_table():
    d, name = Path(tempfile.mkdtemp()), {c[0]: c[1] for c in COMPOUNDS}
    with gzip.open(d / 'compounds.tsv.gz', 'wt') as f:
        f.write('compound_id\tname\tinchi\tsmiles\tchebi\tpubchem_cid\tkegg\n')
        f.write(''.join(f'{c}\t{n}\t\t{s}\t{ch}\t\t\n' for c, n, s, ch in COMPOUNDS))
    with gzip.open(d / 'entries.jsonl.gz', 'wt') as f:
        for eid, ec, eq, species, *_ in ENTRIES:
            f.write(json.dumps({'id': int(eid), 'publication': {'pubmed_id': '40'},
                                'reaction': {'id': 9000 + int(eid), 'equation': eq, 'is_transport': False,
                                             'species': [{'role': r, 'stoch_value': n, 'compound': {'id': int(c), 'name': name[c]}}
                                                         for r, c, n in species]},
                                'enzyme_description': {'ec_number': ec, 'proteins': []}}) + '\n')
    return products.sabio(d / 'entries.jsonl.gz', d / 'compounds.tsv.gz')


def main():
    t, b, s = tables(), brenda_table(), sabio_table()
    drawn = dict(x.rstrip('\n').split('\t')[:2] for x in open(products.REF / 'rhea-chebi-smiles.tsv'))
    fails = []

    def check(name, got, want):
        if got != want:
            fails.append(f'{name}: got {got!r}, not {want!r}')

    def of(**w):
        return st.find(w, t, b, s)

    def cell(**w):
        return st.text(of(**w)['stoichiometry'])

    # Rhea: read from the side the record's line reads from, its own numbers, a negative one used and a positive one made
    lactate = of(products_source='rhea', rhea_id='RHEA:10000', reaction='(S)-lactate + NAD(+) → pyruvate + NADH + H(+)')
    check('Rhea', lactate, {'stoichiometry': [
        {'name': '(S)-lactate', 'chebi': LACTATE, 'coefficient': -1}, {'name': 'NAD(+)', 'chebi': NAD, 'coefficient': -1},
        {'name': 'pyruvate', 'chebi': PYRUVATE, 'coefficient': 1}, {'name': 'NADH', 'chebi': NADH, 'coefficient': 1},
        {'name': 'H(+)', 'chebi': H, 'coefficient': 1}], 'reaction_balance': 'balanced', 'reaction_completed': '', 'reaction_as_written': ''})
    check('Rhea, from its other side', cell(products_source='rhea', rhea_id='RHEA:10000', reaction='pyruvate + NADH + H(+) → (S)-lactate + NAD(+)'),
          f'pyruvate [{PYRUVATE}] -1; NADH [{NADH}] -1; H(+) [{H}] -1; (S)-lactate [{LACTATE}] +1; NAD(+) [{NAD}] +1')
    check('Rhea, a number', cell(products_source='rhea', rhea_id='RHEA:10008', reaction='D-cellobiose + H2O → 2 beta-D-glucose'),
          f'D-cellobiose [{CELLOBIOSE}] -1; H2O [{H2O}] -1; beta-D-glucose [{GLC}] +2')
    # Rhea balances its reactions: one of a polymer, which no drawing settles, is taken as balanced; a slip is not hidden
    dna = of(products_source='rhea', rhea_id='RHEA:10012', reaction="DNA(n) + a 2'-deoxyribonucleoside 5'-triphosphate → DNA(n+1) + diphosphate")
    check('Rhea, a polymer', (st.text(dna['stoichiometry']), dna['reaction_balance']), (
        "DNA(n) -1; a 2'-deoxyribonucleoside 5'-triphosphate [CHEBI:61560] -1; DNA(n+1) +1; diphosphate [CHEBI:33019] +1", 'balanced'))
    slip = of(products_source='rhea', rhea_id='RHEA:10016', reaction='fumarate + NADH → succinate + NAD(+)')
    check('Rhea, a slip', (slip['reaction_balance'], slip['reaction_completed']), ('balanced except H+', ''))
    slip = of(products_source='rhea', rhea_id='RHEA:10080', reaction='fumarate → (S)-malate')
    check('Rhea, a slip, not filled in', (slip['reaction_balance'], slip['reaction_completed']), ('balanced except H2O', ''))

    # BRENDA and SABIO-RK, both as their curators typed them and read from the other side: what is filled in, from what,
    # and that it only adds to their line
    def both_ways(source, key, eq, want, made, done):
        for i in (0, 1) if source == 'brenda' else (0,):
            line, full = (' → '.join(x.split(' = ')[::-1 if i else 1]) for x in (eq, made or eq))
            w = dict(products_source=source, reaction=line, products=[{'name': 'as products.fill gives it'}], **key)
            got = of(**w)
            check(f'{source}, {line}', (got['reaction_balance'], got.get('reaction', line), got['reaction_completed'], got['reaction_as_written']),
                  (want, full, done, line if made else ''))
            check(f'{source}, {line}: its line', st.line_of(got['stoichiometry']), full.replace('1/2 ', '0.5 '))
            check(f'{source}, {line}: again', st.find({**w, **got}, t, b, s), got)
            check(f'{source}, {line}: counted from its IDs', st.counted(got['stoichiometry'], source, t) in ('', want), True)
            if made:
                check(f'{source}, {line}: what is new', (st.added(got['stoichiometry'], line), bool(st.DONE.fullmatch(done))),
                      (done.split(' from ')[0].split(' by ')[0], True))
                check(f'{source}, {line}: its products', [(x['name'], x.get('count', 1)) for x in got.get('products', [])[1:]],
                      [(x['name'], x['coefficient']) for x in got['stoichiometry'] if x['coefficient'] > 0][1:])
            else:
                check(f'{source}, {line}: its products', 'products' in got, False)

    for ec, eq, want, made, done in BRENDA:
        both_ways('brenda', {'brenda_ec': ec}, eq, want, made, done)
    for eid, _, eq, _, want, made, done in ENTRIES:
        both_ways('sabio', {'sabio_entry': eid}, eq, want, made, done)
    # the products as tools/products.py gives them, with what is filled in: a number, H+ after them
    got = of(products_source='brenda', brenda_ec='1.4.1.13', reaction='L-glutamate + NADP+ → L-glutamine + 2-oxoglutarate + NADPH', products=[
        {'name': 'L-glutamine', 'chebi': 'CHEBI:58359', 'smiles': 'A'}, {'name': '2-oxoglutarate', 'chebi': 'CHEBI:16810', 'smiles': 'B'},
        {'name': 'NADPH', 'chebi': 'CHEBI:57783', 'smiles': 'C'}])
    check('its products', got['products'], [{'name': 'L-glutamine', 'chebi': 'CHEBI:58359', 'smiles': 'A'}, {'name': '2-oxoglutarate', 'chebi': 'CHEBI:16810', 'smiles': 'B'},
                                           {'name': 'NADPH', 'chebi': 'CHEBI:57783', 'smiles': 'C'}, {'name': 'H+', 'chebi': H, 'smiles': '[H+]'}])
    check('its numbers', st.text(got['stoichiometry']), 'L-glutamate [CHEBI:29985] -2; NADP+ [CHEBI:58349] -1; L-glutamine [CHEBI:58359] +1; '
          f'2-oxoglutarate [CHEBI:16810] +1; NADPH [CHEBI:57783] +1; H+ [{H}] +1')
    check('a number among its products', of(products_source='brenda', brenda_ec='3.2.1.20', reaction='maltose + H2O → D-glucose', products=[
        {'name': 'D-glucose', 'chebi': 'CHEBI:4167', 'smiles': 'A'}])['products'], [{'name': 'D-glucose', 'chebi': 'CHEBI:4167', 'smiles': 'A', 'count': 2}])
    check('BRENDA, a number that is none', cell(products_source='brenda', brenda_ec='3.6.1.1', reaction='n GTP + H2O → n GDP + phosphate'),
          'GTP [CHEBI:37565] -n; H2O [CHEBI:15377] -1; GDP [CHEBI:58189] +n; phosphate [CHEBI:43474] +1')
    none = {'stoichiometry': [], 'reaction_balance': '', 'reaction_completed': '', 'reaction_as_written': ''}
    kept = [of(products_source='brenda', brenda_ec='9.9.9.9', reaction=' → '.join(sorted(x))) for x in st.MISNAMED]
    check('found, and none filled in: each MISNAMED', [(bool(x['stoichiometry']), x['reaction_balance'], x['reaction_completed'], st.counted(
        x['stoichiometry'], 'brenda', t)) for x in kept], [(True, 'not balanced', '', 'not balanced')] * len(kept))
    check('a line its source does not hold', of(products_source='brenda', brenda_ec='3.2.1.26', reaction='sucrose → D-fructose'), none)
    check('SABIO-RK, its numbers', cell(products_source='sabio', sabio_entry='502', reaction='2 Fumarate + 2 H2O → 2 (S)-Malate'),
          'Fumarate [CHEBI:29806] -2; H2O [CHEBI:15377] -2; (S)-Malate [CHEBI:15589] +2')
    check('no other compound\'s ID', cell(products_source='sabio', sabio_entry='506', reaction='Ethyl glutarate + H2O → Ethanol + Glutarate'),
          'Ethyl glutarate -1; H2O [CHEBI:15377] -1; Ethanol [CHEBI:16236] +1; Glutarate [CHEBI:30921] +1')
    check('nor as products.own_compound knows it', cell(products_source='sabio', sabio_entry='507', reaction='Tri-N-acetylchitotriose → '
          'Di-N-acetylchitotriose'), 'Tri-N-acetylchitotriose -1; Di-N-acetylchitotriose +1')
    # each compound's ID is its product's as tools/products.py publishes it (products.own_compound)
    for ec, eq in (('3.4.13.9', 'Met-Pro + H2O → Met + Pro'), ('3.4.24.75', 'pentaglycine + H2O → diglycine + triglycine')):
        made = [products.own_compound(products.bpart({'name': x, 'count': 1}, t), t)['chebi'] for x in eq.split(' → ')[1].split(' + ')]
        check(f'{eq}: its products\' IDs', [x['chebi'] for x in of(products_source='brenda', brenda_ec=ec, reaction=eq)['stoichiometry'][2:]], made)
        check(f'{eq}: they are free compounds', all(made) and not any('*' in products.chebi_names()[0][x][2] for x in made), True)
    # a hydrolase's test substrate from its own structure, its counter-ion aside (Leu-AMC as its hydrochloride)
    amc = dict(products_source='structure', reaction='Leu-AMC + H2O → L-leucine + 7-amino-4-methylcoumarin', substrate_chebi='',
               products=[{'name': 'L-leucine', 'chebi': 'CHEBI:57427', 'smiles': 'CC(C)CC(N)C(=O)O'},
                         {'name': '7-amino-4-methylcoumarin', 'chebi': 'CHEBI:51771', 'smiles': 'Cc1cc(=O)oc2cc(N)ccc12'}])
    leu = 'CC(C)CC(N)C(=O)Nc1ccc2c(C)cc(=O)oc2c1'
    for smiles in (leu, f'Cl.{leu}', f'[Na+].{leu}'):
        check(f'structure, {smiles}', (cell(**amc, smiles=smiles), of(**amc, smiles=smiles)['reaction_balance']), (
            'Leu-AMC -1; H2O [CHEBI:15377] -1; L-leucine [CHEBI:57427] +1; 7-amino-4-methylcoumarin [CHEBI:51771] +1', 'balanced except H+'))
    named = [st.find(dict(amc, smiles=leu, substrate_chebi=x), t, b, s)['stoichiometry'][0]['chebi'] for x in ('CHEBI:73586', '')]
    check('structure, its substrate with a ChEBI ID and without', named, ['CHEBI:73586', ''])
    ester = dict(products_source='structure', reaction='pNPA + H2O → acetate + 4-nitrophenol', substrate_chebi='', smiles='CC(=O)Oc1ccc(cc1)[N+](=O)[O-]',
                 products=[{'name': 'acetate', 'chebi': 'CHEBI:30089', 'smiles': 'CC(=O)O'}, {'name': '4-nitrophenol', 'chebi': 'CHEBI:57917', 'smiles': 'O=[N+]([O-])c1ccc(O)cc1'}])
    check('structure, counted from the ChEBI IDs it gives', of(**ester)['reaction_balance'], 'balanced except H+')
    check('structure, a piece cut off', of(**amc, smiles=f'CC(=O)O.{leu}')['reaction_balance'], 'not balanced')
    check('a record with no reaction', of(products_source='', reaction=''), none)
    # the numbers: whole, a fraction, none; the cell reads back at its last spaces
    check('signed', [st.signed(*x) for x in ((1, -1), (2, 1), ('1/2', -1), ('0.5', 1), ('n', -1), ('(n+1)', 1))], [-1, 2, -0.5, 0.5, '-n', '(n+1)'])
    items = [{'name': 'alpha-D-glucose 1-phosphate', 'chebi': 'CHEBI:58601', 'coefficient': -1}, {'name': 'compound 5', 'chebi': '', 'coefficient': 0.5},
             {'name': '(phosphate)n', 'chebi': '', 'coefficient': '-n'}, {'name': 'H2O', 'chebi': H2O, 'coefficient': '(n+1)'}]
    check('text', st.text(items), f'alpha-D-glucose 1-phosphate [CHEBI:58601] -1; compound 5 +0.5; (phosphate)n -n; H2O [{H2O}] +(n+1)')
    check('text, read back', [x.rsplit(' ', 1)[1] for x in st.text(items).split('; ')], ['-1', '+0.5', '-n', '+(n+1)'])
    check('text of nothing', st.text([]) + st.text(None), '')
    # and stands for its line, as recheck has it (a number, a compound or a side changed gives another line)
    check('line', st.line_of(items), 'alpha-D-glucose 1-phosphate + n (phosphate)n → 0.5 compound 5 + (n+1) H2O')
    # recheck's two tests: what a filled-in line has beyond its source's (H2O and H+ may be new, a number where none was
    # written; None where anything else differs), and the balance counted from the numbers and ChEBI IDs alone
    full = of(products_source='brenda', brenda_ec='1.4.1.13', reaction='L-glutamine + 2-oxoglutarate + NADPH → L-glutamate + NADP+')['stoichiometry']
    for line, want in (('L-glutamine + 2-oxoglutarate + NADPH → L-glutamate + NADP+', 'coefficients, H+'),
                       ('L-glutamine + 2-oxoglutarate + NADPH + H+ → L-glutamate + NADP+', 'coefficients'),
                       ('L-glutamine + 2-oxoglutarate + NADPH → 2 L-glutamate + NADP+', 'H+'), ('L-glutamine + 2-oxoglutarate + NADPH + H+ → 2 L-glutamate + NADP+', ''),
                       ('L-glutamine + 2-oxoglutarate + NADPH → 3 L-glutamate + NADP+', None),
                       ('L-glutamine + 2-oxoglutarate → L-glutamate + NADP+', None), ('2-oxoglutarate + L-glutamine + NADPH → L-glutamate + NADP+', None),
                       ('L-glutamine + 2-oxoglutarate + NADPH → L-glutamate + NADP+ + H2O', None), ('L-glutamate + NADP+ → L-glutamine + 2-oxoglutarate + NADPH', None),
                       ('L-glutamine + 2-oxoglutarate + NADPH', None)):
        check(f'added, {line}', st.added(full, line), want)
    two = of(products_source='brenda', brenda_ec='1.11.1.14', reaction='benzyl alcohol + H2O2 → benzaldehyde + H2O')['stoichiometry']
    check('added, a number for its H2O', st.added(two, 'benzyl alcohol + H2O2 → benzaldehyde + H2O'), 'H2O')
    for line, want in COUNTED.items():
        ec = next(x[0] for x in BRENDA if x[1] == line.replace(' → ', ' = '))
        check(f'counted, {line}', st.counted(of(products_source='brenda', brenda_ec=ec, reaction=line)['stoichiometry'], 'brenda', t), want)
    for name, n, want in (('L-glutamate', 1, 'coefficient missing or wrong'), ('L-glutamate', 9, 'coefficient missing or wrong'), ('H+', -7, 'balanced except H+'),
                          ('H+', 1, 'balanced except H+'), ('L-glutamate', 2, 'balanced')):
        check(f'counted, {n} for {name}', st.counted([{**x, 'coefficient': n if x['name'] == name else x['coefficient']} for x in full], 'brenda', t), want)
    for x, want in (('H+ from RHEA:16049', True), ('coefficients, H2O by balancing', True), ('coefficients, H2O, H+ from RHEA:1', True), ('H+', False),
                    ('', False), (' by balancing', False), ('H+, coefficients by balancing', False), ('H2O from RHEA:', False)):
        check(f'DONE, {x!r}', bool(st.DONE.fullmatch(x)), want)
    # what the site says beside a line: what was filled in, else what is wrong, else nothing (never for H+ alone)
    for done, said, want in (('H+ from RHEA:1', 'balanced', 'H+ added from RHEA:1'), ('coefficients, H2O by balancing', 'balanced except H+', 'coefficients, H2O added by balancing'),
                             ('', 'balanced except H2O', 'balanced except H2O'), ('', 'balanced except H+', ''), ('', 'balanced', ''), ('', 'not known', '')):
        check(f'mark, {done or said}', st.mark({'reaction_completed': done, 'reaction_balance': said}), want)
    check('mark of no reaction', st.mark({}), '')
    # one set of numbers, or none said
    part = lambda name, smiles: {'name': name, 'count': 1, 'chebi': '', 'smiles': smiles, 'sure': True}  # noqa: E731
    ethanol, ethanal, o2, h2o2, h2o = (part(*x) for x in (('ethanol', 'CCO'), ('ethanal', 'CC=O'), ('O2', 'O=O'), ('H2O2', 'OO'), ('H2O', 'O')))
    check('one balance', st.one_balance([ethanol, o2], [ethanal, h2o]), ([2, 1], [2, 2], 0))
    ha, a, hb, b_ = ({**part(x, x), 'chebi': x} for x in ('CC(=O)O', 'CC(=O)[O-]', 'CCC(=O)O', 'CCC(=O)[O-]'))  # as their IDs draw them
    check('one balance, H+ outside it', st.one_balance([ha], [a]), ([1], [1], 1))
    check('one balance, H2O outside it too', st.one_balance([ethanol, h2o2], [ethanal], tuple(st.FREE)), ([1, 1], [1], 2, 0))
    check('H2O it does not list', st.one_balance([ethanol, o2], [ethanal]), None)
    check('H2O it lists', st.one_balance([part('phenol', 'Oc1ccccc1'), o2], [part('catechol', 'Oc1ccccc1O'), h2o]), None)
    check('several balances', [st.one_balance([ethanol, o2], [ethanal, h2o2, h2o]), st.one_balance([ha, b_], [a, hb])], [None, None])
    check('no balance', st.one_balance([ethanol], [part('ethylamine', 'CCN')]), None)
    ring = lambda n: part(f'C{n}H{2 * n}', f"C1{'C' * (n - 2)}C1")  # noqa: E731
    check('one compound taken once', st.one_balance([ring(6)], [ring(3)]), ([1], [2], 0))
    check('an accident of the formulas', st.one_balance([ring(4)], [ring(3)]), None)  # 3 of one, 4 of the other
    check("a drawing: Rhea's, else ChEBI's, neither", [st.drawing(x, {'drawn': {LACTATE: 'X'}}) for x in (LACTATE, H2O, 'CHEBI:0')],
          ['X', products.chebi_names()[0][H2O][2], ''])
    check("Rhea's drawing first", st.compound({'name': 'lactate', 'count': 1, 'chebi': LACTATE, 'smiles': 'C'}, 'rhea', t)['smiles'], drawn[LACTATE])
    # an ID that neither Rhea nor ChEBI draws: SABIO-RK's own drawing, uncharged as one without an ID, and no surer
    own = st.compound({'name': 'propanoate', 'count': 1, 'chebi': 'CHEBI:0', 'smiles': 'CCC(O)=O'}, 'rhea', t)
    check('its own drawing beside an ID', (own['sure'], st.atoms(own)['H'], st.atoms(own)['q']), (False, 5, -1))
    check('a class is counted as its ID draws it', st.atoms({**own, 'smiles': '*CC(O)=O'})['q'], 0)
    check('a class is not one whole compound', [st.whole([st.compound(p, 'rhea', t)]) for p in t['reactions']['10012'][0] if '*' in p['smiles']], [False])
    check("a salt's drawing is not counted", st.compound({'name': 'sodium phosphate', 'count': 1}, 'brenda', t)['smiles'], '')
    # polymers have no formula to count; names that only look like one do
    for name, want in (('(phosphate)n', 1), ('RNAn+1', 1), ('amylose', 1), ('poly(A)', 1), ('DNA(n+1)', 1), ('dextran', 1), ('chitin', 1),
                       ('Pectate', 1), ('limit dextrin', 1), ('alpha-cyclodextrin', 0), ('spectinomycin', 0), ('22:4(n-6)', 0), ('polydatin', 0),
                       ('polyneuridine aldehyde', 0), ('chitobiose', 0), ('tRNA', 1), ('echinulin', 0), ('mannan', 1), ('mannanase', 0),
                       ('[GlcNAc-(1->4)-Mur2Ac(oyl-L-Ala-gamma-D-Glu-L-Lys-D-Ala-D-Ala)]n-diphosphoundecaprenol', 1),
                       ('[GlcNAc-(1->4)-Mur2Ac(oyl-L-Ala-gamma-D-Glu-L-Lys-D-Ala-D-Ala)]n+1-diphosphoundecaprenol', 1),
                       ('tri-n-butyl phosphate', 0), ('[4Fe-4S]n-butyl isocyanide', 1)):
        check(f'polymer: {name}', bool(st.POLYMER.search(name)), bool(want))
    # names that state their own H+
    for name, want in (('oleic acid', 1), ('acetoacetic acid ester', 1), ('NH3', 1), ('ammonia', 1), ('hydrogen sulfide', 1), ('HCl', 1), ('CN-', 1),
                       ('H2CO3', 1), ('Dihydrogen carbonate', 1), ('hydrogensulfite', 1), ('bisulfite', 1), ('HX', 1), ('carboxylic acids', 1), ('diethyl hydrogen phosphate', 1),
                       ('NH4+', 0), ('oleate', 0), ('H2O2', 0), ('HCO3-', 0), ('Hydrogencarbonate', 0), ('HS-', 0), ('placid', 0), ('hydrogen peroxide', 0),
                       ('hydrogen phosphate', 0), ('(R)-2-haloacid', 0), ('HOCl', 0), ('H2', 0), ('GSH', 0)):
        check(f'its own H+: {name}', bool(st.OWN_HYDRON.search(name)), bool(want))
    # every record's fields (catlog.py export): one list for one line, its own dict for each record
    rows = [dict(products_source='', reaction='')] + [dict(amc, smiles=leu) for _ in range(2)]
    st.fill(rows)
    check('fill', [(len(w['stoichiometry']), w['reaction_balance']) for w in rows], [(0, ''), (4, 'balanced except H+'), (4, 'balanced except H+')])
    # what carries them on: the export's CSV, the site's records (the earlier version's too, by the same rules), the record
    # page's mark and the file Browse's Reactions view reads (cloudflare/pages.py record_xrefs)
    import catlog
    import export_site
    try:
        import pages
    except ImportError:  # the website's own code is not in this repository: its two checks below are left out
        pages = None
    import site_release
    carried = ('stoichiometry', 'reaction_balance', 'reaction_completed', 'reaction_as_written')
    check('the CSV\'s columns', [x for x in carried if x not in catlog.FLAT], [])
    check('the site\'s fields', [(m.REACTION_FIELDS, m.REACTION_TABLE) for m in (site_release, export_site)], [(
        ('reaction', 'reaction_display', 'products_source', 'rhea_id', 'rhea_found_by', 'brenda_ec', 'brenda_found_by', 'sabio_entry', 'sabio_found_by',
         'reaction_license', 'products', *carried, 'products_reason'), ('reaction', 'products_source', 'rhea_id', 'reaction_completed'))] * 2)
    check('the README\'s field notes', [x for x in site_release.REACTION_FIELDS if x not in str(site_release.FIELDS)], [])
    d = Path(tempfile.mkdtemp())
    (d / 'base.jsonl').write_text(''.join(json.dumps({'pubmed_id': '1', 'ec_number': ec, 'substrate_name': n, 'smiles': smi}) + '\n' for ec, n, smi in (
        ('3.2.1.21', 'cellobiose', drawn[CELLOBIOSE]), ('3.2.1.21', 'casein', ''), ('3.2.1.20', 'maltose', drawn['CHEBI:17306']))))
    found = list(site_release.base_products(d / 'base.jsonl', d / 'out.json', t, b, s, lookups=d / 'lookups.json').values())
    check('an earlier record', (st.text(found[0].get('stoichiometry')), found[0].get('reaction_balance'), found[0].get('reaction_completed')), (
        f'D-cellobiose [{CELLOBIOSE}] -1; H2O [{H2O}] -1; beta-D-glucose [{GLC}] +2', 'balanced', None))
    check('an earlier record with no reaction', list(found[1]), ['products_reason'])
    check('an earlier record filled in', [found[2].get(k) for k in ('reaction', 'reaction_display', 'reaction_completed', 'reaction_as_written')] + [
        [x.get('count') for x in found[2].get('products') or []]],
        ['maltose + H2O → 2 D-glucose', 'maltose + H₂O → 2 D-glucose', 'coefficients from RHEA:10008', 'maltose + H2O → D-glucose', [2]])
    full = []
    for k, ec, line in (('a', '1.1.3.13', '1-hexanol + O2 + H2O → hexanal + H2O2'), ('b', '1.1.1.27', '(S)-lactate + NAD+ → pyruvate + NADH'),
                        ('c', '1.1.1.1', 'benzyl alcohol + NAD+ → benzaldehyde + NADH'), ('d', '3.1.3.41', '4-nitrophenyl phosphate → 4-nitrophenol + phosphate')):
        w = {'record_key': k, 'reaction': line, 'products_source': 'brenda', 'brenda_ec': ec, 'products': []}
        full.append({**w, **of(**w)})
    # the same lines from a source that writes them in full, and filled in otherwise
    full += [{**full[1], 'record_key': 'e', 'reaction_completed': '', 'reaction_as_written': ''},
             {**full[3], 'record_key': 'f', 'reaction_completed': 'H+ from RHEA:10032'}, {'record_key': 'g'}]
    with gzip.open(d / 'full.jsonl.gz', 'wt') as f:
        f.write(''.join(json.dumps(r) + '\n' for r in full))
    if pages:
        *_, reactions, lines = pages.record_xrefs(d, {'enriched_download': {'path': 'full.jsonl.gz'}})
        check('the record pages\' marks', {k: v[5] for k, v in reactions.items()}, {
            'a': 'balanced except H₂O', 'b': 'H⁺ added from RHEA:10000', 'c': '', 'd': 'H₂O, H⁺ added from RHEA:10032', 'e': '',
            'f': 'H⁺ added from RHEA:10032'})
        check('the Reactions view\'s file', lines, {r['reaction']: [st.text(r['stoichiometry']), r['reaction_balance'], done] for r, done in zip(full, (
            '', '', '', 'H2O, H+ from RHEA:10032'))})
    if not set(st.MARKED) < set(st.BALANCE) or {x[2] for x in BRENDA} | {x[4] for x in ENTRIES} != set(st.BALANCE):
        fails.append('BALANCE and MARKED: a word no case above holds')
    if fails:
        sys.exit('\n'.join(fails) + f'\n{len(fails)} failed')
    print(f'ok: {len(REACTIONS)} Rhea reactions, {len(BRENDA)} BRENDA equations both ways and {len(ENTRIES)} SABIO-RK entries, every case as expected')


if __name__ == '__main__':
    main()
