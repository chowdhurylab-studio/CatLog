"""tools/products.py: a record's products are the other side of the one Rhea reaction of its enzyme that holds its
substrate (and its cosubstrate), read from the side that holds it; none, with the reason, otherwise. Small Rhea tables
written here; ChEBI's names from sources/ref (python3 tools/ref_structures.py). Offline.
Usage: python3 tools/test_products.py"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import products  # noqa: E402
import site_release  # noqa: E402
import structures  # noqa: E402

DNTP, PPI, CYS, AMP = 'CHEBI:61560', 'CHEBI:33019', 'CHEBI:35235', 'CHEBI:456215'
ARYL_DIALKYL, DIALKYL, ARYL_OH = 'CHEBI:58989', 'CHEBI:59143', 'CHEBI:33853'
LACTATE, PYRUVATE, NAD, NADH, NADP, NADPH, H = 'CHEBI:16651', 'CHEBI:15361', 'CHEBI:57540', 'CHEBI:57945', 'CHEBI:58349', 'CHEBI:57783', 'CHEBI:15378'
GLC6P_A, FRU6P_B, ATP, ADP = 'CHEBI:58225', 'CHEBI:57634', 'CHEBI:30616', 'CHEBI:456216'
ALA_L, ALA_D, SUCC, FUM, Q, QH2 = 'CHEBI:57972', 'CHEBI:57416', 'CHEBI:30031', 'CHEBI:29806', 'CHEBI:132124', 'CHEBI:24646'
SMILES = {LACTATE: 'C[C@H](O)C([O-])=O', PYRUVATE: 'CC(=O)C([O-])=O', H: '[H+]', ATP: 'Nc1ncnc2n(cnc12)[C@@H]1O[C@H](COP([O-])(=O)OP([O-])(=O)OP([O-])([O-])=O)[C@@H](O)[C@H]1O',
          ADP: 'Nc1ncnc2n(cnc12)[C@@H]1O[C@H](COP([O-])(=O)OP([O-])([O-])=O)[C@@H](O)[C@H]1O',
          GLC6P_A: 'O[C@H]1O[C@H](COP([O-])([O-])=O)[C@@H](O)[C@H](O)[C@H]1O', FRU6P_B: 'OC[C@@]1(O)O[C@H](COP([O-])([O-])=O)[C@@H](O)[C@@H]1O',
          ALA_L: 'C[C@H]([NH3+])C([O-])=O', ALA_D: 'C[C@@H]([NH3+])C([O-])=O', SUCC: '[O-]C(=O)CCC([O-])=O', FUM: '[O-]C(=O)/C=C/C([O-])=O',
          Q: '*C1=C(*)C(=O)C(*)=C(*)C1=O', QH2: '*c1c(*)c(O)c(*)c(*)c1O',
          DNTP: '*[C@H]1C[C@H](O)[C@@H](COP(=O)([O-])OP(=O)([O-])OP(=O)([O-])[O-])O1', PPI: 'O=P([O-])([O-])OP(=O)([O-])O',
          CYS: 'N[C@@H](CS)C(=O)O', AMP: 'Nc1ncnc2n(cnc12)[C@@H]1O[C@H](COP([O-])([O-])=O)[C@@H](O)[C@H]1O',
          ARYL_DIALKYL: '*OP(=O)(O*)Oc1ccccc1*', DIALKYL: '*OP(=O)([O-])O*', ARYL_OH: '*c1ccccc1O'}
GLCNAC1P, UTP, UDPGLCNAC = 'CHEBI:57776', 'CHEBI:46398', 'CHEBI:57705'  # Rhea's drawings, amides drawn as amides
HCO3 = 'CHEBI:17544'  # hydrogencarbonate, of carbonic anhydrase's reaction
MN2, MN3, H2O2 = 'CHEBI:29035', 'CHEBI:29041', 'CHEBI:16240'  # of manganese peroxidase's reaction
SMILES.update({HCO3: 'OC([O-])=O', MN2: '[Mn+2]', MN3: '[Mn+3]', H2O2: 'OO'})
SMILES.update({GLCNAC1P: 'CC(=O)N[C@H]1[C@@H](OP(=O)([O-])[O-])O[C@H](CO)[C@@H](O)[C@@H]1O',
               UTP: 'O=c1ccn([C@@H]2O[C@H](COP(=O)([O-])OP(=O)([O-])OP(=O)([O-])[O-])[C@@H](O)[C@H]2O)c(=O)[nH]1',
               UDPGLCNAC: 'CC(=O)N[C@H]1[C@@H](OP(=O)([O-])OP(=O)([O-])OC[C@H]2O[C@@H](n3ccc(=O)[nH]c3=O)[C@H](O)[C@@H]2O)'
                          'O[C@H](CO)[C@@H](O)[C@@H]1O'})
COA = ('CC(C)(COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-])[C@@H](O)C(=O)NCCC(=O)'
       'NCCS')  # coenzyme A, its thiol last: COA + an acyl group is the thioester
QUINATE, FERULOYL_COA, FQA_4, COASH = 'CHEBI:29751', 'CHEBI:87305', 'CHEBI:60078', 'CHEBI:57287'
SMILES.update({QUINATE: 'O=C([O-])[C@]1(O)C[C@@H](O)[C@@H](O)[C@H](O)C1', FERULOYL_COA: COA + 'C(=O)/C=C/c1ccc(O)c(OC)c1', COASH: COA,
               FQA_4: 'COc1cc(/C=C/C(=O)O[C@H]2[C@H](O)C[C@](O)(C(=O)[O-])C[C@H]2O)ccc1O'})
COUMAROYL_E, COUMAROYL, MALONYL = 'CHEBI:85008', 'CHEBI:57355', 'CHEBI:57384'  # as Rhea draws them: (E), and without E/Z
CHALCONE, BENZALACETONE, CO2, FORMATE = 'CHEBI:15413', 'CHEBI:68636', 'CHEBI:16526', 'CHEBI:15740'
SMILES.update({COUMAROYL_E: COA + 'C(=O)/C=C/c1ccc(O)cc1', COUMAROYL: COA + 'C(=O)C=Cc1ccc(O)cc1', MALONYL: COA + 'C(=O)CC(=O)[O-]',
               CHALCONE: 'O=C(/C=C/c1ccc(O)cc1)c1c(O)cc(O)cc1O', BENZALACETONE: 'CC(=O)C=Cc1ccc(O)cc1', CO2: 'O=C=O',
               FORMATE: 'O=C[O-]'})
ANTHOCYANIDIN_GLC, ANTHOCYANIDIN_ACYL = 'CHEBI:16307', 'CHEBI:71505'  # classes, drawn with '*'
SMILES.update({ANTHOCYANIDIN_GLC: '*c1cc(-c2[o+]c3cc(O)cc(O)c3cc2O[C@@H]2O[C@H](CO)[C@@H](O)[C@H](O)[C@H]2O)cc([1*])c1O', ANTHOCYANIDIN_ACYL:
               '*c1cc(-c2[o+]c3cc(O)cc([O-])c3cc2O[C@@H]2O[C@H](COC(=O)C=Cc3ccc(O)cc3)[C@@H](O)[C@H](O)[C@H]2O)cc(*)c1O'})
NAMES = {ANTHOCYANIDIN_GLC: 'an anthocyanidin 3-O-beta-D-glucoside',
         ANTHOCYANIDIN_ACYL: 'an anthocyanidin 3-O-[6-O-(4-hydroxycinnamoyl)-beta-D-glucoside]',
         COUMAROYL_E: '(E)-4-coumaroyl-CoA', COUMAROYL: '4-coumaroyl-CoA', MALONYL: 'malonyl-CoA', CO2: 'CO2', FORMATE: 'formate',
         CHALCONE: "2',4,4',6'-tetrahydroxychalcone", BENZALACETONE: '4-hydroxybenzalacetone', QUINATE: 'L-quinate', FERULOYL_COA: '(E)-feruloyl-CoA', FQA_4: '4-O-feruloyl-D-quinate', COASH: 'CoA',
         LACTATE: '(S)-lactate', PYRUVATE: 'pyruvate', NAD: 'NAD(+)', NADH: 'NADH', NADP: 'NADP(+)', NADPH: 'NADPH', H: 'H(+)',
         GLC6P_A: 'alpha-D-glucose 6-phosphate', FRU6P_B: 'beta-D-fructose 6-phosphate', ATP: 'ATP', ADP: 'ADP',
         ALA_L: 'L-alanine', ALA_D: 'D-alanine', SUCC: 'succinate', FUM: 'fumarate', Q: 'a quinone', QH2: 'a quinol',
         DNTP: "a 2'-deoxyribonucleoside 5'-triphosphate", PPI: 'diphosphate', CYS: 'L-cysteine', AMP: 'AMP',
         ARYL_DIALKYL: 'an aryl dialkyl phosphate', DIALKYL: 'a dialkyl phosphate', ARYL_OH: 'an aryl alcohol',
         GLCNAC1P: 'N-acetyl-alpha-D-glucosamine 1-phosphate', UTP: 'UTP', UDPGLCNAC: 'UDP-N-acetyl-alpha-D-glucosamine',
         HCO3: 'hydrogencarbonate', MN2: 'Mn(2+)', MN3: 'Mn(3+)', H2O2: 'H2O2'}
REACTIONS = [  # id, equation, ChEBI IDs in its order, EC
    ('10000', '(S)-lactate + NAD(+) = pyruvate + NADH + H(+)', [LACTATE, NAD, PYRUVATE, NADH, H], '1.1.1.27'),
    ('10004', '(S)-lactate + NADP(+) = pyruvate + NADPH + H(+)', [LACTATE, NADP, PYRUVATE, NADPH, H], '1.1.1.27'),
    ('10008', 'alpha-D-glucose 6-phosphate = beta-D-fructose 6-phosphate', [GLC6P_A, FRU6P_B], '5.3.1.9'),
    ('10012', 'L-alanine = D-alanine', [ALA_L, ALA_D], '5.1.1.1'),
    ('10016', 'succinate + a quinone = fumarate + a quinol', [SUCC, Q, FUM, QH2], '1.3.5.1'),
    ('10020', '(S)-lactate + 2 Fe(III)-[cytochrome c] = pyruvate + 2 Fe(II)-[cytochrome c] + 2 H(+)',
     [LACTATE, 'CHEBI:29034', PYRUVATE, 'CHEBI:29033', H], '1.1.2.3'),
    ('15021', 'L-quinate + (E)-feruloyl-CoA = 4-O-feruloyl-D-quinate + CoA', [QUINATE, FERULOYL_COA, FQA_4, COASH], '2.3.1.99'),
    ('11128', "(E)-4-coumaroyl-CoA + 3 malonyl-CoA + 3 H(+) = 2',4,4',6'-tetrahydroxychalcone + 3 CO2 + 4 CoA",
     [COUMAROYL_E, MALONYL, H, CHALCONE, CO2, COASH], '2.3.1.74'),
    ('34483', '4-coumaroyl-CoA + malonyl-CoA + H2O + H(+) = 4-hydroxybenzalacetone + 2 CO2 + 2 CoA',
     [COUMAROYL, MALONYL, 'CHEBI:15377', H, BENZALACETONE, CO2, COASH], '2.3.1.212'),
    ('35411', 'an anthocyanidin 3-O-beta-D-glucoside + (E)-4-coumaroyl-CoA = '
              'an anthocyanidin 3-O-[6-O-(4-hydroxycinnamoyl)-beta-D-glucoside] + CoA + H(+)',
     [ANTHOCYANIDIN_GLC, COUMAROYL_E, ANTHOCYANIDIN_ACYL, COASH, H], '2.3.1.215'),
    ('10024', 'beta-D-fructose 6-phosphate + ATP = beta-D-fructose 1,6-bisphosphate + ADP + H(+)',
     [FRU6P_B, ATP, 'CHEBI:32966', ADP, H], '2.7.1.11'),
    ('22508', "DNA(n) + a 2'-deoxyribonucleoside 5'-triphosphate = DNA(n+1) + diphosphate", [DNTP, PPI], '2.7.7.7'),
    ('10030', 'an aryl dialkyl phosphate + H2O = a dialkyl phosphate + an aryl alcohol + H(+)',
     [ARYL_DIALKYL, 'CHEBI:15377', DIALKYL, ARYL_OH, H], '3.1.8.1'),
    ('10034', 'tRNA(Cys) + L-cysteine + ATP = L-cysteinyl-tRNA(Cys) + AMP + diphosphate', [CYS, ATP, AMP, PPI], '6.1.1.16'),
    ('13509', 'N-acetyl-alpha-D-glucosamine 1-phosphate + UTP + H(+) = UDP-N-acetyl-alpha-D-glucosamine + diphosphate',
     [GLCNAC1P, UTP, H, UDPGLCNAC, PPI], '2.7.7.23'),
    ('15985', 'formate + NAD(+) = CO2 + NADH', [FORMATE, NAD, CO2, NADH], '1.17.1.9'),
    ('10748', 'hydrogencarbonate + H(+) = CO2 + H2O', [HCO3, H, CO2, 'CHEBI:15377'], '4.2.1.1'),
    ('22776', '2 Mn(2+) + H2O2 + 2 H(+) = 2 Mn(3+) + 2 H2O', [MN2, H2O2, H, MN3, 'CHEBI:15377'], '1.11.1.13'),
]


def tables(moved=''):
    d = Path(tempfile.mkdtemp())
    if moved:  # the old EC numbers' table (products.build_moved), which this test's folder has only when given
        (d / products.EC_MOVED.name).write_text(moved)
    (d / 'rhea_participants.tsv').write_text('Reaction identifier\tEquation\tChEBI identifier\tEC number\n' + ''.join(
        f"RHEA:{r}\t{eq}\t{';'.join(ids)}\tEC:{ec}\n" for r, eq, ids, ec in REACTIONS))
    (d / 'rhea2ec.tsv').write_text('RHEA_ID\tDIRECTION\tMASTER_ID\tID\n')
    (d / 'rhea2uniprot_sprot.tsv').write_text('RHEA_ID\tDIRECTION\tMASTER_ID\tID\n' + ''.join(
        f'{r}\tUN\t{r}\t{acc}\n' for r, acc in (('10000', 'P00338'), ('11128', 'Q9AU11'), ('11128', 'B0LDU5'), ('34483', 'B0LDU5'))))
    (d / 'rhea-chebi-smiles.tsv').write_text(''.join(f'{a}\t{s}\n' for a, s in SMILES.items()))
    names = {**NAMES, 'CHEBI:32966': 'beta-D-fructose 1,6-bisphosphate', 'CHEBI:29034': 'iron(3+)', 'CHEBI:29033': 'iron(2+)',
             'CHEBI:15377': 'H2O', 'CHEBI:57692': 'FAD', 'CHEBI:58032': 'anhydrotetracycline'}
    (d / 'chebiId_name.tsv').write_text(''.join(f'{a}\t{n}\n' for a, n in names.items()))
    (d / 'chebi_pH7_3_mapping.tsv').write_text('CHEBI\tCHEBI_PH7_3\tORIGIN\n422\t16651\tcomputation\n')  # (S)-lactic acid
    (d / 'chebi_conj.tsv').write_text('chebi_a\tchebi_b\twhy\n')
    return products.tables(d)


PENICILLOATE = '[(2R)-2-amino-2-(4-hydroxyphenyl)acetyl]amino'  # of amoxicillin, in its BRENDA names
BRENDA = [  # EC, equation (as build_brenda writes it), the papers its entries cite, BRENDA's reversibility mark
    ('3.2.1.26', 'sucrose + H2O = D-fructose + D-glucose', '1 2', ''),
    ('3.2.1.26', 'raffinose + H2O = D-fructose + melibiose', '3', ''),
    ('3.2.1.26', 'raffinose + H2O = alpha-D-galactose + sucrose', '4', 'ir'),
    ('3.2.1.26', 'maltose + H2O = ?', '1', ''),
    ('6.3.2.9', 'ATP + UDP-N-acetyl-alpha-D-muramoyl-L-alanine + D-glutamate = ADP + phosphate + '
                'UDP-N-acetyl-alpha-D-muramoyl-L-alanyl-D-glutamate', '27', ''),  # ChEBI draws its compound as an imidic acid
    ('3.4.21.62', 'N-succinyl-Ala-Ala-Pro-Phe-4-nitroanilide + H2O = N-succinyl-Ala-Ala-Pro-Phe + 4-nitroaniline', '5', ''),
    ('1.1.1.27', '(S)-lactate + NAD+ = pyruvate + NADH + H+', '9', 'r'),
    ('2.3.1.99', 'feruloyl-CoA + quinate = CoA + 3-O-feruloylquinate', '36305861', 'r'),  # its paper's own entry
    ('2.3.1.215', 'malvidin 3-O-beta-D-glucoside + coumaroyl-CoA = CoA + malvidin 3-O-(6-O-coumaroyl)-beta-D-glucoside',
     '26395841', ''),
    ('1.11.1.16', '2 2,6-dimethoxyphenol + H2O2 = coerulignone + 2 H2O', '6', ''),
    ('4.1.2.13', 'D-fructose 1,6-bisphosphate = glycerone phosphate + D-glyceraldehyde 3-phosphate', '8', 'r'),
    ('3.4.24.27', 'Gly-Phe-Leu + H2O = Phe-Leu + Gly-Phe + Gly + Leu', '10', ''),
    ('1.1.99.1', 'cyclohexanol + ferricyanide = cyclohexanal + ferrocyanide', '10', ''),
    ('1.1.99.1', 'UDP-galactose + phloretin = UDP + 3\'-', '10', ''),
    ('1.1.3.47', '5-hydroxymethylfurfural + O2 = 5-hydroxymethylfuran-2-carbaldehyde + H2O2', '8', ''),
    ('3.1.1.1', '4-nitrophenyl-butanoat + H2O = 4-nitrophenol + butanoate', '12', ''),
    ('3.2.1.21', 'cellobiose + H2O = 2 beta-D-glucose', '13', ''),
    ('3.2.1.21', 'cellobiose + H2O = 2 D-glucose', '14', ''),
    ('3.2.1.21', 'cellobiose + H2O = D-glucose + D-galactose', '15', ''),
    ('3.2.1.23', 'lactose + H2O = D-galactose + D-glucose', '16', ''),
    ('2.7.1.300', 'ATP + glycerol = ADP + sn-glycerol 3-phosphate', '21', ''),
    # one reaction in two entries of one paper (4321764's): ChEBI draws its '(R)-mevalonate', not its 'mevalonate'
    ('1.1.1.88', '(R)-mevalonate + CoA + 2 NAD+ = (S)-3-hydroxy-3-methylglutaryl-CoA + 2 NADH + 2 H+', '60', 'r'),
    ('1.1.1.88', '3-hydroxy-3-methylglutaryl-CoA + NADH + H+ = mevalonate + CoA + NAD+', '60', 'r'),
    # one reaction in two entries, the one ChEBI draws every product of and one naming 'sorbitol', which it does not draw
    ('1.1.1.21', 'D-glucose + NADPH + H+ = D-sorbitol + NADP+', '61', 'r'),
    ('1.1.1.21', 'D-glucose + NADPH + H+ = sorbitol + NADP+', '61', 'r'),
    # one reaction in two entries of one paper (16233615's), the drawn one leaving out the configuration the other states
    ('1.1.1.1', '2-pentanol + NAD+ = 2-pentanone + NADH + H+', '62', 'r'),
    ('1.1.1.1', '2-pentanone + NADH + H+ = (S)-2-pentanol + NAD+', '62', ''),
    # the same where the drawn one has stereo of its own: CoA's centres, but the double bond left open
    ('1.2.1.44', '(E)-cinnamaldehyde + CoA + NADP+ = cinnamoyl-CoA + NADPH + H+', '63', ''),
    ('1.2.1.44', '(E)-cinnamaldehyde + CoA + NADP+ = trans-cinnamoyl-CoA + NADPH + H+', '63', ''),
    # the same where the drawn one leaves the anomer out but prints a configuration ('D-') of its own
    ('5.4.2.300', 'N-acetyl-alpha-D-glucosamine 1-phosphate = N-acetyl-D-glucosamine 6-phosphate', '64', 'r'),
    ('5.4.2.300', 'N-acetyl-alpha-D-glucosamine 1-phosphate = N-acetyl-alpha-D-glucosamine 6-phosphate', '64', 'r'),
    # one reaction in two entries of one paper (7669808), the drawn one another EC number's and without the H+
    ('1.4.1.23', 'L-leucine + H2O + NAD+ = 2-oxoisohexanoate + NH3 + NADH + H+', '65', 'r'),
    ('1.4.1.8', 'L-leucine + H2O + NAD+ = 2-oxoisocaproate + NADH + NH3', '65', 'r'),
    # one reaction of one EC number, the drawn entries of the racemate and of a name neither ChEBI nor OPSIN reads
    ('1.4.3.2', 'L-asparagine + H2O + O2 = alpha-ketosuccinamic acid + NH3 + H2O2', '66', 'r'),
    ('1.4.3.2', 'DL-asparagine + H2O + O2 = 2-oxosuccinamic acid + NH3 + H2O2', '67', ''),
    ('1.4.3.2', 'L-Asn + H2O + O2 = 2-oxosuccinamic acid + NH3 + H2O2', '68', ''),
    # the drawn one states more, a centre the other leaves open
    ('3.5.2.6', f'amoxicillin + H2O = (2R,4S)-2-[(R)-{{{PENICILLOATE}}}(carboxy)methyl]-5,5-dimethyl-1,3-thiazolidine-4-carboxylic acid', '69', ''),
    ('3.5.2.6', f'amoxicillin + H2O = (2R,4S)-2-[[{PENICILLOATE}](carboxy)methyl]-5,5-dimethyl-1,3-thiazolidine-4-carboxylic acid', '69', ''),
    # one compound read as two tautomers, of one InChIKey
    ('2.5.1.152', "S-adenosyl-L-methionine + D-histidine = N-[(3S)-3-amino-3-carboxypropyl]-D-histidine + S-methyl-5'-thioadenosine", '70', ''),
    ('2.5.1.152', "S-adenosyl-L-methionine + D-histidine = S-methyl-5'-thioadenosine + "
                  '(2S)-2-amino-4-[[(1R)-1-carboxy-2-(1H-imidazol-4-yl)ethyl]amino]butanoate', '70', ''),
    ('1.5.1.37', 'FAD + NADH + H+ = FADH2 + NAD+', '24', ''),
    ('1.14.13.38', 'anhydrotetracycline + NADPH + H+ + O2 = 5a,11a-dehydrotetracycline + NADP+ + H2O', '25', ''),
    # BRENDA's own spellings of a cosubstrate: a dye with its state, an amino acid by its code, either cofactor
    ('1.3.99.301', 'succinate + oxidized 2,6-dichlorophenolindophenol = fumarate + reduced 2,6-dichlorophenolindophenol', '72', ''),
    ('2.6.1.301', 'L-Ala + 2-oxoglutarate = pyruvate + L-glutamate', '73', ''),
    ('1.1.1.301', '(S)-lactate + NAD(P)+ = pyruvate + NAD(P)H + H+', '74', ''),
    # a dye's state (glycolate oxidase's line, which a glyoxylate record named with 'DCIP' must not read backwards) and a
    # dye written on both sides in one state, BRENDA's slip
    ('1.1.3.301', 'glycolate + 2,6-dichlorophenolindophenol = glyoxylate + reduced 2,6-dichlorophenolindophenol', '76', ''),
    ('1.1.99.301', 'D-glucose + ferricenium ion = D-glucono-1,5-lactone + ferrocenium ion', '77', ''),
    # a phenol's oxidation by manganese peroxidase, as BRENDA writes it without the Mn2+ that is its substrate
    ('1.11.1.13', 'guaiacol + H2O2 = tetraguaiacol + H2O', '79', ''),
]
OPSIN = {'4-nitrophenyl-butanoat': 'CCCC(=O)Oc1ccc([N+](=O)[O-])cc1',  # what OPSIN reads the names as, for the test
         '(S)-2-pentanol': 'CCC[C@H](C)O',
         'trans-cinnamoyl-CoA': 'O=C(/C=C/c1ccccc1)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O'
                                '[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O',
         'N-acetyl-alpha-D-glucosamine 6-phosphate': 'CC(=O)N[C@@H]1[C@@H](O)[C@H](O)[C@@H](COP(=O)(O)O)O[C@@H]1O',
         '2-oxoisohexanoate': 'CC(C)CC(=O)C(=O)O', 'alpha-ketosuccinamic acid': 'NC(=O)CC(=O)C(=O)O',
         f'(2R,4S)-2-[[{PENICILLOATE}](carboxy)methyl]-5,5-dimethyl-1,3-thiazolidine-4-carboxylic acid':
             'CC1(C)S[C@H](C(NC(=O)[C@H](N)c2ccc(O)cc2)C(=O)O)N[C@H]1C(=O)O',
         '(2S)-2-amino-4-[[(1R)-1-carboxy-2-(1H-imidazol-4-yl)ethyl]amino]butanoate':
             'N[C@@H](CCN[C@H](Cc1c[nH]cn1)C(=O)O)C(=O)O'}


def brenda_table():
    d = Path(tempfile.mkdtemp())
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n' + ''.join(
        f'{ec}\t{eq}\t{pm}\t{rev}\n' for ec, eq, pm, rev in BRENDA))
    b = products.brenda(d / 'brenda_reactions.tsv')
    b['opsin'] = dict(OPSIN)  # no Java in the test: OPSIN's readings given
    return b


SABIO_COMPOUNDS = [  # compound_id, name, SMILES (as SABIO-RK draws it: often without stereo), its ChEBI IDs
    ('40', 'H2O', '[H]O[H]', '15377'), ('39', 'H+', '[H]', '15378'), ('7', 'Unknown', '', ''),
    ('100', 'Fumarate', 'OC(=O)C=CC(O)=O', '18012 29806'), ('101', '(S)-Malate', 'OC(CC(O)=O)C(O)=O', '30797 15589'),
    ('102', 'L-Alanine', 'CC(N)C(O)=O', '16977'), ('103', 'D-Alanine', 'CC(N)C(O)=O', '15570'),
    ('104', 'NAD+', '', '15846'), ('105', 'NADH', '', '16908'), ('106', 'Oxaloacetate', 'OC(=O)CC(=O)C(O)=O', '30744 16452'),
    ('107', 'Sucrose', 'OCC1OC(CO)(OC2OC(CO)C(O)C(O)C2O)C(O)C1O', '17992'), ('108', 'Phosphate', 'OP(O)(O)=O', '26078 43474'),
    ('109', 'alpha-D-Glucose 1-phosphate', 'OCC1OC(OP(O)(O)=O)C(O)C(O)C1O', '29042'),
    ('110', 'D-Fructose', 'OCC1(O)OCC(O)C(O)C1O', '37721'), ('111', 'D-Glucose', 'OCC1OC(O)C(O)C(O)C1O', '4167'),
    ('112', 'Acceptor', '', ''), ('113', 'Reduced acceptor', '', ''), ('114', 'Succinate', 'OC(=O)CCC(O)=O', ''),
    ('115', 'Fumaric acid', 'OC(=O)/C=C/C(O)=O', '18012'),
    ('116', '(S)-Lactate', 'CC(O)C(O)=O', '422 16651'), ('117', 'Pyruvate', 'CC(=O)C(O)=O', '15361'),
    ('118', '4-Nitrophenyl butanoate', 'CCCC(=O)Oc1ccc(cc1)[N+](=O)[O-]', ''), ('119', 'Butanoate', 'CCCC(O)=O', ''),
    ('120', '4-Nitrophenol', 'Oc1ccc(cc1)[N+](=O)[O-]', '57917'),
    ('121', '(S)-Malate', 'OC(CC(O)=O)C(O)=O', '17992 30797'),  # annotated with sucrose's ChEBI ID first: another compound
    ('122', 'Fumarate', 'OC(=O)/C=C/C(O)=O', '18300'),  # drawn trans, annotated with maleic acid's ID
    ('131', 'Fumarate', 'OC(=O)/C=C/C(O)=O', '18012'),
    ('132', 'Fumarate', '', '18300 18012'),  # not drawn, annotated with both isomers' IDs
    ('123', 'Glycerone phosphate', 'OCC(=O)COP(O)(O)=O', '16108'), ('124', 'NAD+', '', '15846'),
    ('125', 'sn-Glycerol 3-phosphate', 'OCC(O)COP(O)(O)=O', '15978'), ('126', 'Glycerol', 'OCC(O)CO', '17754'),
    ('127', 'D-Fructose 6-phosphate', '', '57634'), ('128', 'ADP', '', '456216'),
    ('129', 'D-Fructose 1,6-bisphosphate', '', '32966'), ('130', 'ATP', '', '30616'),
    # drawn as RDKit reads SABIO-RK's InChIs: amides as imidic acids
    ('133', 'N-Acetyl-D-glucosamine 1-phosphate', 'CC(O)=N[C@H]1[C@@H](OP(O)(O)=O)O[C@H](CO)[C@@H](O)[C@@H]1O', ''),
    ('134', 'UDP-N-acetyl-D-glucosamine',
     'CC(O)=N[C@H]1[C@@H](OP(O)(=O)OP(O)(=O)OC[C@H]2O[C@@H](n3ccc(=O)[nH]c3=O)[C@H](O)[C@@H]2O)O[C@H](CO)[C@@H](O)[C@@H]1O', ''),
    ('135', 'UTP', '', '46398'), ('136', 'Diphosphate', 'OP(O)(=O)OP(O)(O)=O', '')]
SABIO_ENTRIES = [  # entry ID, PMID, EC, UniProt accessions, equation, [(role, compound ID, count)], transport
    ('501', '40', '4.2.1.2', ['P10001'], 'Fumarate + H2O = (S)-Malate', [('Substrate', '100', '1'), ('Substrate', '40', '1'),
                                                                          ('Product', '101', '1')], False),
    ('502', '40', '4.2.1.2', ['P10001'], 'Fumaric acid + H2O = (S)-Malate', [('Substrate', '115', '1'), ('Substrate', '40', '1'),
                                                                              ('Product', '101', '1')], False),
    ('503', '41', '1.3.99.1', [], 'Succinate + Acceptor = Fumarate + Reduced acceptor', [
        ('Substrate', '114', '1'), ('Substrate', '112', '1'), ('Product', '100', '1'), ('Product', '113', '1')], False),
    ('504', '41', '5.1.1.10', [], 'L-Alanine = D-Alanine', [('Substrate', '102', '1'), ('Product', '103', '1')], False),
    ('505', '41', '4.2.1.2', [], 'Fumarate + H2O = n (S)-Malate', [('Substrate', '100', '1'), ('Substrate', '40', '1'),
                                                                      ('Product', '101', 'n')], False),
    ('506', '42', '1.1.1.37', [], '(S)-Malate + NAD+ = Oxaloacetate + NADH + H+', [
        ('Substrate', '101', '1'), ('Substrate', '104', '1'), ('Product', '106', '1'), ('Product', '105', '1'),
        ('Product', '39', '1')], False),
    ('507', '43', '2.4.1.7', [], 'Sucrose + Phosphate = alpha-D-Glucose 1-phosphate + D-Fructose', [
        ('Substrate', '107', '1'), ('Substrate', '108', '1'), ('Product', '109', '1'), ('Product', '110', '1')], False),
    ('508', '43', '2.4.1.7', [], 'Sucrose + H2O = D-Glucose + D-Fructose', [
        ('Substrate', '107', '1'), ('Substrate', '40', '1'), ('Product', '111', '1'), ('Product', '110', '1')], False),
    ('509', '44', '4.2.1.2', [], 'Fumarate + H2O = (S)-Malate', [('Substrate', '100', '1'), ('Substrate', '40', '1'),
                                                                  ('Product', '101', '1')], True),
    ('510', '45', '4.2.1.2', [], '(S)-Malate = Fumarate + H2O', [('Substrate', '101', '1'), ('Product', '100', '1'),
                                                                  ('Product', '40', '1')], False),
    ('511', '46', '4.2.1', [], 'Fumarate + H2O = (S)-Malate', [('Substrate', '100', '1'), ('Substrate', '40', '1'),
                                                                ('Product', '101', '1')], False),
    ('512', '9', '1.1.1.27', ['P00338'], '(S)-Lactate + NAD+ = Pyruvate + NADH', [
        ('Substrate', '116', '1'), ('Substrate', '104', '1'), ('Product', '117', '1'), ('Product', '105', '1')], False),
    ('513', '30', '3.1.1.1', [], '4-Nitrophenyl butanoate + H2O = Butanoate + 4-Nitrophenol', [
        ('Substrate', '118', '1'), ('Substrate', '40', '1'), ('Product', '119', '1'), ('Product', '120', '1')], False),
    ('514', '47', '4.2.1.2', [], 'Fumarate + H2O = (S)-Malate + Succinate', [  # more carbon out than in
        ('Substrate', '100', '1'), ('Substrate', '40', '1'), ('Product', '101', '1'), ('Product', '114', '1')], False),
    ('515', '48', '4.2.1.2', [], 'Fumarate + H2O = (S)-Malate', [('Substrate', '100', '1'), ('Substrate', '40', '1'),
                                                                  ('Product', '121', '1')], False),
    ('516', '48', '4.2.1.2', [], '(S)-Malate = Fumarate + H2O', [('Substrate', '121', '1'), ('Product', '100', '1'),
                                                                  ('Product', '40', '1')], False),
    ('517', '49', '3.4.22.n14', [], 'Fumarate + H2O = (S)-Malate', [('Substrate', '100', '1'), ('Substrate', '40', '1'),
                                                                     ('Product', '101', '1')], False),
    ('518', '53', '4.2.1.2', [], 'Fumarate + H2O = (S)-Malate', [('Substrate', '122', '1'), ('Substrate', '40', '1'),
                                                                  ('Product', '101', '1')], False),
    # the lumped step of a model: two EC numbers in one field, and a bare class digit
    ('519', '54', 'Complex 1.1.1.8/3.1.3.21', [], 'Glycerone phosphate + NADH = NAD+ + Glycerol', [
        ('Substrate', '123', '1'), ('Substrate', '105', '1'), ('Product', '124', '1'), ('Product', '126', '1')], False),
    ('520', '54', '1.1.1.8', [], 'Glycerone phosphate + NADH = NAD+ + sn-Glycerol 3-phosphate', [
        ('Substrate', '123', '1'), ('Substrate', '105', '1'), ('Product', '124', '1'), ('Product', '125', '1')], False),
    ('521', '55', '3', [], 'Fumarate + H2O = (S)-Malate', [('Substrate', '100', '1'), ('Substrate', '40', '1'),
                                                           ('Product', '101', '1')], False),
    ('523', '56', '4.2.1.2', [], 'Fumarate + H2O = (S)-Malate', [('Substrate', '131', '1'), ('Substrate', '40', '1'),
                                                                  ('Product', '101', '1')], False),
    ('524', '57', '4.2.1.2', [], 'Fumarate + H2O = (S)-Malate', [('Substrate', '132', '1'), ('Substrate', '40', '1'),
                                                                  ('Product', '101', '1')], False),
    # a kinase's cofactor substrate: Rhea gives the reaction by its EC number first
    ('522', '50', '2.7.1.11', [], 'ATP + D-Fructose 6-phosphate = ADP + D-Fructose 1,6-bisphosphate', [
        ('Substrate', '130', '1'), ('Substrate', '127', '1'), ('Product', '128', '1'), ('Product', '129', '1')], False),
    ('525', '58', '2.7.7.23', [], 'UTP + N-Acetyl-D-glucosamine 1-phosphate = Diphosphate + UDP-N-acetyl-D-glucosamine', [
        ('Substrate', '135', '1'), ('Substrate', '133', '1'), ('Product', '136', '1'), ('Product', '134', '1')], False)]


def sabio_table():
    import gzip
    import json
    d = Path(tempfile.mkdtemp())
    with gzip.open(d / 'compounds.tsv.gz', 'wt') as f:
        f.write('compound_id\tname\tinchi\tsmiles\tchebi\tpubchem_cid\tkegg\n')
        f.write(''.join(f'{c}\t{n}\t\t{s}\t{ch}\t\t\n' for c, n, s, ch in SABIO_COMPOUNDS))
    names = {c: n for c, n, _, _ in SABIO_COMPOUNDS}
    with gzip.open(d / 'entries.jsonl.gz', 'wt') as f:
        for eid, pm, ec, accs, eq, species, transport in SABIO_ENTRIES:
            f.write(json.dumps({'id': int(eid), 'publication': {'pubmed_id': pm},
                                'reaction': {'id': 9000 + int(eid), 'equation': eq, 'is_transport': transport,
                                             'species': [{'role': 'Catalyst', 'stoch_value': '1', 'compound': {'id': 0, 'name': 'Enzyme'}}]
                                             + [{'role': r, 'stoch_value': n, 'compound': {'id': int(c), 'name': names[c]}}
                                                for r, c, n in species]},
                                'enzyme_description': {'ec_number': ec, 'proteins': [{'uniprot_id': a} for a in accs]}}) + '\n')
    return products.sabio(d / 'entries.jsonl.gz', d / 'compounds.tsv.gz')


def record(**kw):
    base = {'pubmed_id': '1', 'substrate_name': '', 'substrate_full_name': '', 'cosubstrate': '', 'uniprot_id': '',
            'ec_number': '', 'smiles': '', 'smiles_how': 'ChEBI', 'substrate_chebi': '', 'substrate_inchikey': ''}
    out = {**base, **kw}
    if out['smiles'] and not out['substrate_inchikey']:
        out['substrate_inchikey'] = products.inchikey(out['smiles'])
    return out


# 'deuteroporphyrin' as OPSIN reads it: porphine with one deuterium
PORPHINE_D = '[2H]c1c2nc(cc3ccc(cc4nc(cc5ccc1[nH]5)C=C4)[nH]3)C=C2'


def cosubstrate_cases(check, fru6p, lactate, t):
    """The cosubstrate field as papers print it (products.cosubstrate_names, told, read_more, needed, brenda_written; 23 Dec
    2026). Read first as printed, without its amount and the words on how it was given or what it did; for a record that
    leaves without a reaction, once more by the other names its cosubstrates go by (SAME), with Mg2+ or Mn2+ as the enzyme's
    activator where the reaction holds no metal ion, and last in BRENDA's entries by BRENDA's own spellings. Returns what
    fails."""
    fails = []
    for text, want in (('NADPH (0.1 mM)', [['NADPH']]), ('NADH 0.15 mM', [['NADH']]), ('aspartate 5 mmol/l, ATP 0.9 mmol/l', [['aspartate'], ['ATP']]),
                       ('ATP and CoA, both at a saturating concentration', [['ATP'], ['CoA']]),
                       ('DCPIP (2,6-dichlorophenol-indophenol), 80 µM, artificial electron acceptor', [['DCPIP', '2,6-dichlorophenol-indophenol']]),
                       ('Sop2 (sophorose), donor', [['Sop2', 'sophorose']]), ('artificial electron acceptor', [['artificial electron acceptor']]),
                       ('BH4 ((6R)-L-erythro-5,6,7,8-tetrahydrobiopterin), 50.0 uM', [['BH4', '(6R)-L-erythro-5,6,7,8-tetrahydrobiopterin']]),
                       ('ATP-Mg', [['ATP']]), ('MnADP−, HCO3−', [['ADP'], ['HCO3−']]), ('PPi.Mg^{2+}', [['PPi']]),
                       ('primer/template DNA, templating base G', [['primer/template DNA']]),
                       ('CO2 (as 10 mM NaH14CO3)', [['CO2', 'NaH14CO3']]), ('inosine (2.0 mM), with 1 mM phosphate', [['inosine'], ['phosphate']]),
                       ('Grx2 (with 1 mM GSH)', [['Grx2']]), ('acrylyl-CoA (from 0.1 mM CoA)', [['acrylyl-CoA']]),
                       ('glycerate 1,3-bisphosphate (1 mM or 2 mM, in excess)', [['glycerate 1,3-bisphosphate']]),
                       # whole words only: no role word in 'coenzyme A', no filler in 'isatin'
                       ('coenzyme A', [['coenzyme A']]), ('isatin', [['isatin']]), ('acetyl coenzyme A', [['acetyl coenzyme A']]),
                       # a list's item that is a role alone is the list's compound, as Rhea's A and AH2 are; so is a role word
                       # with its state: the earlier version's deiodinase, cyclooxygenase and selenocysteine lyase lists
                       ('Acceptor; H2O', [['Acceptor'], ['H2O']]), ('Reduced acceptor', [['Reduced acceptor']]),
                       ('reduced acceptor, at saturation', [['reduced acceptor']]), ('NAD+, electron acceptor', [['NAD+']]),
                       ('Hydrogen donor', [['Hydrogen donor']]), ('Oxidized donor', [['Oxidized donor']]),
                       ('acceptor (DCPIP)', [['DCPIP']]), ('X as electron acceptor', [['X']]),
                       # but a bracket beside a dropped template base is a note on it, no compound
                       ('19-mer primer / 30-mer template DNA (3-terminally matched primer), templating base undamaged dA (ND)',
                        [['19-mer primer / 30-mer template DNA', '3-terminally matched primer']])):
        if products.cosubstrate_names(text) != want:
            fails.append(f'cosubstrate_names({text!r}) = {products.cosubstrate_names(text)}, not {want}')
    more = products.read_more([['UDPGA'], ['MgCl2'], ['NiCl2'], ['Mn2+']])
    if 'UDP-glucuronate' not in more[0] or products.ACTIVATES not in more[1] or products.ACTIVATES in more[2] or products.ACTIVATES not in more[3]:
        fails.append(f'read_more: {more}')
    metal_free, metal = [[{'name': 'ATP'}], [{'name': 'ADP'}]], [[{'name': 'Mn(2+)'}, {'name': 'H2O2'}], [{'name': 'Mn(3+)'}]]
    if products.needed(more[1:2], metal_free) != [] or products.needed(more[1:2], metal) != more[1:2]:
        fails.append('needed: Mg2+ is an activator only where the reaction holds no metal ion')
    # read as printed, without the amount after the name and the words on how it was given or what it did
    check('cosubstrate: an amount after the name', record(**lactate, ec_number='1.1.1.27', cosubstrate='NAD+ 2 mM'), {'rhea_id': 'RHEA:10000'})
    check('cosubstrate: at saturation', record(**lactate, ec_number='1.1.1.27', cosubstrate='NAD+, at saturation'), {'rhea_id': 'RHEA:10000'})
    check('cosubstrate: a role word', record(**lactate, ec_number='1.1.1.27', cosubstrate='NAD+, electron acceptor'), {'rhea_id': 'RHEA:10000'})
    check('cosubstrate: a role alone names no partner', record(**lactate, ec_number='1.1.1.27', cosubstrate='artificial electron acceptor'),
          {'products_reason': 'cosubstrate_not_in_reaction'})
    check('cosubstrate: ATP with its Mg', record(substrate_name='F6P', smiles=fru6p, ec_number='2.7.1.11', cosubstrate='ATP-Mg'), {'rhea_id': 'RHEA:10024'})
    check('cosubstrate: ATP with its Mn', record(substrate_name='F6P', smiles=fru6p, ec_number='2.7.1.11', cosubstrate='MnATP2-'), {'rhea_id': 'RHEA:10024'})
    # then by the other names it goes by, and the trace says so
    for name, w, rid in (('an abbreviation', record(**lactate, ec_number='1.1.1.27', cosubstrate='DPN'), 'RHEA:10000'),
                         ("the reaction's compound", record(substrate_name='ATP', smiles=SMILES[ATP], ec_number='2.7.1.11', cosubstrate='F6P, 5 mM'), 'RHEA:10024'),
                         ('Mg2+ beside it', record(substrate_name='F6P', smiles=fru6p, ec_number='2.7.1.11', cosubstrate='ATP; MgCl2 (5 mM)'), 'RHEA:10024')):
        got = check(f'cosubstrate: {name}', w, {'rhea_id': rid})
        if products.MORE_READ not in got['products_how']:
            fails.append(f"cosubstrate: {name}: the trace does not say how ({got['products_how'][-200:]})")
    check('cosubstrate: Ni2+ is no activator', record(substrate_name='F6P', smiles=fru6p, ec_number='2.7.1.11', cosubstrate='ATP; NiCl2'),
          {'products_reason': 'cosubstrate_not_in_reaction'})
    # last, BRENDA's own spellings: a dye with its state (a state the record prints must be the entry's), an amino acid by
    # its code, NAD(P) for either cofactor
    succinate = dict(substrate_name='succinate', smiles='O=C(O)CCC(=O)O', ec_number='1.3.99.301')
    for name, w, ec in (('a dye with its state', record(**succinate, cosubstrate='DCPIP', pubmed_id='72'), '1.3.99.301'),
                        ('an amino acid by its code', record(substrate_name='2-oxoglutarate', smiles='O=C(O)CCC(=O)C(=O)O', ec_number='2.6.1.301',
                                                             cosubstrate='L-alanine'), '2.6.1.301'),
                        ('NAD(P)+', record(**lactate, ec_number='1.1.1.301', cosubstrate='NAD+'), '1.1.1.301')):
        got = check(f'cosubstrate, BRENDA: {name}', w, {'products_source': 'brenda', 'brenda_ec': ec})
        if products.WRITTEN_READ not in got['products_how']:
            fails.append(f"cosubstrate, BRENDA: {name}: the trace does not say how ({got['products_how'][-200:]})")
    check('cosubstrate, BRENDA: the other state', record(**succinate, cosubstrate='reduced DCPIP'), {'products_source': ''})
    # a dye named without its state is the oxidized one, never BRENDA's 'reduced' dye, which would read this line backwards
    check('cosubstrate, BRENDA: an unstated dye is not the reduced one', record(substrate_name='glyoxylate', smiles='O=CC(=O)O',
          ec_number='1.1.3.301', cosubstrate='DCIP'), {'products_source': ''})
    check('cosubstrate, BRENDA: ... and is the oxidized one', record(substrate_name='glycolate', smiles='OCC(=O)O', ec_number='1.1.3.301',
          cosubstrate='DCIP'), {'products_source': 'brenda', 'reaction': 'glycolate + 2,6-dichlorophenolindophenol → glyoxylate + '
                                                                            'reduced 2,6-dichlorophenolindophenol'})
    # a line whose dye is unchanged, one compound on both sides by the names it goes by, is BRENDA's slip
    check('cosubstrate, BRENDA: a dye unchanged', record(substrate_name='D-glucose', smiles='OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O',
          ec_number='1.1.99.301', cosubstrate='ferrocenium (0.4 mM)'), {'products_source': ''})
    for sides, want in (([[{'name': 'D-glucose'}, {'name': 'ferricenium ion'}], [{'name': 'gluconolactone'}, {'name': 'ferrocenium ion'}]], True),
                        ([[{'name': 'X'}, {'name': 'reduced phenazine methosulfate'}], [{'name': 'Y'}, {'name': 'reduced phenazine methosulfate'}]], True),
                        ([[{'name': 'D-glucose'}, {'name': 'ferrocenium ion'}], [{'name': 'gluconolactone'}, {'name': 'ferrocene'}]], False),
                        ([[{'name': 'starch'}, {'name': 'glucose 1-phosphate'}], [{'name': 'starch'}, {'name': 'phosphate'}]], False)):
        if products.dye_unchanged(sides) != want:
            fails.append(f'dye_unchanged({sides}) is {not want}')
    if not all(k in products.WRONG_BRENDA for k in (
            ('2.5.1.31', 'isopentenyl diphosphate + farnesyl diphosphate = C55-polyprenyl diphosphate + C50-polyprenyl diphosphate + diphosphate'),
            ('2.4.1.152', 'GDP-beta-L-fucose + D-lactose = GDP + 3 L-Fuc-alpha-(1->3)-[D-Gal-beta(1->4)]-D-Glc'),
            ('2.4.1.384', "UDP-alpha-D-glucose + apigenin = apigenin 4'-O-glucoside + apigenin 7-O-glucoside + apigenin 4',7-O-diglucoside + UDP"),
            ('1.3.99.4', 'corticosterone + acceptor = 1,4-pregnene-17alpha,21-diol-3,20-dione + reduced acceptor'))):
        fails.append("WRONG_BRENDA: the slips the cosubstrate route reached")
    # proline written by a primary amino acid's template (2-oxopentanoate and NH3): never read in
    if not all(k in products.WRONG_BRENDA for k in (
            ('1.4.3.3', 'D-proline + H2O + O2 = 2-oxopentanoic acid + NH3 + H2O2'), ('1.4.3.3', 'D-Pro + H2O + O2 = 2-oxopentanoate + NH3 + H2O2'),
            ('1.4.3.1', 'D-proline + H2O + O2 = 2-oxopentanoic acid + NH3 + H2O2'), ('1.4.99.6', 'D-proline + H2O + FAD = 2-oxopentanoic acid + NH3 + FADH2'))):
        fails.append("WRONG_BRENDA: proline's oxidation to 2-oxopentanoate")
    # the lines the blind paper check of 24 Dec found wrong among the reactions a name alone newly reaches
    if not (('2.5.1.18', '7-chloro-4-nitrobenzo-2-oxa-1,3-diazole + GSH = 7-chloro-4-glutathionylbenzo-2-oxa-1,3-diazole') in products.WRONG_BRENDA
            and ('4.2.3.4', '(3S)-3-fluoro-3-deoxy-D-arabino-heptulosonate 7-phosphate = (6S)-6-fluoro-dehydroquinate + '
                            '1-epi-(6S)-6-fluoro-dehydroquinate') in products.WRONG_BRENDA
            and all(k in products.WRONG_SABIO for k in (('17449626', '3641'), ('7989339', '6499'), ('2044840', '10070')))
            and products.wrong_rhea({'pubmed_id': '11042211'}, 'Q5XF20', ['2.4.1.177']) == {'21636'}
            and products.wrong_rhea({'pubmed_id': '11042211'}, 'O23401', ['2.4.1.120']) == {'21636'}
            and not products.wrong_rhea({'pubmed_id': '1'}, 'Q5XF20', ['2.4.1.126'])):
        fails.append('the lines the paper check of 24 Dec found wrong are not all listed')
    # where the other names make several reactions fit, the last look asks only the paper's own entries, as find() does after
    # Rhea's several: an L-lactate record with Mg2+ alone, of an EC number with the NAD+ and the NADP+ reaction, gets none
    # (the review of 23 Dec: it had taken the EC number's one BRENDA line)
    check('cosubstrate: Mg2+ alone and two reactions', record(**lactate, ec_number='1.1.1.27', cosubstrate='Mg2+', pubmed_id='999'),
          {'products_source': '', 'products_reason': 'cosubstrate_not_in_reaction'})
    # Mg2+ or Mn2+ is never the activator of an enzyme whose own Rhea reactions hold that metal: manganese peroxidase's
    # Mn2+ is its substrate, so BRENDA's line of guaiacol, which leaves it out, is not this record's
    if products.read_more([['Mn2+']], {'mn'}) != [['Mn2+']] or products.enzyme_metals('', ['1.11.1.13'], t) != {'mn'}:
        fails.append(f"a metal the enzyme's Rhea reactions hold: {products.read_more([['Mn2+']], {'mn'})}, "
                     f"{products.enzyme_metals('', ['1.11.1.13'], t)}")
    check('cosubstrate: Mn2+ of manganese peroxidase', record(substrate_name='guaiacol', smiles='COc1ccccc1O', ec_number='1.11.1.13',
                                                             cosubstrate='H2O2; Mn2+'), {'products_source': ''})
    # in a later look a cosubstrate is never the participant that holds the substrate: carbonic anhydrase's CO2, read by its
    # name 'hydrogencarbonate', is not its carbonic acid
    check('cosubstrate: not the substrate itself', record(substrate_name='carbonic acid', smiles='OC(O)=O', ec_number='4.2.1.1',
                                                         cosubstrate='CO2'), {'products_source': ''})
    # a hydrolase's test substrate under a partial EC number of class 3 (every number of the record's field)
    ester = dict(substrate_name='4-nitrophenyl butanoate', smiles='CCCC(=O)Oc1ccc(cc1)[N+](=O)[O-]', pubmed_id='75', uniprot_id='P99999')
    check('test substrate: a partial EC number', record(**ester, ec_number='3.1.1.-'),
          {'products_source': 'structure', 'reaction': '4-nitrophenyl butanoate + H2O → butyric acid + 4-nitrophenol'})
    check('test substrate: a partial EC number of another class beside it', record(**ester, ec_number='3.1.1.-; 2.3.1.-'), {'products_source': ''})
    for ec, want in (('3.4.21.-', True), ('3.-.-.-', True), ('3.4.22.n14', True), ('3.1.1.1; 3.1.2.-', True), ('2.3.1.-', False),
                     ('3.1.1.-; 2.3.1.-', False), ('', False)):
        if products.only_hydrolases(ec, {'moved': {}}) != want:
            fails.append(f'only_hydrolases({ec!r}) is {not want}')
    return fails


def old_ec_cases(t, b, s):
    """An EC number since transferred or deleted is read as the numbers it is now (products.ec_moved, now_ecs): every route
    looks under them too, a number split in two is two candidates (one reaction or none), and the record keeps its printed
    number. The numbers here are made up: 1.1.1.900 is now 1.1.1.27, and so on. Returns what fails."""
    import io
    import json
    import tarfile
    fails = []
    moved = {'1.1.1.900': ['1.1.1.27'], '1.1.99.900': ['1.1.1.27', '1.1.2.3'], '3.2.1.900': ['3.2.1.26'], '4.2.1.900': ['4.2.1.2'],
             '3.1.1.900': ['4.6.1.900'], '3.1.1.901': ['3.1.1.1'], '2.7.1.900': ['2.7.1.11'], '2.7.1.901': ['2.7.1.300'],
             '2.7.7.900': ['2.7.7.7'], '6.1.1.900': ['6.1.1.16'], '3.2.1.21': ['3.2.1.901'], '1.2.1.2': ['1.17.1.9']}
    tm = {**t, 'moved': moved}
    lactate = dict(substrate_name='L-lactate', smiles='C[C@H](O)C(=O)O', substrate_chebi='CHEBI:422')
    sucrose = dict(substrate_name='sucrose', smiles='OC[C@H]1O[C@@](CO)(O[C@H]2O[C@H](CO)[C@@H](O)[C@H](O)[C@H]2O)[C@@H](O)[C@@H]1O')
    fumarate = dict(substrate_name='fumarate', smiles='O=C(O)/C=C/C(=O)O')
    cases = (  # what, the record, wanted with the old numbers read as their new ones, wanted without
        ("Rhea's reaction of the new number", record(**lactate, ec_number='1.1.1.900', cosubstrate='NADP+'),
         {'rhea_id': 'RHEA:10004', 'rhea_found_by': 'ec'}, {'products_reason': 'no_rhea_reaction'}),
        ('a number split in two: two candidates, no one reaction', record(**lactate, ec_number='1.1.99.900'),
         {'products_reason': 'several_reactions'}, {'products_reason': 'no_rhea_reaction'}),
        ('a number split in two: the cosubstrate decides', record(**lactate, ec_number='1.1.99.900', cosubstrate='cytochrome c'),
         {'rhea_id': 'RHEA:10020'}, {'products_reason': 'no_rhea_reaction'}),
        ("BRENDA's entry of the new number that cites the paper", record(**sucrose, ec_number='3.2.1.900'),
         {'products_source': 'brenda', 'brenda_found_by': 'paper', 'brenda_ec': '3.2.1.26'}, {'products_reason': 'no_rhea_reaction'}),
        ("BRENDA's entry of the new number", record(**sucrose, ec_number='3.2.1.900', pubmed_id='7'),
         {'products_source': 'brenda', 'brenda_found_by': 'ec', 'brenda_ec': '3.2.1.26'}, {'products_reason': 'no_rhea_reaction'}),
        ("SABIO-RK's entry under the new number", record(**fumarate, ec_number='4.2.1.900', pubmed_id='40'),
         {'sabio_entry': '501'}, {'products_source': ''}),
        ("Rhea's class participant under the new number", record(
            substrate_name='dTTP', ec_number='2.7.7.900', cosubstrate='primer-template DNA',
            smiles='Cc1cn([C@H]2C[C@H](O)[C@@H](COP(=O)(O)OP(=O)(O)OP(=O)(O)O)O2)c(=O)[nH]c1=O'),
         {'rhea_id': 'RHEA:22508', 'rhea_found_by': 'ec'}, {'products_reason': 'no_rhea_reaction'}),
        ("Rhea's polymer participant under the new number", record(
            substrate_name='tRNACys', smiles_how='macromolecule or generic name ("tRNACys")', ec_number='6.1.1.900', cosubstrate='cysteine; ATP'),
         {'rhea_id': 'RHEA:10034', 'rhea_found_by': 'ec'}, {'products_reason': 'generic_substrate'}),
        ("an old number's own entries stay", record(
            substrate_name='cellobiose', ec_number='3.2.1.21', pubmed_id='13',
            smiles='OC[C@H]1O[C@@H](O[C@H]2[C@H](O)[C@@H](O)C(O)O[C@@H]2CO)[C@H](O)[C@@H](O)[C@@H]1O'),
         {'brenda_ec': '3.2.1.21', 'brenda_found_by': 'paper'}, {'brenda_ec': '3.2.1.21', 'brenda_found_by': 'paper'}),
        ("NAD+'s formate dehydrogenase, once 1.2.1.2", record(substrate_name='formate', smiles='O=CO', ec_number='1.2.1.2'),
         {'rhea_id': 'RHEA:15985', 'rhea_found_by': 'ec'}, {'products_reason': 'no_rhea_reaction'}),
        # a reaction WRONG_RHEA lists under the number an old one is now: the tungsten enzyme uses no NAD+ (Q72EJ1, 41787858)
        ("... and Desulfovibrio's, which uses no NAD+", record(substrate_name='formate', smiles='O=CO', ec_number='1.2.1.2',
                                                                    uniprot_id='Q72EJ1'), {'rhea_id': ''}, {'rhea_id': ''}),
        ('a current number is left alone', record(**lactate, ec_number='1.1.1.27', cosubstrate='NADP+'),
         {'rhea_id': 'RHEA:10004'}, {'rhea_id': 'RHEA:10004'}))
    for what, w, want, without in cases:
        for tt, wanted in ((tm, want), (t, without)):
            got = products.find(dict(w), tt, None, b, s)
            if any(got.get(k) != v for k, v in wanted.items()):
                fails.append(f"an old EC number, {what}{'' if tt is tm else ' (not read as its new one)'}: "
                             f"{ {k: got.get(k) for k in wanted} } ({got['products_how'][-200:]})")
    # the record keeps its printed number, and the trace names the number that gave the reaction
    w = record(**lactate, ec_number='1.1.1.900', cosubstrate='NADP+')
    how = products.find(w, tm, None, b, s)['products_how']
    if w['ec_number'] != '1.1.1.900' or 'EC 1.1.1.900 (now 1.1.1.27), under EC 1.1.1.27' not in how:
        fails.append(f"an old EC number: the record's own number and the trace ({w['ec_number']}; {how})")
    how = products.find(record(**sucrose, ec_number='3.2.1.900'), tm, None, b, s)['products_how']
    if "EC 3.2.1.26 'sucrose + H2O = D-fructose + D-glucose'" not in how or 'EC 3.2.1.900 (now 3.2.1.26)' not in how:
        fails.append(f"an old EC number: BRENDA's trace ({how})")
    # a number split in several is several enzymes': an entry under another of its numbers that holds the substrate is a second
    # reaction also where the carbon rule sets it aside for a misnamed product (21081665's polyamine oxidases, EC 1.5.3.11: the
    # back-conversion entry writes '3-aminobutanal'); so for a record of two numbers, but not one under the number that gave the
    # line, nor one under an old number beside the one number it is now (one enzyme's)
    d = Path(tempfile.mkdtemp())
    spd, back = 'spermidine + O2 + H2O = propane-1,3-diamine + 4-aminobutanal + H2O2', 'spermidine + O2 + H2O = putrescine + 3-aminobutanal + H2O2'
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n' + ''.join(f'{ec}\t{eq}\t{pm}\t\n' for ec, eq, pm in (
        ('1.5.3.14', spd, '42 43'), ('1.5.3.16', back, '42'), ('1.5.3.14', back, '43'))))
    pao = products.brenda(d / 'brenda_reactions.tsv')
    pao['opsin'] = {'3-aminobutanal': 'CC(N)CC=O', '4-aminobutanal': 'NCCCC=O'}
    split = {**t, 'moved': {'1.5.3.900': ['1.5.3.14', '1.5.3.16'], '1.5.3.901': ['1.5.3.14'], '1.5.3.16': ['1.5.3.14']}}
    line, several = {'products_source': 'brenda', 'brenda_ec': '1.5.3.14', 'reaction': spd.replace(' = ', ' → ')}, {'products_reason': 'several_reactions'}
    for what, ec, pm, want in (('a split number, the misnamed entry of another of its numbers', '1.5.3.900', '42', several),
                               ("... of the EC number's entries", '1.5.3.900', '', several),
                               ('... of the number that gave the line', '1.5.3.900', '43', line),
                               ('a number transferred to one', '1.5.3.901', '42', line), ('a current number', '1.5.3.14', '42', line),
                               ('an old number with a misnamed entry of its own', '1.5.3.16', '42', line), ('two current numbers', '1.5.3.14; 1.5.3.16', '42', several)):
        got = products.find(record(substrate_name='Spd', substrate_full_name='spermidine', smiles='NCCCCNCCCN', ec_number=ec, pubmed_id=pm),
                            split if what != 'two current numbers' else t, None, pao, s)
        if any(got.get(k) != v for k, v in want.items()):
            fails.append(f"an old EC number, {what}: { {k: got.get(k) for k in want} } ({got['products_how'][-260:]})")
    # ... and in the looks a named cosubstrate brings (by its other names, by BRENDA's spellings): the misnamed entry of
    # another of the split number's numbers is a second reaction there too
    for co, want in (('O2', several), ('MgCl2', {'products_source': '', 'reaction': ''})):
        got = products.find(record(substrate_name='Spd', substrate_full_name='spermidine', smiles='NCCCCNCCCN', ec_number='1.5.3.900',
                                   pubmed_id='42', cosubstrate=co), split, None, pao, s)
        if any(got.get(k) != v for k, v in want.items()):
            fails.append(f"an old EC number, a split number with cosubstrate {co}: { {k: got.get(k) for k in want} } "
                         f"({got['products_how'][-260:]})")
    # OPSIN reads 'deuteroporphyrin' as porphine with one deuterium (OPSIN_MISREAD): not used, so a record drawn as porphine
    # is not that compound
    asked, structures.opsin = structures.opsin, lambda names: {n: {'deuteroporphyrin': PORPHINE_D, 'ferrochelatase product 7': 'CCO'}.get(n) for n in names}
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n4.98.1.1\tdeuteroporphyrin + Fe2+ = ferrochelatase product 7 + 2 H+\t44\t\n')
    porphyrin = products.brenda(d / 'brenda_reactions.tsv')
    try:
        read = products.opsin_names(porphyrin, t)
        got = products.find(record(substrate_name='porphyrin', smiles=PORPHINE_D.replace('[2H]', ''), ec_number='4.98.1.1', pubmed_id='44'), t, None, porphyrin, s)
    finally:
        structures.opsin = asked
    if set(read) != {'ferrochelatase product 7'} or got['products']:
        fails.append(f"OPSIN's reading of deuteroporphyrin is not used: {sorted(read)}, {got['reaction'] or got['products_reason']}")
    # a hydrolase's test substrate is cut only where the numbers its old one is now are hydrolases' too
    ester = dict(substrate_name='4-nitrophenyl butanoate', smiles='CCCC(=O)Oc1ccc(cc1)[N+](=O)[O-]', pubmed_id='30')
    for ec, tt, cut in (('3.1.1.901', tm, True), ('3.1.1.900', tm, False), ('3.1.1.900', t, True)):
        if (products.released_find(record(**ester, ec_number=ec), tt) is not None) != cut:
            fails.append(f"an old EC number, a test substrate of EC {ec}{'' if tt is tm else ' (not read as its new one)'}: cut is {not cut}")
    # the earlier version's records, a cofactor's own paper's entry too (site_release.base_products, products.own_line)
    d = Path(tempfile.mkdtemp())
    base = [{'pubmed_id': '20', 'ec_number': '2.7.1.900', 'substrate_name': 'fructose 6-phosphate', 'smiles': SMILES[FRU6P_B]},
            {'pubmed_id': '21', 'ec_number': '2.7.1.901', 'substrate_name': 'ATP', 'smiles': SMILES[ATP]}]
    (d / 'base.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in base))
    want = ['beta-D-fructose 6-phosphate + ATP → beta-D-fructose 1,6-bisphosphate + ADP + H(+)', 'ATP + glycerol → ADP + sn-glycerol 3-phosphate']
    for tt, wanted in ((tm, want), (t, ['', ''])):
        found = site_release.base_products(d / 'base.jsonl', d / 'base_products.json', tt, b, s, lookups=d / 'lookups.json')
        got = [found[site_release.base_identity(r)].get('reaction', '') for r in base]
        if got != wanted:
            fails.append(f"an old EC number, the earlier version's records{'' if tt is tm else ' (not read as its new one)'}: {got}")
    # BRENDA's history sentence: the numbers it names, a range as each of its numbers; only a transferred or deleted number
    for said, want in (('transferred to EC 5.4.2.11 and EC 5.4.2.12', ['5.4.2.11', '5.4.2.12']),
                       ('deleted, included in EC 3.4.23.18-20, EC 3.4.23.30', ['3.4.23.18', '3.4.23.19', '3.4.23.20', '3.4.23.30']),
                       ('deleted. Now classified as EC 4.3.1.23', ['4.3.1.23']), ('deleted', []),
                       ('transferred, now EC 3.5.99.14,', ['3.5.99.14']), ('reinstated 2006, had been eliminated in 1972', []),
                       ('', []), (None, [])):
        if products.moved_to(said) != want:
            fails.append(f'moved_to({said!r}) = {products.moved_to(said)}')
    # the table built from BRENDA's archive (build_moved), and what each old number is now (ec_moved): the numbers its
    # sentence names, with the entries that list it among their synonyms where it names any (BRENDA cuts 4.3.1.5's
    # sentence after its first number), each chain followed to its end; an old number that names none ends its branch,
    # one that only a synonym names is not followed, and ENZYME_NOW's are added. A bare synonym adds nothing to a whole
    # sentence (1.6.5.5 lists 'EC 1.6.99.2', which went to 1.6.5.2 alone; 1.1.5.5 lists 'EC 1.1.99.8'), one marked
    # 'formerly' does, and one with another comment never does
    entries = {
        '1.2.3.2': {'history': 'transferred to EC 1.1.3.22'}, '1.1.3.22': {'history': 'transferred to EC 1.17.3.2'},
        '1.17.3.2': {'synonyms': [{'value': 'EC 1.2.3.2.'}, {'value': 'EC 1.1.3.22'}, {'value': 'xanthine oxidase'}]},
        '4.3.1.5': {'history': 'deleted. Now classified as EC 4.3.1.23'}, '4.3.1.23': {'synonyms': [{'value': 'EC 4.3.1.5'}]},
        '4.3.1.24': {'synonyms': [{'value': 'EC 4.3.1.5', 'comment': 'formerly'}, 'PAL']},
        '3.4.23.6': {'history': 'deleted, included in EC 3.4.23.18-20, EC 3.4.23.30'}, '3.4.23.19': {'history': 'deleted'},
        '3.4.23.20': {'history': 'transferred to EC 3.4.21.103'},
        '4.1.2.6': {'history': 'deleted'}, '2.1.2.1': {'synonyms': [{'value': 'EC 4.1.2.6'}]},
        '9.9.9.1': {'history': 'transferred to EC 9.9.9.2'}, '9.9.9.2': {'history': 'transferred to EC 9.9.9.1'},
        '4.1.2.8': {'history': 'reinstated 2006, had been eliminated in 1972', 'synonyms': [{'value': 'EC 4.1.2.6'}]},
        '3.4.13.8': {'history': 'transferred to EC 3.4.13.18'},
        '1.6.99.2': {'history': 'transferred to EC 1.6.5.2'}, '1.6.5.2': {'synonyms': [{'value': 'EC 1.6.99.2', 'comment': 'formerly'}]},
        '1.6.5.5': {'synonyms': [{'value': 'EC 1.6.99.2'}]},
        '1.1.99.8': {'history': 'transferred to EC 1.1.2.7 and EC 1.1.2.8'}, '1.1.5.5': {'synonyms': [{'value': 'EC 1.1.99.8'}]},
        '1.6.6.4': {'history': 'transferred to EC 1.7.1.4'}, '1.7.1.15': {'synonyms': [{'value': 'EC 1.6.6.4', 'comment': 'formerly'}]},
        '1.7.99.4': {'history': 'transferred to EC 1.7.1.1, nitrate reductase'}, '1.7.1.2': {'synonyms': [{'value': 'EC 1.7.99.4'}]},
        '1.5.1.29': {'history': 'deleted, now covered by EC 1.5.1.38 [FMN reductase'}, '1.5.1.39': {'synonyms': ['EC 1.5.1.29']},
        '2.4.1.130': {'history': 'transferred. Now covered by EC 2.4.1.258'}, '2.4.1.259': {'synonyms': [{'value': 'EC 2.4.1.130'}]},
        '2.4.1.98': {'history': 'deleted, included in EC 2.4.1.90'}, '2.4.1.38': {'synonyms': [{'value': 'EC 2.4.1.98'}]},
        '3.6.3.9': {'history': 'transferred. Now EC 7.2.2.13'}, '7.2.2.3': {'synonyms': [{'value': 'EC 3.6.3.9', 'comment': 'related'}]}}
    text = json.dumps({'release': 'test', 'data': {ec: {'id': ec, **e} for ec, e in entries.items()}}, indent=2).encode()
    with tarfile.open(d / 'brenda.json.tar.gz', 'w:gz') as tf:
        info = tarfile.TarInfo('brenda.json')
        info.size = len(text)
        tf.addfile(info, io.BytesIO(text))
    table = products.build_moved(d / 'brenda.json.tar.gz', d / 'brenda_ec_moved.tsv')
    got = products.ec_moved(table)
    want = {'1.2.3.2': ['1.17.3.2'], '1.1.3.22': ['1.17.3.2'], '4.3.1.5': ['4.3.1.23', '4.3.1.24'],
            '3.4.23.6': ['3.4.23.18', '3.4.21.103', '3.4.23.30'], '3.4.23.20': ['3.4.21.103'],
            '3.4.13.8': ['3.4.13.18', '3.4.13.19'], '3.4.12.1': ['3.4.16.5', '3.4.16.6'],
            '1.6.99.2': ['1.6.5.2'], '1.1.99.8': ['1.1.2.7', '1.1.2.8'], '1.6.6.4': ['1.7.1.4', '1.7.1.15'],
            '1.7.99.4': ['1.7.1.1', '1.7.1.2'], '1.5.1.29': ['1.5.1.38', '1.5.1.39'], '2.4.1.130': ['2.4.1.258', '2.4.1.259'],
            '2.4.1.98': ['2.4.1.90'], '3.6.3.9': ['7.2.2.13']}
    if got != want:
        fails.append(f'ec_moved from a small archive: {got}')
    if tables(table.read_text())['moved'] != want or t['moved']:
        fails.append("tables(): the old EC numbers of its folder's table, none where it has no table")
    return fails


def cofactor_cases(t):
    """A cofactor's reaction is its own paper's entries' alone (products.cofactor_find), also where Rhea answers first by the
    EC number (site_release.base_products). Each case is a paper of its own with an ATP record of EC 2.7.1.11, whose Rhea
    reaction holds ATP; tables of their own, so no other test shares them. Returns what fails."""
    import gzip
    import json
    f6p, fbp = 'D-fructose 6-phosphate', 'D-fructose 1,6-bisphosphate'
    t6p, tbp = 'D-tagatose 6-phosphate', 'D-tagatose 1,6-bisphosphate'
    fwd, rev = lambda a, c: f'ATP + {a} = ADP + {c}', lambda a, c: f'ADP + {c} = ATP + {a}'
    back = [way('L-sorbose 6-phosphate', 'L-sorbose 1,6-bisphosphate') for way in (fwd, rev)]
    wrong = [way('D-psicose 6-phosphate', 'D-psicose 1,6-bisphosphate') for way in (fwd, rev)]
    kinase, none = ('brenda', f'ATP + {f6p} → ADP + {fbp}', ''), ('', '', 'cofactor_substrate')
    sabio = ('sabio', 'ATP + D-Fructose 6-phosphate → ADP + D-Fructose 1,6-bisphosphate', '')
    ring = 'beta-D-fructose 6-phosphate'
    held = ('brenda', f'ATP + {ring} → ADP + {fbp}', '')
    cases = [  # what the paper's entries are: BRENDA's [(equation, mark)], the ChEBI ID of its SABIO-RK entry's product, wanted
        ('its BRENDA entry', [(fwd(f6p, fbp), '')], '', kinase),
        ('no entry of its own, only the EC number\'s', [], '', none),
        ('its SABIO-RK entry names the same products', [(fwd(f6p, fbp), '')], '16905', kinase),
        ('its SABIO-RK entry names other products', [(fwd(t6p, tbp), '')], '32966',
         sabio),
        ('its SABIO-RK entry has other numbers', [(f'2 ATP + {f6p} = 2 ADP + {fbp}', '')], '16905', sabio),
        ('its SABIO-RK entry starts from another partner', [(fwd('D-glucose + phosphate', fbp), '')], '16905', sabio),
        ('two product sets', [(fwd(f6p, fbp), ''), (fwd(t6p, tbp), '')], '', none),
        # an entry with ATP among its products: its reaction read from the right on BRENDA's reversible mark, where the
        # paper's unmarked entries, read so too, give the same products; never without the mark. An entry that holds ATP
        # among its substrates as written is its reaction whatever the others write
        ('on the reversible mark', [(rev(f6p, fbp), 'r')], '', kinase),
        ('without the mark', [(rev(f6p, fbp), '')], '', none),
        ('on the mark, beside an unmarked entry of other products', [(rev(f6p, fbp), 'r'), (rev(t6p, tbp), '')], '', none),
        ('on the mark, beside an unmarked entry of the same products', [(rev(f6p, fbp), 'r'), (rev(f6p, fbp + ' + H+'), '')], '', kinase),
        ('on the mark, beside an unmarked entry with an unknown', [(rev(f6p, fbp), 'r'), (f'ADP + {tbp} = ATP + ?', '')], '', kinase),
        ('as written, beside an unmarked entry of other products', [(fwd(f6p, fbp), ''), (rev(t6p, tbp), '')], '', kinase),
        # entries of one product set with different partners: the ones with those of the Rhea reaction the record was held
        # at (RHEA:10024, beta-D-fructose 6-phosphate; H2O and H+ aside), not the longest; where none has them, the longest,
        # then the last by name
        ('two partners, one of them Rhea\'s', [(fwd(ring, fbp), ''), (fwd(f'{t6p} + H2O', fbp), '')], '', held),
        ('two partners, one of them Rhea\'s, on the mark', [(rev(ring, fbp), 'r'), (rev(f'{t6p} + H2O', fbp), 'r')], '', held),
        ('two partners, one of them Rhea\'s with H2O', [(fwd(f'{ring} + H2O', fbp), ''), (fwd(f'{t6p} + phosphate + H2O', fbp), '')],
         '', ('brenda', f'ATP + {ring} + H2O → ADP + {fbp}', '')),
        ('two partners, neither of them Rhea\'s', [(fwd(t6p, fbp), ''), (fwd('L-sorbose 6-phosphate', fbp), '')], '',
         ('brenda', f'ATP + L-sorbose 6-phosphate → ADP + {fbp}', '')),
        # a record drawn as another compound than its name (drawn below): the line must hold ATP on the side it is read from,
        # else the entries are asked again with ChEBI's ATP; a record drawn as its partner has its line already
        ('drawn as ADP', [(fwd(f6p, fbp), 'r')], '', kinase),
        ('MgATP drawn as ADP', [(fwd(f6p, fbp), 'r')], '', kinase),
        ('drawn as ADP, no entry of ATP', [(f'ADP + {f6p} = AMP + {fbp}', '')], '', none),
        ('drawn as ADP, its SABIO-RK entry of ATP', [(f'ADP + {f6p} = AMP + {fbp}', '')], '16905', sabio),
        ('drawn as AMP, which its paper\'s entry holds and Rhea\'s reaction does not',
         [(fwd(f6p, fbp), ''), ('AMP + H2O = adenosine + phosphate', '')], '', kinase),
        ('drawn as its partner', [(fwd(ring, fbp), ''), (fwd(t6p, tbp), '')], '', held),
        # an entry of products.BACKWARDS is read from its right side only: never ATP's reaction, nor a second product set,
        # from its left; a second one from its right
        ('BACKWARDS, ATP on its left', [(back[0], 'r')], '', none),
        ('BACKWARDS, ATP on its left, beside its reaction', [(fwd(f6p, fbp), ''), (back[0], 'r')], '', kinase),
        ('BACKWARDS, ATP on its left, beside one on the mark', [(rev(f6p, fbp), 'r'), (back[0], 'r')], '', kinase),
        ('BACKWARDS, ATP on its right, beside one on the mark', [(rev(f6p, fbp), 'r'), (back[1], '')], '', none),
        # an entry of products.WRONG_BRENDA is read neither way
        ('WRONG_BRENDA alone', [(wrong[0], ''), (wrong[1], 'r')], '', none),
        ('WRONG_BRENDA beside its reaction', [(fwd(f6p, fbp), ''), (wrong[0], ''), (wrong[1], 'r')], '', kinase),
        ('WRONG_BRENDA beside one on the mark', [(rev(f6p, fbp), 'r'), (wrong[0], ''), (wrong[1], '')], '', kinase)]
    fails, d = [], Path(tempfile.mkdtemp())
    papers = [str(101 + i) for i in range(len(cases))]

    def table(rows, opsin=None):
        path = Path(tempfile.mkdtemp()) / 'brenda_reactions.tsv'
        path.write_text('ec\tequation\tpapers\treversible\n' + ''.join('\t'.join(r) + '\n' for r in rows))
        out = products.brenda(path)
        out['opsin'] = opsin or {}
        return out
    with gzip.open(d / 'compounds.tsv.gz', 'wt') as f:
        f.write('compound_id\tname\tinchi\tsmiles\tchebi\tpubchem_cid\tkegg\n')
        f.write(''.join(f'{c}\t{n}\t\t\t{x}\t\t\n' for c, n, x in (
            ('1', 'ATP', '30616'), ('2', 'D-Fructose 6-phosphate', '57634'), ('3', 'ADP', '456216'),
            ('16905', 'D-Fructose 1,6-bisphosphate', '16905'), ('32966', 'D-Fructose 1,6-bisphosphate', '32966'))))
    with gzip.open(d / 'entries.jsonl.gz', 'wt') as f:
        for pm, (_, _, made, _) in zip(papers, cases):
            species = [('Substrate', 1, 'ATP'), ('Substrate', 2, 'D-Fructose 6-phosphate'), ('Product', 3, 'ADP'),
                       ('Product', made, 'D-Fructose 1,6-bisphosphate')]
            if made:
                f.write(json.dumps({
                    'id': int(pm), 'publication': {'pubmed_id': pm}, 'enzyme_description': {'ec_number': '2.7.1.11'},
                    'reaction': {'id': 1, 'equation': 'ATP + D-Fructose 6-phosphate = ADP + D-Fructose 1,6-bisphosphate',
                                 'species': [{'role': r, 'stoch_value': '1', 'compound': {'id': int(c), 'name': n}}
                                             for r, c, n in species]}}) + '\n')
    listed = [(products.BACKWARDS, ('2.7.1.11', e)) for e in back] + [(products.WRONG_BRENDA, ('2.7.1.11', e)) for e in wrong]
    try:
        for where, key in listed:
            where[key] = 'test'
        s = products.sabio(d / 'entries.jsonl.gz', d / 'compounds.tsv.gz')
        b = table([('2.7.1.11', eq, pm, mark) for pm, (_, entries, _, _) in zip(papers, cases) for eq, mark in entries])
        drawn = lambda what: SMILES[next((c for x, c in (('as ADP', ADP), ('as AMP', AMP), ('as its partner', FRU6P_B)) if f'drawn {x}' in what), ATP)]
        base = [{'pubmed_id': pm, 'ec_number': '2.7.1.11', 'substrate_name': what.split()[0] if what.startswith('MgATP') else 'ATP',
                 'smiles': drawn(what)} for pm, (what, *_) in zip(papers, cases)]
        (d / 'base.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in base))
        found = site_release.base_products(d / 'base.jsonl', d / 'base_products.json', t, b, s, lookups=d / 'lookups.json')
        for r, (what, _, _, want) in zip(base, cases):
            g = found[site_release.base_identity(r)]
            got = (g.get('products_source', ''), g.get('reaction', ''), g.get('products_reason', ''))
            if got != want or (g.get('products') and 'paper' not in (g['brenda_found_by'], g['sabio_found_by'])):
                fails.append(f'a cofactor, {what}: {got}, expected {want}')
    finally:
        for where, key in listed:
            where.pop(key, None)
    # a record whose own BRENDA comment names another partner or activity than its paper's entry (products.OTHER_ASSAY) gets
    # none, whether the entry was asked here (ATP of EC 2.7.1.11) or by find() itself; an exchange assay is a partial activity
    want = {('14245351', 'NAD+'): none, ('3365097', 'NAD+'): none, ('12450807', 'NADH'): none, ('12450807', 'NADPH'): none,
            ('22016788', 'NADH'): none, ('5139533', 'AMP'): none, ('10748155', 'acetyl-CoA'): none, ('6626505', 'AMP'): none,
            ('16731973', 'NADP+'): none, ('1958701', 'NADP+'): none, ('18261751', 'NADP+'): none, ('17277890', 'NAD+'): none,
            ('17669159', 'NAD+'): none, ('8065908', 'ATP'): none, ('15301544', 'NADH'): none,
            **{(pm, 'ATP'): ('', '', 'partial_reaction') for pm in ('8532520', '9062123', '16741232', '15882062', '34573', '31184')},
            **{(pm, n): ('brenda', f'{n} + glycerol → acetone + H2O', '') for pm, n in (('12450807', 'NAD+'), ('101', 'ATP'))}}
    base = [{'pubmed_id': pm, 'ec_number': ec, 'substrate_name': n, 'smiles': products.name_compound(n, t)[1]}
            for ec in ('2.7.1.11', '2.7.1.300') for pm, n in want]
    (d / 'base.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in base))
    found = site_release.base_products(d / 'base.jsonl', d / 'base_products.json', t, table(
        [(r['ec_number'], f"{r['substrate_name']} + glycerol = acetone + H2O", r['pubmed_id'], '') for r in base]), s,
        lookups=d / 'lookups.json')
    for r in base:
        g = found[site_release.base_identity(r)]
        got = (g.get('products_source', ''), g.get('reaction', ''), g.get('products_reason', ''))
        if got != want[r['pubmed_id'], r['substrate_name']]:
            fails.append(f"a comment that names another assay, {r['pubmed_id']} {r['substrate_name']} of EC {r['ec_number']}: {got}")
    # what ends find() ends it too: a tautomerization run against the assay the record names (products.as_assayed)
    hpp, enol = '3-(4-hydroxyphenyl)pyruvate', '2-hydroxy-3-(4-hydroxyphenyl)prop-2-enoate'
    taut = table([('5.3.2.1', f'{hpp} = {enol}', '101', '')], {enol: 'O=C(O)C(O)=Cc1ccc(O)cc1'})
    for said, want in (('ketonization assay', ('', 'cofactor_substrate')), ('enolization assay', (f'{hpp} → {enol}', ''))):
        got = products.cofactor_find(record(pubmed_id='101', ec_number='5.3.2.1', substrate_name=hpp, conditions=said,
                                            smiles='O=C(O)C(=O)Cc1ccc(O)cc1'), t, taut, s)
        if (got['reaction'], got['products_reason']) != want:
            fails.append(f"a cofactor's own entry, {said}: {got['reaction'] or got['products_reason']}, expected {want}")
    # ... and a participant is compared by its neutral form where that is the same compound (products.neutral_key): FMN is
    # ChEBI's FMN(3-), charged on a ring nitrogen; two lines' products too: iron(II) sulfate, stored as sulfuric acid, is
    # not sulfate, D-glucose is beta-D-glucose
    import structures
    fmn = structures.finish(products.chebi_names()[0]['CHEBI:58210'][2])[0]
    got = products.cofactor_find(record(pubmed_id='101', ec_number='3.1.3.102', substrate_name='FMN', smiles=fmn), t,
                                 table([('3.1.3.102', 'FMN(3-) + H2O = riboflavin + phosphate', '101', '')]), s)
    if got['reaction'] != 'FMN(3-) + H2O → riboflavin + phosphate':
        fails.append(f"a cofactor drawn neutral, its entry's charged: {got['reaction'] or got['products_how']}")
    # ... and of two partners Rhea's is known beside a cofactor its entry writes otherwise: 'NAD(P)H' (4300866)
    nadph = structures.finish(products.chebi_names()[0][NADPH][2])[0]
    got = products.cofactor_find(record(pubmed_id='101', ec_number='1.1.1.27', substrate_name='NADPH', smiles=nadph), t, table(
        [('1.1.1.27', f'{x} = (S)-lactate + NAD(P)+', '101', '') for x in ('pyruvate + NAD(P)H', 'hydroxypyruvate + NAD(P)H + H+')]),
        s, 'RHEA:10004')
    if got['reaction'] != 'pyruvate + NAD(P)H → (S)-lactate + NAD(P)+':
        fails.append(f"a cofactor's two partners, the cofactor written NAD(P)H: {got['reaction'] or got['products_how']}")
    # ... two results are one reaction by their products, those products' numbers and their partners (products.same_result)
    parts = lambda side: products.product_list([products.bpart({'name': n.removeprefix('2 '), 'count': 2 if n.startswith('2 ') else 1}, t)
                                                for n in side])
    line = lambda made, used=(): {'products': parts(made), 'left': parts(used)}
    glutamate, gln, nh3 = ('L-glutamate',), ('L-glutamine', '2-oxoglutarate'), ('NH3', '2-oxoglutarate')
    for x, y, want in ((line(['iron(II) sulfate']), line(['sulfate']), False),
                       (line(['beta-D-glucose']), line(['D-glucose', 'H+']), True), (line(['D-glucose', 'H+']), line(['beta-D-glucose']), True),
                       (line(['D-glucose']), line(['D-galactose']), False),
                       (line(['glutathione', 'NADP+']), line(['2 glutathione', 'NADP+']), False),
                       (line(['2 glutathione', 'NADP+']), line(['NADP+', '2 glutathione']), True),
                       (line(glutamate, nh3 + ('H+',)), line(glutamate, gln + ('H+',)), False),
                       (line(glutamate, gln), line(glutamate, gln + ('H2O',)), True),
                       (line(glutamate, ('L-Asp',)), line(glutamate, ('L-aspartate',)), True),
                       (line(glutamate, (f6p,)), line(glutamate, (ring,)), True)):
        if products.same_result(x, y, t) != want:
            fails.append(f"same_result, {[[(p.get('count', 1), p['name']) for p in r[k]] for r in (x, y) for k in ('left', 'products')]}: {not want}")
    return fails


def sabio_rhea_cases():
    """Rhea's reaction in place of the line a SABIO-RK entry gave, where the entry names it and it is the line's own reaction
    (products.sabio_rhea): the substrate on one side with the cosubstrate, the same products in the same numbers, and no
    configuration that the line leaves open; one such reaction or none; only the entry that gave the line. Tables of its
    own (a Rhea reaction more: glucose-6-phosphate isomerase written without the anomers), so no other test shares them.
    Returns what fails."""
    import gzip
    import json
    import stoichiometry
    fails, d = [], Path(tempfile.mkdtemp())
    g6p, f6p = 'CHEBI:61548', 'CHEBI:61527'  # as Rhea names them: D-glucose 6-phosphate, D-fructose 6-phosphate, no anomer
    SMILES.update({g6p: 'O=P([O-])([O-])OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O', f6p: 'O=P([O-])([O-])OC[C@H]1OC(O)(CO)[C@@H](O)[C@@H]1O'})
    NAMES.update({g6p: 'D-glucose 6-phosphate', f6p: 'D-fructose 6-phosphate'})
    SMILES.update({c: products.chebi_names()[0][c][2] for c in (NAD, NADH, NADP, NADPH)})  # drawn, as Rhea's cofactors are
    malate, water, serine, d_serine, ammonium = 'CHEBI:15589', 'CHEBI:15377', 'CHEBI:33384', 'CHEBI:35247', 'CHEBI:28938'
    SMILES.update({malate: 'O=C([O-])C[C@H](O)C(=O)[O-]', water: 'O', serine: '[NH3+][C@@H](CO)C([O-])=O', d_serine: '[NH3+][C@H](CO)C([O-])=O',
                   ammonium: '[NH4+]'})
    NAMES.update({malate: '(S)-malate', serine: 'L-serine', d_serine: 'D-serine', ammonium: 'NH4(+)'})
    more = [('20000', 'D-glucose 6-phosphate = D-fructose 6-phosphate', [g6p, f6p], '5.3.1.900'),
            ('20004', 'fumarate + H2O = (S)-malate', [FUM, water, malate], '4.2.1.900'),
            ('20008', 'L-serine = pyruvate + NH4(+)', [serine, PYRUVATE, ammonium], '4.3.1.900'),
            ('20012', 'D-serine = pyruvate + NH4(+)', [d_serine, PYRUVATE, ammonium], '4.3.1.901')]
    REACTIONS.extend(more)
    try:
        t = tables()
    finally:
        del REACTIONS[-len(more):]
    # ChEBI's pH 7.3 forms, by which SABIO-RK's IDs are Rhea's (the small table of tables() has (S)-lactate's alone)
    t['ph'].update({'CHEBI:15846': NAD, 'CHEBI:16908': NADH, 'CHEBI:18009': NADP, 'CHEBI:16474': NADPH, 'CHEBI:4170': g6p,
                    'CHEBI:17665': GLC6P_A, 'CHEBI:16084': FRU6P_B})
    compounds = [  # compound_id, name, SMILES as SABIO-RK draws it, its ChEBI IDs
        ('1', '(S)-Lactate', 'CC(O)C(O)=O', '422 16651'), ('2', 'Pyruvate', 'CC(=O)C(O)=O', '15361'), ('3', 'NAD+', '', '15846'),
        ('4', 'NADH', '', '16908'), ('5', 'H+', '[H]', '15378'), ('6', 'NADP+', '', '18009'), ('7', 'NADPH', '', '16474'),
        ('8', 'Lactate', 'CC(O)C(O)=O', '24996'),  # no configuration: ChEBI's 'lactate'
        # drawn with no anomer, and with it
        ('9', 'D-Glucose 6-phosphate', 'O=P(O)(O)OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O', '4170'),
        ('10', 'D-Fructose 6-phosphate', 'O=P(O)(O)OC[C@H]1OC(O)(CO)[C@@H](O)[C@@H]1O', '61527'),
        ('11', 'alpha-D-Glucose 6-phosphate', 'O=P(O)(O)OC[C@H]1O[C@H](O)[C@H](O)[C@@H](O)[C@@H]1O', '17665'),
        ('12', 'beta-D-Fructose 6-phosphate', 'O=P(O)(O)OC[C@H]1O[C@](O)(CO)[C@@H](O)[C@@H]1O', '16084'),
        # named and drawn without a configuration, listed with the ID of one stereoisomer: SABIO-RK's list alone states none
        ('13', 'Lactate', 'CC(O)C(O)=O', '24996 16651'),
        # a compound with no configuration, by SABIO-RK's ChEBI ID alone: ChEBI does not know the name, SABIO-RK draws nothing
        ('14', 'Oxidized lactate product', '', '15361'), ('15', 'H2O', '[H]O[H]', '15377'), ('16', 'Fumarate', 'OC(=O)/C=C/C(O)=O', '29806'),
        ('17', '(S)-Malate', 'OC(=O)C[C@H](O)C(O)=O', '15589'), ('18', 'L-Serine', 'NC(CO)C(O)=O', '33384'),
        ('19', 'D-Serine', 'NC(CO)C(O)=O', '35247'), ('20', 'NH4+', '[H][N+]([H])([H])[H]', '28938')]
    lac, lac_h = [('Substrate', '1', '1'), ('Substrate', '3', '1'), ('Product', '2', '1'), ('Product', '4', '1')], [('Product', '5', '1')]
    back = lambda made: [('Substrate', '2', '1'), ('Substrate', '4', '1'), ('Product', made, '1'), ('Product', '3', '1')]
    entries = [  # entry ID, PMID, equation, species, the Rhea reactions it names
        ('601', '70', '(S)-Lactate + NAD+ = Pyruvate + NADH', lac, ['10000']),
        # its link is to another reaction: other products, another number, a cosubstrate the reaction lacks
        ('602', '71', '(S)-Lactate + NADP+ = Pyruvate + NADPH',
         [('Substrate', '1', '1'), ('Substrate', '6', '1'), ('Product', '2', '1'), ('Product', '7', '1')], ['10000']),
        ('603', '72', '(S)-Lactate + 2 NAD+ = Pyruvate + 2 NADH',
         [('Substrate', '1', '1'), ('Substrate', '3', '2'), ('Product', '2', '1'), ('Product', '4', '2')], ['10000']),
        ('604', '73', '(S)-Lactate + NAD+ = Pyruvate + NADH', lac, ['10020']),
        # a product whose configuration the line leaves open, and the same line with it stated
        ('605', '74', 'Pyruvate + NADH = Lactate + NAD+', back('8'), ['10000']),
        ('606', '75', 'Pyruvate + NADH = (S)-Lactate + NAD+', back('1'), ['10000']),
        # two reactions named: the one that says no more than the line; both where the line states the anomers
        ('607', '76', 'D-Glucose 6-phosphate = D-Fructose 6-phosphate', [('Substrate', '9', '1'), ('Product', '10', '1')], ['10008', '20000']),
        ('608', '77', 'alpha-D-Glucose 6-phosphate = beta-D-Fructose 6-phosphate', [('Substrate', '11', '1'), ('Product', '12', '1')],
         ['10008', '20000']),
        # two entries of one paper with the same products: the one that gives the line names none
        ('609', '78', '(S)-Lactate + NAD+ = Pyruvate + NADH + H+', lac + lac_h, []),
        ('610', '78', '(S)-Lactate + NAD+ = Pyruvate + NADH', lac, ['10000']),
        ('611', '79', '(S)-Lactate + NAD+ = Pyruvate + NADH', lac, ['99996']),  # a Rhea reaction the table does not hold
        # the substrate's own configuration, left open by the record and by the line
        ('612', '80', 'Lactate + NAD+ = Pyruvate + NADH',
         [('Substrate', '8', '1'), ('Substrate', '3', '1'), ('Product', '2', '1'), ('Product', '4', '1')], ['10000']),
        # a product named and drawn with no configuration, (S)-lactate's ID among those SABIO-RK lists for it
        ('613', '81', 'Pyruvate + NADH = Lactate + NAD+', back('13'), ['10000']),
        # a cosubstrate the line holds and the reaction does not, where all else agrees: water, which the comparison sets aside
        ('614', '82', '(S)-Lactate + NAD+ + H2O = Pyruvate + NADH', [lac[0], lac[1], ('Substrate', '15', '1'), lac[2], lac[3]], ['10000']),
        ('615', '83', '(S)-Lactate + NAD+ = Oxidized lactate product + NADH', [lac[0], lac[1], ('Product', '14', '1'), lac[3]], ['10000']),
        ('616', '84', 'Fumarate = (S)-Malate', [('Substrate', '16', '1'), ('Product', '17', '1')], ['20004']),  # its water left out
        # one product set of two isomers of the substrate, each entry naming its own reaction
        ('617', '85', 'D-Serine = Pyruvate + NH4+', [('Substrate', '19', '1'), ('Product', '2', '1'), ('Product', '20', '1')], ['20012']),
        ('618', '85', 'L-Serine = Pyruvate + NH4+', [('Substrate', '18', '1'), ('Product', '2', '1'), ('Product', '20', '1')], ['20008'])]
    with gzip.open(d / 'compounds.tsv.gz', 'wt') as f:
        f.write('compound_id\tname\tinchi\tsmiles\tchebi\tpubchem_cid\tkegg\n')
        f.write(''.join(f'{c}\t{n}\t\t{x}\t{ch}\t\t\n' for c, n, x, ch in compounds))
    names = {c: n for c, n, _, _ in compounds}
    with gzip.open(d / 'entries.jsonl.gz', 'wt') as f:
        for eid, pm, eq, species, rhea in entries:
            f.write(json.dumps({
                'id': int(eid), 'publication': {'pubmed_id': pm}, 'enzyme_description': {'ec_number': ''},
                'reaction': {'id': 9000 + int(eid), 'equation': eq,
                             'species': [{'role': r, 'stoch_value': n, 'compound': {'id': int(c), 'name': names[c]}} for r, c, n in species]},
                # as SABIO-RK lists them: the reaction's four Rhea IDs, its master first
                'external_links': {'reaction': [{'id': 9000 + int(eid), 'key': 'RheaReactionID', 'value': str(int(r) + k)}
                                                for r in rhea for k in range(4)]
                                   # other databases' links are bare numbers too: a KEGG pathway is no Rhea reaction
                                   + [{'id': 9000 + int(eid), 'key': 'KeggReactionID', 'value': 'R00703'},
                                      {'id': 9000 + int(eid), 'key': 'KeggPathwayID', 'value': '10000'}]}}) + '\n')
    s = products.sabio(d / 'entries.jsonl.gz', d / 'compounds.tsv.gz')
    b = products.brenda(d / 'none.tsv')  # no BRENDA entry cites these papers
    lactate = dict(substrate_name='L-lactate', smiles='C[C@H](O)C(=O)O', substrate_chebi='CHEBI:422')
    pyruvate = dict(substrate_name='pyruvate', smiles='CC(=O)C(=O)O', cosubstrate='NADH')
    glc6p = dict(substrate_name='glucose 6-phosphate', smiles='O=P(O)(O)OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O')
    rhea = lambda rid, line: {'products_source': 'rhea', 'rhea_id': f'RHEA:{rid}', 'rhea_found_by': 'sabio', 'reaction': line,
                              'sabio_entry': '', 'sabio_found_by': '', 'brenda_ec': '', 'products_reason': ''}
    sabio = lambda entry: {'products_source': 'sabio', 'sabio_entry': entry, 'sabio_found_by': 'paper', 'rhea_id': '', 'rhea_found_by': ''}
    lactate_line = '(S)-lactate + NAD(+) → pyruvate + NADH + H(+)'
    cases = [  # what, the record, wanted
        ('the entry names it', record(**lactate, pubmed_id='70'), rhea('10000', lactate_line)),
        ('the entry names it, of the EC number\'s two reactions', record(**lactate, pubmed_id='70', ec_number='1.1.1.27'),
         rhea('10000', lactate_line)),
        ('the entry names it, the cosubstrate on its side', record(**lactate, pubmed_id='70', cosubstrate='NAD+'), rhea('10000', lactate_line)),
        ('a reaction of other products', record(**lactate, pubmed_id='71'), sabio('602')),
        ('a product in another number', record(**lactate, pubmed_id='72'), sabio('603')),
        ('a reaction of another acceptor', record(**lactate, pubmed_id='73', cosubstrate='NAD+'), sabio('604')),
        ('a reaction without the cosubstrate', record(**lactate, pubmed_id='82', cosubstrate='NAD+; H2O'), sabio('614')),
        ('... which the record does not name', record(**lactate, pubmed_id='82', cosubstrate='NAD+'), rhea('10000', lactate_line)),
        ("a product with no configuration, by SABIO-RK's ChEBI ID", record(**lactate, pubmed_id='83'), rhea('10000', lactate_line)),
        ('a line that leaves its water out', record(substrate_name='fumarate', smiles='O=C(O)/C=C/C(=O)O', pubmed_id='84'),
         rhea('20004', 'fumarate + H2O → (S)-malate')),
        # a record drawn without stereo fits both isomers' entries: the one its name names; none where it names neither
        ('two isomers, the one named', record(substrate_name='L-serine', smiles='NC(CO)C(=O)O', pubmed_id='85'),
         rhea('20008', 'L-serine → pyruvate + NH4(+)')),
        ('two isomers, the other one named', record(substrate_name='D-serine', smiles='NC(CO)C(=O)O', pubmed_id='85'),
         rhea('20012', 'D-serine → pyruvate + NH4(+)')),
        ('two isomers, neither named', record(substrate_name='substrate 7', smiles='NC(CO)C(=O)O', pubmed_id='85'),
         {'products_source': '', 'products_reason': 'several_reactions'}),
        ('a configuration the line leaves open', record(**pyruvate, pubmed_id='74'), sabio('605')),
        ('the configuration the line states', record(**pyruvate, pubmed_id='75'), rhea('10000', 'pyruvate + NADH + H(+) → (S)-lactate + NAD(+)')),
        ('a configuration only SABIO-RK\'s list of ChEBI IDs gives', record(**pyruvate, pubmed_id='81'), sabio('613')),
        ('the substrate\'s configuration, which the line leaves open',
         record(substrate_name='lactate', smiles='CC(O)C(=O)O', pubmed_id='80'), sabio('612')),
        ('two named, one of them saying no more than the line', record(**glc6p, pubmed_id='76'),
         rhea('20000', 'D-glucose 6-phosphate → D-fructose 6-phosphate')),
        ('two named, both the line\'s', record(**glc6p, pubmed_id='77'), sabio('608')),
        ('another entry of the paper names it, not the line\'s own', record(**lactate, pubmed_id='78'), sabio('609')),
        ('a Rhea reaction the table does not hold', record(**lactate, pubmed_id='79'), sabio('611')),
        ('no structure: the line stays', record(substrate_name='(S)-Lactate', pubmed_id='70', smiles_how='nothing found'), sabio('601')),
        ('a partial activity', record(**lactate, pubmed_id='70', conditions='half-reaction'), {'products_source': '', 'products_reason': 'partial_reaction'})]
    for what, w, want in cases:
        got = products.find(w, t, None, b, s)
        if any(got.get(k) != v for k, v in want.items()) or got.keys() != products.NONE_FIELDS.keys():
            fails.append(f"Rhea named by SABIO-RK, {what}: got { {k: got.get(k) for k in want} } (how: {got['products_how']})")
    # the trace names the entry; the fields carry Rhea's ID and no SABIO-RK terms; the stoichiometry is Rhea's
    w = record(**lactate, pubmed_id='70')
    full = products._find(w, t, None, b, s)
    if 'SABIO-RK entry 601 of this paper names' not in full['products_how']:
        fails.append(f"Rhea named by SABIO-RK, the trace: {full['products_how']}")
    shown = site_release.reaction_fields({**products.fields(full), **stoichiometry.find({**w, **full}, t, b, s)})
    if shown.get('reaction_license') or shown.get('sabio_entry') or shown.get('rhea_id') != 'RHEA:10000' \
            or shown.get('reaction_balance') != 'balanced' or [x['coefficient'] for x in shown.get('stoichiometry', ())] != [-1, -1, 1, 1, 1]:
        fails.append(f'Rhea named by SABIO-RK, the fields published: {shown}')
    if not products.sabio_links_rhea('70', 'RHEA:10000', s) or products.sabio_links_rhea('71', 'RHEA:10004', s) \
            or products.sabio_links_rhea('1', 'RHEA:10000', s):
        fails.append('sabio_links_rhea: a SABIO-RK entry of the paper names the Rhea reaction (recheck)')
    # ... and what that reaction needs beside the record's substrate and cosubstrate goes with it (find(more=True))
    for co, want in (('', ['NAD(+)']), ('NAD+', [])):
        got = products.find(record(**lactate, pubmed_id='70', cosubstrate=co), t, None, b, s, more=True)
        if got['rhea_found_by'] != 'sabio' or got['unnamed'] != want:
            fails.append(f"Rhea named by SABIO-RK, the compounds it needs beside the record's (cosubstrate {co!r}): {got['unnamed']}")
    # a reaction listed as not the enzyme's (products.WRONG_RHEA) is never taken that way either
    products.WRONG_RHEA[('70', '1.1.1.27', '10000')] = 'test'
    try:
        got = products.find(record(**lactate, pubmed_id='70', ec_number='1.1.1.27'), t, None, b, s)
    finally:
        del products.WRONG_RHEA[('70', '1.1.1.27', '10000')]
    if got.get('sabio_entry') != '601':
        fails.append(f"Rhea named by SABIO-RK, a reaction of WRONG_RHEA: {got.get('reaction')} {got.get('rhea_id')}")
    # a SABIO-RK line listed as not its paper's enzyme's (products.WRONG_SABIO) is never read in: no line, so nothing named
    products.WRONG_SABIO[('70', '9601')] = 'test'
    try:
        got = products.find(record(**lactate, pubmed_id='70'), t, None, b, products.sabio(d / 'entries.jsonl.gz', d / 'compounds.tsv.gz'))
    finally:
        del products.WRONG_SABIO[('70', '9601')]
    if got.get('reaction') or got.get('products_reason') != 'no_ec_or_uniprot':
        fails.append(f"WRONG_SABIO: a listed line was read in: {got.get('reaction')} {got.get('products_reason')}")
    # ... the lines the review of 23 Dec found, each another enzyme's of the same substrate, among them
    found = [('3276326', 10859), ('3276326', 11551), ('3276326', 1918), ('8304211', 100), ('16614057', 148), ('16181493', 8707), ('8304211', 51)]
    with gzip.open(d / 'more.jsonl.gz', 'wt') as f:
        for i, (pm, rid) in enumerate(found):
            f.write(json.dumps({'id': 700 + i, 'publication': {'pubmed_id': pm}, 'enzyme_description': {'ec_number': ''}, 'reaction': {
                'id': rid, 'equation': '(S)-Lactate = Pyruvate', 'species': [
                    {'role': 'Substrate', 'stoch_value': '1', 'compound': {'id': 1, 'name': '(S)-Lactate'}},
                    {'role': 'Product', 'stoch_value': '1', 'compound': {'id': 2, 'name': 'Pyruvate'}}]}}) + '\n')
    read = products.sabio(d / 'more.jsonl.gz', d / 'compounds.tsv.gz')['id']
    if read != {'706': '8304211'}:  # that paper's synthetase line stays
        fails.append(f"WRONG_SABIO: the lines of 3276326, 8304211, 16614057 and 16181493: {read}")
    # the earlier version's records: a cofactor keeps the Rhea reaction its own paper's SABIO-RK entry names, also where
    # Rhea answered first by the EC number alone (the cofactor hold: site_release.base_record, products.own_line); one of
    # a paper with no entry stays held
    nadh, nad = (products.chebi_names()[0][c][2] for c in ('CHEBI:16908', 'CHEBI:15846'))
    base = [{'pubmed_id': '70', 'ec_number': '', 'substrate_name': 'L-lactate', 'smiles': lactate['smiles']},
            {'pubmed_id': '75', 'ec_number': '', 'substrate_name': 'NADH', 'smiles': nadh},
            {'pubmed_id': '75', 'ec_number': '1.1.1.27', 'substrate_name': 'NADH', 'smiles': nadh},
            {'pubmed_id': '70', 'ec_number': '1.1.1.27', 'substrate_name': 'NAD+', 'smiles': nad},
            {'pubmed_id': '1', 'ec_number': '1.1.1.27', 'substrate_name': 'NADH', 'smiles': nadh},
            {'pubmed_id': '74', 'ec_number': '1.1.1.27', 'substrate_name': 'NADH', 'smiles': nadh}]
    (d / 'base.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in base))
    found = site_release.base_products(d / 'base.jsonl', d / 'base_products.json', t, b, s, lookups=False)
    back_line = 'pyruvate + NADH + H(+) → (S)-lactate + NAD(+)'
    want = [('rhea', 'RHEA:10000', 'sabio', lactate_line, ''), ('rhea', 'RHEA:10000', 'sabio', back_line, ''),
            ('rhea', 'RHEA:10000', 'sabio', back_line, ''), ('rhea', 'RHEA:10000', 'sabio', lactate_line, ''),
            ('', '', '', '', 'cofactor_substrate'),
            ('sabio', '', '', 'Pyruvate + NADH + H+ → Lactate + NAD+', '')]  # the line stays, its H+ filled in (stoichiometry)
    got = [tuple(g.get(k, '') for k in ('products_source', 'rhea_id', 'rhea_found_by', 'reaction', 'products_reason'))
           for g in (found[site_release.base_identity(r)] for r in base)]
    if got != want or any(found[site_release.base_identity(r)].get('reaction_license') for r in base[:5]):
        fails.append(f'Rhea named by SABIO-RK, the earlier version\'s records: {got}')
    # ... and one whose name ChEBI draws as another compound than its line's: the structure that version gave it is another's
    for name, want in (('L-lactate', 'RHEA:10000'), ('lactate', 'RHEA:10000'), ('substrate 7', 'RHEA:10000'), ('acetoin', ''), ('D-lactate', '')):
        got = site_release.base_record({'pubmed_id': '70', 'ec_number': '', 'substrate_name': name, 'smiles': lactate['smiles']}, t, b, s, None)[1]
        if got['rhea_id'] != want:
            fails.append(f"an earlier-version record named {name!r}, drawn as L-lactate: {got['reaction'] or got['products_reason']}")
    # another compound is one of another formula, or another stereoisomer; a sugar's open chain against the ring ChEBI draws
    # under the name is not told from two compounds, so the line stays (15996099's 3-deoxy-D-manno-oct-2-ulosonic acid)
    for name, want in (('D-mannopyranose', True), ('pyruvate', True), ('D-glucopyranose', False), ('aldehydo-D-glucose', False),
                       ('a name ChEBI does not draw', False)):
        if products.named_otherwise({'reaction': 'D-glucopyranose + ATP → ADP + D-glucose 6-phosphate'}, name, t) != want:
            fails.append(f"named_otherwise: {name!r} against a line of D-glucopyranose: {not want}")
    return fails


def main():
    t = tables()
    b = brenda_table()
    s = sabio_table()
    fails = []
    # ChEBI's structure index (products.chebi_keys, InChIKey -> entries) as a small fixed one
    saved_keys, products._chebi_keys = products._chebi_keys, {
        products.inchikey('CCCC(=O)O'): ['CHEBI:30772'],  # butyric acid
        products.inchikey('OC[C@H]1O[C@@H](O)[C@H](O)[C@@H](O)[C@@H]1O'): ['CHEBI:15903', 'CHEBI:18246'],  # glucose, a glucan
        products.inchikey('OC[C@H]1O[C@@H](O)[C@@H](O)[C@@H](O)[C@@H]1O'): ['CHEBI:27857', 'CHEBI:28563'],  # a mannan, mannose
        products.inchikey('O=P(O)(O)O'): ['CHEBI:26078', 'CHEBI:52641'],  # phosphoric acid, polyphosphoric acid
        products.inchikey('CC(=O)O'): ['CHEBI:15366'],  # acetic acid
        products.inchikey('CCOP(=O)(O)OCC'): ['CHEBI:27708'],  # diethyl hydrogen phosphate
        products.inchikey('N[C@H]1[C@H](O)O[C@H](CO)[C@@H](O)[C@@H]1O'): ['CHEBI:16261', 'CHEBI:28393']}  # chitosan, beta-D-glucosamine
    sugars = {n: products.name_compound(n, t) for n in ('beta-D-galactose', 'alpha-L-fucose', 'alpha-D-glucose', 'beta-D-xylose')}  # ChEBI's
    products._chebi_keys.update({products.inchikey(smi): [acc] for acc, smi in sugars.values() if smi})

    def check(name, w, want, paper=None):
        got = products.find(w, t, paper, b, s)
        ok = all(got.get(k) == v for k, v in want.items()) and got.keys() == products.NONE_FIELDS.keys()  # fill() takes them all
        if not ok:
            fails.append(f"{name}: got { {k: got.get(k) for k in want} } (how: {got['products_how']})")
        return got

    lactate = dict(substrate_name='L-lactate', smiles='C[C@H](O)C(=O)O', substrate_chebi='CHEBI:422')
    # the UniProt entry's own reaction first; its pH 7.3 form makes (S)-lactic acid Rhea's (S)-lactate
    got = check('uniprot route', record(**lactate, uniprot_id='P00338', ec_number='1.1.1.27'),
                {'rhea_id': 'RHEA:10000', 'rhea_found_by': 'uniprot',
                 'reaction': '(S)-lactate + NAD(+) → pyruvate + NADH + H(+)'})
    if [p['name'] for p in got['products']] != ['pyruvate', 'NADH', 'H(+)'] or got['products'][0]['smiles'] != 'CC(=O)C(=O)O':
        fails.append(f"products of the uniprot route: {got['products']}")
    # no UniProt entry: the EC's two reactions hold lactate; the cosubstrate decides, NAD (written so) is NAD(+)
    check('two reactions, no cosubstrate', record(**lactate, ec_number='1.1.1.27'), {'products_reason': 'several_reactions'})
    check('cosubstrate NADP+', record(**lactate, ec_number='1.1.1.27', cosubstrate='NADP+ (0.2 mM)'),
          {'rhea_id': 'RHEA:10004', 'rhea_found_by': 'ec'})
    check('cosubstrate NAD', record(**lactate, ec_number='1.1.1.27', cosubstrate='NAD'), {'rhea_id': 'RHEA:10000'})
    # the substrate on the right: the products are the left side, and the reaction reads from the right
    check('reverse direction', record(substrate_name='pyruvate', smiles='CC(=O)C(=O)O', ec_number='1.1.1.27', cosubstrate='NADH'),
          {'reaction': 'pyruvate + NADH + H(+) → (S)-lactate + NAD(+)', 'rhea_id': 'RHEA:10000'})
    # a cosubstrate on the other side, or one the reaction does not hold (an artificial acceptor)
    check('cosubstrate on the other side', record(substrate_name='pyruvate', smiles='CC(=O)C(=O)O', ec_number='1.1.1.27',
                                                  cosubstrate='NAD+'), {'products_reason': 'cosubstrate_not_in_reaction'})
    check('artificial acceptor', record(substrate_name='succinate', smiles='O=C(O)CCC(=O)O', ec_number='1.3.5.1',
                                        cosubstrate='DCPIP'), {'products_reason': 'cosubstrate_not_in_reaction'})
    got = check('generic product kept as Rhea writes it', record(substrate_name='succinate', smiles='O=C(O)CCC(=O)O',
                                                                  ec_number='1.3.5.1'), {'rhea_id': 'RHEA:10016'})
    if got['products'] and got['products'][1] != {'name': 'a quinol', 'chebi': QH2, 'smiles': ''}:
        fails.append(f"a generic product has its ChEBI ID and no SMILES: {got['products']}")
    # a protein participant: its carrier names it, with no ChEBI ID or SMILES; Rhea's count is kept
    got = check('cytochrome c', record(**lactate, ec_number='1.1.2.3', cosubstrate='horse heart cytochrome c'),
                {'rhea_id': 'RHEA:10020', 'reaction': '(S)-lactate + 2 Fe(III)-[cytochrome c] → pyruvate + 2 Fe(II)-[cytochrome c] + 2 H(+)'})
    if got['products'] and got['products'][1] != {'name': 'Fe(II)-[cytochrome c]', 'chebi': '', 'smiles': '', 'count': 2}:
        fails.append(f"a protein product: {got['products']}")
    check('reduced cytochrome c is not the oxidized one', record(**lactate, ec_number='1.1.2.3', cosubstrate='reduced cytochrome c'),
          {'products_reason': 'cosubstrate_not_in_reaction'})
    # stereo: a sugar drawn without its anomer takes the reaction's; one drawn as the other anomer is another compound
    check('anomer from the reaction', record(substrate_name='Glc6P', smiles='OC1O[C@H](COP(=O)(O)O)[C@@H](O)[C@H](O)[C@H]1O',
                                             ec_number='5.3.1.9'), {'rhea_id': 'RHEA:10008', 'reaction':
                                             'alpha-D-glucose 6-phosphate → beta-D-fructose 6-phosphate'})
    check('another anomer', record(substrate_name='beta-D-glucose 6-phosphate', ec_number='5.3.1.9',
                                   smiles='O[C@@H]1O[C@H](COP(=O)(O)O)[C@@H](O)[C@H](O)[C@H]1O'),
          {'products_reason': 'substrate_not_in_reactions'})
    # a racemase read without the stereo: the substrate is on both sides, no direction; with it, one side
    check('no direction', record(substrate_name='alanine', smiles='CC(N)C(=O)O', ec_number='5.1.1.1'),
          {'products_reason': 'substrate_on_both_sides'})
    check('D-alanine', record(substrate_name='D-alanine', smiles='C[C@@H](N)C(=O)O', ec_number='5.1.1.1'),
          {'reaction': 'D-alanine → L-alanine'})
    # MgATP is ATP; a cosubstrate the same paper's records draw as a structure ('Fru-P', a label of its own) is that compound
    fru6p = 'OC[C@@]1(O)O[C@H](COP(=O)(O)O)[C@@H](O)[C@@H]1O'
    paper = products.paper_names([record(substrate_name='Fru-P', smiles=fru6p), record(substrate_name='MgATP', smiles='x')])['1']
    check('MgATP and the paper\'s Fru-P', record(substrate_name='ATP', smiles=SMILES[ATP], ec_number='2.7.1.11',
                                                cosubstrate='Fru-P, 5 mM'), {'products_reason': 'cosubstrate_not_in_reaction'})
    check('... with the paper\'s names', record(substrate_name='ATP', smiles=SMILES[ATP], ec_number='2.7.1.11', cosubstrate='Fru-P'),
          {'rhea_id': 'RHEA:10024'}, paper)
    check('MgATP', record(substrate_name='F6P', smiles=fru6p, ec_number='2.7.1.11', cosubstrate='MgATP2-'), {'rhea_id': 'RHEA:10024'})
    # a labelled product separated by ion exchange is no exchange assay (11872742, 12788913); the exchange of a label is one
    said = lambda x: products.partial_activity({'conditions': x})
    for x in ('[14C]AdoMet cation-exchange assay', '[14C]AdoMet cation exchange', '[14C]homospermidine measured by ion exchange',
              '[3H]product, anion exchange reaction mix'):
        if said(x):
            fails.append(f'partial_activity: {x!r} read as {said(x)!r}')
    for x in ('ATP-PPi exchange assay', '[32P]PPi exchange', 'isotope exchange rate', 'transamination exchange reaction', 'ADP/ATP exchange assay',
              'ATP:PP_i exchange: 50 mM Tris-HCl, 10 mM KF', 'ATP:PPi exchange',
              'half transamination reaction of the PMP-form enzyme with the 2-oxo acid (no amino acid donor)', 'half-transamination reaction'):
        if not said(x):
            fails.append(f'partial_activity: {x!r} not read as a partial activity')
    if said('half the reaction volume was withdrawn'):
        fails.append("partial_activity: 'half the reaction volume' read as a half-reaction")
    # a phosphoenolpyruvate carboxykinase's pyruvate kinase-like activity makes pyruvate, not oxaloacetate (20211682,
    # 11277994, 16469427); pyruvate kinase in a coupled assay, or another enzyme's '-like activity', says nothing
    for x in ('pyruvate kinase-like activity; 100 mM MOPS buffer pH 7.0; coupled assay: 0.20 mM NADH, 4 U lactate dehydrogenase',
              'PK-like activity (PEP + ADP -> pyruvate + ATP); 100 mM MOPS, 2 mM MnCl2', 'pyruvate kinase-like reaction; 100 mM MOPS buffer (pH 6.6)'):
        if not said(x):
            fails.append(f'partial_activity: {x!r} not read as another activity than the reaction')
    for x in ('PEP-forming direction; coupled assay: pyruvate kinase (3 U/mL, 1 mM ADP) and lactate dehydrogenase',
              'chymotrypsin-like activity of the 20S proteasome', 'esterase-like activity: hydrolysis of p-NPA'):
        if said(x):
            fails.append(f'partial_activity: {x!r} read as {said(x)!r}')
    # the Rhea reactions that reading the cosubstrate as printed reached for two enzymes whose UniProt entry carries another
    # enzyme's number, and the names whose ChEBI or SABIO-RK compound is another one (24 Dec 2026)
    for who, ec, rid in (('O82832', '2.5.1.90', '27798'), ('A9KSL6', '2.4.1.230', '11176')):
        if products.wrong_rhea({'pubmed_id': ''}, who, [ec]) != {rid}:
            fails.append(f'WRONG_RHEA: {who} under EC {ec} does not list RHEA:{rid}')
    # the sources' lines the sweep of 24 Dec found and a paper check held wrong
    for key in (('1.2.4.1', '2-oxobutanoate + oxidized 2,6-dichlorophenolindophenol = propanal + CO2 + reduced 2,6-dichlorophenolindophenol'),
                ('1.2.4.1', '2-oxovalerate + oxidized 2,6-dichlorophenolindophenol = butanal + CO2 + reduced 2,6-dichlorophenolindophenol'),
                ('3.2.1.49', '4-nitrophenyl alpha-N-acetylgalactosaminide + H2O = 2-nitrophenol + alpha-N-acetylgalactosamine'),
                ('3.4.11.6', '[Arg0]-Met-enkephalin + H2O = Met-enkephalin + de-[Tyr]-Met-enkephalin'),
                ('3.2.1.81', 'neoagarododecaose + H2O = neoagarohexaose + neoagarotetraose + neoagarooctaose'),
                ('3.4.21.2', 'benzyloxycarbonyl-L-Leu-Gly-amide + H2O = benzyloxycarbonyl-L-Leu-Gly + NH3'),
                ('1.4.3.22', 'cystamine + H2O + O2 = 2-mercaptoethanal + H2O2 + NH3'),
                ('1.4.3.22', '3-hydroxycadaverine + H2O + O2 = 3-hydroxy-4-aminopentanal + H2O2 + NH3'),
                ('3.4.11.18', 'Met-S-Gly-Phe + H2O = Met + Gly-Phe'),
                ('1.3.1.32', '3-fluoromaleylacetate + NADH = 2-fluoro-3-oxohexanedioic acid + NAD+'),
                ('3.6.1.9', "3-aminopyridine 1,N6-ethenoadenine dinucleotide + H2O = 3-aminopyridine riboside + N6-etheneadenosine 5'-phosphate"),
                ('4.1.99.2', '2-bromo-L-Tyr + H2O = 2-bromophenol + pyruvate + NH3'), ('4.1.99.2', '2-bromophenol + pyruvate + NH3 = 2-bromo-L-Tyr + H2O'),
                ('4.1.99.2', '3-bromo-L-Tyr + H2O = 3-bromophenol + pyruvate + NH3'), ('4.1.99.2', '3-bromophenol + pyruvate + NH3 = 3-bromo-L-Tyr + H2O')):
        if key not in products.WRONG_BRENDA:
            fails.append(f'WRONG_BRENDA does not list {key}')
    if ('10028694', '3416') not in products.WRONG_SABIO:
        fails.append("WRONG_SABIO does not list 10028694's stachyose line")
    for name, means in (('3-deoxy-d-fructose', '3-deoxyfructose'), ('gallotannin', ''), ('(phosphate)2', 'diphosphate'),
                        ('(phosphate)3', 'triphosphate')):
        if products.MISDRAWN.get(name) != means:
            fails.append(f'MISDRAWN: {name!r} is not read as {means!r}')
    fails += cosubstrate_cases(check, fru6p, lactate, t)
    # the earlier version's cofactor beside only Mg2+ or Mn2+ names no partner where a later look set the metal aside: held as
    # a single name is (site_release.base_record, the review of 23 Dec); a list that names a partner keeps its reaction
    import json
    d = Path(tempfile.mkdtemp())
    base = [{'pubmed_id': '78', 'ec_number': '2.7.1.11', 'substrate_name': n} for n in
            ('ATP; Mg2+', 'ATP; MgCl2', 'ATP (with MgCl2 as cosubstrate)', 'ATP; fructose 6-phosphate')]
    (d / 'base.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in base))
    found = site_release.base_products(d / 'base.jsonl', d / 'base_products.json', t, b, s, lookups=d / 'lookups.json')
    got = [found[site_release.base_identity(r)].get('rhea_id', '') for r in base]
    if got != ['', '', '', 'RHEA:10024']:
        fails.append(f"the earlier version's cofactor beside only Mg2+ or Mn2+: {got}")
    # ... by the hold itself (cofactor_substrate), not by the list naming too few of the line's compounds
    got = [found[site_release.base_identity(r)].get('products_reason', '') for r in base[:2]]
    if got != ['cofactor_substrate', 'cofactor_substrate']:
        fails.append(f"the earlier version's cofactor beside only Mg2+ or Mn2+, the reason: {got}")
    # a list's line found by BRENDA's own spellings: the line's 'NAD(P)+' is the list's NAD+, so the list names it all
    row = {'pubmed_id': '79', 'ec_number': '1.1.1.301', 'substrate_name': 'L-lactate; NAD+'}
    (d / 'base2.jsonl').write_text(json.dumps(row) + '\n')
    got = site_release.base_products(d / 'base2.jsonl', d / 'base2_products.json', t, b, s, lookups=d / 'lookups2.json')[
        site_release.base_identity(row)]
    if got.get('reaction') != '(S)-lactate + NAD(P)+ → pyruvate + NAD(P)H + H+':
        fails.append(f"an earlier-version list answered by BRENDA's spellings: {got.get('reaction') or got.get('products_reason')} "
                     f"({str(got.get('products_how'))[-200:]})")
    # a partial activity the record's own text names (its location or an assay part of its conditions): none; the same
    # words in a coupled-assay part, or a burst measurement, leave the products
    check('exchange assay', record(**lactate, uniprot_id='P00338', conditions='ATP-PPi exchange assay; 50 mM Tris-HCl pH 8'),
          {'products_reason': 'partial_reaction'})
    check('half-reaction in the location', record(**lactate, uniprot_id='P00338', evidence={'kcat': {
        'location': 'Table 2, reductive half-reaction'}}), {'products_reason': 'partial_reaction'})
    check('uncoupled', record(**lactate, uniprot_id='P00338', conditions='uncoupled NADH oxidation, varied lactate'),
          {'products_reason': 'partial_reaction'})
    check('words in a coupled-assay part', record(**lactate, uniprot_id='P00338',
                                                  conditions='25 °C; coupled assay: an ATPase reaction uncoupled from it'),
          {'rhea_id': 'RHEA:10000'})
    check('burst', record(**lactate, uniprot_id='P00338', conditions='pre-steady-state burst, stopped flow'),
          {'rhea_id': 'RHEA:10000'})
    # no reaction to find
    check('no EC or UniProt', record(**lactate), {'products_reason': 'no_ec_or_uniprot'})
    check('no Rhea reaction', record(**lactate, ec_number='3.4.21.1'), {'products_reason': 'no_rhea_reaction'})
    check('not in the reactions', record(substrate_name='acetoin', smiles='CC(=O)C(C)O', ec_number='1.1.1.27'),
          {'products_reason': 'substrate_not_in_reactions'})
    check('generic substrate', record(substrate_name='casein', smiles='', smiles_how='macromolecule or generic name ("casein")',
                                      ec_number='3.4.21.1'), {'products_reason': 'generic_substrate'})
    check('no structure', record(substrate_name='X-7', smiles='', smiles_how='no structure source matched', ec_number='1.1.1.27'),
          {'products_reason': 'no_substrate_structure'})
    # BRENDA, when no Rhea reaction fits: an entry of the record's EC number that cites its paper, else any entry of it
    sucrose = dict(substrate_name='sucrose', ec_number='3.2.1.26',
                   smiles='OC[C@H]1O[C@@](CO)(O[C@H]2O[C@H](CO)[C@@H](O)[C@H](O)[C@H]2O)[C@@H](O)[C@@H]1O')
    got = check('BRENDA, the paper\'s own entry', record(**sucrose), {
        'products_source': 'brenda', 'brenda_found_by': 'paper', 'brenda_ec': '3.2.1.26', 'rhea_id': '',
        'reaction': 'sucrose + H2O → D-fructose + D-glucose', 'products_reason': ''})
    if [(p['name'], bool(p['chebi']), bool(p['smiles'])) for p in got['products']] != [('D-fructose', True, True), ('D-glucose', True, True)]:
        fails.append(f"BRENDA's products take ChEBI's compound for their names: {got['products']}")
    check('BRENDA, another paper\'s entry', record(**{**sucrose, 'pubmed_id': '7'}),
          {'products_source': 'brenda', 'brenda_found_by': 'ec', 'reaction': 'sucrose + H2O → D-fructose + D-glucose'})
    check('BRENDA, two product sets', record(substrate_name='raffinose', ec_number='3.2.1.26',
                                             smiles='OC[C@H]1O[C@@](CO)(O[C@H]2O[C@H](CO[C@H]3O[C@H](CO)[C@H](O)[C@H](O)[C@H]3O)[C@@H](O)[C@H](O)[C@H]2O)[C@@H](O)[C@@H]1O'),
          {'products_reason': 'several_reactions', 'products_source': ''})
    check('BRENDA, products not known', record(substrate_name='maltose', ec_number='3.2.1.26',
                                               smiles='OC[C@H]1O[C@H](O[C@H]2[C@H](O)[C@@H](O)C(O)O[C@@H]2CO)[C@H](O)[C@@H](O)[C@@H]1O'),
          {'products_reason': 'no_rhea_reaction', 'products_source': ''})
    # BRENDA writes substrates = products as studied: a substrate among the products takes the reverse reaction only when
    # BRENDA marks it reversible or the record's cosubstrate is among the products too
    check('BRENDA, the reverse of a reversible entry', record(
        substrate_name='glycerone phosphate', smiles='OCC(=O)COP(=O)(O)O', ec_number='4.1.2.13', pubmed_id='8',
        cosubstrate='glyceraldehyde 3-phosphate'),
        {'reaction': 'glycerone phosphate + D-glyceraldehyde 3-phosphate → D-fructose 1,6-bisphosphate'})
    check('BRENDA, the reverse of an oxidase', record(substrate_name='HMFCA', smiles='O=Cc1ccc(CO)o1', ec_number='1.1.3.47',
                                                      pubmed_id='8'), {'products_source': ''})
    check('BRENDA, a cosubstrate the entry does not hold', record(**sucrose, cosubstrate='NAD+'),
          {'products_reason': 'no_rhea_reaction', 'products_source': ''})
    check('BRENDA, a partial activity', record(**sucrose, conditions='half-reaction; 50 mM acetate buffer'),
          {'products_reason': 'partial_reaction'})
    # the printed name decides when ChEBI does not give BRENDA's name; never against the skeleton ChEBI draws for it
    suc_pna = 'OC(=O)CCC(=O)N[C@@H](C)C(=O)N[C@@H](C)C(=O)N1CCC[C@H]1C(=O)N[C@@H](Cc1ccccc1)C(=O)Nc1ccc(cc1)[N+](=O)[O-]'
    check('BRENDA, the printed name', record(substrate_name='Suc-AAPF-pNA', substrate_full_name='N-succinyl-Ala-Ala-Pro-Phe-4-nitroanilide',
                                            ec_number='3.4.21.62', smiles=suc_pna, pubmed_id='5'),
          {'brenda_found_by': 'paper', 'reaction': 'N-succinyl-Ala-Ala-Pro-Phe-4-nitroanilide + H2O → N-succinyl-Ala-Ala-Pro-Phe + 4-nitroaniline'})
    check('BRENDA, the printed name over another skeleton', record(**{**sucrose, 'smiles': 'CCO'}),
          {'products_source': '', 'products_reason': 'no_rhea_reaction'})
    # products with more carbon than the substrates, where every participant is drawn: alternatives written as one
    # reaction, or a misnamed product (the paper check of 2026-12-16 found both); a name cut off is no product
    for name, kw, why in (
            ('two cleavages in one equation', dict(substrate_name='Gly-Phe-Leu', ec_number='3.4.24.27',
                                                   smiles='NCC(=O)N[C@@H](Cc1ccccc1)C(=O)N[C@@H](CC(C)C)C(=O)O'), 'products_unbalanced'),
            ('a misnamed product', dict(substrate_name='cyclohexanol', smiles='OC1CCCCC1', ec_number='1.1.99.1'), 'products_unbalanced'),
            ('a name cut off', dict(substrate_name='phloretin', smiles='Oc1ccc(CCC(=O)c2c(O)cc(O)cc2O)cc1', ec_number='1.1.99.1'),
             'unknown_products')):
        got = check(f'BRENDA, {name}', record(**kw, pubmed_id='10'), {'products_source': ''})
        if why not in got['products_how']:
            fails.append(f"BRENDA, {name}: refused for another reason ({got['products_how']})")
    # a BRENDA name ChEBI does not give matches through OPSIN's reading of it (never a published structure)
    got = check('BRENDA, OPSIN reading', record(substrate_name='pNP-butyrate', smiles='CCCC(=O)Oc1ccc([N+](=O)[O-])cc1',
                                                 ec_number='3.1.1.1', pubmed_id='12'),
                {'brenda_found_by': 'paper', 'reaction': '4-nitrophenyl-butanoat + H2O → 4-nitrophenol + butanoate'})
    if 'OPSIN' not in got['products_how']:
        fails.append(f"BRENDA, OPSIN reading: {got['products_how']}")
    # entries naming the same products otherwise (an anomer drawn or not) are one product set; another product is not
    cellobiose = dict(substrate_name='cellobiose', ec_number='3.2.1.21',
                      smiles='OC[C@H]1O[C@@H](O[C@H]2[C@H](O)[C@@H](O)C(O)O[C@@H]2CO)[C@H](O)[C@@H](O)[C@@H]1O')
    check('BRENDA, one product written two ways', record(**cellobiose, pubmed_id='13'), {'brenda_found_by': 'paper'})
    check('BRENDA, two product sets', record(**cellobiose, pubmed_id='99'), {'products_reason': 'several_reactions'})
    # a record with no EC number: the BRENDA entries that cite its paper, of any EC number
    lactose = dict(substrate_name='lactose', smiles='OC[C@H]1O[C@@H](O[C@H]2[C@H](O)[C@@H](O)C(O)O[C@@H]2CO)[C@H](O)[C@@H](O)[C@H]1O')
    check('no EC: the paper\'s BRENDA entry', record(**lactose, pubmed_id='16'),
          {'brenda_found_by': 'paper', 'brenda_ec': '3.2.1.23', 'reaction': 'lactose + H2O → D-galactose + D-glucose'})
    check('no EC, no entry', record(**lactose, pubmed_id='17'), {'products_reason': 'no_ec_or_uniprot'})
    # a class participant (Rhea draws it with '*'): its member's products when the other side is fully drawn
    dttp = 'Cc1cn([C@H]2C[C@H](O)[C@@H](COP(=O)(O)OP(=O)(O)OP(=O)(O)O)O2)c(=O)[nH]c1=O'
    got = check('class participant', record(substrate_name='dTTP', smiles=dttp, ec_number='2.7.7.7',
                                            cosubstrate='24-mer/36-mer primer-template DNA'),
                {'rhea_id': 'RHEA:22508', 'reaction': "DNA(n) + a 2'-deoxyribonucleoside 5'-triphosphate → DNA(n+1) + diphosphate"})
    if [x['name'] for x in got['products']] != ['DNA(n+1)', 'diphosphate']:
        fails.append(f"class participant products: {got['products']}")
    # ... and only a member: a ribonucleotide, with its 2'-hydroxyl, is no 2'-deoxyribonucleoside 5'-triphosphate (20519499's
    # rCTP with DNA polymerase beta), nor is a 2'-fluoro analogue
    for name, sugar in (('rTTP', '[C@H]2[C@H](O)[C@H](O)'), ("2'-F-dTTP", '[C@H]2[C@H](F)[C@H](O)')):
        check(f'class participant, not a member: {name}', record(
            substrate_name=name, smiles=dttp.replace('[C@H]2C[C@H](O)', sugar), ec_number='2.7.7.7', cosubstrate='24-mer/36-mer primer-template DNA'),
            {'rhea_id': '', 'products_source': ''})
    # no class is written as a product (Rhea's 'a dialkyl phosphate'); the test substrate's own products follow (7.)
    got = check('class participant, a class written as product', record(substrate_name='paraoxon', ec_number='3.1.8.1',
                                                                       smiles='CCOP(=O)(OCC)Oc1ccc(cc1)[N+](=O)[O-]'),
                {'products_source': 'structure', 'reaction': 'paraoxon + H2O → diethyl hydrogen phosphate + 4-nitrophenol'})
    if 'a dialkyl phosphate' in got['reaction']:
        fails.append('class participant: a class written as product')
    # a macromolecule substrate named as Rhea's polymer participant (tRNACys is tRNA(Cys))
    check('tRNA by name', record(substrate_name='tRNACys', smiles='', smiles_how='macromolecule or generic name ("tRNACys")',
                                 ec_number='6.1.1.16', cosubstrate='cysteine; ATP'),
          {'rhea_id': 'RHEA:10034', 'reaction': 'tRNA(Cys) + L-cysteine + ATP → L-cysteinyl-tRNA(Cys) + AMP + diphosphate'})
    check('tRNA of another amino acid', record(substrate_name='tRNALeu', smiles='', smiles_how='macromolecule or generic name',
                                               ec_number='6.1.1.16', cosubstrate='cysteine; ATP'), {'products_reason': 'generic_substrate'})
    # Rhea first; with several Rhea reactions, only the paper's own BRENDA entry may choose
    check('Rhea before BRENDA', record(**lactate, uniprot_id='P00338', ec_number='1.1.1.27', pubmed_id='9'),
          {'products_source': 'rhea', 'rhea_id': 'RHEA:10000'})
    check('several Rhea reactions, BRENDA of another paper', record(**lactate, ec_number='1.1.1.27'),
          {'products_reason': 'several_reactions'})
    check('several Rhea reactions, the paper\'s BRENDA entry', record(**lactate, ec_number='1.1.1.27', pubmed_id='9'),
          {'products_source': 'brenda', 'brenda_found_by': 'paper', 'reaction': '(S)-lactate + NAD+ → pyruvate + NADH + H+'})
    # coefficients, and the equation without the flat file's trail
    got = check('BRENDA coefficients', record(substrate_name='2,6-dimethoxyphenol', smiles='COc1cccc(OC)c1O', ec_number='1.11.1.16',
                                              pubmed_id='6', cosubstrate='H2O2'),
                {'reaction': '2 2,6-dimethoxyphenol + H2O2 → coerulignone + 2 H2O'})
    if got['products'] and got['products'][-1].get('count') != 2:
        fails.append(f"BRENDA's count: {got['products']}")
    for value, want in (('GTP + H2O = GDP + phosphate  |#58# GDP binding structure analysis | {ir} <1,2,4>', 'GTP + H2O = GDP + phosphate'),
                        ('CoA + acetoacetyl-CoA = 2 acetyl-CoA {r}', 'CoA + acetoacetyl-CoA = 2 acetyl-CoA'),
                        ('pectic acid + H2O = D-galacturonic acid + ?  |#2# traces <2>| <1,2,3>', 'pectic acid + H2O = D-galacturonic acid + ?')):
        if products.brenda_equation(value) != want:
            fails.append(f'brenda_equation({value!r}) = {products.brenda_equation(value)!r}')
    # 7. a hydrolase's test substrate, where neither database has a reaction: cut by water at the bond to the group it
    # releases, both products drawn from its structure and named (Rhea's or ChEBI's name by structure, else the printed
    # name less the group's token)
    pnp_butanoate = dict(substrate_name='4-nitrophenyl butanoate', smiles='CCCC(=O)Oc1ccc(cc1)[N+](=O)[O-]', pubmed_id='30')
    got = check('test substrate: an ester', record(**pnp_butanoate, ec_number='3.1.1.1'),
                {'products_source': 'structure', 'reaction': '4-nitrophenyl butanoate + H2O → butyric acid + 4-nitrophenol',
                 'rhea_id': '', 'brenda_ec': ''})
    if [(p['chebi'], p['smiles']) for p in got['products']] != [('CHEBI:30772', 'CCCC(=O)O'),
                                                                 ('CHEBI:57917', 'O=[N+]([O-])c1ccc(O)cc1')]:
        fails.append(f"test substrate products: {got['products']}")
    check('test substrate: a peptide anilide, named as printed',
          record(substrate_name='Suc-Ala-Ala-Pro-Phe-pNA', pubmed_id='30', ec_number='3.4.21.1',
                 smiles='OC(=O)CCC(=O)N[C@@H](C)C(=O)N[C@@H](C)C(=O)N1CCC[C@H]1C(=O)N[C@@H](Cc1ccccc1)C(=O)Nc1ccc(cc1)[N+](=O)[O-]'),
          {'products_source': 'structure', 'reaction': 'Suc-Ala-Ala-Pro-Phe-pNA + H2O → Suc-Ala-Ala-Pro-Phe + 4-nitroaniline'})
    check('test substrate: a phosphate, no polymer name',
          record(substrate_name='pNPP', smiles='O=P(O)(O)Oc1ccc(cc1)[N+](=O)[O-]', ec_number='3.1.3.1', pubmed_id='30'),
          {'reaction': 'pNPP + H2O → phosphoric acid + 4-nitrophenol'})
    check('test substrate: one sugar, no polymer name',
          record(substrate_name='4MU-beta-Man', ec_number='3.2.1.25', pubmed_id='30',
                 smiles='Cc1cc(=O)oc2cc(O[C@@H]3O[C@H](CO)[C@@H](O)[C@H](O)[C@@H]3O)ccc12'),
          {'reaction': '4MU-beta-Man + H2O → beta-D-mannose + 4-methylumbelliferone'})
    # the sugar keeps its anomer: the group is cut off at its own carbon, and the anomeric carbon keeps every bond it has.
    # With the bond to that carbon taken off and a new one put on, the centre came out inverted for about half of all
    # drawings (RDKit reads a centre by the order of its atom's bonds): these two gave alpha-D-galactose and beta-L-fucose
    for name, smi, sugar in (('2-naphthyl beta-D-galactopyranoside', 'OC[C@H]1O[C@@H](Oc2ccc3ccccc3c2)[C@H](O)[C@@H](O)[C@H]1O', 'beta-D-galactose'),
                             ('4-nitrophenyl alpha-L-fucopyranoside', 'C[C@@H]1O[C@@H](Oc2ccc([N+](=O)[O-])cc2)[C@@H](O)[C@H](O)[C@@H]1O', 'alpha-L-fucose'),
                             ('4-nitrophenyl beta-D-glucopyranoside', 'OC[C@H]1O[C@@H](Oc2ccc(cc2)[N+](=O)[O-])[C@H](O)[C@@H](O)[C@@H]1O', 'beta-D-glucose'),
                             ('4-nitrophenyl alpha-D-glucopyranoside', 'OC[C@H]1O[C@H](Oc2ccc(cc2)[N+](=O)[O-])[C@H](O)[C@@H](O)[C@@H]1O', 'alpha-D-glucose')):
        got = products.released_find(record(substrate_name=name, smiles=smi, ec_number='3.2.1.21', pubmed_id='30'), t)
        want = products.inchikey(products.name_compound(sugar, t)[1])
        if not want or not got or products.inchikey(got['products'][0]['smiles']) != want or products.anomers(got['products'][0]['name']) != products.anomers(sugar):
            fails.append(f"test substrate: {name} gives {sugar}, as it is drawn: {got and got['reaction']}")
    # ChEBI draws chitosan as its unit, beta-D-glucosamine: the sugar is named as the sugar (POLYMER_NAME)
    check('test substrate: a sugar ChEBI also files as its polymer',
          record(substrate_name='GlcN-pNP', smiles='N[C@H]1[C@H](Oc2ccc([N+](=O)[O-])cc2)O[C@H](CO)[C@@H](O)[C@@H]1O', ec_number='3.2.1.165',
                 pubmed_id='30'), {'reaction': 'GlcN-pNP + H2O → beta-D-glucosamine + 4-nitrophenol'})
    from rdkit import Chem
    import random
    glucoside = Chem.MolFromSmiles('OC[C@H]1O[C@@H](Oc2ccc(cc2)[N+](=O)[O-])[C@H](O)[C@@H](O)[C@@H]1O')
    beta_glucose = products.inchikey('OC[C@H]1O[C@@H](O)[C@H](O)[C@@H](O)[C@@H]1O')
    shuffle, made = random.Random(7), set()
    for _ in range(24):  # the same glucoside with its atoms in another order each time
        order = list(range(glucoside.GetNumAtoms()))
        shuffle.shuffle(order)
        m = Chem.MolFromSmiles(Chem.MolToSmiles(Chem.RenumberAtoms(glucoside, order), canonical=False))
        x = next(a.GetIdx() for a in m.GetAtoms() if a.GetSymbol() == 'O' and not a.IsInRing() and {n.GetIsAromatic() for n in a.GetNeighbors()} == {True, False})
        y = next(n.GetIdx() for n in m.GetAtomWithIdx(x).GetNeighbors() if not n.GetIsAromatic())
        cut = products.released_cut(m, x, y)
        made.add((products.inchikey(cut[1]) == beta_glucose, products.inchikey(cut[0]) == products.inchikey('Oc1ccc(cc1)[N+](=O)[O-]')) if cut else None)
    if made != {(True, True)}:
        fails.append(f'test substrate: the cut keeps the anomeric centre in every atom order, and frees 4-nitrophenol: {made}')
    # a structure of the other anomer than the record's own name states is not the record's compound: no cut (SABIO-RK draws
    # its 'p-Nitrophenol alpha-D-xylopyranoside' as the beta-xyloside); a sugar a lookup drew with no configuration neither,
    # while a record's own structure is cut as it is drawn
    xyloside, flat = 'O=[N+]([O-])c1ccc(O[C@@H]2OC[C@@H](O)[C@H](O)[C@H]2O)cc1', 'O=[N+]([O-])c1ccc(OC2OC(CO)C(O)C(O)C2O)cc1'
    for what, w, cut in (('the anomer its name states', record(substrate_name='pNP-beta-D-Xyl', smiles=xyloside, ec_number='3.2.1.37'), True),
                         ('no anomer named', record(substrate_name='pNPX', smiles=xyloside, ec_number='3.2.1.37'), True),
                         ('the other anomer than its name states', record(substrate_name='pNP-alpha-D-Xyl', smiles=xyloside, ec_number='3.2.1.37'), False),
                         ('... in its full name', record(substrate_name='pNPX', substrate_full_name='4-nitrophenyl α-D-xylopyranoside',
                                                         smiles=xyloside, ec_number='3.2.1.37'), False),
                         ('a flat sugar of its own', record(substrate_name='pNP-alpha-D-Glc', smiles=flat, ec_number='3.2.1.20'), True),
                         ('a flat sugar looked up for the name', {**record(substrate_name='pNP-alpha-D-Glc', smiles=flat, ec_number='3.2.1.20'),
                                                                  'looked_up': True}, False)):
        if (products.released_find(w, t) is not None) != cut:
            fails.append(f"test substrate: {what}: {'not ' if cut else ''}cut")
    for name, want in (('β-naphthyl alpha-D-galactopyranoside', {'alpha'}), ('pNP-β-Glc', {'beta'}), ('2-naphthyl acetate', set()),
                       ('N-acetyl-beta-D-glucosamine', {'beta'}), ('4-nitrophenyl N-acetyl-α-D-galactosaminide', {'alpha'}),
                       ('beta-naphthylamide', set()), ('D-glucose', set())):
        if products.anomers(name) != want:
            fails.append(f'anomers({name!r}): {products.anomers(name)}')
    maltoside = 'OC[C@H]1O[C@H](O[C@H]2[C@H](O)[C@@H](O)[C@@H](Oc3ccc(cc3)[N+](=O)[O-])O[C@@H]2CO)[C@H](O)[C@@H](O)[C@@H]1O'
    for name, w in (('a sugar chain', record(substrate_name='pNP-maltoside', smiles=maltoside, ec_number='3.2.1.20')),
                    ('not a hydrolase', record(**pnp_butanoate, ec_number='2.3.1.1')),
                    ('another cosubstrate', record(**pnp_butanoate, ec_number='3.1.1.1', cosubstrate='NAD+')),
                    ('an ether', record(substrate_name='4-nitrophenyl ethyl ether', smiles='CCOc1ccc(cc1)[N+](=O)[O-]',
                                        ec_number='3.1.1.1'))):
        if check(f'test substrate: {name}', w, {})['products_source'] == 'structure':
            fails.append(f'test substrate: {name} was given products')
    # 10978616's Lys- and Phe-AMC, which the earlier version drew as the D forms (DRAWN_D), are not cut into D-amino acids;
    # its L-drawn Met-AMC is cut, and so is the same drawing in another paper
    for res, smi in (('Lys', 'Cc1cc(=O)oc2cc(N=C(O)[C@H](N)CCCCN)ccc12'), ('Phe', 'Cc1cc(=O)oc2cc(N=C(O)[C@H](N)Cc3ccccc3)ccc12'),
                     ('Met', 'CSCC[C@H](N)C(O)=Nc1ccc2c(C)cc(=O)oc2c1')):
        for pm in ('10978616', '30'):
            check(f'{res}-AMC of {pm}', record(substrate_name=f'{res}-4-methylcoumaryl-7-amide', smiles=smi, ec_number='3.4.11.14', pubmed_id=pm),
                  {'products_source': '' if pm == '10978616' and res != 'Met' else 'structure'})
    if products.released_find(record(**pnp_butanoate, ec_number='3.1.1.1', cosubstrate='H2O'), t) is None:
        fails.append('test substrate: water named as the cosubstrate')
    # a drawing in two pieces that is no salt is not cut (the earlier version's Z-Phe-Arg-AMC, drawn as Arg-AMC beside Z-Phe,
    # gave L-arginine); a hydrochloride is
    zfr = 'Cc1cc(=O)oc2cc(NC(=O)[C@@H](N)CCCNC(=N)N)ccc12.O=C(N[C@@H](Cc1ccccc1)C(=O)O)OCc1ccccc1'
    if products.released_find(record(substrate_name='Z-Phe-Arg-AMC', smiles=zfr, ec_number='3.4.22.1', pubmed_id='30'), t) is not None:
        fails.append('test substrate: a drawing in two pieces was cut')
    salt = record(substrate_name='Leu-AMC', smiles='CC1=CC(=O)OC2=C1C=CC(=C2)NC(=O)C(CC(C)C)N.Cl', ec_number='3.4.11.18', pubmed_id='30')
    if products.released_find(salt, t) is None:
        fails.append('test substrate: a hydrochloride was not cut')
    # no cut at a phosphorus that carries a hydrogen: ChEBI files an H-phosphonate diester under 'p-nitrophenyl phenyl
    # phosphonate' (CHEBI:91050), which gave records of the phenylphosphonate monoester 'phenyl hydrogen phosphonate'; the
    # monoester itself is cut
    for what, smi, cut in (('an H-phosphonate ester', 'O=[N+]([O-])c1ccc(O[PH](=O)Oc2ccccc2)cc1', False),
                           ('a phenylphosphonate ester', 'O=[N+]([O-])c1ccc(OP(=O)(O)c2ccccc2)cc1', True)):
        got = products.released_find(record(substrate_name='p-nitrophenyl phenylphosphonate', smiles=smi, ec_number='3.1.4.1',
                                            pubmed_id='30'), t)
        if (got is not None) != cut or cut and not got['reaction'].endswith(' + 4-nitrophenol'):
            fails.append(f"test substrate: {what} {'was not' if cut else 'was'} cut: {got and got['reaction']}")
    # 8. SABIO-RK's entries for the record's own paper, last: the one product set its entries of the record's enzyme
    # give with the substrate among their substrates (and on no other side), the cosubstrate there too, every product a
    # drawn compound with a whole-number count; SABIO-RK's names, and its ChEBI entry's structure where it draws none
    fumarate = dict(substrate_name='fumarate', smiles='O=C(O)/C=C/C(=O)O', ec_number='4.2.1.2', pubmed_id='40')
    got = check('SABIO-RK, the paper\'s entry', record(**fumarate, uniprot_id='P10001'), {
        'products_source': 'sabio', 'sabio_entry': '501', 'sabio_found_by': 'paper', 'rhea_id': '', 'brenda_ec': '',
        'reaction': 'Fumarate + H2O → (S)-Malate', 'products_reason': ''})
    if got['products'] != [{'name': '(S)-Malate', 'chebi': 'CHEBI:30797', 'smiles': 'O=C(O)C[C@H](O)C(=O)O'}]:
        fails.append(f"SABIO-RK products (ChEBI's structure, with the stereo SABIO-RK's drawing leaves out): {got['products']}")
    check('SABIO-RK, by its ChEBI ID', record(**{**fumarate, 'substrate_chebi': 'CHEBI:29806', 'substrate_inchikey': 'x',
                                                 'smiles': 'O=C([O-])/C=C/C(=O)[O-]'}), {'sabio_entry': '501'})
    check('SABIO-RK, no EC number and no UniProt entry', record(**{**fumarate, 'ec_number': ''}),
          {'products_source': 'sabio', 'sabio_entry': '501'})
    for name, kw in (('an entry of another UniProt entry', dict(uniprot_id='P99999')), ('another EC number', dict(ec_number='4.2.1.3')),
                     ('a partial EC number of another class', dict(ec_number='1.1.1.1', pubmed_id='46'))):
        got = check(f'SABIO-RK, {name}', record(**{**fumarate, **kw}), {'products_source': ''})
        if 'another_enzyme' not in got['products_how']:
            fails.append(f'SABIO-RK, {name}: refused for another reason ({got["products_how"]})')
    check('SABIO-RK, a partial EC number it starts with', record(**{**fumarate, 'pubmed_id': '46'}), {'sabio_entry': '511'})
    check('SABIO-RK, a provisional EC number', record(**{**fumarate, 'pubmed_id': '49', 'ec_number': '3.4.22.n14'}), {'sabio_entry': '517'})
    # every EC number of the field is read: a complex's, a bare class digit
    dhap = dict(substrate_name='DHAP', smiles='OCC(=O)COP(=O)(O)O', pubmed_id='54', cosubstrate='NADH')
    got = check('SABIO-RK, a complex of other EC numbers', record(**dhap, ec_number='1.1.99.5', uniprot_id='P32191'),
                {'products_source': ''})
    if 'another_enzyme 2' not in got['products_how']:
        fails.append(f"SABIO-RK, a complex of other EC numbers: refused for another reason ({got['products_how']})")
    check('SABIO-RK, one EC number of a complex', record(**dhap, ec_number='3.1.3.21'), {'sabio_entry': '519'})
    check('SABIO-RK, another class', record(**{**fumarate, 'pubmed_id': '55'}), {'products_source': ''})
    check('SABIO-RK, its class', record(**{**fumarate, 'pubmed_id': '55', 'ec_number': '3.1.1.1'}), {'sabio_entry': '521'})
    check('SABIO-RK, another provisional EC number', record(**{**fumarate, 'pubmed_id': '49', 'ec_number': '3.4.22.n15'}),
          {'products_source': ''})
    check('SABIO-RK, the other stereoisomer', record(**{**fumarate, 'pubmed_id': '42', 'ec_number': '1.1.1.37',
                                                       'substrate_name': '(R)-malate', 'smiles': 'O=C(O)C[C@@H](O)C(=O)O'}),
          {'products_source': ''})
    for name, kw, why in (
            ('the substrate on both sides', dict(substrate_name='alanine', smiles='CC(N)C(=O)O', ec_number='5.1.1.10',
                                                 pubmed_id='41'), 'substrate_on_both_sides'),
            ('an undrawn product', dict(substrate_name='succinate', smiles='O=C(O)CCC(=O)O', ec_number='1.3.99.1',
                                        pubmed_id='41'), 'products_not_drawn'),
            ('a product of no whole-number count', dict(**{**fumarate, 'pubmed_id': '41'}), 'products_not_drawn'),
            ('a cosubstrate the entry lacks', dict(**fumarate, cosubstrate='NAD+'), 'cosubstrate_not_in_reaction'),
            ('the substrate among the products only', dict(**{**fumarate, 'pubmed_id': '45'}), 'substrate_among_products')):
        got = check(f'SABIO-RK, {name}', record(**kw), {'products_source': ''})
        if why not in got['products_how']:
            fails.append(f'SABIO-RK, {name}: refused for another reason ({got["products_how"]})')
    check('SABIO-RK, a transport entry', record(**{**fumarate, 'pubmed_id': '44'}), {'products_source': ''})
    got = check('SABIO-RK, more carbon in the products', record(**{**fumarate, 'pubmed_id': '47'}), {'products_source': ''})
    if 'products_unbalanced' not in got['products_how']:
        fails.append(f'SABIO-RK, more carbon in the products: refused for another reason ({got["products_how"]})')
    # a ChEBI ID SABIO-RK gives a compound it draws as another one is not that compound's: never its product's ID or
    # structure, nor a match for the record's substrate
    got = check('SABIO-RK, an annotation of another compound', record(**{**fumarate, 'pubmed_id': '48'}), {'sabio_entry': '515'})
    if got['products'] != [{'name': '(S)-Malate', 'chebi': 'CHEBI:30797', 'smiles': 'O=C(O)C[C@H](O)C(=O)O'}]:
        fails.append(f"SABIO-RK, an annotation of another compound: {got['products']}")
    # stereo: an ID whose structure has the drawing's skeleton and other stereo is not the compound's (SABIO-RK's drawn
    # trans 'Fumarate' listing maleic acid's ID); a record of the other isomer matches it by neither ID nor structure
    maleate = dict(substrate_name='maleate', smiles='O=C(O)/C=C\\C(=O)O', substrate_chebi='CHEBI:18300', ec_number='4.2.1.2',
                   pubmed_id='53')
    check('SABIO-RK, the cis isomer against a trans-drawn entry', record(**maleate), {'products_source': ''})
    check('SABIO-RK, the trans isomer it draws', record(**{**fumarate, 'pubmed_id': '53'}), {'sabio_entry': '518'})
    check('SABIO-RK, a ChEBI ID the record\'s own structure contradicts', record(**{**maleate, 'substrate_chebi': 'CHEBI:18012',
                                                                                    'pubmed_id': '56'}), {'products_source': ''})
    check('SABIO-RK, the ChEBI ID of the isomer it draws', record(**{**fumarate, 'pubmed_id': '56', 'substrate_chebi': 'CHEBI:18012'}),
          {'sabio_entry': '523'})
    # a compound SABIO-RK does not draw, listed with rival isomers' IDs: the one ChEBI names as SABIO-RK does
    check('SABIO-RK, a rival isomer\'s ID beside the named one', record(**{**maleate, 'pubmed_id': '57'}), {'products_source': ''})
    check('SABIO-RK, the named isomer\'s ID', record(**{**fumarate, 'pubmed_id': '57', 'substrate_chebi': 'CHEBI:18012'}),
          {'sabio_entry': '524'})
    # a product SABIO-RK lists with another isomer's ID first takes the one ChEBI names as SABIO-RK does
    info = products.chebi_names()[0]
    for name, ids, smi, want in (
            ('Cellotetraose', ['CHEBI:61988', 'CHEBI:62974'],  # alpha-maltotetraose first, as SABIO-RK lists them
             'OCC4OC(OC1C(O)C(O)C(OC1(CO))OC2C(O)C(O)C(OC2(CO))OC3C(O)C(O)C(O)OC3(CO))C(O)C(O)C4(O)', 'CHEBI:62974'),
            ('all-trans-Retinal', ['CHEBI:45487', 'CHEBI:15035', 'CHEBI:17898'],  # 13-cis-retinal first
             'CC(=CC=O)C=CC=C(C)C=CC1=C(C)CCCC1(C)(C)', 'CHEBI:17898')):
        got = products.sabio_product({'cid': name, 'name': name, 'chebi': ids, 'smiles': [smi], 'count': 1}, t)
        if got != (want, info[want][2]):
            fails.append(f'SABIO-RK product {name}: {got[0]}, not {want}')
    # an isotope-labelled form is another compound, not a rival isomer that would void the unlabelled one
    glucose = {'cid': 'Glucose', 'name': 'Glucose', 'chebi': ['CHEBI:88300', 'CHEBI:17925'], 'smiles': ['OCC1OC(O)C(O)C(O)C1(O)']}
    if products.sabio_chebis(glucose) != ['CHEBI:17925']:
        fails.append(f'SABIO-RK, a labelled form: {products.sabio_chebis(glucose)}')
    check('SABIO-RK, a substrate matched only by another compound\'s ID', record(
        substrate_name='sucrose', smiles=sucrose['smiles'], substrate_chebi='CHEBI:17992', ec_number='4.2.1.2', pubmed_id='48'),
        {'products_source': ''})
    check('SABIO-RK, a cosubstrate the entry holds', record(substrate_name='L-malate', smiles='O=C(O)C[C@H](O)C(=O)O', ec_number='1.1.1.37',
                                                          pubmed_id='42', cosubstrate='NAD (2 mM)'),
          {'sabio_entry': '506', 'reaction': '(S)-Malate + NAD+ → Oxaloacetate + NADH + H+'})
    check('SABIO-RK, two product sets', record(substrate_name='sucrose', smiles=sucrose['smiles'], ec_number='2.4.1.7', pubmed_id='43'),
          {'products_source': '', 'products_reason': 'several_reactions'})
    check('SABIO-RK, the cosubstrate decides', record(substrate_name='sucrose', smiles=sucrose['smiles'], ec_number='2.4.1.7',
                                                      pubmed_id='43', cosubstrate='Pi'),
          {'sabio_entry': '507', 'reaction': 'Sucrose + Phosphate → alpha-D-Glucose 1-phosphate + D-Fructose'})
    check('SABIO-RK, a partial activity', record(**fumarate, conditions='half-reaction; 50 mM phosphate'),
          {'products_source': '', 'products_reason': 'partial_reaction'})
    # drawings are compared, and products published, with their amides drawn as amides (products.draw): RDKit draws an
    # InChI's amide as an imidic acid, as SABIO-RK's compounds and ChEBI's entries rebuilt from their InChI are drawn.
    # A record so drawn (9733680's GlcNAc-1-P from SABIO-RK, the anomer left open) is Rhea's amide-drawn compound, with
    # the anomer from the reaction; a record drawn as an amide is BRENDA's compound as ChEBI rebuilt it (20659527's
    # UDP-MurNAc-L-Ala as the fifth pass stores it, the anomer left open) and SABIO-RK's imidic one, whose product is
    # published as its amide; a test substrate so drawn is cut at its anilide; ChEBI's N-acetyl-L-histidine is published
    # as an amide
    from rdkit import Chem
    canon = lambda s: Chem.MolToSmiles(Chem.MolFromSmiles(s))
    glcnac1p = 'CC(O)=N[C@H]1C(OP(=O)(O)O)O[C@H](CO)[C@@H](O)[C@@H]1O'
    check('an imidic acid drawing: Rhea', record(substrate_name='GlcNAc-1-P', smiles=glcnac1p, ec_number='2.7.7.23',
                                                 cosubstrate='UTP'),
          {'rhea_id': 'RHEA:13509', 'reaction': 'N-acetyl-alpha-D-glucosamine 1-phosphate + UTP + H(+) → '
                                                'UDP-N-acetyl-alpha-D-glucosamine + diphosphate'})
    uma = ('CC(=O)N[C@H]1C(OP(=O)(O)OP(=O)(O)OC[C@H]2O[C@@H](n3ccc(O)nc3=O)[C@H](O)[C@@H]2O)O[C@H](CO)[C@@H](O)[C@@H]1'
           'O[C@H](C)C(=O)N[C@@H](C)C(=O)O')
    check('an imidic acid drawing: BRENDA', record(substrate_name='UMA (UDP-MurNAc-L-Ala)', ec_number='6.3.2.9', pubmed_id='27',
                                                   substrate_full_name='UDP-N-acetylmuramoyl-L-alanine', smiles=uma,
                                                   cosubstrate='ATP (2 mM), D-Glu (1 mM)'),
          {'products_source': 'brenda', 'brenda_found_by': 'paper'})
    got = check('an imidic acid drawing: SABIO-RK', record(substrate_name='GlcNAc-1-P', pubmed_id='58',
                                                           smiles=glcnac1p.replace('CC(O)=N', 'CC(=O)N')), {'sabio_entry': '525'})
    udp = 'CC(=O)N[C@H]1[C@@H](OP(O)(=O)OP(O)(=O)OC[C@H]2O[C@@H](n3ccc(=O)[nH]c3=O)[C@H](O)[C@@H]2O)O[C@H](CO)[C@@H](O)[C@@H]1O'
    if [p['smiles'] for p in got['products'] if p['name'] == 'UDP-N-acetyl-D-glucosamine'] != [canon(udp)]:
        fails.append(f"a product drawn as an imidic acid is published as its amide: {got['products']}")
    check('an imidic acid drawing: a test substrate', record(substrate_name='4-nitroacetanilide', ec_number='3.1.1.1', pubmed_id='30',
                                                            smiles='CC(O)=Nc1ccc(cc1)[N+](=O)[O-]'),
          {'products_source': 'structure', 'reaction': '4-nitroacetanilide + H2O → acetic acid + 4-nitroaniline'})
    nah = products.product_list([{'name': 'N-acetyl-L-histidine', 'count': 1, 'chebi': 'CHEBI:16437',
                                  'smiles': 'CC(O)=N[C@@H](Cc1cnc[nH]1)C(=O)O'}])
    if nah[0]['smiles'] != canon('CC(=O)N[C@@H](Cc1cnc[nH]1)C(=O)O'):
        fails.append(f'a product drawn as an imidic acid is published as its amide: {nah}')
    # and with their aromatic lactims and imines as oxo and amino forms (structures.ring_tautomer), as the sixth SMILES
    # pass stores a substrate: UDP-MurNAc-L-Ala so stored is BRENDA's compound as ChEBI rebuilt it, uracil drawn 4-hydroxy;
    # a UTP drawn 4-hydroxy is published as its oxo form
    check('an aromatic lactim drawing: BRENDA', record(substrate_name='UMA (UDP-MurNAc-L-Ala)', ec_number='6.3.2.9',
                                                       pubmed_id='27', substrate_full_name='UDP-N-acetylmuramoyl-L-alanine',
                                                       smiles=uma.replace('n3ccc(O)nc3=O', 'n3ccc(=O)[nH]c3=O'),
                                                       cosubstrate='ATP (2 mM), D-Glu (1 mM)'),
          {'products_source': 'brenda', 'brenda_found_by': 'paper'})
    utp = products.product_list([{'name': 'UTP', 'count': 1, 'chebi': 'CHEBI:46398',
                                  'smiles': 'Oc1ccn([C@@H]2O[C@H](COP(=O)(O)OP(=O)(O)OP(=O)(O)O)[C@@H](O)[C@H]2O)c(=O)n1'}])
    if utp[0]['smiles'] != canon('O=c1ccn([C@@H]2O[C@H](COP(=O)(O)OP(=O)(O)OP(=O)(O)O)[C@@H](O)[C@H]2O)c(=O)[nH]1'):
        fails.append(f'a product drawn as a lactim is published as its oxo form: {utp}')
    # Rhea's reaction of EC 2.3.1.99 makes the 4-O ester, bamboo's HQT (36305861) only the 3-O one (WRONG_RHEA): the paper's
    # records take its BRENDA entry, from either substrate; another paper's keep Rhea's
    own = {'products_source': 'brenda', 'brenda_found_by': 'paper', 'reaction': 'feruloyl-CoA + quinate → CoA + 3-O-feruloylquinate'}
    quinic = dict(substrate_name='Quinic acid', smiles='O=C(O)[C@]1(O)C[C@@H](O)[C@@H](O)[C@H](O)C1', substrate_chebi='CHEBI:17521',
                  cosubstrate='feruloyl-CoA', ec_number='2.3.1.99')
    check("a paper's own reaction, not the one Rhea lists: quinic acid", record(**quinic, pubmed_id='36305861'), own)
    check("a paper's own reaction, not the one Rhea lists: feruloyl-CoA", record(
        substrate_name='Feruloyl-CoA', smiles=structures.finish(SMILES[FERULOYL_COA])[0], cosubstrate='quinic acid',
        ec_number='2.3.1.99', pubmed_id='36305861'), own)
    check("Rhea's reaction of that EC number, for another paper", record(**quinic, pubmed_id='99'),
          {'products_source': 'rhea', 'rhea_id': 'RHEA:15021'})
    # the raspberry polyketide synthases PKS1 (Q9AU11) and PKS4 (B0LDU5): their UniProt entries' chalcone synthase reaction
    # is not the one of a record of benzalacetone synthase activity, EC 2.3.1.212 (WRONG_RHEA)
    malonyl = dict(substrate_name='malonyl-CoA', smiles=structures.finish(SMILES[MALONYL])[0])
    coumaroyl = dict(substrate_name='4-coumaroyl-CoA', smiles=structures.finish(SMILES[COUMAROYL_E])[0], ec_number='2.3.1.212')
    for acc in ('Q9AU11', 'B0LDU5'):
        check(f"{acc}, EC 2.3.1.212, 4-coumaroyl-CoA drawn (E): not chalcone synthase's reaction", record(**coumaroyl, uniprot_id=acc),
              {'rhea_id': '', 'products_reason': 'substrate_not_in_reactions'})
    check("Q9AU11, EC 2.3.1.212, malonyl-CoA: the EC number's reaction", record(**malonyl, uniprot_id='Q9AU11', ec_number='2.3.1.212'),
          {'rhea_id': 'RHEA:34483', 'rhea_found_by': 'ec'})
    check('Q9AU11 as a chalcone synthase', record(**malonyl, uniprot_id='Q9AU11', ec_number='2.3.1.74'), {'rhea_id': 'RHEA:11128'})
    check('B0LDU5, both reactions hold malonyl-CoA', record(**malonyl, uniprot_id='B0LDU5', ec_number='2.3.1.212'),
          {'products_reason': 'several_reactions'})
    # Rhea's reaction of EC 2.3.1.215 names its glucoside as a class, 26395841's BRENDA entry as malvidin's (WRONG_RHEA)
    acyl = dict(substrate_name='coumaroyl-CoA', smiles=coumaroyl['smiles'], ec_number='2.3.1.215')
    check("26395841's coumaroyl-CoA: malvidin's glucoside, not a class", record(**acyl, pubmed_id='26395841'), {
        'products_source': 'brenda', 'brenda_found_by': 'paper',
        'reaction': 'malvidin 3-O-beta-D-glucoside + coumaroyl-CoA → CoA + malvidin 3-O-(6-O-coumaroyl)-beta-D-glucoside'})
    check('that EC number, for another paper', record(**acyl, pubmed_id='99'), {'rhea_id': 'RHEA:35411'})
    # a ChEBI compound ChEBI does not draw is the drawn one of its name with stereo left open (one_compound): 4321764's
    # two entries, 'mevalonate' (CHEBI:25350) and '(R)-mevalonate', are one product set, so the paper's BRENDA entries
    # give its DL-HMG-CoA record their reaction (two sets would leave it to SABIO-RK), from the entry whose products are
    # all drawn (drawn_products), which also writes the two NADH the other entry wrote as one
    hmg = ('CC(O)(CC(=O)O)CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)'
           '[C@H](O)[C@@H]1OP(=O)(O)O')
    check('a ChEBI compound with no structure joins its drawn form', record(
        substrate_name='DL-HMG-CoA', substrate_full_name='DL-3-hydroxy-3-methylglutaryl coenzyme A', smiles=hmg,
        ec_number='1.1.1.-', cosubstrate='NADH', pubmed_id='60'),
        {'products_source': 'brenda', 'brenda_found_by': 'paper',
         'reaction': '(S)-3-hydroxy-3-methylglutaryl-CoA + 2 NADH + 2 H+ → (R)-mevalonate + CoA + 2 NAD+'})
    # of the entries of one product set, one whose products are all drawn gives the reaction: D-sorbitol with its
    # structure, not the bare 'sorbitol' (which the equation's sort order had picked)
    got = check('the entry with every product drawn', record(
        substrate_name='D-glucose', smiles='OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O', substrate_chebi='CHEBI:4167',
        ec_number='1.1.1.21', cosubstrate='NADPH', pubmed_id='61'),
        {'products_source': 'brenda', 'reaction': 'D-glucose + NADPH + H+ → D-sorbitol + NADP+'})
    if not all(p.get('smiles') for p in got.get('products') or [{}]):
        fails.append(f"the entry with every product drawn: products {got.get('products')}")
    check('but not one that leaves out the configuration another entry states', record(
        substrate_name='2-pentanone', smiles='CCCC(C)=O', ec_number='1.1.1.1', cosubstrate='NADH', pubmed_id='62'),
        {'products_source': 'brenda', 'reaction': '2-pentanone + NADH + H+ → (S)-2-pentanol + NAD+'})
    check('nor one whose drawing has other stereo only', record(
        substrate_name='cinnamaldehyde', smiles='O=C/C=C/c1ccccc1', ec_number='1.2.1.44', cosubstrate='NADP+', pubmed_id='63'),
        {'products_source': 'brenda', 'reaction': '(E)-cinnamaldehyde + CoA + NADP+ → trans-cinnamoyl-CoA + NADPH + H+'})
    check('nor one whose own configuration leaves the anomer out', record(
        substrate_name='GlcNAc-1-P', smiles='CC(=O)N[C@@H]1[C@@H](O)[C@H](O)[C@@H](CO)O[C@@H]1OP(=O)(O)O', ec_number='5.4.2.300',
        pubmed_id='64'), {'products_source': 'brenda', 'reaction':
                          'N-acetyl-alpha-D-glucosamine 1-phosphate → N-acetyl-alpha-D-glucosamine 6-phosphate'})
    check("nor one with fewer participants, another EC number's (7669808)", record(
        substrate_name='L-Leucine', smiles='CC(C)C[C@H](N)C(=O)O', cosubstrate='NAD+', pubmed_id='65'),
        {'products_source': 'brenda', 'brenda_ec': '1.4.1.23',
         'reaction': 'L-leucine + H2O + NAD+ → 2-oxoisohexanoate + NH3 + NADH + H+'})
    check('nor one that names the substrate as the racemate', record(
        substrate_name='L-asparagine', smiles='NC(=O)CC(N)C(=O)O', ec_number='1.4.3.2'),
        {'products_source': 'brenda', 'reaction': 'L-asparagine + H2O + O2 → alpha-ketosuccinamic acid + NH3 + H2O2'})
    check('but one that abbreviates it (2044840)', record(
        substrate_name='L-Asn', smiles='NC(=O)C[C@H](N)C(=O)O', ec_number='1.4.3.2'),
        {'products_source': 'brenda', 'reaction': 'L-Asn + H2O + O2 → 2-oxosuccinamic acid + NH3 + H2O2'})
    check('and one that states more', record(
        substrate_name='Amoxicillin', smiles='CC1(C)S[C@@H]2[C@H](NC(=O)[C@H](N)c3ccc(O)cc3)C(=O)N2[C@H]1C(=O)O',
        ec_number='3.5.2.6', pubmed_id='69'), {'products_source': 'brenda', 'reaction':
            f'amoxicillin + H2O → (2R,4S)-2-[(R)-{{{PENICILLOATE}}}(carboxy)methyl]-5,5-dimethyl-1,3-thiazolidine-4-carboxylic acid'})
    check('and one that draws another tautomer', record(
        substrate_name='D-histidine', smiles='N[C@H](Cc1cnc[nH]1)C(=O)O', ec_number='2.5.1.152', pubmed_id='70'),
        {'products_source': 'brenda', 'reaction': 'S-adenosyl-L-methionine + D-histidine → '
                                                  "N-[(3S)-3-amino-3-carboxypropyl]-D-histidine + S-methyl-5'-thioadenosine"})
    for a, c, want in (('mevalonate', '(R)-mevalonate', True), ('mevalonate', '(R)-mevalonolactone', False),
                       ('DL-mevalonate', '(R)-mevalonate', False),  # no ChEBI compound, no structure: no join
                       ('NAD(P)H', 'NADPH', False),  # ChEBI's NAD(P)H has no structure; its name is not NADPH's
                       ('sorbitol', 'D-sorbitol', True), ('erythrose', 'D-erythrose', True),
                       # a name that prints its own configuration is not a drawn compound of another one: ChEBI draws
                       # BRENDA's 'D-Leu' as the D-leucine residue, with '*', and not L-glucose, trans-stilbene oxide,
                       # alpha-endorphin; alpha and beta are a descriptor only before D or L
                       ('D-Leu', 'Leu', False), ('L-glucose', 'D-glucose', False), ('L-fructose', 'D-fructose', False),
                       ('trans-stilbene oxide', 'cis-stilbene oxide', False), ('alpha-endorphin', 'beta-endorphin', False),
                       ('naphthol', 'alpha-naphthol', False), ('NAD(P)H', 'alpha-NAD(P)H', False)):
        if products.one_compound(products.product_id({'name': a}, t), products.product_id({'name': c}, t)) != want:
            fails.append(f"one_compound({a!r}, {c!r}) is {not want}, expected {want}")
    # last: a record Rhea, BRENDA or the substrate's structure gives products keeps them
    check('Rhea before SABIO-RK', record(**lactate, uniprot_id='P00338', ec_number='1.1.1.27', pubmed_id='9'), {'products_source': 'rhea'})
    check('BRENDA before SABIO-RK', record(**lactate, ec_number='1.1.1.27', pubmed_id='9'), {'products_source': 'brenda'})
    check('the substrate\'s structure before SABIO-RK', record(**pnp_butanoate, ec_number='3.1.1.1'), {'products_source': 'structure'})
    if products.sabio_find(record(**pnp_butanoate, ec_number='3.1.1.1'), t, [], None, '', ['3.1.1.1'], s)[0] is None:
        fails.append('SABIO-RK: the test substrate\'s own entry')
    if s['id'].get('501') != '40' or '509' in s['id']:
        fails.append(f"SABIO-RK's entries by ID (a transport entry left out): {s['id']}")
    # the earlier version's records on the site (site_release.base_products): the same rules, from what they carry
    import json as _json
    d = Path(tempfile.mkdtemp())
    base = [{'pubmed_id': '1', 'ec_number': '3.2.1.26', 'uniprot_id': None, 'substrate_name': 'sucrose (at pH 4.5)',
             'smiles': sucrose['smiles']},
            {'supporting_pmids': ['9'], 'ec_number': '1.1.1.27', 'uniprot_id': 'P00338', 'substrate_name': 'L-lactate',
             'smiles': 'C[C@H](O)C(=O)O'},
            {'pubmed_id': '3', 'ec_number': '3.4.21.1', 'substrate_name': 'casein', 'smiles': ''},
            {'pubmed_id': '3', 'ec_number': '3.4.21.1', 'substrate_name': 'X-7', 'smiles': ''},
            # a cofactor names no partner: its EC number alone would decide the reaction (the partner keeps its own)
            {'pubmed_id': '20', 'ec_number': '2.7.1.11', 'substrate_name': 'ATP', 'smiles': SMILES[ATP]},
            {'pubmed_id': '20', 'ec_number': '2.7.1.11', 'substrate_name': 'fructose 6-phosphate', 'smiles': SMILES[FRU6P_B]},
            # the paper's own BRENDA entry is its reaction; the same entry found by the EC number alone is not
            {'pubmed_id': '21', 'ec_number': '2.7.1.300', 'substrate_name': 'ATP', 'smiles': SMILES[ATP]},
            {'pubmed_id': '22', 'ec_number': '2.7.1.300', 'substrate_name': 'ATP (at 30 degrees Celsius)', 'smiles': SMILES[ATP]},
            # ... and so is its paper's own SABIO-RK entry, also where Rhea gives a reaction by its EC number first
            {'pubmed_id': '42', 'ec_number': '1.1.1.37', 'substrate_name': 'NAD+',
             'smiles': products.chebi_names()[0]['CHEBI:15846'][2]},
            {'pubmed_id': '50', 'ec_number': '2.7.1.11', 'substrate_name': 'ATP', 'smiles': SMILES[ATP]}]
    (d / 'base.jsonl').write_text(''.join(_json.dumps(r) + '\n' for r in base))
    found = site_release.base_products(d / 'base.jsonl', d / 'base_products.json', t, b, s, lookups=d / 'lookups.json')
    got = [found[site_release.base_identity(r)] for r in base]
    want = [('brenda', 'sucrose + H2O → D-fructose + D-glucose', ''), ('rhea', '(S)-lactate + NAD(+) → pyruvate + NADH + H(+)', ''),
            ('', '', 'generic_substrate'), ('', '', 'no_substrate_structure'), ('', '', 'cofactor_substrate'),
            ('rhea', 'beta-D-fructose 6-phosphate + ATP → beta-D-fructose 1,6-bisphosphate + ADP + H(+)', ''),
            ('brenda', 'ATP + glycerol → ADP + sn-glycerol 3-phosphate', ''), ('', '', 'cofactor_substrate'),
            ('sabio', '(S)-Malate + NAD+ → Oxaloacetate + NADH + H+', ''),
            ('sabio', 'ATP + D-Fructose 6-phosphate → ADP + D-Fructose 1,6-bisphosphate', '')]
    if [(g.get('products_source', ''), g.get('reaction', ''), g.get('products_reason', '')) for g in got] != want:
        fails.append(f'base_products: {got}')
    if _json.loads((d / 'base_products.json').read_text()) != found or site_release.base_substrate_name('a; n b; a') != 'a; b':
        fails.append('base_products: the file it writes, or base_substrate_name')
    # a reaction SABIO-RK gives carries its entry, its route and SABIO-RK's terms; no other reaction carries them
    if (got[-2].get('sabio_entry'), got[-2].get('sabio_found_by'), got[-2].get('reaction_license')) != ('506', 'paper', site_release.SABIO_TERMS) \
            or any(g.get('reaction_license') or g.get('sabio_entry') for g in got[:-2]):
        fails.append(f'reaction_fields: SABIO-RK\'s entry, route and terms: {got}')
    for n, want in (('NADH', True), ('NAD(P)H', True), ('NADP+', True), ('NAD(+)', True), ('beta-NAD+', True), ('ATP', True),
                    ('acetyl-CoA', True), ('S-adenosylmethionine', True), ('reduced glutathione', True), ('O(2)', True),
                    ('NADH (at 24 degrees Celsius and pH 7.5)', True), ('NAD (under anaerobic conditions at 37 degrees Celsius)', True),
                    ('ATP analogue', False), ('L-lactate', False), ('NADH oxidase', False), ('phosphate', False),
                    ('(+)-catechin', False), ('NADH (at pH 7 with S2AL as substrate)', False),
                    ('ATP (in the presence of 0.2 mM dGTP)', False)):
        if products.cofactor(n) != want:
            fails.append(f'cofactor({n!r}) = {products.cofactor(n)}')
    for n, line, want in (('NAD+', 'L-lactate + NAD+', True), ('NAD+', 'pyruvate + NADH + H+', False), ('NADP+', 'L-lactate + NAD+', False),
                          ('NAD(P)+', 'L-lactate + NAD+', True), ('NAD(P)+', 'L-lactate + NADP+', True), ('NAD+', 'L-lactate + NAD(P)+', True),
                          ('NADH', 'pyruvate + NAD(P)H + H+', True), ('NAD(+) (at 40 degrees Celsius)', 'L-lactate + 2 NAD+', True),
                          ('beta-NAD+', 'L-lactate + NAD+', True), ('MgATP', '2 ATP + glycerol', True), ('ATP-Mg', 'ATP + glycerol', True),
                          ('Mg-ATP', 'ADP + glycerol', False), ('reduced CoA', 'acetate + CoA + ATP', True), ('CoA', 'acetyl-CoA + H2O', False),
                          ('GSH', '2 glutathione + H2O2', True), ('oxygen', '2 NADH + O2', True), ('O2', 'NADH + H2O2', False)):
        if products.holds_named({'reaction': f'{line} → ATP + NAD+ + NADP+ + O2'}, n, t) != want:
            fails.append(f'holds_named: {line!r} and {n!r}: {not want}')
    fails += cofactor_cases(t)
    fails += old_ec_cases(t, b, s)
    fails += sabio_rhea_cases()
    # what a reaction needs beside the record's substrate and the compounds its cosubstrate names (find(more=True), 'unnamed':
    # drawn compounds of the substrate's side, H2O and H+ aside), by each finder's own matching; the earlier version's
    # substrate lists are held to it (site_release.base_record). find() itself gives the reaction's fields alone
    f6p = dict(substrate_name='fructose 6-phosphate', smiles=structures.finish(SMILES[FRU6P_B])[0], ec_number='2.7.1.11')
    malate = dict(substrate_name='(S)-malate', smiles='O=C(O)C[C@H](O)C(=O)O', ec_number='1.1.1.37', pubmed_id='42')
    for what, w, source, want in (
            ('Rhea', record(**f6p), 'rhea', ['ATP']), ('Rhea, the cosubstrate named', record(**f6p, cosubstrate='MgATP'), 'rhea', []),
            ("BRENDA, the paper's entry", record(**lactate, ec_number='1.1.1.27', pubmed_id='9'), 'brenda', ['NAD+']),
            ('BRENDA, no EC number', record(**lactate, pubmed_id='9'), 'brenda', ['NAD+']),
            ('SABIO-RK', record(**malate), 'sabio', ['NAD+']), ('SABIO-RK, the cosubstrate named', record(**malate, cosubstrate='NAD+'), 'sabio', []),
            ('water is no such compound', record(**fumarate, uniprot_id='P10001'), 'sabio', []),
            ('no reaction', record(**lactate, ec_number='9.9.9.9'), '', [])):
        got = products.find(w, t, None, b, s, more=True)
        if got['products_source'] != source or got['unnamed'] != want or 'unnamed' in products.find(w, t, None, b, s):
            fails.append(f"the compounds a reaction needs beside the record's, {what}: {got['products_source']} {got['unnamed']}")
    # a class (drawn with '*') and a participant with no structure are no compound a record could have named
    side = [{'name': 'a quinone', 'chebi': 'CHEBI:132124', 'smiles': '*C1=C(*)C(=O)C(*)=C(*)C1=O'}, {'name': 'a protein', 'chebi': '', 'smiles': ''},
            {'name': 'pyruvate', 'chebi': PYRUVATE, 'smiles': 'CC(=O)C([O-])=O'}, {'name': 'H2O', 'chebi': 'CHEBI:15377', 'smiles': 'O'},
            {'name': 'H(+)', 'chebi': H, 'smiles': '[H+]'}]
    if products.unnamed(side, lambda p: False, t) != ['pyruvate'] or products.unnamed(side, lambda p: p['name'] == 'pyruvate', t):
        fails.append(f"unnamed: of a class, an undrawn participant, pyruvate, H2O and H+ only pyruvate: {products.unnamed(side, lambda p: False, t)}")
    # a BRENDA entry a paper check found wrong is never read in (products.WRONG_BRENDA)
    wrong = ('3.2.1.26', 'maltose + H2O = ?')
    products.WRONG_BRENDA[wrong] = 'test'
    try:
        if any(e['equation'] == wrong[1] for e in brenda_table()['ec']['3.2.1.26']):
            fails.append('WRONG_BRENDA: a listed entry was read in')
    finally:
        del products.WRONG_BRENDA[wrong]
    # ... and every listed entry is a line of the BRENDA table on this Mac (a key written otherwise leaves nothing out)
    if products.BRENDA_TABLE.exists():
        with open(products.BRENDA_TABLE) as f:
            lines = {tuple(x.rstrip('\n').split('\t')[:2]) for x in f}
        if [k for k in products.WRONG_BRENDA if k not in lines]:
            fails.append(f"WRONG_BRENDA: not in {products.BRENDA_TABLE.name}: {[k for k in products.WRONG_BRENDA if k not in lines]}")
    # ... and every reaction of WRONG_RHEA is one of Rhea's on this Mac
    if (products.REF / 'rhea_participants.tsv').exists():
        with open(products.REF / 'rhea_participants.tsv') as f:
            ids = {x.split('\t', 1)[0].replace('RHEA:', '') for x in f}
        if [k for k in products.WRONG_RHEA if k[2] not in ids]:
            fails.append(f"WRONG_RHEA: not Rhea's: {[k for k in products.WRONG_RHEA if k[2] not in ids]}")
    if products.SABIO_ENTRIES.exists():  # and every line of WRONG_SABIO is SABIO-RK's: its paper's, under that reaction ID
        import gzip
        import json
        papers, found = {pm for pm, _ in products.WRONG_SABIO}, set()
        with gzip.open(products.SABIO_ENTRIES, 'rt') as f:
            for e in (json.loads(x) for x in f if any(pm in x for pm in papers)):
                found.add((str((e.get('publication') or {}).get('pubmed_id') or ''), str((e.get('reaction') or {}).get('id') or '')))
        if set(products.WRONG_SABIO) - found:
            fails.append(f"WRONG_SABIO: not in {products.SABIO_ENTRIES.name}: {sorted(set(products.WRONG_SABIO) - found)}")
    # a name ChEBI gives to compounds of different formulas is the one Rhea names so (products.rhea_named): ChEBI's 'ADP'
    # is also the tripeptide Ala-Asp-Pro, its 'AMP' ampicillin, its 'CDP' chlordiazepoxide; a BRENDA product so named
    # gets the compound Rhea's reactions give it
    got = check("BRENDA's ADP", record(pubmed_id='21', ec_number='2.7.1.300', substrate_name='glycerol', smiles='OCC(O)CO',
                                       cosubstrate='ATP'),
                {'products_source': 'brenda', 'reaction': 'ATP + glycerol → ADP + sn-glycerol 3-phosphate'})
    adp = (got['products'] or [{}])[0]
    if (adp.get('chebi'), products.inchikey(adp.get('smiles', ''))[:25]) != (ADP, products.inchikey(SMILES[ADP])[:25]):
        fails.append(f"BRENDA's ADP is Rhea's ADP, with its structure: {got['products']}")
    if products.name_compound('AMP', t)[0] != AMP:
        fails.append(f"BRENDA's AMP is Rhea's AMP: {products.name_compound('AMP', t)}")
    # none when Rhea names no compound so (this test's Rhea names no 'CDP' and no 'Ala'), names so compounds of two
    # formulas, or names so only a compound with no structure (Rhea's 'A', any acceptor)
    two = {**t, 'rname': {**t['rname'], 'CHEBI:73342': 'ADP'}}
    acceptor = {**t, 'rname': {**t['rname'], 'CHEBI:13193': 'A'}}
    for n, tt in (('CDP', t), ('Ala', t), ('ADP', two), ('A', acceptor)):
        if products.name_compound(n, tt) != ('', ''):
            fails.append(f'name_compound({n!r}): none, got {products.name_compound(n, tt)}')
    # ... and a record named so still takes BRENDA's entry by its printed name where it has no ChEBI ID of its own (the
    # earlier version's records): ChEBI's FAD is FAD(3-), charged on a ring nitrogen, which changes the InChIKey's first
    # block, so the record's structure and ChEBI's are compared neutral (products.skeleton)
    fad = 'CC1=CC2=C(C=C1C)N(C3=NC(=O)NC(=O)C3=N2)CC(C(C(COP(=O)(O)OP(=O)(O)OCC4C(C(C(O4)N5C=NC6=C(N=CN=C65)N)O)O)O)O)O'
    check('FAD by its printed name', record(pubmed_id='24', ec_number='1.5.1.37', substrate_name='FAD', smiles=fad,
                                            cosubstrate='NADH'),
          {'products_source': 'brenda', 'reaction': 'FAD + NADH + H+ → FADH2 + NAD+'})
    if products.skeleton(products.chebi_names()[0]['CHEBI:57692'][2]) != products.inchikey(fad)[:14]:
        fails.append('skeleton: FAD(3-) and FAD drawn neutral are one skeleton')
    # ... and ChEBI's anhydrotetracycline (its pH 7.3 form, neutralized) is another tautomer than the earlier version's
    check('a tautomer by its printed name', record(
        pubmed_id='25', ec_number='1.14.13.38', substrate_name='anhydrotetracycline', cosubstrate='NADPH',
        smiles='CC1=C2C=CC=C(C2=C(C3=C1CC4C(C(=O)C(=C(C4(C3=O)O)O)C(=O)N)N(C)C)O)O'),
        {'products_source': 'brenda', 'reaction': 'anhydrotetracycline + NADPH + H+ + O2 → 5a,11a-dehydrotetracycline + NADP+ + H2O'})
    # ... but only a tautomer that moves a hydrogen between heteroatoms: one moved onto or off a carbon can be another
    # compound (15078100's NMeH and OPSIN's reading of 'N-methyldihydronicotinamide', the earlier version's DHAP drawn as
    # GAP), so a keto and enol form stay apart too (barbituric acid)
    for what, a, b, want in (
            ('lawsone as its 1,2-quinone tautomer', 'O=C1C(=O)c2ccccc2C(O)=C1', 'O=C1C=C(O)C(=O)c2ccccc21', True),
            ('HOPDA drawn as its 6-enol', 'O=C(O)C(=O)C=CC=C(O)c1ccccc1', 'O=C(O)C(O)=CC=CC(=O)c1ccccc1', True),
            ('NMeH and OPSIN\'s reading', 'CNC(=O)C1=CC=CNC1', 'CNC(=O)C1C=CC=NC1', False),
            ('GAP and DHAP', 'OC(C=O)COP(=O)(O)O', 'OCC(=O)COP(=O)(O)O', False),
            ('barbituric acid and its enol', 'O=C1CC(=O)NC(=O)N1', 'Oc1cc(O)nc(O)n1', False)):
        if products.one_skeleton({'substrate_inchikey': products.inchikey(a), 'smiles': a}, b) != want:
            fails.append(f"one_skeleton, {what}: {not want}, expected {want}")
    # a participant ChEBI draws charged is compared by its neutral form on the structure path and in the EC number's index
    # too (products.neutral_key), as on the printed name's: ChEBI's molybdate(2-) has another first block than molybdic
    # acid, so the earlier version's MoO42- records saw only the entry that names it so, 'ATP + MoO42- = AMP +
    # adenylylmolybdate', never 'ATP + molybdate = diphosphate + adenylyl molybdate': two product sets give none
    d = Path(tempfile.mkdtemp())
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n'
                                            '2.7.7.4\tATP + MoO42- = AMP + adenylylmolybdate\t42\t\n'
                                            '2.7.7.4\tATP + molybdate = diphosphate + adenylyl molybdate\t42\t\n')
    moo4 = products.brenda(d / 'brenda_reactions.tsv')
    moo4['opsin'] = {}
    for pm in ('42', ''):  # its paper's entries, then the EC number's (ec_candidates)
        got = products.find(record(pubmed_id=pm, ec_number='2.7.7.4', substrate_name='MoO42-', smiles='O=[Mo](=O)(O)O'),
                            t, None, moo4, s)
        if got.get('products_reason') != 'several_reactions':
            fails.append(f"molybdate named two ways ({'its paper' if pm else 'the EC number'}): "
                         f"{got.get('reaction') or got.get('products_reason')} ({got.get('products_how', '')[:200]})")
    # BRENDA's TMP, TDP, TTP and TDP-sugars are thymidine's (products.asked): ChEBI and Rhea give 'TDP' to ribothymidine's
    # 5-methyl-UDP, CHEBI:61417; BRENDA's TDP-43 is a protein, no compound
    dt = {**t, 'rname': {**t['rname'], 'CHEBI:58369': 'dTDP'}}
    for n, want in (('TDP', 'CHEBI:58369'), ('TDP(in)', 'CHEBI:58369'), ('TDP-43', '')):
        if products.bpart({'name': n, 'count': 1}, dt)['chebi'] != want:
            fails.append(f"BRENDA's {n!r}: {products.bpart({'name': n, 'count': 1}, dt)['chebi']!r}, expected {want!r}")
    # BRENDA slips the review of 22 Dec found, each read in as BRENDA writes it beside an entry that does not make it: no
    # record takes the slip (products.WRONG_BRENDA)
    for what, ec, kw, lines, bad in (
            ("quinoline 2-oxidoreductase given isoquinoline's product", '1.3.99.17',
             dict(pubmed_id='2090161', substrate_name='2-(4-iodophenyl)-3-(4-nitrophenyl)-5-phenyl-2H-tetrazolium chloride',
                  smiles='C1=CC=C(C=C1)C2=NN([N+](=N2)C3=CC=C(C=C3)[N+](=O)[O-])C4=CC=C(C=C4)I'),
             [('quinoline + iodonitrotetrazolium chloride + H2O = isoquinoline-1-one + reduced iodonitrotetrazolium chloride',
               '12654012', ''), ('quinoline + acceptor = 2-oxo-1,2-dihydroquinoline + reduced acceptor', '2090161', '')],
             'isoquinolin'),
            ('H2S from H2 and methyl viologen', '1.12.98.4',
             dict(pubmed_id='', substrate_name='methyl viologen', smiles='C[N+]1=CC=C(C=C1)C2=CC=[N+](C=C2)C'),
             [('H2 + methyl viologen = H2S + reduced methyl viologen', 'NP2D4F6134', 'r'),
              ('H2 + polysulfide(n) = H2S + polysulfide(n-1)', '8389482', 'r')], 'H2S'),
            ('carboxylate reductase releasing phosphate', '1.2.1.30',
             dict(pubmed_id='17102130', substrate_name='benzoate', smiles='O=C(O)c1ccccc1'),
             [('benzoate + NADPH + ATP = benzaldehyde + NADP+ + AMP + phosphate', '15006821 17102130', ''),
              ('benzoate + NADPH + H+ + ATP = benzaldehyde + NADP+ + AMP + diphosphate', '28450969 31430496 31628973', 'ir')],
             'AMP + phosphate'),
            ("beta-alanine written 'Ala'", '3.4.19.5', dict(pubmed_id='', substrate_name='beta-Ala-Ala', smiles='CC(C(=O)O)NC(=O)CCN'),
             [('beta-Ala-Ala + H2O = Ala + Ala', '28723955', '')], 'Ala + Ala'),
    ):
        d = Path(tempfile.mkdtemp())
        (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n'
                                                + ''.join(f'{ec}\t{eq}\t{pm}\t{rev}\n' for eq, pm, rev in lines))
        slips = products.brenda(d / 'brenda_reactions.tsv')
        slips['opsin'] = {}
        got = products.find(record(ec_number=ec, **kw), t, None, slips, s)
        if bad in (got.get('reaction') or ''):
            fails.append(f"BRENDA's slip, {what}: {got.get('reaction')} ({got.get('products_how', '')[-200:]})")
    # ... the entries the review of 2026-12-22 found, and their papers' with the same slip: each read in without its line in
    # products.WRONG_BRENDA; the paper's right entry stands, else none
    fd, folate, lyase = 'ferredoxin iron-sulfur cluster', '5-formyltetrahydrofolate', 'citrate (pro-3S)-lyase'
    for ec, name, entries, want in (
            ('1.5.1.20', 'NADH', ['1-pyrroline-5-carboxylate + NADH + H+ = L-proline + NAD+'], ''),
            ('1.1.3.17', 'O2', ['choline + 2 O2 + H2O2 = betaine + 2 H2O2'], ''),
            ('6.3.2.3', 'ATP', [f'ATP + gamma-L-Glu-L-{x} + Gly = ADP + phosphate + glutathione' for x in ('alpha-aminobutyrate', 'Cys')],
             'ATP + gamma-L-Glu-L-Cys + Gly → ADP + phosphate + glutathione'),
            ('6.3.4.25', 'ATP', [f"ATP + {x} + L-aspartate = ADP + phosphate + 2-amino-2'-deoxy-N6-[(2S)-succino]adenylate" for x in ('dGMP', 'diMP')],
             "ATP + dGMP + L-aspartate → ADP + phosphate + 2-amino-2'-deoxy-N6-[(2S)-succino]adenylate"),
            ('1.6.1.4', 'NADP+', [f'NADH + H+ + 2 NADP+ + 2 reduced {fd} = NAD+ + 2 NADPH + 2 {x} {fd}' for x in ('oxidized', 'reduced')],
             f'NADH + H+ + 2 NADP+ + 2 reduced {fd} → NAD+ + 2 NADPH + 2 oxidized {fd}'),
            ('1.1.1.49', 'NADP+', ['D-galactose 6-phosphate + NAD(P)+ = D-galactonate 6-phosphate + NADH'], ''),
            ('1.13.11.18', 'glutathione', ['glutathione + sulfite + 2 H+ = S-sulfanylglutathione + O2 + H2O'], ''),
            ('1.13.11.18', 'glutathione', ['S-sulfanylglutathione + O2 + H2O = glutathione + sulfite + 2 H+'], ''),
            ('1.6.3.2', 'NADH', ['2 NADH + H+ + O2 = NAD+ + 2 H2O'], ''), ('1.6.3.2', 'NADPH', ['2 NAD(P)H + H+ + O2 = NAD(P)+ + 2 H2O'], ''),
            ('6.2.1.22', 'ATP', [f'ATP + propionate + {lyase} = AMP + diphosphate + citrate(pro-3S)-lyase'], ''),
            *(('6.2.1.22', 'acetate', [f'{n}TP + acetate + {lyase} = {n}MP + diphosphate + citrate(pro-3S)-lyase'], '')
              for n in ('A', 'C', 'G', 'I', 'U', 'dA', 'dT')),
            ('6.3.3.2', 'ATP', [f'ATP + {folate} = ADP + phosphate + 5,10-meth{x}tetrahydrofolate' for x in ('enyl', 'ylene')],
             f'ATP + {folate} → ADP + phosphate + 5,10-methenyltetrahydrofolate'),
            ('6.3.3.2', 'ATP', [f'ATP + {folate}-pentaglutamate = ADP + phosphate + 5,10-methylenetetrahydrofolate-pentaglutamate'], ''),
            *(('6.3.3.2', folate, [f'{n}TP{x} + {folate} = {n}DP{x} + phosphate + 5,10-methylenetetrahydrofolate'], '')
              for n, x in (('A', 'gammaS'), ('C', ''), ('G', ''), ('I', ''), ('U', ''), ('dA', ''), ('dT', ''), ('araA', ''))),
            *(('1.1.1.263', 'NADP+', [f'{x} + NADP+ = {y} + NADPH'], '') for x, y in (
                ('D-glucosone', 'D-mannose'), ('D-galactosone', 'D-talose'), ('D-allosone', 'D-altrose'), ('D-xylosone', 'D-lyxose'),
                ('6-deoxy-D-glucosone', '6-deoxy-D-mannose'))),
            ('1.1.1.188', 'NADP+', ['prostaglandin D2 + NADP+ = 9alpha,11beta-prostaglandin F2 + NADPH'], ''),
            ('1.1.1.188', 'NADP+', ['prostaglandin H2 + NADP+ = prostaglandin F2alpha + NADPH + H+'], ''),
            # ... and the reviews of 23 Dec, in what old EC numbers newly reached
            ('1.4.3.22', 'spermidine', ['spermidine + H2O + O2 = 1,3-diaminopropane + NH3 + H2O2'], ''),
            ('1.6.5.2', '1,4-benzoquinone', [f'1,4-benzoquinone + NADPH{h} = 1,4-benzo{x} + NADP+' for h, x in (('', 'semiquinone'), (' + H+', 'quinol'))],
             '1,4-benzoquinone + NADPH + H+ → 1,4-benzoquinol + NADP+'),
            ('1.6.5.2', '5-hydroxy-1,4-naphthoquinone',
             ['5-hydroxy-1,4-naphthoquinone + NADPH = 5-hydroxy-1,4-naphthosemiquinone + NADP+'], ''),
            ('3.2.1.52', "N,N'-diacetylchitobiose", ["N,N'-diacetylchitobiose + H2O = deacetylated chitooligosaccharides + acetate"], ''),
            ('3.3.2.9', '(S)-styrene oxide', ['(S)-styrene oxide + H2O = 1,2-diphenylethane-1,2-diol'], ''),
            # ... in what a substrate's name alone reached
            ('1.1.99.24', '2-oxoglutarate', ['L-3-hydroxybutyrate + 2-oxoglutarate = acetoacetate + 2-oxoglutarate'], ''),
            ('1.1.99.24', '(S)-3-hydroxybutanoate', ['L-3-hydroxybutyrate + 2-oxoglutarate = acetoacetate + 2-oxoglutarate'], ''),
            ('1.8.4.2', 'glutathione', ['2-mercaptoethanol glutathione disulfide + glutathione = 2-mercaptoethanol disulfide + '
                                        'glutathione disulfide'], ''),
            # ... in what EnzymeMap's structures reached
            ('2.4.1.133', 'UDP-alpha-D-galactose', ['UDP-alpha-D-galactose + 4-methylumbelliferyl alpha-D-xylopyranoside = UDP + '
                                                    '4-methylumbelliferyl 4-O-beta-D-galactopyranosyl-beta-D-xylopyranoside'], '')):
        d = Path(tempfile.mkdtemp())
        (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n' + ''.join(f'{ec}\t{eq}\t1\tr\n' for eq in entries))
        one = products.brenda(d / 'brenda_reactions.tsv')
        one['opsin'] = {}
        got = products.find(record(ec_number=ec, substrate_name=name, smiles=products.name_compound(name, t)[1]), t, None, one, s)
        if (got.get('reaction') or '') != want or not products.name_compound(name, t)[1]:
            fails.append(f"BRENDA's slip, EC {ec} {entries[-1]!r}: {got.get('reaction') or got.get('products_reason')}, expected {want!r}")
    # ... and the ones whose substrates have no structure of ChEBI's to ask them by: none is read in
    d = Path(tempfile.mkdtemp())
    xyl = 'Xylbeta(1-4)'
    slips = [('3.4.24.11', 'amyloid-beta1-40 + H2O = Abeta1-16 + Abeta 1-17 + Abeta1-19'),
             ('4.2.2.2', 'pentagalacturonic acid = saturated digalacturonic acid + unsaturated trigalacturonic acid + saturated '
                         'trigalacturonic acid + unsaturated digalacturonic acid'),
             ('4.2.2.2', 'tetragalacturonic acid = altered trigalacturonic acid + digalacturonic acid + altered digalacturionic acid + '
                         'D-galacturonic acid'),
             ('1.14.14.1', 'indole + [reduced NADPH-hemoprotein reductase] + O2 = (2Z)-2-(3-oxo-1,3-dihydro-2H-indol-2-ylidene)-1,2-dihydro-'
                           '3H-indol-3-one + (3Z)-3-(3-oxo-1,3-dihydro-2H-indol-2-ylidene)-1,3-dihydro-2H-indol-2-one + [oxidized '
                           'NADPH-hemoprotein reductase] + H2O'),
             ('3.2.1.139', f'aldotriouronic acid + H2O = 4-O-methyl-alpha-D-glucuronic acid + {xyl * 2}Xyl'),
             ('3.2.1.131', f'aldotriouronic acid + H2O = 4-O-methyl-alpha-D-glucuronic acid + {xyl * 2}Xyl'),
             ('3.2.1.131', f'aldotetraouronic acid + H2O = 4-O-methyl-D-glucuronic acid + {xyl * 3}Xyl'),
             ('3.2.1.131', f'aldopentaouronic acid + H2O = 4-O-methyl-D-glucuronic acid + {xyl * 4}Xyl'),
             ('3.5.1.41', '(GlcNAc)4 + H2O = (GlcNAc)3-Gln + acetate'), ('3.5.1.41', '(GlcNAc)3 + H2O = (GlcNAc)2-Gln + acetate')]
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n' + ''.join(f'{ec}\t{eq}\t1\t\n' for ec, eq in slips))
    read = products.brenda(d / 'brenda_reactions.tsv')['ec']
    if read:
        fails.append(f"BRENDA's slips read in: {[e['equation'][:60] for es in read.values() for e in es]}")
    # an entry BRENDA writes against the direction its paper measured is read from the right only (products.BACKWARDS):
    # 2542222's NO reductase reduced NO with reduced PMS, so its PMS record gets no 'N2O + PMS' reaction, and its NO
    # record keeps the one it reads from the right
    d = Path(tempfile.mkdtemp())
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n1.7.2.5\tN2O + phenazine methosulfate + H2O = '
                                            'NO + reduced phenazine methosulfate\t18931133 2542222\tr\n')
    nor = products.brenda(d / 'brenda_reactions.tsv')
    nor['opsin'] = {}
    for name, smi, want in (('phenazine methosulfate', 'C[N+]1=C2C=CC=CC2=NC3=CC=CC=C31', ''),
                            ('NO', '[N]=O', 'NO + reduced phenazine methosulfate → N2O + phenazine methosulfate + H2O')):
        got = products.find(record(pubmed_id='2542222', ec_number='1.7.2.5', substrate_name=name, smiles=smi), t, None, nor, s)
        if (got.get('reaction') or '') != want:
            fails.append(f"an entry written backwards, {name}: {got.get('reaction') or got.get('products_reason')}, expected {want!r}")
    # ... and iodotyrosine deiodinase's lines, written as the iodination (34748729): 3-iodo-L-tyrosine loses its iodine
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n' + ''.join(f'1.21.1.1\t{eq}\t{pm}\t{rev}\n' for eq, pm, rev in (
        ('3-iodo-L-tyrosine + NADP+ + iodide = 3,5-diiodo-L-tyrosine + NADPH + H+', '34748729', ''),
        ('3-iodo-L-tyrosine + NADPH + H+ = L-tyrosine + NADP+ + iodide', '25395621', 'r'))))
    mit = products.brenda(d / 'brenda_reactions.tsv')
    mit['opsin'] = {}
    got = products.find(record(pubmed_id='34748729', ec_number='1.21.1.1', substrate_name='I-Tyr', smiles='N[C@@H](Cc1ccc(O)c(I)c1)C(=O)O'),
                        t, None, mit, s)
    if got.get('reaction') != '3-iodo-L-tyrosine + NADPH + H+ → L-tyrosine + NADP+ + iodide':
        fails.append(f"a deiodinase's line written as the iodination: {got.get('reaction') or got.get('products_reason')}")
    if products.BRENDA_TABLE.exists():  # ... each listed entry a line of the BRENDA table on this Mac
        with open(products.BRENDA_TABLE) as f:
            lines = {tuple(x.rstrip('\n').split('\t')[:2]) for x in f}
        if [k for k in products.BACKWARDS if k not in lines]:
            fails.append(f"BACKWARDS: not in {products.BRENDA_TABLE.name}: {[k for k in products.BACKWARDS if k not in lines]}")
    # a drawing's neutral form is compared only where it is the same compound: its other pieces counter-ions or water, its
    # hydrogens changed only by protons (products.protonation_of); else, and where it cannot be read, the drawing's own key
    edta = 'O=C([O-])CN(CCN(CC(=O)[O-])CC(=O)[O-])CC(=O)[O-].[Fe+{}]'
    for what, x, y, same in (
            ('methyl viologen dichloride and its cation', 'C[n+]1ccc(-c2cc[n+](C)cc2)cc1.[Cl-].[Cl-]', 'C[n+]1ccc(-c2cc[n+](C)cc2)cc1', True),
            ('PMS with its methyl sulfate and the cation', 'COS(=O)(=O)[O-].C[n+]1c2ccccc2nc2ccccc21', 'C[n+]1c2ccccc2nc2ccccc21', True),
            ('molybdate and molybdic acid', '[O]=[Mo](=[O])([O-])[O-]', 'O=[Mo](=O)(O)O', True),
            ('iron(II) sulfate and sulfate', 'O=S(=O)([O-])[O-].[Fe+2]', 'O=S(=O)([O-])[O-]', False),
            ('glycerol drawn with phosphoric acid and glycerol', 'O=P(O)(O)O.OCC(O)CO', 'OCC(O)CO', False),
            ('borohydride and borane', '[H][B-]([H])([H])[H]', 'B', False),
            ('Fe(III)-EDTA and Fe(II)-EDTA', edta.format(3), edta.format(2), False)):
        if (products.neutral_key(x)[:14] == products.neutral_key(y)[:14]) != same:
            fails.append(f'neutral_key, {what}: {"another" if same else "one"} first block')
    if not products.neutral_key('O=c1nc(O)[cH-]c(O)n1'):  # barbiturate(1-), whose uncharged form RDKit cannot read
        fails.append("neutral_key: '' for a drawing whose neutral form cannot be read")
    # a keto-enol tautomerization read against the direction the record's text names (ketonization makes the keto form):
    # the record's drawing is the other tautomer, so its compound is on both sides
    d = Path(tempfile.mkdtemp())
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n5.3.2.1\t3-(4-hydroxyphenyl)pyruvate = '
                                            '2-hydroxy-3-(4-hydroxyphenyl)prop-2-enoate\t13416270\t\n')
    taut = products.brenda(d / 'brenda_reactions.tsv')
    taut['opsin'] = {'2-hydroxy-3-(4-hydroxyphenyl)prop-2-enoate': 'O=C(O)C(O)=Cc1ccc(O)cc1'}
    for said, want in (('ketonization followed spectrophotometrically at 300 nm', ('', 'substrate_on_both_sides')),
                       ('enolization (keto to enol) assay', ('3-(4-hydroxyphenyl)pyruvate → 2-hydroxy-3-(4-hydroxyphenyl)prop-2-enoate', ''))):
        got = products.find(record(pubmed_id='11439086', ec_number='5.3.2.1', substrate_name='3-(4-hydroxyphenyl)pyruvate',
                                   smiles='O=C(O)C(=O)Cc1ccc(O)cc1', conditions=said), t, None, taut, s)
        if (got.get('reaction'), got.get('products_reason')) != want:
            fails.append(f"tautomerase, {said[:12]}: {got.get('reaction') or got.get('products_reason')}")
    # SABIO-RK's 'TDP' (21231), drawn and annotated as ribothymidine's, is read as its dTDP (products.SABIO_READ)
    import gzip
    import json as _j
    d = Path(tempfile.mkdtemp())
    with gzip.open(d / 'compounds.tsv.gz', 'wt') as f:
        f.write('compound_id\tname\tinchi\tsmiles\tchebi\tpubchem_cid\tkegg\n'
                '1679\tdTTP\t\tCC1=CN(C(=O)NC1(=O))C2CC(O)C(COP(O)(=O)OP(O)(=O)OP(O)(O)=O)O2\t18077\t\t\n'
                '1874\tDeoxyadenosine\t\tNc3ncnc2c3(ncn2(C1CC(O)C(CO)O1))\t17256\t\t\n'
                '62\tdAMP\t\tNc3ncnc2c3(ncn2(C1CC(O)C(COP(O)(O)=O)O1))\t17713\t\t\n'
                '21231\tTDP\t\t\t61377 61417\t\t\n'
                '1333\tdTDP\t\tCC1=CN(C(=O)NC1(=O))C2CC(O)C(COP(O)(=O)OP(O)(O)=O)O2\t18075 58369\t\t\n')
    with gzip.open(d / 'entries.jsonl.gz', 'wt') as f:
        f.write(_j.dumps({'id': 67106, 'publication': {'pubmed_id': '11737647'}, 'enzyme_description': {'ec_number': '2.7.1.76'},
                          'reaction': {'id': 1, 'equation': "2'-Deoxyadenosine + TTP = TDP + dAMP", 'species': [
                              {'role': r, 'stoch_value': '1', 'compound': {'id': c, 'name': n}} for r, c, n in (
                                  ('Substrate', 1679, 'TTP'), ('Substrate', 1874, "2'-Deoxyadenosine"),
                                  ('Product', 62, 'dAMP'), ('Product', 21231, 'TDP'))]}}) + '\n')
    got = products.find(record(pubmed_id='11737647', ec_number='2.7.1.76', substrate_name='TTP', smiles=dttp), t, None, brenda_table(),
                        products.sabio(d / 'entries.jsonl.gz', d / 'compounds.tsv.gz'))
    tdp = [x for x in got['products'] if x['name'] == 'TDP']
    if got.get('sabio_entry') != '67106' or not tdp or tdp[0]['chebi'] not in ('CHEBI:18075', 'CHEBI:58369'):
        fails.append(f"SABIO-RK's TDP: {got.get('reaction') or got.get('products_reason')} {tdp}")
    # each product has the compound its name means (products.own_compound), and no structure from a drawing in several
    # pieces but a salt's; its line stays as BRENDA or SABIO-RK writes it
    ph = {**t, 'ph': {**t['ph'], 'CHEBI:16643': 'CHEBI:57844', 'CHEBI:16867': 'CHEBI:57932', 'CHEBI:17203': 'CHEBI:60039',
                      'CHEBI:24786': 'CHEBI:62745'}}  # the free amino acids' pH 7.3 forms, and iminodiacetic acid's
    d = Path(tempfile.mkdtemp())
    named = (  # EC number, BRENDA's line, the record's substrate, (ChEBI ID, structure) wanted of its products
        ('3.4.13.9', 'Met-Pro + H2O = Met + Pro', 'Met-Pro', 'CSCC[C@H](N)C(=O)N1CCC[C@H]1C(=O)O',
         {'Met': ('CHEBI:57844', 'CSCC[C@H](N)C(=O)O'), 'Pro': ('CHEBI:60039', 'O=C(O)[C@@H]1CCCN1')}),  # not the residues
        ('5.1.1.10', 'L-Met = D-Met', 'L-Met', 'CSCC[C@H](N)C(=O)O', {'D-Met': ('CHEBI:57932', 'CSCC[C@@H](N)C(=O)O')}),
        ('3.4.11.1', 'Leu-L-Met + H2O = Leu + L-Met', 'Leu-L-Met', 'CC(C)C[C@H](N)C(=O)N[C@@H](CCSC)C(=O)O',
         {'L-Met': ('CHEBI:57844', 'CSCC[C@H](N)C(=O)O')}),  # a spelling ChEBI does not list
        ('3.4.24.75', 'pentaglycine + H2O = diglycine + triglycine', 'pentaglycine', 'NCC(=O)NCC(=O)NCC(=O)NCC(=O)NCC(=O)O',
         {'diglycine': ('CHEBI:17201', 'NCC(=O)NCC(=O)O'), 'triglycine': ('CHEBI:63961', 'NCC(=O)NCC(=O)NCC(=O)O')}),
        # the compound ChEBI also calls 'diglycine'. BRENDA's one line with it writes oxaloacetate for glyoxylate and is
        # listed in products.WRONG_BRENDA (23 Dec), so the line is written here as the reaction that makes it
        ('1.5.1.22', 'Gly + glyoxylate + NADH + H+ = N-carboxymethylglycine + NAD+ + H2O', 'Gly', 'NCC(=O)O',
         {'N-carboxymethylglycine': ('CHEBI:62745', 'O=C(O)CNCC(=O)O')}),
        ('3.4.11.2', 'L-Leu-4-nitroanilide + H2O = L-Leu + 4-nitroanilide', 'L-Leu-4-nitroanilide',
         'CC(C)C[C@H](N)C(=O)Nc1ccc([N+](=O)[O-])cc1', {'4-nitroanilide': ('CHEBI:17064', 'Nc1ccc([N+](=O)[O-])cc1')}),
        ('2.8.2.4', "3'-phosphoadenylylsulfate + daidzein = adenosine 3',5'-bisphosphate + daidzein sulfate", 'daidzein',
         'O=c1c(-c2ccc(O)cc2)coc2cc(O)ccc12', {'daidzein sulfate': ('', '')}),
        ('1.8.5.4', 'sulfide + menadione = sulfur + menadiol', 'menadione', 'CC1=CC(=O)c2ccccc2C1=O', {'sulfur': ('CHEBI:26833', '')}),
        ('1.11.1.7', '2 K4[Fe(CN)6] + H2O2 = K3[Fe(CN)6] + H2O + K2O', 'H2O2', 'OO',  # a salt's compound, and no K+ for K2O
         {'K3[Fe(CN)6]': ('CHEBI:30060', 'N#[C][Fe-3]([C]#N)([C]#N)([C]#N)([C]#N)[C]#N'), 'K2O': ('CHEBI:88321', '')}))
    (d / 'brenda_reactions.tsv').write_text('ec\tequation\tpapers\treversible\n' + ''.join(f'{ec}\t{eq}\t1\t\n' for ec, eq, *_ in named))
    own = products.brenda(d / 'brenda_reactions.tsv')
    own['opsin'] = {}
    with gzip.open(d / 'compounds.tsv.gz', 'wt') as f:
        f.write('compound_id\tname\tinchi\tsmiles\tchebi\tpubchem_cid\tkegg\n'
                '1\tDopamine\t\tNCCc1ccc(O)c(O)c1\t\t\t\n'
                '21154\tDopamine sulfate\t\tc1cc(c(cc1CCN)O)O.OS(=O)(=O)O\t\t\t\n'
                '2\tTri-N-acetylchitotriose\t\tCC(=O)NC1C(O)OC(CO)C(C1O)OC1OC(CO)C(C(O)C1NC(C)=O)OC1OC(CO)C(O)C(O)C1NC(C)=O\t\t\t\n'
                '29397\tDi-N-acetylchitotriose\t\t\t84373\t\t\n')
    with gzip.open(d / 'entries.jsonl.gz', 'wt') as f:
        for eid, ec, sub, prod in ((8368, '2.8.2.1', (1, 'Dopamine'), (21154, 'Dopamine sulfate')),
                                   (53704, '3.5.1.41', (2, 'Tri-N-acetylchitotriose'), (29397, 'Di-N-acetylchitotriose'))):
            f.write(_j.dumps({'id': eid, 'publication': {'pubmed_id': '1'}, 'enzyme_description': {'ec_number': ec}, 'reaction': {
                'id': 1, 'equation': f'{sub[1]} = {prod[1]}', 'species': [
                    {'role': r, 'stoch_value': '1', 'compound': {'id': c, 'name': n}} for r, (c, n) in (('Substrate', sub), ('Product', prod))]}}) + '\n')
    drawn = products.sabio(d / 'entries.jsonl.gz', d / 'compounds.tsv.gz')
    for ec, eq, name, smi, want in named + (
            ('2.8.2.1', 'Dopamine = Dopamine sulfate', 'Dopamine', 'NCCc1ccc(O)c(O)c1', {'Dopamine sulfate': ('', '')}),
            ('3.5.1.41', 'Tri-N-acetylchitotriose = Di-N-acetylchitotriose', 'Tri-N-acetylchitotriose',
             'CC(=O)NC1C(O)OC(CO)C(C1O)OC1OC(CO)C(C(O)C1NC(C)=O)OC1OC(CO)C(O)C(O)C1NC(C)=O', {'Di-N-acetylchitotriose': ('', '')})):
        got = products.find(record(ec_number=ec, substrate_name=name, smiles=smi), ph, None, own, drawn)
        made = {x['name']: (x['chebi'], x['smiles']) for x in got['products']}
        if got['reaction'] != eq.replace(' = ', ' → ') or any(made.get(n) != w for n, w in want.items()):
            fails.append(f"a product's own compound, {eq!r}: {got['reaction'] or got['products_how']} {made}, expected {want}")
    if {x['name']: x['chebi'] for x in own['ec']['3.4.13.9'][0]['sides'][1]} != {'Met': 'CHEBI:16044', 'Pro': 'CHEBI:50342'}:
        fails.append('own_compound: the participants the reactions are matched by have changed')
    # the cosubstrate field's compounds
    for text, want in (('NADPH (0.1 mM)', [['NADPH']]), ('ATP, CoA', [['ATP'], ['CoA']]),
                       ('farnesyl diphosphate (FPP)', [['farnesyl diphosphate', 'FPP']]), ('2 mM ATP', [['ATP']]),
                       ('O2 (air-saturated)', [['O2']]), ('UDPGA (UDP-glucuronic acid), 5 mM', [['UDPGA', 'UDP-glucuronic acid']]),
                       ('Mg-ATP', [['ATP']]), ('NADH and 2-oxoglutarate', [['NADH'], ['2-oxoglutarate']])):
        if products.cosubstrate_names(text) != want:
            fails.append(f'cosubstrate_names({text!r}) = {products.cosubstrate_names(text)}')
    # the page's line: charges and formulas written as the site writes them, other names as Rhea writes them
    for text, want in (('pyruvate + NADH + H(+) → (S)-lactate + NAD(+)', 'pyruvate + NADH + H⁺ → (S)-lactate + NAD⁺'),
                       ('2 H2O2 → O2 + 2 H2O', '2 H₂O₂ → O₂ + 2 H₂O'), ('L-glutamate + NH4(+) → x', 'L-glutamate + NH₄⁺ → x'),
                       ('FMNH2 + Mg(2+)(out) → FMN', 'FMNH₂ + Mg²⁺(out) → FMN'), ('(S)-2-hydroxy acid', '(S)-2-hydroxy acid'),
                       ('beta-D-Gal-(1->4)-D-Glc + H2O → D-Glc', 'β-D-Gal-(1→4)-D-Glc + H₂O → D-Glc'),
                       # (2026-12-21) the bare signs BRENDA and SABIO-RK write: an element's ion (its digit the charge), a
                       # formula (one digit its count, a second the charge), a bracketed ion, a cation's name; a sign after a
                       # space is a database's slip and stays
                       ('pyruvate + NADH + H+ → L-lactate + NAD+', 'pyruvate + NADH + H⁺ → L-lactate + NAD⁺'),
                       ('2 Fe3+ + Cl- + Cu+ → Se2-', '2 Fe³⁺ + Cl⁻ + Cu⁺ → Se²⁻'),
                       ('NH4+ + HCO3- + OH- → SO42- + MoO42-', 'NH₄⁺ + HCO₃⁻ + OH⁻ → SO₄²⁻ + MoO₄²⁻'),
                       ('Fe(CN)63- → [Fe(CN)6]4- + K3Fe(CN)6', 'Fe(CN)₆³⁻ → [Fe(CN)₆]⁴⁻ + K₃Fe(CN)₆'),
                       ('NAD(P)+ + thio-NAD+ + N6-(2-aminoethyl)-NAD+ → x', 'NAD(P)⁺ + thio-NAD⁺ + N6-(2-aminoethyl)-NAD⁺ → x'),
                       ('mannose + → D-glucose 6-phosphate', 'mannose + → D-glucose 6-phosphate'),
                       ('2n NADP+ + 2n H+ → x', '2n NADP⁺ + 2n H⁺ → x'),
                       # a side of the membrane after the ion, as BRENDA writes it
                       ('2 H+[side 1] + H2O[side 2] → H+ [side 2] + Ca2+/in + n Na+/out',
                        '2 H⁺[side 1] + H₂O[side 2] → H⁺ [side 2] + Ca²⁺/in + n Na⁺/out'),
                       # names the sign reads two ways stay as written (the branch review of 2026-12-21, R4); a lone
                       # digit after a bracketed group that is the whole formula is its charge
                       ('O2- + H+ → O2 + H2O2', 'O2- + H⁺ → O₂ + H₂O₂'),
                       ('N3- + I3- + Br3- → S2- + Se2- + Fd2-', 'N3- + I3- + Br3- → S²⁻ + Se²⁻ + Fd²⁻'),
                       ('luciferin + MgATP2- → AMP + ATP4- + MnATP2-', 'luciferin + MgATP2- → AMP + ATP4- + MnATP2-'),
                       ('(SeO3)2- + (VO4)3- → Fe(CN)3- + Fe(CN)63-', '(SeO₃)²⁻ + (VO₄)³⁻ → Fe(CN)3- + Fe(CN)₆³⁻'),
                       # an ion a name ends with, as on the line's other side (R4's staged line)
                       ('cellobiose + Fe3+ → cellobiono-1,5-lactone + reduced Fe3+',
                        'cellobiose + Fe³⁺ → cellobiono-1,5-lactone + reduced Fe³⁺'),
                       # (the readability review of 2026-12-21, ascii-to-symbols, as its checker fixed it) the characters the
                       # databases spell in ASCII, as Rhea's own HTML writes them; the same list in cloudflare/test_reactions.mjs
                       ('alpha-D-glucose 1-phosphate + ATP + H(+) → ADP-alpha-D-glucose + diphosphate',
                        'α-D-glucose 1-phosphate + ATP + H⁺ → ADP-α-D-glucose + diphosphate'),
                       ('2 (4Z,15Z)-bilirubin IXalpha + O2 → 2 biliverdin IXalpha + 2 H2O',
                        '2 (4Z,15Z)-bilirubin IXα + O₂ → 2 biliverdin IXα + 2 H₂O'),
                       ('betaine + deltamethrin → oNPbetagal6P',
                        'betaine + deltamethrin → oNPbetagal6P'),
                       ('Delta(1)-piperideine-2-carboxylate + DELTA1-piperideine → delta1-pyrroline + Delta(12,14)-PGJ2',
                        'Δ¹-piperideine-2-carboxylate + Δ1-piperideine → Δ1-pyrroline + Δ¹²,¹⁴-PGJ2'),
                       ('delta-valerolactone + DELTAUA-GlcNAc + delta(L-2-Aminoadipyl)-L-cysteinyl-D-valine → DELTA-4,5-uronic acid + RTADELTA + DELTA639 protein',
                        'δ-valerolactone + ΔUA-GlcNAc + δ(L-2-Aminoadipyl)-L-cysteinyl-D-valine → Δ-4,5-uronic acid + RTAΔ + Δ639 protein'),
                       ('rhodopsin + hnu → x',
                        'rhodopsin + hν → x'),
                       ('beta-D-glucosyl-(1<->1)-N-octadecanoylsphing-4-enine + H2O → N-octadecanoylsphing-4-enine + D-glucose',
                        'β-D-glucosyl-(1↔1)-N-octadecanoylsphing-4-enine + H₂O → N-octadecanoylsphing-4-enine + D-glucose'),
                       ('reduced [NADPH--hemoprotein reductase] + O2 → oxidized [NADPH--hemoprotein reductase] + GalNAc4SO3--beta-x',
                        'reduced [NADPH—hemoprotein reductase] + O₂ → oxidized [NADPH—hemoprotein reductase] + GalNAc4SO3--β-x'),
                       ('2 (+)-pulegone → (-)-menthone + (+/-)-x + (+-)-y + L-(-)carnitine',
                        '2 (+)-pulegone → (−)-menthone + (±)-x + (±)-y + L-(-)carnitine'),
                       ("IMP + GTP → N(6)-(1,2-dicarboxyethyl)-AMP + N(6')-x + P(1),P(4)-bis(5'-adenosyl) tetraphosphate + N(omega)-phospho-L-arginine",
                        "IMP + GTP → N⁶-(1,2-dicarboxyethyl)-AMP + N⁶'-x + P¹,P⁴-bis(5'-adenosyl) tetraphosphate + Nω-phospho-L-arginine"),
                       ('Fe(III)-x + Co(I)-y + Boc-E(OBzl)-AR-MCA → N(tau)-z + N6-(2-aminoethyl)-NAD+ + C4 (P4-P1)',
                        'Fe(III)-x + Co(I)-y + Boc-E(OBzl)-AR-MCA → N(tau)-z + N6-(2-aminoethyl)-NAD⁺ + C4 (P4-P1)'),
                       # (the build review of 2026-12-22) Greek letters written together, a locant's primes
                       # and one before a closed bracket whole; a doubled hyphen a dash in square brackets only
                       ("betabeta'-methyleneoxy-Ap4A + H2O → alphaalpha-tropomyosin + 9alpha,11beta-prostaglandin F2alphabeta + alphagammadelta complex + gammasemialdehyde",
                        "ββ'-methyleneoxy-Ap4A + H₂O → αα-tropomyosin + 9α,11β-prostaglandin F2αβ + αγδ complex + gammasemialdehyde"),
                       ("(N(2),N(2),N(7))-trimethyl-GMP + N(8),N'(8)-citryl-bis(spermidine) → N(delta),N(omega')-dihydroxy-N(omega)-methyl-L-arginine + N(omega),N(omega)'-dimethyl-L-arginine + N(6) + O(2)beta-x",
                        "(N²,N²,N⁷)-trimethyl-GMP + N⁸,N'⁸-citryl-bis(spermidine) → Nδ,Nω'-dihydroxy-Nω-methyl-L-arginine + Nω,Nω'-dimethyl-L-arginine + N(6) + O(2)β-x"),
                       ("3-L--tyrosyl-tRNAPhe + N-hydroxy-N--phenyl-propionamide → N(4)-(beta-D-GlcNAc)-L--asparaginyl-[protein] + apo-[aequorin]--coelenterazine + [NADH--hemoprotein reductase]",
                        "3-L--tyrosyl-tRNAPhe + N-hydroxy-N--phenyl-propionamide → N⁴-(β-D-GlcNAc)-L--asparaginyl-[protein] + apo-[aequorin]--coelenterazine + [NADH—hemoprotein reductase]")):
        if site_release.reaction_display(text) != want:
            fails.append(f'reaction_display({text!r}) = {site_release.reaction_display(text)!r}')
    products._chebi_keys = saved_keys
    print('\n'.join(fails) or f'ok: {len(REACTIONS)} Rhea reactions, {len(BRENDA)} BRENDA entries and {len(SABIO_ENTRIES)} SABIO-RK '
          'entries, every case as expected')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
