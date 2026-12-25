"""Reaction products of a record: the other side of the enzyme's curated Rhea reaction that holds its substrate.

Products come only from a curated reaction (Rhea's first: local files in sources/ref, python3 tools/ref_structures.py;
then BRENDA's, the substrate's own structure, SABIO-RK's), never from a model, and only when one side of the reaction
holds the record's own substrate:
1. The reactions: those Rhea links to the record's UniProt accession (rhea2uniprot_sprot.tsv; route 'uniprot'), else
   those of its EC number(s) (rhea2ec.tsv and rhea_participants.tsv; route 'ec').
2. The substrate: a participant that is the record's substrate. Its ChEBI ID (with its pH 7.3 form and conjugate acids
   and bases) is the participant's, else its structure is (InChIKey: connectivity and stereo). Stereo the record's
   structure leaves open may come from the reaction (a configuration or anomer not drawn: D-glucose 6-phosphate drawn
   without its anomer is Rhea's alpha-D-glucose 6-phosphate), as the substrate's own Rhea route takes it; stereo the
   structure draws must be the participant's. A substrate on both sides (a transport, an epimerase read without the
   centre that differs) gives no direction: none.
3. The cosubstrate, when the record names one: every compound it names is a participant on the substrate's side. A
   name counts as a participant when it is Rhea's name for it or a ChEBI name or synonym of it (one compound only),
   when the same paper's records give that name a structure that is the participant's, and in a few fixed spellings
   (Pi, PPi, NAD, a salt for its ion, MgATP for ATP, cytochrome c for Fe(III)-[cytochrome c]). A compound the
   reaction does not hold (an artificial acceptor such as DCPIP or ferricyanide for the enzyme's quinone, NADPH for an
   NADH reaction) makes it another reaction: none.
4. The products: the other side, as Rhea writes it (names, ChEBI IDs, SMILES drawn like the substrate's: draw), when
   exactly one reaction holds the substrate and cosubstrate: two leave the products, or the substrate's stereo, to a
   choice the record does not make (several_reactions). A record whose own text says it measured a partial activity
   (an exchange assay, a partial or half-reaction, an uncoupled activity) gets none (partial_reaction).
Rhea writes a reaction without a direction: the side that holds the substrate is the record's left side, and
`reaction` reads from it: 'pyruvate + NADH + H(+) → (S)-lactate + NAD(+)'.
5. When no Rhea reaction fits (no reaction for the EC number or UniProt entry, none that holds the substrate or the
   cosubstrate, or several), BRENDA's curated substrates and products of the record's EC number (BRENDA 2026.1, CC BY
   4.0: sources/brenda_2026_1.json.tar.gz, read into sources/brenda_reactions.tsv): first an entry that cites the
   record's own paper (route 'paper'), then any entry of the EC number (route 'ec'; not when Rhea held the substrate in
   several reactions). The same rules: the substrate a participant on one side (by ChEBI ID or structure, ChEBI giving
   BRENDA's name its compound, or by the printed name itself when ChEBI does not draw that name as another compound), every
   compound the cosubstrate names on that side, the products known ('?' is not), and one product set or none.
   `reaction` then reads BRENDA's names; a product's ChEBI ID and SMILES are ChEBI's for its name (one compound only;
   of a name ChEBI gives to several compounds, the one Rhea names so: ChEBI's 'ADP' is also the tripeptide Ala-Asp-Pro).
   Where ChEBI does not give a BRENDA name, OPSIN's reading of it (structures.opsin) may match it to the substrate or
   cosubstrate and tell whether two entries name the same products; it is never published as a product's structure.
   Where OPSIN reads none either (a peptide written in codes, 'N-carbobenzoxy-Ala-Ala-Leu'), EnzymeMap's structure of
   the name (enzymemap: its table of BRENDA's names, the ones it gives exactly one structure) may match it to the
   substrate or cosubstrate, and does nothing else: it compares no products and is never published (a count of carbon
   with it can only turn the entry away). It is asked last of all, of a record no route gave a reaction, and gives one
   product set or changes nothing.
   Entries whose products are the same compounds (an anomer drawn or not, a charge, another name) are one product set.
   A record with no EC number and no UniProt entry takes the one product set of the BRENDA entries, of any EC number,
   that cite its paper.
6. Last, for a substrate no reaction holds as itself: the one Rhea reaction of its enzyme with a class participant its
   structure belongs to (Rhea's drawing with '*': dCTP is 'a 2'-deoxyribonucleoside 5'-triphosphate'), when the other
   side is fully drawn (or the same nucleic acid, DNA(n) -> DNA(n+1)), so no class is written as a product; a DNA or RNA
   primer, template or duplex the record names is that acid's participant. A macromolecule substrate (a tRNA,
   cytochrome c) is a protein or polymer participant its printed name names (tRNACys is tRNA(Cys)).
7. Then, where neither database has a reaction, a hydrolase's test substrate (released_find): a substrate built to
   release a coloured or fluorescent group (4-nitrophenyl, 2-nitrophenyl, 4-methylcoumarin-7-yl as in AMC and
   4-methylumbelliferyl, 1- or 2-naphthyl) is cut by water at the bond to that group: the group leaves as the free
   phenol, aniline or amine, and the atom on the other side (an ester's or amide's carbonyl carbon, a phosphate's P, a
   sulfate's S, a sugar's anomeric carbon) takes the OH. Both products are drawn from the substrate's own structure
   (products_source structure). Only for a record whose EC numbers are all hydrolases' (EC 3) and that names no
   cosubstrate but water, when every such bond gives the same products, and for a glycoside only of one sugar (an
   endo-acting enzyme may cut inside a chain); each product is named, or there are none.
8. Last, SABIO-RK's entries for the record's own paper (sabio_find; sources/sabio_rk_entries.jsonl.gz and
   sources/ref/sabio_compounds.tsv.gz), after every route whose products are open data, since SABIO-RK's terms
   (non-commercial use only, https://sabiork.h-its.org/ui/terms) bind its reactions and the site says so: the one
   product set of the entries of the record's enzyme (the same UniProt accession where both have one, else, where both
   have EC numbers, one of every EC number the entry's field names, a complex's too, or a partial one the record's
   starts with) that hold its substrate among their substrates, by ChEBI ID (pH 7.3 form, conjugates) or
   structure (stereo the record leaves open), and on no other side, every compound its cosubstrate names there too, and
   products that are all drawn compounds with whole-number counts holding no more carbon than the substrates (BRENDA's
   rule). Transport entries are left out, and the lines found not to be their paper's enzyme's (WRONG_SABIO); a partial
   activity gets none. SABIO-RK writes an entry's reaction as its kinetics were measured, so the record's substrate
   among an entry's products is not that measurement. A ChEBI ID SABIO-RK gives a compound counts only when its
   structure has the heavy atoms of SABIO-RK's drawing (some name another compound: 'TMP' as thiamine monophosphate in
   a thymidine nucleotidase entry) and no stereo the drawing contradicts; of rival isomers SABIO-RK lists under one
   name only the one ChEBI names so counts, with the forms its stereo fits (its 'Cellotetraose' lists
   alpha-maltotetraose first, its 'all-trans-Retinal' 13-cis-retinal), and an isotope-labelled form only where SABIO-RK
   draws a label (its 'D-Allitol' is ChEBI's 13C6-labelled D-sorbitol); a product takes, among rival isomers, the ID
   ChEBI names as SABIO-RK does, its pH 7.3 form, Rhea's where Rhea names it, and ChEBI's structure of it (SABIO-RK's
   drawings mostly leave stereo out), else SABIO-RK's drawing. `reaction` reads SABIO-RK's names; products_source
   sabio, sabio_entry (its entry ID), sabio_found_by paper.
   Where the entry that gave the line names a Rhea reaction (SABIO-RK links an entry's reaction to Rhea's) and that
   reaction is the line's own, Rhea's reaction, open data, is shown in its place (sabio_rhea): it holds the record's
   substrate on one side with every cosubstrate compound (rule 2 and 3), makes the line's products by compound, each in
   the same number, from the same partners (same_result), and states no configuration that the line leaves open
   (says_no_more); one such reaction or none, else the line stays. products_source rhea, rhea_found_by sabio, and no
   SABIO-RK entry on the record: the trace names it.
9. A record with no structure that is no macromolecule or class (named_find): by its printed name alone, in BRENDA's
   entries (its paper's, then its EC number's) and then SABIO-RK's entries for its own paper, where a participant is
   written by that name as spelled (spelled_as: primes, 'NAD(P)' and a count after a bracket kept, which the match key
   drops), under the rules above for the cosubstrate, the products and one product set. Rhea is not asked by name. A record
   of the earlier version first has a structure looked up for its name (site_release.base_record), which goes through
   every rule above; the name alone is used only where no structure is found.
An EC number the IUBMB has since transferred or deleted is read as the numbers it is now (ec_moved, now_ecs: BRENDA's
history of each number, chains followed to their end; 4.1.3.7 is 2.3.3.1, 5.4.2.1 is 5.4.2.11 and 5.4.2.12): every route
above looks under the record's own numbers and those, by the same rules, so a number split in two is two candidates and
gives one reaction or none. The record keeps its printed number; brenda_ec is the number of the entry that gave the
reaction, and the trace names it.
Every result says where it came from (products_source rhea, brenda, structure or sabio; Rhea ID and route: uniprot, ec,
or sabio for a reaction the paper's SABIO-RK entry names; BRENDA's EC number and route, or SABIO-RK's entry and route)
or why there are none (a fixed code, REASONS, and the trace).
Drawings are compared, and products' SMILES written, as a substrate's structure is stored (draw): neutralized, with
imidic acids drawn as amides and aromatic lactims and imines as oxo and amino forms, since SABIO-RK's compounds and some
of ChEBI's entries are read from an InChI, which RDKit draws with their mobile hydrogens on the oxygens.
A BRENDA or SABIO-RK product is written with the compound its name means (own_compound): a three-letter code ('Met') is the
free amino acid, not ChEBI's residue in a chain; the names ChEBI or SABIO-RK give another compound are listed (MISDRAWN);
a drawing in several pieces that is no salt gives no structure.
"""
import csv, re, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
csv.field_size_limit(sys.maxsize)
ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / 'sources' / 'ref'

# Why a record has no products (products_reason): fixed codes, said once for visitors (README_FIRST.txt).
REASONS = {
    'no_substrate_structure': 'the substrate has no structure, and no BRENDA or SABIO-RK entry writes it by its name',
    'generic_substrate': 'the substrate is a macromolecule or a class of compounds',
    'no_ec_or_uniprot': 'the record has no EC number and no UniProt entry',
    'no_rhea_reaction': 'Rhea lists no reaction for its EC number or UniProt entry, and no BRENDA entry of its EC number '
                        'holds the substrate',
    'substrate_not_in_reactions': 'no reaction of the enzyme in Rhea or BRENDA holds the substrate',
    'substrate_on_both_sides': 'the reaction holds the substrate on both sides',
    'cosubstrate_not_in_reaction': 'the reactions that hold the substrate do not hold the cosubstrate',
    'several_reactions': 'several reactions of the enzyme hold the substrate, with different products',
    'partial_reaction': 'the record measured a partial activity of its enzyme (an exchange assay, a partial or '
                        "half-reaction, an uncoupled activity, a carboxykinase's pyruvate kinase-like activity), not the "
                        'reaction',
    'cofactor_substrate': "a record from a database listing whose substrate is a cofactor (NADH, ATP, CoA and the like): "
                          "it names no partner substrate, and no BRENDA or SABIO-RK entry of its own paper gives one "
                          "reaction that fits it",
    'paper_disagrees': "a check against the record's paper found that the reaction found for it is not the one measured",
}
# A cofactor as the substrate of a record built from a database entry (site_release.base_products): such a record names
# no partner substrate, and a cofactor is in so many reactions that its being in the EC number's reaction confirms
# nothing, so the reaction would rest on the database's EC number or UniProt entry alone (the paper check of
# 2026-12-19: an NADH Km a database had filed under malate dehydrogenase got malate dehydrogenase's reaction; the owner:
# hold them back). A BRENDA entry that cites the record's own paper is that paper's reaction, so it stands.
COFACTOR = re.compile(r'^(?:(?:\[?beta\]?-?)?NAD(?:\(P\)|P)?H?\+?|ATP|ADP|AMP|GTP|GDP|UTP|CTP|MgATP|Mg-ATP|ATP-Mg|'
                      r'CoA|CoASH|reduced CoA|coenzyme A|acetyl-CoA|S-adenosyl-L-methionine|S-adenosylmethionine|SAM|'
                      r'AdoMet|FAD|FMN|O2|O\(2\)|oxygen|H2O2|GSH|(?:reduced )?glutathione)$', re.I)


def cofactor_name(name):
    """A substrate name as COFACTOR reads it: '(+)' as '+' (NAD(+)), a trailing assay condition set aside ('(at 37 degrees
    Celsius)', '(under anaerobic conditions ...)') unless it names something 'with' it."""
    return re.sub(r'\s+\((?:at|under) (?!.*\bwith\b).*\)$', '', str(name or '').strip()).replace('(+)', '+')


def cofactor(name):
    """A substrate name of COFACTOR's list."""
    return bool(COFACTOR.match(cofactor_name(name)))


def plain_names(name):
    """A cofactor's name as ChEBI knows it: 'beta-NAD+' is NAD+, 'MgATP' ATP, 'reduced CoA' CoA; 'NAD(P)+' either of two."""
    n = re.sub(r'^(?:\[?beta\]?-?|Mg-?|reduced )(?=NAD|ATP|CoA)|(?<=^ATP)-Mg$', '', cofactor_name(name), flags=re.I)
    return [n.replace('(P)', ''), n.replace('(P)', 'P')] if '(P)' in n else [n]


def holds_named(got, name, t):
    """A cofactor's line holds the cofactor its record names, on the side it is read from. A record of the earlier version
    can be drawn as another compound than its name (22530721's 'ATP' as ADP), and participants match the drawing."""
    left = (BCOEF.sub('', x) for x in got['reaction'].split(' → ')[0].split(' + '))
    return any(brenda_names(n, {'name': x, 'count': 1}, t, None) for p in left for x in plain_names(p) for n in plain_names(name))


def named_otherwise(got, name, t):
    """ChEBI draws a record's printed name as a compound that nothing on the substrate's side of its line is: the record's own
    structure, by which the line was found, is another compound's. Asked of an earlier-version record that a SABIO-RK entry
    gave its line (site_release.base_record): that version drew 4829444's 'alpha-D-Ribose 1-phosphate' as the glucose
    compound, 7005231's 'ubiquinone-1' as 4-nitrobenzaldehyde and 3593283's 'D-mannose' with no configuration, which took
    D-glucose's line. Another compound is one of another formula, or of the same skeleton with a configuration that neither
    leaves open. False where ChEBI does not draw the name, or a participant; and where a participant has the name's formula
    on another skeleton, which can be the open chain of a sugar that ChEBI draws as its ring under the name (15996099's
    3-deoxy-D-manno-oct-2-ulosonic acid and SABIO-RK's octulosonate): the two forms are not told from two compounds here."""
    import structures
    smi = draw(name_compound(name, t)[1])
    left = [bpart({'name': BCOEF.sub('', x), 'count': 1}, t) for x in got['reaction'].split(' → ')[0].split(' + ')]
    if not smi or not all(draw(p['smiles']) for p in left if not group(p['chebi'], t) & HYDRON) or any(
            brenda_names(name, p, t, None) for p in left):
        return False
    key, formula = inchikey(smi), structures.formula(smi)
    drawn = [draw(x['smiles']) for x in left if x['smiles']]
    return not any(struct_same(key, smi, c) or struct_same(inchikey(c), c, smi)
                   or structures.formula(c) == formula and inchikey(c)[:14] != key[:14] for c in drawn)


def unnamed(side, mine, t, part=lambda p: p):
    """The names of the compounds a reaction needs beside the record's own: of the substrate's side (side), the ones drawn
    (ChEBI's structure, no class's '*'; part: the participant with its ChEBI ID and SMILES), H2O and H+ aside, that are neither
    the record's substrate nor a compound its cosubstrate names (mine, the finder's own test of each). Kept with a result
    ('unnamed') for the earlier version's substrate lists (site_release.base_record): a list names all its compounds, so a
    line that needs one more is another activity of the enzyme: 'NADH; O2; H+' under EC 1.6.3.4 took the flavohemoglobin's
    nitric oxide reaction. A class or a carrier protein, with no structure, is written so by the databases alone."""
    return [p['name'] for p in side for q in [part(p)] if q['smiles'] and '*' not in q['smiles']
            and not group(q['chebi'], t) & (HYDRON | {'CHEBI:15377'}) and not mine(p)]


# The cofactors as compounds: COFACTOR's, and CO2 and diphosphate, which a record names as little a partner for. A record
# whose reaction is found from a structure looked up for its name, or from the name alone (site_release.base_products),
# is tested by the compound, whatever its spelling: 'MgATP2-', 'dioxygen', 'acetyl-coenzyme A' and 'CO(2)' passed
# COFACTOR and took their EC number's reaction (the measurement of 22 Dec 2026).
COFACTOR_COMPOUNDS = ('NAD+', 'NADH', 'NADP+', 'NADPH', 'ATP', 'ADP', 'AMP', 'GTP', 'GDP', 'UTP', 'CTP', 'CoA', 'acetyl-CoA',
                      'S-adenosyl-L-methionine', 'FAD', 'FMN', 'O2', 'H2O2', 'glutathione', 'CO2', 'diphosphate')
_cofactors = {}


def cofactor_of(name, smiles, t):
    """The cofactor a substrate is, as COFACTOR or COFACTOR_COMPOUNDS names it, else '': by its name (cofactor), by the
    structure looked up for it, else by ChEBI's compound of one of its spellings (spellings; a Mg-nucleotide as its
    nucleotide, 'MgATP2-'). Compounds are compared by the skeleton of their neutral forms (skeleton)."""
    if cofactor(name):
        return name
    if id(t) not in _cofactors:
        _cofactors[id(t)] = {skeleton(smi): n for n in COFACTOR_COMPOUNDS for smi in [name_compound(n, t)[1]] if smi}
    plain = MG_NUCLEOTIDE.sub('', name)
    names = spellings(name) + ([CHARGE_END.sub('', plain)] if plain != name else [])
    drawn = [smiles] if smiles else [name_compound(n, t)[1] for n in names]
    return next((n for n in names if cofactor(n)), '') or next((_cofactors[id(t)][k] for k in map(skeleton, drawn)
                                                                if k and k in _cofactors[id(t)]), '')


# BRENDA entries (EC number, equation as build_brenda writes it) a paper check found wrong, and the same papers'
# entries with the same slip, never used (2026-12-19); and entries whose equations show their slips (2026-12-21, 22).
_NO_METHYL = "the product's name drops the 5-S-methyl group (15911263)"
_NO_GSH = 'glutathione in a reaction its paper ran without it (12913179: the alcohols with NAD+ only)'
_WATER_CR = ('chromate reduced by water, which cannot reduce it, with no NAD(P)H, the reductant of this quinone reductase '
             '(17294702, 15840577; the electrons do not balance either)')
_REDOX = ('NAD(P)H written beside the compound that is the reduced one, so both sides are reduced or both oxidized and the '
          'reaction cannot run (the paper check of 2026-12-22: 31479646 reduces prostaglandin D2 to 9alpha,11beta-'
          'prostaglandin F2 with NADPH; the other entries by their equations)')
_ISOQUINOLINONE = ("quinoline written to isoquinolin-1-one, the product of isoquinoline 1-oxidoreductase (EC 1.3.99.16): "
                   "quinoline 2-oxidoreductase makes quinolin-2(1H)-one, as this EC number's other entries and Rhea write it "
                   "(12654012, 15296736, 10427712)")
_H2S = ("H2S made from H2, or H2 from H2S, with no sulfur on the other side: sulfhydrogenase's hydrogenase activity reduces "
        "the viologen or NAD(P)+ with H2: H2 + 2 MV2+ = 2 H+ + 2 MV+ (NP2D4F6134)")
_CAR_PI = ("phosphate for diphosphate: carboxylate reductase adenylates the acid, so ATP's other part leaves as "
           "diphosphate, as every other entry of this EC number writes it (15006821, 17102130)")
_METHYLENE = ('5,10-methylene- written for 5,10-methenyltetrahydrofolate: this cyclo-ligase takes water off 5-formyltetrahydrofolate and '
              "reduces nothing, as the EC number's other entries and Rhea write it (9250980, 6421815, 12207015)")
_NO_ACETYL = ("the acetyl group left out of the product: this ligase makes acetyl-[citrate lyase], as 7128585's and 9457870's other entries "
              "write it (3935436, 4365579)")
_MAKES_O2 = ('a persulfide dioxygenase takes up O2 and does not make it: marked reversible, these gave the glutathione records of 5968172 and '
             "30072973 the reaction run backwards (a persulfide record has Rhea's)")
_ONE_NAD = "2 NAD(P)H oxidized to one NAD(P)+: the same paper's NADPH entry has 2 NADP+ (18959761)"
_SHORTENED = ("what was seen as the chain lost one sugar after another, written as the products of one reaction: more sugar "
              "units than the substrate has (29624688; its entries of the tri- and the disaccharide balance)")
_ONE_ELECTRON = ("a semiquinone, the one-electron product of EC 1.6.5.5 (zeta-crystallin), written for the quinol: this NAD(P)H:quinone "
                 "oxidoreductase gives the quinone two electrons, as 12147263's title says and its other lines with known products write")
_ACPS = ("CoA written as the product: holo-[acyl-carrier-protein] synthase moves the 4'-phosphopantetheine arm of the CoA "
         "thioester, its acyl group with it, onto the apo-protein, and adenosine 3',5'-bisphosphate leaves, as this EC number's "
         "other entries write it ('... = adenosine 3',5'-bisphosphate + holo-[acyl-carrier protein]'; 28955970, 21931666, "
         "18022563 and five more)")
WRONG_BRENDA = {
    ('1.3.1.20', '5beta-androstan-3alpha,17beta-diol + NADP+ = 5beta-androstan-3,17-dione + NADPH'):
        'two reductions written with one NADP(H) (8573067 measured the first)',
    ('3.1.1.14', 'pheophytin b + H2O = phytol + pheophorbide'):
        "only chlorophyll b records whose structure lost its magnesium reach it (structures.finish; CLAUDE.md Open items)",
    ('2.4.2.28', "2'-deoxy-2'-azido-5'-deoxy-5'-methylthioadenosine + phosphate = adenine + "
                 "2-deoxy-2-azido-5-thio-D-ribose 1-phosphate"): _NO_METHYL,
    ('2.4.2.28', "2'-deoxy-2'-amino-5'-deoxy-5'-methylthioadenosine + phosphate = adenine + "
                 "2-deoxy-2-amino-5-thio-D-ribose 1-phosphate"): _NO_METHYL,
    ('2.4.2.28', "2'-deoxy-2-fluoro-5'-deoxy-5'-methylthioadenosine + phosphate = adenine + "
                 "2-deoxy-2-fluoro-5-thio-D-ribose 1-phosphate"): _NO_METHYL,
    ('2.4.2.28', "2'-deoxy-5'-deoxy-5'-methylthioadenosine + phosphate = adenine + 2-deoxy-5-thio-D-ribose 1-phosphate"):
        _NO_METHYL,
    ('2.4.2.28', "3'-deoxy-5'-deoxy-5'-methylthioadenosine + phosphate = adenine + 3-deoxy-5-thio-D-ribose 1-phosphate"):
        _NO_METHYL,
    ('2.4.2.28', "5'-deoxy-5'-(2-(pyridin-2-yl)ethyl)-thioadenosine + phosphate = adenine + 5-ethylthio-D-ribose "
                 "1-phosphate"): "the product's name drops the pyridin-2-yl group (15911263)",
    ('2.4.2.28', "5'-deoxy-adenosine + phosphate = adenine + 5-thio-D-ribose 1 phosphate"):
        "5'-deoxyadenosine gives 5-deoxy-D-ribose 1-phosphate, not a thio sugar (15911263)",
    ('1.1.1.284', 'cinnamyl alcohol + glutathione + NAD+ = S-cinnamylglutathione + NADH'): _NO_GSH,
    ('1.1.1.284', 'farnesol + glutathione + NAD+ = S-farnesylglutathione + NADH'): _NO_GSH,
    ('1.1.1.284', 'geraniol + glutathione + NAD+ = S-geranylglutathione + NADH'): _NO_GSH,
    ('1.1.1.284', '12-hydroxydodecanoic acid + glutathione + NAD+ = S-(11-carboxy)undecanylglutathione + NADH'): _NO_GSH,
    ('1.1.1.6', 'pyruvate + NADH + H+ = D-lactate + NADH'):
        "NADH on both sides: reducing pyruvate to D-lactate oxidizes NADH to NAD+ (33020946's entry; the paper's other "
        "entries write NAD+ and NADH on opposite sides)",
    ('1.10.3.2', 'Malachite green = indigo carmine'):
        "two dyes written as substrate and product, without O2 (35008493's entry; BRENDA's other laccase entries write "
        "each dye + O2 = ?)",
    ('1.6.5.2', 'chromate(VI) + H2O = chromate(III) + H2O2'): _WATER_CR,
    ('1.6.5.2', 'chromate(IV) + H2O = chromate(III) + H2O2'): _WATER_CR,
    ('1.1.1.188', '9alpha,11beta-prostaglandin F2 + NADPH + H+ = prostaglandin D2 + NADP+'): _REDOX,
    ('1.1.1.188', 'prostaglandin D2 + NADP+ = 9alpha,11beta-prostaglandin F2 + NADPH + H+'): _REDOX,
    ('1.1.1.263', '1,5-anhydro-D-fructose + NADP+ = 1,5-anhydro-D-mannitol + NADPH'): _REDOX,
    ('1.1.1.263', '3-keto-1,5-anhydro-D-fructose + NADP+ = 1,5-anhydro-D-mannitol + NADPH'): _REDOX,
    ('1.1.1.263', 'D-glucosone + NADP+ = D-mannose + NADPH'): _REDOX,
    ('1.1.1.263', 'D-galactosone + NADP+ = D-talose + NADPH'): _REDOX,
    ('1.1.1.263', 'D-allosone + NADP+ = D-altrose + NADPH'): _REDOX,
    ('1.1.1.263', 'D-xylosone + NADP+ = D-lyxose + NADPH'): _REDOX,
    ('1.1.1.263', '6-deoxy-D-glucosone + NADP+ = 6-deoxy-D-mannose + NADPH'): _REDOX,
    ('1.1.1.188', 'prostaglandin D2 + NADP+ = 9alpha,11beta-prostaglandin F2 + NADPH'): _REDOX,
    ('1.1.1.188', 'prostaglandin H2 + NADP+ = prostaglandin F2alpha + NADPH + H+'): _REDOX,
    ('1.3.1.77', '(-)-epicatechin + NADH + H+ = cyanidin + NAD+'): _REDOX,
    ('1.1.1.184', 'cyclohex-2-en-1-ol + NADPH = cyclohex-2-en-1-one + NADP+'): _REDOX,
    ('1.3.99.17', 'quinoline + iodonitrotetrazolium chloride + H2O = isoquinoline-1-one + reduced iodonitrotetrazolium '
                  'chloride'): _ISOQUINOLINONE,
    ('1.3.99.17', 'quinoline + H2O + iodonitrotetrazolium chloride = isoquinolin-1-one + reduced iodonitrotetrazolium '
                  'chloride'): _ISOQUINOLINONE,
    ('1.3.99.17', 'quinoline + p-iodonitro-tetrazolium violet + H2O = isoquinoline-1-one + reduced p-iodonitro-tetrazolium '
                  'violet'): _ISOQUINOLINONE,
    ('1.12.98.4', 'H2 + methyl viologen = H2S + reduced methyl viologen'): _H2S,
    ('1.12.98.4', 'H2 + benzyl viologen = H2S + reduced benzyl viologen'): _H2S,
    ('1.12.98.4', 'H2 + NADP+ = H2S + NADPH + H+'): _H2S,
    ('1.12.98.4', 'H2S + NADH + H+ = H2 + NAD+'): _H2S,
    ('1.12.98.4', 'H2S + NADPH + H+ = H2 + NADP+'): _H2S,
    ('1.2.1.30', 'benzoate + NADPH + ATP = benzaldehyde + NADP+ + AMP + phosphate'): _CAR_PI,
    ('1.2.1.30', 'coniferic acid + NADPH + ATP = coniferyl aldehyde + NADP+ + AMP + phosphate'): _CAR_PI,
    ('1.5.1.20', '1-pyrroline-5-carboxylate + NADH + H+ = L-proline + NAD+'):
        "pyrroline-5-carboxylate reductase's reaction (EC 1.5.1.2) under methylenetetrahydrofolate reductase's number (3702701; BRENDA's "
        "comments on that paper's values name menadione and methylenetetrahydrofolate)",
    ('1.1.3.17', 'choline + 2 O2 + H2O2 = betaine + 2 H2O2'): 'H2O2 for H2O among the substrates (20184377, 20447376, 20467737)',
    ('6.3.2.3', 'ATP + gamma-L-Glu-L-alpha-aminobutyrate + Gly = ADP + phosphate + glutathione'):
        'glutathione made from the aminobutyrate analogue, which has no sulfur (10964706)',
    ('6.3.4.25', "ATP + diMP + L-aspartate = ADP + phosphate + 2-amino-2'-deoxy-N6-[(2S)-succino]adenylate"):
        "the 2-amino product of dGMP, the paper's other entry, made from dIMP, which has no 2-amino group (33926954)",
    ('1.6.1.4', 'NADH + H+ + 2 NADP+ + 2 reduced ferredoxin iron-sulfur cluster = NAD+ + 2 NADPH + 2 reduced ferredoxin iron-sulfur '
                "cluster"): "reduced ferredoxin on both sides (20675474; the paper's other two entries have it oxidized on one)",
    ('1.1.1.49', 'D-galactose 6-phosphate + NAD(P)+ = D-galactonate 6-phosphate + NADH'):
        'NAD(P)+ reduced to NADH, also for an NADP+ record (2270145, 11311853)',
    ('1.13.11.18', 'glutathione + sulfite + 2 H+ = S-sulfanylglutathione + O2 + H2O'): _MAKES_O2,
    ('1.13.11.18', 'S-sulfanylglutathione + O2 + H2O = glutathione + sulfite + 2 H+'): _MAKES_O2,
    ('1.6.3.2', '2 NADH + H+ + O2 = NAD+ + 2 H2O'): _ONE_NAD,
    ('1.6.3.2', '2 NAD(P)H + H+ + O2 = NAD(P)+ + 2 H2O'): _ONE_NAD,
    ('6.2.1.22', 'ATP + propionate + citrate (pro-3S)-lyase = AMP + diphosphate + citrate(pro-3S)-lyase'): _NO_ACETYL,
    **{('6.2.1.22', f'{n}TP + acetate + citrate (pro-3S)-lyase = {n}MP + diphosphate + citrate(pro-3S)-lyase'): _NO_ACETYL
       for n in ('A', 'C', 'G', 'I', 'U', 'dA', 'dT')},
    ('6.3.3.2', 'ATP + 5-formyltetrahydrofolate-pentaglutamate = ADP + phosphate + 5,10-methylenetetrahydrofolate-pentaglutamate'):
        _METHYLENE,
    **{('6.3.3.2', f'{a} + 5-formyltetrahydrofolate = {b} + phosphate + 5,10-methylenetetrahydrofolate'): _METHYLENE
       for a, b in (('ATPgammaS', 'ADPgammaS'), *((f'{n}TP', f'{n}DP') for n in ('A', 'C', 'G', 'I', 'U', 'dA', 'dT', 'araA')))},
    ('3.4.19.5', 'beta-Ala-Ala + H2O = Ala + Ala'): "beta-alanine written 'Ala', which is L-alanine (28723955)",
    ('3.4.13.17', 'L-Ala-D-Ala + H2O = L-Ala + Ala'): "D-alanine written 'Ala', which is L-alanine (6444201)",
    # seen in the reactions that old EC numbers, read as the numbers they are now, reached (2026-12-22)
    ('3.4.21.4', 'N-benzyloxycarbonyl-L-lysine benzyl ester + H2O = N-benzyloxycarbonyl-L-lysine + toluene'):
        "a benzyl ester's hydrolysis gives benzyl alcohol, not toluene (4472038)",
    ('3.2.1.52', "N,N',N'',N''',N'''',N'''''-hexaacetylchitohexaose + H2O = N-acetyl-beta-D-glucosamine + "
                 "N,N',N'',N''',N''''pentaacetylchitopentaose + N,N',N'',N'''-tetraacetylchitotetraose"): _SHORTENED,
    ('3.2.1.52', "N,N',N'',N''',N''''-pentaacetylchitopentaose + H2O = N-acetyl-beta-D-glucosamine + "
                 "N,N',N'',N'''-tetraacetylchitotetraose + N,N',N''-triacetylchitotriose"): _SHORTENED,
    ('3.2.1.52', "N,N',N'',N'''-tetraacetylchitotetraose + H2O = N-acetyl-beta-D-glucosamine + N,N',N''-triacetylchitotriose + "
                 "N,N'-diacetylchitobiose"): _SHORTENED,
    # seen in the reactions that records with no structure, matched by their name, reached (2026-12-22)
    ('2.6.1.16', 'L-gamma-glutamyl-p-nitroanilide + H2O = L-glutamine + p-nitroaniline'):
        "L-glutamine written for L-glutamate: water cuts 4-nitroaniline off the gamma-glutamyl group and leaves the acid; as "
        "written the right side has a nitrogen more than the left (17309446, 17559838, 17941647)",
    ('1.18.1.2', 'reduced ferricyanide + NADP+ + H+ = ferrocyanide + NADPH'):
        "ferrocyanide on both sides, once as 'reduced ferricyanide': nothing is oxidized for the NADP+ reduced (23611948)",
    ('3.2.1.49', 'GalNAc-alpha-pNP + H2O = 4-nitrophenol + alpha-D-galactosamine'):
        "the product's name drops the N-acetyl group: this glycosidase releases N-acetyl-D-galactosamine, as the EC number's "
        "other entries write it (31530641)",
    **{('2.7.8.7', eq): _ACPS for eq in (
        *(f'{a}-CoA + apo-[acyl-carrier protein] = CoA + {a}-[acyl-carrier protein]' for a in (
            '3-hydroxybutanoyl', 'acetoacetyl', 'acetyl', 'benzoyl', 'butanoyl', 'crotonyl', 'dodecanoyl', 'lauroyl', 'malonyl',
            'myristoyl', 'palmitoyl')),
        'acetyl-CoA + acyl-carrier protein = CoA + acetyl-[acyl-carrier protein]',
        'apo-[acyl-carrier protein] + acetyl-CoA = CoA + acetyl-[acyl-carrier protein]',
        *(f'acetyl-CoA + polyketide synthase {n} = CoA + acetyl-polyketide synthase {n}' for n in (1, 2, 16)))},
    ('3.2.1.26', 'stachyose + H2O = D-fructose + alpha-D-Gal-(1->6)-alpha-D-Gal-(1->6)-alpha-D-Gal'):
        "a third galactose written for the glucose: stachyose without its fructose is manninotriose, "
        "alpha-D-Gal-(1->6)-alpha-D-Gal-(1->6)-D-Glc (26279524)",
    ('4.1.2.24', 'N,N-Dimethyl1-naphthylamine N-oxide = N-Methylaniline + formaldehyde'):
        "N-methylaniline, the product of the EC number's own substrate, written for a naphthylamine N-oxide, which gives "
        "N-methyl-1-naphthylamine (5961882)",
    ('3.1.8.1', 'diethyl 3-fluorophenyl phosphate + H2O = diethyl phosphate + 4-fluorophenol'):
        "4-fluorophenol written for 3-fluorophenol, the line of the 4-fluorophenyl ester copied (30730705; 15835926's entry "
        "of the same compound writes 3-fluorophenol)",
    ('3.7.1.4', 'phlorhizin + H2O = 3-(4-hydroxyphenyl)propanoate + arbutin'):
        "arbutin, hydroquinone's glucoside, written for phlorin, phloroglucinol's: as written an oxygen is missing on the "
        "right, and 5441377's entry of the 3-hydroxy analogue writes 'phloroglucinol beta-D-glucoside' (27773655, 4407344, "
        "5441377, 810166)",
    # seen in the reactions that entries read with EnzymeMap's structures reached (2026-12-23): every line gained was
    # screened for sides that hold different heavy atoms, and the ones that did were read
    ('3.5.1.88', 'formyl-MFHQ + H2O = formate + MMFQ'): "the product's letters are not the substrate's: MFHQ (19236878)",
    **{('3.4.21.117', f'{x}HLY-4-nitroanilide + H2O = {x}LHLY + 4-nitroaniline'):
       "the product has a leucine more than the substrate (27697464)" for x in 'KQ'},
    ('3.4.24.27', 'GFSA + H2O = Gly-Phe + Phe-Ser-Ala + Gly + Ser-Ala'):
        "two cleavages of one tetrapeptide written as one reaction: the right side holds it twice (9003446)",
    ('3.5.3.15', 'N-acetyl-Arg methyl ester + H2O = N-acetyl-citrulline + NH4+'):
        "the product's name drops the methyl ester, which this deiminase leaves on: the same papers' entry of L-Arg methyl "
        "ester writes 'L-citrulline methyl ester' (1778991, 7872804)",
    ('2.4.3.6', 'CMP-N-acetyl-beta-neuraminate + 4-methylumbelliferyl beta-lactoside = CMP + '
                'alpha-Neu5Ac-(2->3)-beta-D-Gal-(1->4)-beta-D-Glc'):
        "the product's name drops the 4-methylumbelliferyl group of the acceptor (22583967)",
    ('1.5.1.22', 'L-Ala + oxaloacetate + NADH + H+ = [[(1S)-1-carboxyethyl]amino]propanedioic acid + NAD+ + H2O'):
        "a propanedioic acid written for the butanedioic acid that oxaloacetate gives: the right side is a carbon short "
        "(17350870)",
    ('1.5.1.22', 'Gly + oxaloacetate + NADH + H+ = N-carboxymethylglycine + NAD+ + H2O'):
        "the same paper's other oxaloacetate line, its product two carbons short: N-carboxymethylglycine is what glyoxylate "
        "gives (17350870; with only the L-Ala line left out, this one became the EC number's one product set for oxaloacetate)",
    ('3.4.21.1', 'benzoyl-4-guanidinophenyl ester + H2O = benzoyl + 4-guanidinophenol'):
        "'benzoyl', a group and no compound, written for benzoate (10848965)",
    **{('1.1.1.1', eq): "an aldehyde, 'heptanal', written for the ketone a secondary alcohol gives, bicyclo[2.2.1]heptan-2-one "
                        "(2943270)" for eq in (
        'R-(+)-trans-bicyclo(2.2.1)-heptanol + NAD+ = R-(+)-trans-bicyclo(2.2.1)-heptanal + NADH',
        'S-(-)-cis-bicyclo(2.2.1)-heptanol + NAD+ = S-(-)-cis-bicyclo(2.2.1)-heptanal + NADH',
        'S-(-)-trans-bicyclo(2.2.1)-heptanol + NAD+ = S-(-)-cis-bicyclo(2.2.1)-heptanal + NADH + H+')},
    ('1.1.3.7', '(R,S)-4-methoxybenzyl alcohol + O2 = 1-(4-methoxyphenyl)ethanol + H2O2'):
        "the product named is another substrate of the paper, 1-(4-methoxyphenyl)ethanol, a carbon more than the alcohol "
        "oxidized: 4-methoxybenzyl alcohol gives 4-methoxybenzaldehyde (22271643)",
    # read in the reactions gained, every one of them in the end, in a second screen that also counts hydrogens (a line
    # whose sides differ only there has a product in another oxidation state), and in the validation by hiding
    **{('1.1.1.53', eq): "androsterone (3alpha-hydroxy-5alpha-androstan-17-one) and 5alpha-dihydrotestosterone "
                         "(17beta-hydroxy-5alpha-androstan-3-one) written as a redox pair: they are isomers, so the line "
                         "reduces or oxidizes NAD(P) with nothing else changed. The same paper's entry of the pair it means "
                         "reads '5alpha-androstan-17beta-ol-3-one + NAD(P)H + H+ = 5alpha-androstan-3alpha,17beta-diol + "
                         "NAD(P)+' (2064995)" for eq in (
        '5alpha-androstan-3alpha-ol-17-one + alpha-NAD+ = 5alpha-dihydrotestosterone + alpha-NADH + H+',
        '5alpha-androstan-3alpha-ol-17-one + beta-NAD+ = 5alpha-dihydrotestosterone + beta-NADH + H+',
        '5alpha-dihydrotestosterone + alpha-NADH + H+ = 5alpha-androstan-3alpha-ol-17-one + alpha-NAD+',
        '5alpha-dihydrotestosterone + alpha-NADPH + H+ = 5alpha-androstan-3alpha-ol-17-one + alpha-NADP+',
        '5alpha-dihydrotestosterone + beta-NADH + H+ = 5alpha-androstan-3alpha-ol-17-one + beta-NAD+')},
    ('3.5.1.115', 'mycothiol bimane + H2O = mycothiol + bimane'):
        "no hydrolysis of the conjugate: this amidase cuts the amide between the N-acetylcysteine and the glucosamine of a "
        "mycothiol S-conjugate, as the EC number's other entries write ('an N-acetyl L-cysteine-S-conjugate + "
        "1-O-(2-amino-2-deoxy-alpha-D-glucopyranosyl)-1D-myo-inositol'), and leaves the bimane on the sulfur (25514023)",
    ('3.5.1.44', 'L-Ile-L-Gln-L-Asn-L-Cys-L-Pro-L-Leu-Gly-NH2 + H2O = L-Ile-L-Gln-L-Asn-L-Cys-L-Pro-L-Leu-Gly + NH3'):
        "the product keeps the glutamine and drops the C-terminal amide: this glutaminase deamidates the glutamine's side "
        "chain, Gln to Glu in the other entries of the same papers (1012012, 4928623, NP0465D920)",
    ('2.4.1.17', '4-methylumbeliferone + UDP-alpha-D-glucuronate = 4-methylumbelliferyl-7-O-alpha-D-glucuronide'):
        "UDP left out of the products, and the glucuronide called alpha: the transferase inverts the anomer, and the EC "
        "number's other entries of 4-methylumbelliferone write 'UDP + 4-methylumbelliferyl beta-D-glucuronide' (22981363 "
        "and six more papers)",
    ('6.3.4.4', 'ATP + IMP + L-Asp = GDP + phosphate + adenylosuccinate'):
        "GDP written as what ATP leaves: ADP (the EC number's entries of UTP, ITP and XTP write UDP, IDP and XDP; "
        "16981730, 9457844)",
    ('3.2.1.53', '4-nitrophenyl-N-acetyl-beta-D-galactosaminide + H2O = 4-nitrophenol + N-acetyl-beta-D-glucosamine'):
        "a galactosaminide written to give N-acetylglucosamine (18303772): records of 21297160 had taken it from the EC "
        "number's entries, while their own paper's entry, which only EnzymeMap's structure of its name reaches, writes "
        "N-acetyl-D-galactosamine",
    **{('1.1.99.30', f'D-gulonate + oxidized {dye} = D-arabino-hex-2-ulosonate + reduced {dye}'):
       "D-gluconate's product written for D-gulonate: oxidized at C-2, D-gulonate gives D-xylo-hex-2-ulosonate, and "
       "D-arabino-hex-2-ulosonate is 2-dehydro-D-gluconate (8000871)"
       for dye in ('anthraquinone-2,6-disulfonate', 'benzyl viologen', 'carboxamido-methyl viologen')},
    **{('4.1.1.20', f'{dd}-2,6-diaminoheptanedioate = L-lysine + CO2'):
       "L-lysine written as what D,D-diaminopimelate gives: the decarboxylation leaves the other centre as it is, D "
       "(21640851; meso-diaminopimelate, D at the carbon that loses CO2, is what gives L-lysine)" for dd in ('DD', 'D,D')},
    ('4.3.1.24', '(2E)-3-nitro-cinnamic acid + NH3 = 4-nitro-L-phenylalanine'):
        "4-nitro written for the 3-nitro product: adding ammonia does not move the nitro group, and the same paper's "
        "entries of the 3-bromo and 3-fluoro acids write 3- (NPF5EED87A)",
    # found by the reviews of 23 Dec 2026 in what the routes of these two days newly reached: under old EC numbers,
    ('1.4.3.22', 'spermidine + H2O + O2 = 1,3-diaminopropane + NH3 + H2O2'):
        "four of spermidine's seven carbons are in no product, and an amine oxidase that releases ammonia leaves an aldehyde; the "
        "papers of the records that took it write '= ?' (14686927, 12529179)",
    ('1.6.5.2', '1,4-benzoquinone + NADPH = 1,4-benzosemiquinone + NADP+'): _ONE_ELECTRON,
    ('1.6.5.2', '5-hydroxy-1,4-naphthoquinone + NADPH = 5-hydroxy-1,4-naphthosemiquinone + NADP+'): _ONE_ELECTRON,
    ('3.2.1.52', "N,N'-diacetylchitobiose + H2O = deacetylated chitooligosaccharides + acetate"):
        "a deacetylase's products: this beta-N-acetylhexosaminidase releases N-acetylglucosamine, as the same papers' entries "
        "write it, '(N-acetyl-beta-D-glucosamine)2 + H2O = 2 N-acetyl-beta-D-glucosamine' (NP404E4668, 8085829, 9063965)",
    ('3.3.2.9', '(S)-styrene oxide + H2O = 1,2-diphenylethane-1,2-diol'):
        "a phenyl group more than styrene oxide has: its diol is 1-phenylethane-1,2-diol, as the same paper's entry of the (R) "
        "form writes it (11166814)",
    # ... by a substrate's name alone,
    ('1.1.99.24', 'L-3-hydroxybutyrate + 2-oxoglutarate = acetoacetate + 2-oxoglutarate'):
        "2-oxoglutarate on both sides: this transhydrogenase makes D-2-hydroxyglutarate of it (1784339, 3182820)",
    ('3.4.24.11', 'amyloid-beta1-40 + H2O = Abeta1-16 + Abeta 1-17 + Abeta1-19'):
        "three overlapping fragments of one peptide, alternatives written as one reaction (26931059)",
    ('4.2.2.2', 'pentagalacturonic acid = saturated digalacturonic acid + unsaturated trigalacturonic acid + saturated '
                'trigalacturonic acid + unsaturated digalacturonic acid'):
        "two cleavages written as one reaction: ten units from five (6035509)",
    ('4.2.2.2', 'tetragalacturonic acid = altered trigalacturonic acid + digalacturonic acid + altered digalacturionic acid + '
                'D-galacturonic acid'): "two cleavages written as one reaction: eight units from four (13727438)",
    ('1.14.14.1', 'indole + [reduced NADPH-hemoprotein reductase] + O2 = (2Z)-2-(3-oxo-1,3-dihydro-2H-indol-2-ylidene)-1,2-dihydro-'
                  '3H-indol-3-one + (3Z)-3-(3-oxo-1,3-dihydro-2H-indol-2-ylidene)-1,3-dihydro-2H-indol-2-one + [oxidized '
                  'NADPH-hemoprotein reductase] + H2O'):
        "indigo and indirubin, each two indoles joined, written as made together from one (21057946)",
    ('1.8.4.2', '2-mercaptoethanol glutathione disulfide + glutathione = 2-mercaptoethanol disulfide + glutathione disulfide'):
        "2-mercaptoethanol disulfide written for 2-mercaptoethanol: four sulfur atoms from three (18216016, 20406640, 21707412)",
    **{(ec, f'{aldo} acid + H2O = 4-O-methyl-{glca}-glucuronic acid + {"Xylbeta(1-4)" * n}Xyl'):
       "a xylose more than the substrate has: the name counts the glucuronic acid, so an aldotriouronic acid holds two xyloses "
       "(11937059, 20804758, 19015820)" for ec, aldo, glca, n in (
           ('3.2.1.139', 'aldotriouronic', 'alpha-D', 2), ('3.2.1.131', 'aldotriouronic', 'alpha-D', 2),
           ('3.2.1.131', 'aldotetraouronic', 'D', 3), ('3.2.1.131', 'aldopentaouronic', 'D', 4),
           ('3.2.1.139', 'aldopentaouronic', 'D', 4), ('3.2.1.139', 'aldopentauronic', 'D', 4))},
    ('3.2.1.131', 'aldobiouronic acid + H2O = 2 D-xylose + 4-O-methyl-D-glucuronic acid'):
        "a xylose more than the substrate has, as in the same paper's longer ones (19015820, 25184498)",
    **{('3.5.1.41', f'(GlcNAc){n} + H2O = (GlcNAc){n - 1}-Gln + acetate'):
       "glutamine written for the glucosamine this deacetylase leaves (30755482, 32114175, 36615307)" for n in range(3, 7)},
    ('3.5.1.41', '(GlcNAc)2 + H2O = (GlcNAc)-Gln + acetate'): "glutamine written for the glucosamine this deacetylase leaves (36615307)",
    # ... by EnzymeMap's structures
    ('2.4.1.133', 'UDP-alpha-D-galactose + 4-methylumbelliferyl alpha-D-xylopyranoside = UDP + 4-methylumbelliferyl '
                  '4-O-beta-D-galactopyranosyl-beta-D-xylopyranoside'):
        "the acceptor called the alpha-xyloside and its product the beta one: the enzyme's acceptor is the beta-xyloside, as the EC "
        "number's other entries and 25568325's own records name it",
}
# BRENDA entries written against the direction their papers measured, marked reversible: read only from right to left,
# from the side their paper's substrate is on (2026-12-22). 2542222's NO reductase reduced NO with PMS reduced by
# ascorbate: read from the left, its 'phenazine methosulfate' record showed N2O oxidized to NO, while its NO record reads
# the entry from the right, as measured (and would lose that reaction if the entry were left out).
HALOGENS = (('iodo', 'iodide'), ('bromo', 'bromide'), ('chloro', 'chloride'))
BACKWARDS = {
    ('1.7.2.5', 'N2O + phenazine methosulfate + H2O = NO + reduced phenazine methosulfate'):
        'NO reductase reduces NO with reduced PMS (2542222, 18931133); it does not oxidize N2O',
    ('1.1.3.23', 'thiamine acetic acid + H2O2 = thiamine + O2 + H2O'):
        "thiamine oxidase makes thiamine acetic acid and H2O2, as the same paper's other entry writes it, marked "
        'irreversible (2988447)',
    # iodotyrosine deiodinase, written as the iodination, IUBMB's way: it has only been seen to take the halogen off, and
    # a 3-iodo-L-tyrosine record read from the left showed 3,5-diiodo-L-tyrosine made (the review of 23 Dec 2026)
    **{('1.21.1.1', f'{a} = {c}'): 'iodotyrosine deiodinase takes the halogen off with NADPH; it does not put one on (34748729, 30052294)'
       for a, c in (*((f'3-{x}-L-tyrosine + NADP+ + {ion}', f'3,5-di{x}-L-tyrosine + NADPH + H+') for x, ion in HALOGENS),
                    *((f'L-tyrosine + 2 NADP+ + 2 {ion}', f'3,5-di{x}-L-tyrosine + 2 NADPH + 2 H+') for x, ion in HALOGENS),
                    ('L-tyrosine + NADP+ + iodide', '3-iodo-L-tyrosine + NADPH + H+'),
                    ('L-tyrosine + NADP+ + iodide', '3,5-diiodo-L-tyrosine + NADPH + H+'))},
}
# Cofactor records of the earlier version, (PMID, substrate name), whose own BRENDA comment, which the site prints beside
# them, names another partner or another activity than the reaction their paper's entries give: none (the review of
# 2026-12-22 tied each comment to its value; the last seven and 31184 were found after it by the same test, over every
# published cofactor record that has a reaction). A list, not a parser: most comments that name a compound agree, or
# belong to another value. 2270145's NADP+ ('with glucose 6-phosphate') and 3702701's NADH ('reduction of menadione')
# need no line: all their papers' entries gave them is in WRONG_BRENDA.
OTHER_ASSAY = {
    ('14245351', 'NAD+'): 'cosubstrate 0.3 mM GDP-mannose',
    ('3365097', 'NAD+'): 'substrate 4-isopropyl-2,3-dihydroxybenzoate',
    ('12450807', 'NADH'): 'electron acceptor 2,6-dichlorophenolindophenol',
    ('12450807', 'NADPH'): 'electron acceptor 2,6-dichlorophenolindophenol',
    ('22016788', 'NADH'): 'electron acceptor resazurine, benzyl viologen or methyl viologen',
    ('5139533', 'AMP'): 'reaction with cytochrome c',
    ('10748155', 'acetyl-CoA'): 'acetyl-CoA hydrolysis',
    ('6626505', 'AMP'): "5',5'''-P1,P4-tetraphosphate formation",
    **{(pm, 'ATP'): 'ATP-diphosphate exchange' for pm in ('8532520', '9062123', '16741232', '15882062', '34573',
                                                          '31184')},
    ('16731973', 'NADP+'): 'cosubstrate: propionaldehyde',
    ('1958701', 'NADP+'): 'reduction of corticosterone',
    ('18261751', 'NADP+'): 'reduction of corticosterone',  # of the Km it shows; its paper's own value names no steroid
    ('17277890', 'NAD+'): '10 mM sodium arsenate',  # in place of phosphate
    ('17669159', 'NAD+'): '10 mM sodium arsenate',
    ('8065908', 'ATP'): 'seryl-AMP formation',
    ('15301544', 'NADH'): 'enoylreductase activity; beta-ketoreductase activity',
}
# A record whose own text says it measured a partial activity of its enzyme: the reaction's other side is not what the
# assay made (the review of 2026-12-16 found glutamine hydrolysis, a variant's uncoupled activity, given the full
# reaction's products; the owner chose the clear-cut wordings only, 802 records then: an exchange assay, a partial or
# half-reaction, an uncoupled activity). Read in the printed location and in the conditions' assay parts, never in a
# coupled-assay, detection or titration part; a burst or pre-steady-state measurement is the reaction itself.
# Since 24 Dec 2026 also the 'pyruvate kinase-like activity' (or reaction, 'PK-like') of a phosphoenolpyruvate
# carboxykinase, PEP + ADP or GDP -> pyruvate + ATP or GTP with no CO2: 29 records of six papers, 24 of them shown
# with the carboxylation their papers call another reaction (20211682: 'the phosphorylation of the nucleoside
# diphosphate by PEP to yield the corresponding nucleoside triphosphate and pyruvate'). No other '-like activity' is
# read so: a proteasome's 'trypsin-like activity' is its own reaction. A 'half transamination reaction' is a
# half-reaction with the word between (9058208's PMP-form enzyme with a 2-oxo acid and no amino donor, shown with the
# whole transamination and a glutamate that was not there).
# not an exchange assay: a labelled product separated by cation, anion or ion exchange (11872742, 12135357)
ION = r'(?<!\bion[-‐‑– ])(?<!cation[-‐‑– ])(?<!anion[-‐‑– ])'
PARTIAL = re.compile(r'(?<![\w-])(?:ATP[-–/: ]?PP_?i|PP_?i[-–/: ]?ATP|pyrophosphate[-–/ ]ATP|ATP[-–/ ]pyrophosphate|isotope|32P|18O|'
                     r'\[\d+[A-Z][a-z]?\][\w-]*)[^;]{0,25}' + ION + r'\bexchange\b|' + ION +
                     r'\bexchange (?:assay|reaction|rate)\b|'
                     r'\bpartial reaction|\bhalf[- ](?:transamination[- ])?reaction|\buncoupl|'
                     r'\b(?:pyruvate kinase|PK)[-‐‑– ]like (?:activity|activities|reaction)', re.I)
AUXILIARY = re.compile(r'^\s*(?:coupled assay|coupling|detection|active (?:enzyme|site)s?\b|enzyme concentration|titrat)',
                       re.I)
COEF = re.compile(r'^(\d+|\d*n|\(n[+-]\d+\))\s+(?=\S)')
PLACE = re.compile(r'\((?:in|out)\)$')  # a transported compound's side of the membrane, as Rhea writes it


def _num(c):
    return int(c) if c.isdigit() else c


_tables = None


def tables(ref=None):
    """The Rhea reactions with their sides, the reactions per EC and per UniProt accession, and ChEBI's pH 7.3 forms
    and conjugates (read once)."""
    global _tables
    if _tables is not None and ref is None:
        return _tables
    ref = Path(ref or REF)
    rname, rsmi = {}, {}
    for line in open(ref / 'chebiId_name.tsv'):
        a, n = (line.rstrip('\n').split('\t') + [''])[:2]
        rname[a] = n.strip()
    for line in open(ref / 'rhea-chebi-smiles.tsv'):
        a, s = (line.rstrip('\n').split('\t') + [''])[:2]
        rsmi[a] = s.strip()
    reactions, ec2r, uni2r = {}, defaultdict(set), defaultdict(set)
    with open(ref / 'rhea_participants.tsv') as f:
        next(f)
        for line in f:
            rid, eq, chebis, ecs = (line.rstrip('\n').split('\t') + ['', '', '', ''])[:4]
            rid = rid.replace('RHEA:', '')
            reactions[rid] = sides(eq, [c for c in chebis.split(';') if c.startswith('CHEBI:')], rname, rsmi)
            for e in re.findall(r'\d+\.\d+\.\d+\.\d+', ecs):
                ec2r[e].add(rid)
    for line in open(ref / 'rhea2ec.tsv'):
        f = line.rstrip('\n').split('\t')
        if len(f) == 4 and f[2] in reactions:  # a directed reaction's master
            ec2r[f[3]].add(f[2])
    for line in open(ref / 'rhea2uniprot_sprot.tsv'):
        f = line.rstrip('\n').split('\t')
        if len(f) == 4 and f[2] in reactions:
            uni2r[f[3]].add(f[2])
    ph, conj = {}, defaultdict(set)
    with open(ref / 'chebi_pH7_3_mapping.tsv') as f:
        next(f)
        for line in f:
            a, b = line.split('\t')[:2]
            if a != b:
                ph[f'CHEBI:{a}'] = f'CHEBI:{b}'
    for line in open(ref / 'chebi_conj.tsv'):
        a, b = line.split('\t')[:2]
        if a.startswith('CHEBI:'):
            conj[a].add(b); conj[b].add(a)
    out = {'reactions': reactions, 'ec': ec2r, 'uniprot': uni2r, 'ph': ph, 'conj': conj, 'rname': rname,
           'moved': ec_moved() if ref == REF else ec_moved(ref / EC_MOVED.name)}
    if ref == REF or _tables is None:
        _tables = out
    return out


# ---------- old EC numbers ----------

# An EC number the IUBMB has transferred or deleted, read as the numbers it is now. BRENDA 2026.1 (CC BY 4.0) keeps every
# such number as an entry with a history sentence ('transferred to EC 2.3.3.1', 'deleted, included in EC 3.4.23.18-28, EC
# 3.4.23.30'). Its file cuts a sentence at the first bracket, so a split written with names in brackets ('Now EC 4.3.1.23
# (tyrosine ammonia-lyase), EC 4.3.1.24 ...') names only its first number: the entries that list the old number among
# their synonyms ('EC 4.3.1.5') complete it. Not every such synonym is a transfer (the review of 23 Dec 2026): 1.6.5.5
# lists a bare 'EC 1.6.99.2', which went to 1.6.5.2 alone (ENZYME, and 1.6.5.2's own synonym, 'formerly'), so a rat
# NAD(P)H:quinone oxidoreductase record took zeta-crystallin's one-electron reaction. A bare synonym adds a number only
# to a sentence that can have been cut (WHOLE_HISTORY), one marked 'formerly' to any, one with another comment
# ('related', 'identical with') to none. Checked against ENZYME's 'Transferred entry' lines (CC BY 4.0;
# sequences.transferred_to, the transfers enrich had asked by 22 Dec 2026; ExPASy did not answer that day, so no others):
# the same numbers, but for two where BRENDA's entries add one marked 'formerly' or named in the sentence (2.3.3.16 for
# 4.1.3.7, 3.4.21.66 for 3.4.21.14) and the two of ENZYME_NOW, which has more. A sentence that says where a deleted
# number went ('included in', 'now covered by', 'activity due to') is followed like a transfer: the record's own
# substrate must still be in one reaction there. A bare 'deleted' names nothing and is not followed.
BRENDA_ARCHIVE = ROOT / 'sources' / 'brenda_2026_1.json.tar.gz'
EC_MOVED = REF / 'brenda_ec_moved.tsv'  # git-ignored like sources/ref; built from the archive when missing or older
OLD_EC = re.compile(r'^\s*(?:transferred|deleted)\b', re.I)
EC_NAMED = re.compile(r'(\d+\.\d+\.\d+\.)(\d+)(?:-(\d+))?')  # 'EC 3.4.23.18-28' is each number of the range
EC_SYNONYM = re.compile(r'EC\s*(\d+\.\d+\.\d+\.\d+)\.?')
# a history sentence that only points to other numbers, whole as BRENDA's file has it; one that was cut at a bracket says
# 'Now EC ...' or goes on after its number ('transferred to EC 1.7.1.1, nitrate reductase', 'now covered by EC 1.5.1.38 [FMN')
WHOLE_HISTORY = re.compile(r'(?:transferred to|deleted, (?:included in|identical to)) EC {0}(?:(?:, and |, | and )EC {0})*'.format(
    r'\d+\.\d+\.\d+\.\d+(?:-\d+)?'))
# What ENZYME names and BRENDA's history does not: 3.4.12.1 is no BRENDA entry, and its sentence for 3.4.13.8 stops at
# 3.4.13.18
ENZYME_NOW = {'3.4.12.1': ['3.4.16.5', '3.4.16.6'], '3.4.13.8': ['3.4.13.19']}


def moved_to(history):
    """The EC numbers the history sentence of an old EC number names, a range as each of its numbers; [] for a sentence
    that does not say transferred or deleted ('reinstated 2006')."""
    if not OLD_EC.match(history or ''):
        return []
    out = []
    for m in EC_NAMED.finditer(history):
        a = int(m.group(2))
        b = int(m.group(3)) if m.group(3) and a < int(m.group(3)) <= a + 50 else a
        out += [f'{m.group(1)}{i}' for i in range(a, b + 1)]
    return list(dict.fromkeys(out))


def build_moved(archive=None, out=None):
    """sources/ref/brenda_ec_moved.tsv from the BRENDA archive, one line per EC number whose history says transferred or
    deleted: the number, the numbers its sentence names and, where it names any, the entries that list it among their
    synonyms as 'formerly' theirs, or with no comment where the sentence can have been cut (WHOLE_HISTORY), and the
    sentence."""
    import brenda_values
    archive, out = Path(archive or BRENDA_ARCHIVE), Path(out or EC_MOVED)
    brenda_values.ARCHIVE = archive
    history, listed = {}, defaultdict(list)
    for ec, e in brenda_values.entries():
        h = re.sub(r'\s+', ' ', str(e.get('history') or '')).strip()
        if OLD_EC.match(h):
            history[ec] = h
            continue
        for x in e.get('synonyms') or []:
            x = x if isinstance(x, dict) else {'value': x}
            m = EC_SYNONYM.fullmatch(str(x.get('value') or '').strip())
            if m and m.group(1) != ec:
                listed[m.group(1)].append((ec, str(x.get('comment') or '').strip().lower()))
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + '.part')
    with open(tmp, 'w') as f:
        f.write('ec\tnow\thistory\n')
        for ec in sorted(history, key=lambda x: [int(n) for n in x.split('.')]):
            named = [x for x in moved_to(history[ec]) if x != ec]
            rest = [x for x, said in listed.get(ec, ()) if said.startswith('formerly')
                    or not said and not WHOLE_HISTORY.fullmatch(history[ec])]
            now = list(dict.fromkeys(named + (rest if named else [])))
            f.write(f"{ec}\t{' '.join(now)}\t{history[ec]}\n")
    tmp.replace(out)
    return out


_moved = None


def ec_moved(path=None):
    """{old EC number: the numbers it is now}, from EC_MOVED (built from the archive first when missing or older) with
    ENZYME_NOW, each chain followed to its end (BRENDA writes 1.2.3.2 to 1.1.3.22, itself transferred to 1.17.3.2; an
    old number that names none ends its branch). Empty when neither file is there."""
    global _moved
    if _moved is not None and path is None:
        return _moved
    p = Path(path or EC_MOVED)
    if path is None and BRENDA_ARCHIVE.exists() and (not p.exists() or p.stat().st_mtime < BRENDA_ARCHIVE.stat().st_mtime):
        build_moved()
    raw = {}
    if p.exists():
        with open(p) as f:
            next(f)
            for line in f:
                ec, now = (line.rstrip('\n').split('\t') + [''])[:2]
                raw[ec] = now.split()
        for ec, more in ENZYME_NOW.items():
            raw[ec] = list(dict.fromkeys(raw.get(ec, []) + more))

    def ends(ec, seen):
        out = []
        for x in raw.get(ec, ()):
            if x not in seen:
                seen.add(x)
                out += ends(x, seen) if x in raw else [x]
        return out
    got = {ec: list(dict.fromkeys(ends(ec, {ec}))) for ec in raw}
    got = {ec: now for ec, now in got.items() if now}
    if path is None:
        _moved = got
    return got


def now_ecs(ecs, t):
    """A record's EC numbers as they are looked up: its own, then the numbers each old one is now (t['moved'])."""
    return list(dict.fromkeys(list(ecs) + [n for e in ecs for n in t['moved'].get(e, ())]))


def ec_label(ecs, t):
    """'EC 5.4.2.1 (now 5.4.2.11, 5.4.2.12)': a record's EC numbers for the trace, an old one with what it is now."""
    return 'EC ' + ', '.join(e + (f" (now {', '.join(t['moved'][e])})" if t['moved'].get(e) else '') for e in ecs)


def sides(eq, chebis, rname, rsmi):
    """(left, right) of an equation, each a list of {'name', 'count', 'chebi', 'smiles'}; None when the equation is not
    'A + B = C + D'. A participant's ChEBI ID is the one at its place in Rhea's list when the list has one per
    participant, else the one Rhea names alike; it is kept only when Rhea's name for that ID is the participant's (a
    protein or polymer participant is listed by its reactive part, 'L-cysteine residue' for '[protein]-dithiol': no
    ChEBI ID, no SMILES)."""
    if eq.count(' = ') != 1:
        return None
    out = []
    for side in eq.split(' = '):
        parts = []
        for t in side.split(' + '):
            t = t.strip()
            m = COEF.match(t)
            parts.append({'name': t[m.end():] if m else t, 'count': _num(m.group(1)) if m else 1})
        out.append(parts)
    flat = out[0] + out[1]
    by_name = {}
    for c in chebis:
        by_name.setdefault(rname.get(c, ''), c)
    for i, p in enumerate(flat):
        bare = PLACE.sub('', p['name'])
        c = chebis[i] if len(chebis) == len(flat) else by_name.get(p['name']) or by_name.get(bare, '')
        p['chebi'] = c if c and rname.get(c) in (p['name'], bare) else ''
        p['smiles'] = rsmi.get(p['chebi'], '') if p['chebi'] else ''
    return out[0], out[1]


# ---------- one compound: ChEBI ID or structure ----------

_groups = {}


def group(acc, t, depth=2):
    """A ChEBI ID with its pH 7.3 form and its conjugate acids and bases (two steps)."""
    k = (id(t), acc)
    if k not in _groups:
        g = {acc, t['ph'].get(acc, acc)}
        frontier = set(g)
        for _ in range(depth):
            frontier = {y for x in frontier for y in t['conj'].get(x, ())} - g
            g |= frontier
        _groups[k] = frozenset(g)
    return _groups[k]


_keys, _mols, _fits, _draws = {}, {}, {}, {}


def draw(smiles):
    """A drawing as products compares and publishes it: the stored form (structures.finish: largest fragment,
    neutralized) with its imidic acids drawn as amides (structures.amides) and its aromatic lactims and imines as oxo and
    amino forms (structures.ring_tautomer), as find_smiles stores a substrate's structure; '' for a generic one with '*'
    or one RDKit cannot read. RDKit draws a structure it reads from an InChI with its mobile hydrogens on the oxygens and
    exocyclic nitrogens, so SABIO-RK's compounds and the ChEBI entries tools/ref_structures.py rebuilt from their InChI
    reach products as imidic acids ('CC(O)=N...') and lactims (a UDP-sugar's uracil 'n3ccc(O)nc3=O'), and a comparison of
    drawings (stereo_fits, the hydrolase cut's patterns) held them apart from the same compound drawn otherwise: a
    UDP-sugar stored as find_smiles draws it lost the BRENDA reaction whose compound is ChEBI's rebuilt drawing."""
    if smiles not in _draws:
        import structures
        s = structures.finish(smiles)[0] if smiles and '*' not in smiles else ''
        _draws[smiles] = structures.ring_tautomer(structures.amides(s)) if s else ''
    return _draws[smiles]


def _mol(smiles):
    """RDKit molecule of a drawing as products compares it (draw), or None."""
    if smiles not in _mols:
        import structures
        s = draw(smiles)
        _mols[smiles] = structures.mol(s) if s else None
    return _mols[smiles]


def inchikey(smiles):
    """Standard InChIKey of a SMILES ('' for a generic structure with '*' or an unreadable one)."""
    if smiles not in _keys:
        k = ''
        if smiles and '*' not in smiles:
            try:
                from rdkit import Chem, RDLogger
                RDLogger.DisableLog('rdApp.*')
                m = Chem.MolFromSmiles(smiles)
                k = Chem.MolToInchiKey(m) if m is not None else ''
            except Exception:
                k = ''
        _keys[smiles] = k
    return _keys[smiles]


def stereo_fits(smiles, part_smiles):
    """The record's structure is the participant's with stereo left open: the same atoms and bonds, and every centre and
    double bond the record draws drawn alike in the participant (the participant may draw more: the anomer of a
    sugar the record draws without one). Compared on both drawings as products draws them (draw: amides as amides,
    aromatic lactims as oxo forms), with the participant's extra stereo removed."""
    k = (smiles, part_smiles)
    if k not in _fits:
        from rdkit import Chem
        a, b = _mol(smiles), _mol(part_smiles)
        ok = False
        if a is not None and b is not None and a.GetNumAtoms() == b.GetNumAtoms() and a.GetNumBonds() == b.GetNumBonds():
            want = Chem.MolToSmiles(a)
            for match in b.GetSubstructMatches(a, useChirality=True, uniquify=False, maxMatches=50):
                c = Chem.RWMol(b)
                for qi, ti in enumerate(match):
                    if a.GetAtomWithIdx(qi).GetChiralTag() == Chem.ChiralType.CHI_UNSPECIFIED:
                        c.GetAtomWithIdx(ti).SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
                for qb in a.GetBonds():
                    if qb.GetStereo() == Chem.BondStereo.STEREONONE:
                        tb = c.GetBondBetweenAtoms(match[qb.GetBeginAtomIdx()], match[qb.GetEndAtomIdx()])
                        if tb is not None and tb.GetBondType() == Chem.BondType.DOUBLE:
                            tb.SetStereo(Chem.BondStereo.STEREONONE)
                for bond in c.GetBonds():  # the direction marks that drew a double bond's stereo
                    if bond.GetBondDir() in (Chem.BondDir.ENDUPRIGHT, Chem.BondDir.ENDDOWNRIGHT):
                        ends = [x for x in (bond.GetBeginAtom(), bond.GetEndAtom())]
                        if not any(nb.GetBondType() == Chem.BondType.DOUBLE and nb.GetStereo() != Chem.BondStereo.STEREONONE
                                   for x in ends for nb in x.GetBonds()):
                            bond.SetBondDir(Chem.BondDir.NONE)
                try:
                    m = c.GetMol()
                    Chem.AssignStereochemistry(m, cleanIt=True, force=True)
                    if Chem.MolToSmiles(m) == want:
                        ok = True
                        break
                except Exception:
                    continue
        _fits[k] = ok
    return _fits[k]


_neutral = {}
# The pieces a salt's drawing may hold beside its compound, as RDKit writes each: counter-ions and water, never a metal,
# sulfate, phosphate or an organic part (FeSO4 and CuSO4 are not sulfate, nor ChEBI's 'Glycerol-phosphate', drawn as
# glycerol with phosphoric acid, glycerol)
COUNTER = {'[Li+]', '[Na+]', '[K+]', '[Rb+]', '[Cs+]', '[NH4+]', '[H+]', '[F-]', '[Cl-]', '[Br-]', '[I-]', '[OH-]', 'O', 'F',
           'Cl', 'Br', 'I', 'COS(=O)(=O)[O-]', 'CC(=O)[O-]', 'O=C([O-])C(F)(F)F', 'O=S(=O)([O-])C(F)(F)F'}


def neutral_key(smiles):
    """The InChIKey of a structure's neutral form (structures.finish: its largest piece, uncharged), as a record's own
    InChIKey is taken from its stored structure, where that form is the same compound (protonation_of): Rhea's and ChEBI's
    pH 7.3 forms are charged, and a charge on a ring nitrogen (FAD(3-), FMN(3-)) or a metal's oxoanion (molybdate) changes
    even the first block. Else, and where the neutral form cannot be read, the structure's own InChIKey."""
    if smiles not in _neutral:
        k = ''
        if smiles and '*' not in smiles:
            import structures
            s = structures.finish(smiles)[0]
            k = (inchikey(s) if s and protonation_of(smiles, s) else '') or inchikey(smiles)
        _neutral[smiles] = k
    return _neutral[smiles]


def protonation_of(smiles, neutral):
    """A neutral form (structures.finish) is the drawing's compound with protons added or taken away: every other piece of
    the drawing a counter-ion or water (COUNTER), and the hydrogens of the piece it keeps changed as much as its charge
    (borohydride uncharged is borane, another compound)."""
    import structures
    from rdkit import Chem
    m, n = structures.mol(smiles), structures.mol(neutral)
    if m is None or n is None:
        return False
    big = structures._lfc.choose(m)
    rest, b = [Chem.MolToSmiles(f) for f in Chem.GetMolFrags(m, asMols=True)], Chem.MolToSmiles(big)
    if b not in rest:
        return False
    rest.remove(b)
    hs = lambda x: sum(a.GetTotalNumHs() for a in x.GetAtoms())  # noqa: E731
    return all(r in COUNTER for r in rest) and hs(n) - hs(big) == Chem.GetFormalCharge(n) - Chem.GetFormalCharge(big)


def same_compound(p, chebi, key, smiles, t):
    """The participant p is this compound (ChEBI ID, InChIKey and SMILES of the record's structure): by ChEBI ID (with
    pH 7.3 form and conjugates), else by structure, the participant's neutral form against the record's (neutral_key).
    '' or how: 'ChEBI ID', 'structure', 'structure, stereo from the reaction'."""
    if not p['chebi']:
        return ''
    if chebi and p['chebi'] in group(chebi, t):
        return 'ChEBI ID'
    pk = neutral_key(p['smiles'])
    if not key or not pk or key[:14] != pk[:14]:
        return ''
    if key[:25] == pk[:25]:
        return 'structure'
    if key[15:25] == 'UHFFFAOYSA' or (smiles and stereo_fits(smiles, p['smiles'])):
        return 'structure, stereo from the reaction'
    return ''


def is_substrate(p, w, t):
    return same_compound(p, w.get('substrate_chebi') or '', w.get('substrate_inchikey') or '', w.get('smiles') or '', t)


# ---------- the cosubstrate ----------

CONC = re.compile(r'^(?:~|≈|about )?\d[\d.,]*\s*(?:[mµμunp]?M|mg/ml|%|atm|µg/ml|U|mmol)\b.*$|^(?:air|oxygen)[- ]saturat\w*$|'
                  r'^(?:saturating|fixed|excess|constant|varied|variable|subsaturating|non-?saturating|in excess)$', re.I)
LEAD = re.compile(r'^(?:\d[\d.,]*\s*(?:[mµμunp]?M)\s+|(?:saturating|fixed|excess|constant)\s+)', re.I)
# Fixed spellings: what the name stands for in every biochemistry paper (norm key -> Rhea's name)
ALIAS = {'nad': 'NAD(+)', 'nadp': 'NADP(+)', 'nadox': 'NAD(+)', 'nadpox': 'NADP(+)', 'nadred': 'NADH', 'nadpred': 'NADPH',
         'pi': 'phosphate', 'ppi': 'diphosphate', 'inorganicphosphate': 'phosphate', 'inorganicpyrophosphate': 'diphosphate',
         'pyrophosphate': 'diphosphate', 'o2': 'O2', 'dioxygen': 'O2', 'oxygen': 'O2', 'molecularoxygen': 'O2',
         'water': 'H2O', 'h2o': 'H2O', 'co2': 'CO2', 'bicarbonate': 'hydrogencarbonate', 'hco3': 'hydrogencarbonate',
         # a salt for the ion that reacts
         'nh4cl': 'NH4(+)', 'ammoniumchloride': 'NH4(+)', 'ammoniumsulfate': 'NH4(+)', 'nh42so4': 'NH4(+)',
         'ammonia': 'NH4(+)', 'ammonium': 'NH4(+)', 'nh3': 'NH4(+)', 'nh4': 'NH4(+)',
         'khco3': 'hydrogencarbonate', 'nahco3': 'hydrogencarbonate', 'sodiumbicarbonate': 'hydrogencarbonate',
         'potassiumbicarbonate': 'hydrogencarbonate', 'nano2': 'nitrite', 'kno2': 'nitrite', 'nano3': 'nitrate',
         'kno3': 'nitrate', 'na2so3': 'sulfite', 'na2s2o3': 'thiosulfate', 'na2s': 'hydrogen sulfide',
         'nahs': 'hydrogen sulfide', 'kcn': 'hydrogen cyanide', 'nacn': 'hydrogen cyanide'}
SALT = re.compile(r'^(?:(?:mono|di|tri|tetra)?(?:sodium|potassium|lithium)|(?:tri)?(?:cyclohexyl)?ammonium salt of)\s+(?=\S)', re.I)
MG_NUCLEOTIDE = re.compile(r'^Mg(?:2\+|\^?\{?2\+\}?|\(2\+\))?[-·]?\s?(?=d?[ACGUTIX][DTM]P(?:\^?\{?[234]?[-−]\}?)?$)', re.I)
CHARGE_END = re.compile(r'(?<=[A-Za-z)])\^?\{?[234]?[-−]\}?$')  # 'MgATP2-' -> 'ATP' after MG_NUCLEOTIDE
REDOX = {'reduced': 'II', 'ferro': 'II', 'oxidized': 'III', 'oxidised': 'III', 'ferri': 'III'}
# The cosubstrate field as papers print it (23 Dec 2026). An amount after the name, with all that follows it ('NaHCO3 10 mM',
# 'ribulose-1,5-bisphosphate, 1.5 mM', 'aspartate 5 mmol/l', and alone 'fixed at 200 µM'):
AMOUNT = re.compile(r'(?:^|[\s,]+)(?:(?:fixed|held|kept|constant|saturating|varied)\s+)*(?:(?:at|of|to)\s+)?(?:about\s+|[~≈≥≤<>]\s*)?\d[\d.,]*'
                    r'(?:\s*(?:[-–]|to)\s*\d[\d.,]*)?\s*(?:[mµμunpf]?M|[mµμunp]?mol/(?:l|liter)|[mµμun]?g/ml|%|atm|mmHg)(?![A-Za-z0-9]).*$', re.I)
# ... and words on how a compound was given or what it did, at the end of its name or alone ('TPNH varied', 'both at a
# saturating concentration', 'artificial electron acceptor'). Whole words only, and an article only after 'at', 'as' and the
# like: a pattern without either took 'coenzyme A' for a role word and 'isatin' for filler (the check of 22 Dec).
ROLE = (r'(?:(?:electron|hydride|proton|methyl|acyl|acetyl|amino|sulfo|sulfate|sulfuryl|phosphate|phosphoryl|glycosyl|glucosyl|sugar|'
        r'prenyl)\s+)?(?:donors?|acceptors?|mediators?|oxidant|reductant)')
_SAID = r'(?:both|each|all|as|at|in|is|was|were|held|kept|artificial|natural|physiological|final|terminal)(?:\s+(?:an?|the|its))?\s+'
# a role word ends a name only after one of those words ('X as electron acceptor') or is all of it: 'reduced acceptor' and
# 'hydrogen donor' are compounds, Rhea's AH2 (the review of 23 Dec)
TOLD = re.compile(rf'(?:(?:^|,?\s+)(?:{_SAID})*(?:(?:sub-?|non-?|near-?)?saturat(?:ing|ed|ion)|fixed|constant|varied|variable|excess|ambient)'
                  rf'|(?:^(?:{_SAID})*|,?\s+(?:{_SAID})+)(?P<role>{ROLE}))(?:\s+(?:concentrations?|levels?|conditions?))?$', re.I)
TEMPLATING = re.compile(r'^(?:next )?templating\b|^insertion opposite\b', re.I)  # the base a polymerase reads, beside its DNA
ROLE_ALONE = re.compile(rf'(?:{_SAID})*{ROLE}', re.I)  # a name that is a role and nothing else
# a compound the field names after its amount ('CO2 (as 10 mM NaH14CO3)', 'inosine (2.0 mM), with 1 mM phosphate'), and words
# on how one was had, which name no compound ('acrylyl-CoA (from 0.1 mM CoA)', 'BPG (generated from 6 mM 3-PG ...)')
GIVEN_AS = re.compile(r'^(?:as|with)\s+(?=\S)', re.I)
HOW_HAD = re.compile(r'^(?:from|(?:re)?generated|extrapolated|made|derived|formed|produced)\b', re.I)
# a nucleotide (or diphosphate) with its Mg2+ or Mn2+, before or after it, and its charge: 'ATP-Mg', 'MnATP2-', 'PPi.Mg2+'
_M = r'M[gn](?:Cl_?2|\^?\{?2\+\}?|\(2\+\))?'
WITH_METAL = re.compile(rf'^(?:{_M}[-·•.]?\s?)?(d?[ACGUTIX][DTM]P|PP_?i)(?:\^?\{{?[1-4]?[-−]\}}?)?(?:\s?[-·•.]\s?{_M})?$', re.I)
# Mg2+ or Mn2+ named beside the cosubstrates (needed), and the metal ions a reaction may hold
ACTIVATOR = re.compile(r'^(?:free\s+)?M[gn](?:\s?\^?\{?\(?2\+\)?\}?|Cl_?2|SO_?4|\(II\))(?:\s+ions?)?$|^(?:magnesium|manganese)(?:\s+(?:ions?|chloride|sulfate))?$', re.I)
METAL_ION = re.compile(r'^(?:Ag|Al|Ba|Ca|Cd|Co|Cr|Cs|Cu|Fe|Hg|K|Li|Mg|Mn|Mo|Na|Ni|Pb|Rb|Sr|V|Zn)(?:\^?\(?\d?\+\)?|\((?:I{1,3}|IV)\))'
                       r'(?:\((?:in|out)\)|\s?\[.*\]|/(?:in|out))?$')
# The names one cosubstrate goes by in papers, Rhea and BRENDA: a field that prints one of them is read as each. Kept apart
# from ALIAS, which spellings() also gives a substrate's name. Each abbreviation was checked against ChEBI's names and
# against the full name that the papers of this catalogue print beside it. ChEBI files some of them under another compound
# ('FPP' under Phe-Pro-Pro) or, as Rhea's compound, not at all; what the printed name then is, the reaction decides, for it
# must hold that compound beside the record's substrate ('THF' is tetrahydrofolate in serine hydroxymethyltransferase's).
SAME = (
    'UDP-glucuronate|UDPGA|UDP-GlcA|UDP-GlcUA|uridine diphosphoglucuronic acid|uridine 5-diphosphoglucuronic acid',
    'UDP-glucose|UDPG|UDP-Glc|uridine diphosphoglucose|uridine 5-diphosphoglucose|uridine diphosphate glucose',
    'UDP-galactose|UDP-Gal|uridine diphosphate galactose', 'UDP-N-acetylglucosamine|UDP-GlcNAc',
    'UDP-N-acetylgalactosamine|UDP-GalNAc', 'UDP-xylose|UDP-Xyl', 'ADP-glucose|ADP-Glc|ADPG', 'GDP-mannose|GDP-Man',
    'GDP-fucose|GDP-Fuc', 'CMP-N-acetylneuraminate|CMP-NeuAc|CMP-Neu5Ac|CMP-NANA|CMP-sialic acid',
    'NADPH|TPNH|beta-NADPH', 'NADH|DPNH|beta-NADH', 'NADP(+)|TPN|TPN+|beta-NADP|beta-NADP+', 'NAD(+)|DPN|DPN+|beta-NAD|beta-NAD+',
    'D-ribulose 1,5-bisphosphate|RuBP|RuDP|RuP2|ribulose-P2|ribulose bisphosphate|ribulose 1,5-diphosphate',
    'phosphoenolpyruvate|PEP|P-enolpyruvate', '2-oxoglutarate|alpha-KG|2-OG|2-KG|alpha-ketoglutarate|2-ketoglutarate',
    'glucose 1-phosphate|G1P|G-1-P|Glc1P|Glc-1-P|alpha-Glc-1-P', 'glucose 6-phosphate|G6P|G-6-P|Glc6P|Glc-6-P',
    'fructose 6-phosphate|F6P|F-6-P|Fru6P|Fru-6-P', 'mannose 1-phosphate|Man1P|Man-1-P', 'galactose 1-phosphate|Gal1P|Gal-1-P',
    'ribose 5-phosphate|R5P', 'xylulose 5-phosphate|Xu5P', 'erythrose 4-phosphate|E4P', 'glyceraldehyde 3-phosphate|GAP',
    '3-phosphoglycerate|3-PGA|3-PG', '3-phosphoshikimate|shikimate 3-phosphate|S3P',
    'farnesyl diphosphate|FPP|farnesyl-PP', 'geranyl diphosphate|GPP', 'geranylgeranyl diphosphate|GGPP',
    'isopentenyl diphosphate|IPP|isopentenyl-PP', 'dimethylallyl diphosphate|DMAPP',
    'tetrahydrofolate|THF|H4folate|H4PteGlu|tetrahydropteroylglutamate', '7,8-dihydrofolate|DHF',
    '5,10-methylenetetrahydrofolate|CH2-THF|5,10-CH2-THF|CH2H4folate|5,10-CH2-H4folate|CH2H4PteGlu|mTHF|methyleneH4folate',
    'tetrahydrobiopterin|(6R)-L-erythro-5,6,7,8-tetrahydrobiopterin|BH4|H4biopterin',
    '2,6-dichlorophenolindophenol|2,6-dichloroindophenol|DCPIP|DCIP|DPIP|dichlorophenolindophenol|dichloroindophenol',
    'phenazine methosulfate|PMS', 'phenazine ethosulfate|PES', 'dithioerythritol|DTE', 'dithiothreitol|DTT',
    'ferricyanide|K3Fe(CN)6|Fe(CN)63-|potassium ferricyanide|potassium hexacyanoferrate(III)',
    'ferrocenium|ferricenium|ferrocenium ion|ferricenium ion|ferrocenium cation|ferrocenium hexafluorophosphate|'
    'ferricenium hexafluorophosphate|FcPF6|Fc+',  # the salt for its ion
    'electron-transfer flavoprotein|electron-transferring flavoprotein|ETF', 'coenzyme F420|F420',
    # the two forms of one carbon in water: papers name the salt they added or the gas for whichever the enzyme takes
    'CO2|hydrogencarbonate|bicarbonate|HCO3-|NaHCO3|KHCO3|sodium bicarbonate|potassium bicarbonate')
_same = {}


def same_names(name):
    """The names of SAME a printed cosubstrate name goes by ([] for one it does not list)."""
    import structures
    if not _same:
        for group in SAME:
            names = group.split('|')
            for n in names:
                _same.setdefault(structures.norm(n), names)
    return _same.get(structures.norm(name), [])


def told(name, inner=False):
    """A printed cosubstrate name without its amount and what follows it, and without the words at its end on how it was given
    or what it did (AMOUNT, TOLD); '' when nothing else is left ('at saturation', '5 mM', 'electron acceptor'). inner: the
    text in a name's bracket, where 'with ...' names another compound, no other name of this one ('Grx2 (with 1 mM GSH)')."""
    n = name.strip()
    if HOW_HAD.match(n) or inner and re.match(r'(?:with|plus)\b', n, re.I):
        return ''
    n = AMOUNT.sub('', LEAD.sub('', GIVEN_AS.sub('', n))).strip(' ,')
    n = re.sub(r'\s+(?:with|as|plus)$', '', n, flags=re.I)  # 'ATP with 5 mM MgCl2': the activator after its amount
    while TOLD.search(n):
        m = TOLD.sub('', n).strip(' ,')
        if re.fullmatch(r'(?:reduced|oxidi[sz]ed)', m, re.I):
            break  # 'reduced acceptor' is a compound, Rhea's AH2 (the earlier version's deiodinase lists)
        n = m
    return '' if CONC.match(n) or TEMPLATING.match(n) or re.fullmatch(r'each|both|all|final|or|and|as|with|in|at|of|to|by|plus', n, re.I) else n


def bracketed(name):
    """('BH4', '(6R)-L-erythro-5,6,7,8-tetrahydrobiopterin') of 'BH4 ((6R)-L-erythro-5,6,7,8-tetrahydrobiopterin)': a name and
    what the bracket at its end holds; the whole name again where no space sets the bracket apart ('CoA(SH)')."""
    if not name.endswith(')'):
        return name, ''
    depth = 0
    for i in range(len(name) - 1, -1, -1):
        depth += (name[i] == ')') - (name[i] == '(')
        if not depth:
            return (name[:i].strip() if name[:i].endswith(' ') and name[:i].strip() else name), name[i + 1:-1].strip()
    return name, ''


def cosubstrate_names(text):
    """The compounds a cosubstrate field names, each as a list of its spellings: 'NADPH (0.1 mM)' -> [['NADPH']],
    'ATP, CoA' -> [['ATP'], ['CoA']], 'farnesyl diphosphate (FPP)' -> [['farnesyl diphosphate', 'FPP']]; amounts, words such
    as 'saturating' or 'electron acceptor' and a template's base are no compound (told), but a field that names only a role
    ('artificial electron acceptor') names a partner it does not say, and keeps it as printed."""
    out, roles = [], []
    t = re.sub(r'\s+', ' ', str(text or '')).strip()
    items = re.split(r'\s*;\s*', t)
    for item in items:
        parts = re.split(r'\s+\+\s+|,\s+(?![^()]*\))|\s+and\s+(?![^()]*\))', item)
        for part in parts:
            part = part.strip(' .')
            raw, inner = bracketed(part if part.endswith(')') else told(part))
            base = told(raw)
            # a compound in a role's bracket is the compound ('acceptor (DCPIP)'); in another's, a note on what was dropped
            # ('templating base undamaged dA (ND)')
            names = [WITH_METAL.sub(r'\1', n) for n in (base, told(inner, inner=True)) if n] if base or ROLE_ALONE.fullmatch(raw.strip()) else []
            if names:
                out.append(list(dict.fromkeys(names)))
            elif any(m and m.group('role') for m in [TOLD.search(part)]):
                (out if len(items) > 1 and len(parts) == 1 else roles).append([part])
    return out or roles


def cosubstrates(w):
    """The compounds a record's cosubstrate field names (cosubstrate_names) but its own substrate."""
    own = {str(w.get(k) or '').strip().lower() for k in ('substrate_name', 'substrate_full_name')} - {''}
    return [alts for alts in cosubstrate_names(w.get('cosubstrate')) if not any(n.strip().lower() in own for n in alts)]


ACTIVATES = '(an activator)'  # beside Mg2+ or Mn2+ in read_more()'s lists: no compound's name


class More(list):
    """read_more()'s lists, by which brenda_match knows find()'s later looks (dye_unchanged)."""


def metal(name):
    """'mg' or 'mn' for a name ACTIVATOR reads, else ''."""
    m = re.match(r'(?:free\s+)?(m[gn]|magnesium|manganese)', name.strip(), re.I)
    return {'magnesium': 'mg', 'manganese': 'mn'}.get(m[1].lower(), m[1].lower()) if m and ACTIVATOR.match(name) else ''


def read_more(cos, partners=()):
    """The cosubstrates (cosubstrates()) as find() reads them once more for a record they gave no reaction: each by every name
    it goes by (SAME), and Mg2+ or Mn2+ as what may be the enzyme's activator (needed), but a metal the enzyme's own Rhea
    reactions hold (partners: 'mn' of a manganese peroxidase, whose BRENDA lines of a phenol leave it out)."""
    return More(list(dict.fromkeys(alts + [x for n in alts for x in same_names(n)]
                                   + [ACTIVATES] * any(metal(n) and metal(n) not in partners for n in alts))) for alts in cos)


def enzyme_metals(acc, ecs, t):
    """The metals, 'mg' and 'mn', that the Rhea reactions of a record's UniProt entry or EC numbers hold (read_more)."""
    rids = set(t['uniprot'].get(acc, ())) if acc else set()
    for e in now_ecs(ecs, t):
        rids |= t['ec'].get(e, set())
    return {p['name'][:2].lower() for rid in rids for side in t['reactions'].get(rid) or () for p in side
            if METAL_ION.match(p['name']) and p['name'][:2].lower() in ('mg', 'mn')}


DYES = ('2,6-dichlorophenolindophenol', 'phenazine methosulfate', 'phenazine ethosulfate', 'ferricyanide', 'ferrocenium')


def dye_unchanged(sides):
    """A line that holds one redox dye on both sides in one state, by its name, a name of SAME or its stated state: BRENDA's
    slips ('D-glucose + ferricenium ion = D-glucono-1,5-lactone + ferrocenium ion', 'reduced phenazine methosulfate' on
    both sides), since an acceptor that takes electrons changes state. Other compounds on both sides can be the line's
    own (a polymer elongated, 2,3-bisphosphoglycerate of a mutase, actin of its ATPase)."""
    import structures

    def key(p):
        n = PLACE.sub('', p['name']).strip()
        same = same_names(n)
        return structures.norm(same[0] if same else n)
    dyes = {structures.norm(d) for d in DYES}
    both = {key(p) for p in sides[0]} & {key(p) for p in sides[1]}
    return any(k in dyes or re.match(r'(?:reduced|oxidi[sz]ed)', k) for k in both)


def needed(cos, sides):
    """The cosubstrates a reaction (its two sides) must hold on its substrate's side: all of them, but, read more (read_more),
    Mg2+ or Mn2+ only where the reaction holds a metal ion. Elsewhere it is the enzyme's activator, no partner; a chelatase's
    or a manganese peroxidase's own metal stays one, and any other metal ion a field names is always asked for."""
    if not any(ACTIVATES in alts for alts in cos) or any(METAL_ION.match(p['name']) for side in sides for p in side):
        return cos
    return [alts for alts in cos if ACTIVATES not in alts]


_chebi_names = None


def chebi_names():
    """(info, by_name, names_of) of ChEBI (structures.chebi)."""
    global _chebi_names
    if _chebi_names is None:
        import structures
        info, by_name, names_of, _ = structures.chebi()
        _chebi_names = (info, by_name, names_of)
    return _chebi_names


_name_ids = {}


def name_ids(name, t):
    """ChEBI IDs a printed name can stand for: ChEBI's names and synonyms written exactly so (else alike after
    normalizing), one compound only (a name ChEBI gives to compounds of different formulas stands for none), with
    their pH 7.3 forms and conjugates."""
    import structures
    k = (id(t), name.strip())
    if k not in _name_ids:
        info, by_name, names_of = chebi_names()
        accs = by_name.get(structures.norm(k[1]), set())
        exact = {a for a in accs if any(x.strip().lower() == k[1].lower() for x in names_of.get(a, []))}
        accs = exact or accs
        forms = {structures.formula(info[a][2]) for a in accs if a in info and info[a][2]} - {''}
        out = set()
        if len(forms) <= 1:
            for a in accs:
                out |= group(a, t)
        _name_ids[k] = frozenset(out)
    return _name_ids[k]


def spellings(name):
    """The name, its fixed spelling (ALIAS, a salt's ion), its structures.rewrites (L-Cys -> L-cysteine) and the acid
    written as its anion ('UDP-glucuronic acid' -> 'UDP-glucuronate'). 'O2-' ('O2.-', 'O2(-)') is superoxide: ALIAS's key
    drops the charge and read it as O2."""
    import structures
    out = [name]
    bare = SALT.sub('', name)
    if bare != name:
        out.append(bare)
    for n in list(out):
        a = 'superoxide' if structures.spelling(n) == 'o2!' else ALIAS.get(structures.norm(n))
        if a:
            out.append(a)
    for n in list(out):
        out += [v for v, _ in structures.rewrites(n)]
    for n in list(out):
        acid = re.sub(r'ic acid\b', 'ate', n)
        if acid != n:
            out.append(acid)
    return list(dict.fromkeys(out))


def carrier(name):
    """A protein or polymer participant's carrier and redox form: 'Fe(III)-[cytochrome c]' -> ('cytochromec', 'III'),
    'reduced [2Fe-2S]-[ferredoxin]' -> ('2fe2sferredoxin', 'II'), 'tRNA(Arg)' -> ('trnaarg', '')."""
    import structures
    n = name.strip()
    form = ''
    m = re.match(r'^Fe\((II|III)\)-', n)
    if m:
        form, n = m.group(1), n[m.end():]
    m = re.match(r'^(reduced|oxidized|oxidised|ferro|ferri)[\s-]*', n, re.I)
    if m:
        form, n = REDOX[m.group(1).lower()], n[m.end():]
    return structures.norm(n.replace('[', '').replace(']', '')), form


def names_participant(name, p, t, paper=None):
    """The printed name is the participant p: its Rhea name or a ChEBI name or synonym of it (or of a spelling of the
    name: spellings()); a name that prints no configuration (or DL-, rac-) Rhea's name without its descriptors; the
    structure the same paper's records give the name (paper: norm name -> [(chebi, key, smiles)]); for a protein or
    polymer participant, its carrier ('cytochrome c', 'horse heart cytochrome c': Fe(III)-[cytochrome c]; a printed
    'reduced' or 'ferro' must be its form)."""
    import structures
    if not p['chebi']:
        if not re.search(r'[\[(]', p['name']) and not re.search(r'tRNA|protein|ferredoxin|cytochrome|thioredoxin', p['name']):
            return False
        want, form = carrier(p['name'])
        got, said = carrier(name)
        return bool(want) and (got == want or got.endswith(want) and len(want) >= 6) and (not said or said == form)
    own = {structures.norm(PLACE.sub('', p['name'])), structures.norm(t['rname'].get(p['chebi'], ''))}
    names = spellings(name)
    if any(structures.norm(n) in own for n in names):
        return True
    if any(name_ids(n, t) & group(p['chebi'], t) for n in names):
        return True
    loose = not structures.has_stereo(name) or re.match(r'(?:DL|dl|rac)-', name)
    if loose:
        theirs = {structures.strip_stereo(re.sub(r'ic acid\b', 'ate', x)) for x in (p['name'], t['rname'].get(p['chebi'], ''))}
        if any(structures.strip_stereo(re.sub(r'ic acid\b', 'ate', re.sub(r'^(?:DL|dl|rac)-', '', n))) in theirs for n in names):
            return True
    for chebi, key, smiles in (paper or {}).get(structures.norm(name), ()):
        if same_compound(p, chebi, key, smiles, t):
            return True
    return False


def paper_names(out):
    """Per paper: norm name -> the structures its records give that substrate name (one structure only: a name the
    paper's records draw as two compounds gives none). A cosubstrate one record names is often another record's
    substrate ('A5P' beside 'PEP')."""
    import structures
    seen = defaultdict(lambda: defaultdict(dict))
    for w in out:
        if not w.get('smiles'):
            continue
        for n in (w.get('substrate_name'), w.get('substrate_full_name')):
            if n and str(n).strip():
                key = w.get('substrate_inchikey') or ''
                seen[str(w['pubmed_id'])][structures.norm(n)][key[:25] or w['smiles']] = (
                    w.get('substrate_chebi') or '', key, w['smiles'])
    return {pmid: {n: list(v.values()) for n, v in names.items() if len(v) == 1} for pmid, names in seen.items()}


# ---------- BRENDA ----------

BRENDA_TABLE = ROOT / 'sources' / 'brenda_reactions.tsv'  # git-ignored; rebuilt from the archive when older than it
BRENDA_FIELDS = ('substrates_products', 'natural_substrates_products')
BCOEF = re.compile(r'^(\d+/\d+|\d+|\d*n|\(n[+-]\d+\))\s+(?=\S)')
UNKNOWN = re.compile(r"\?|^(?:more|products?|unknown(?: products?)?)$|'-$", re.I)  # BRENDA's word for products not known,
# or a name cut off ('UDP-galactose + phloretin = UDP + 3'-')


def brenda_equation(value):
    """BRENDA's equation without the flat file's trail: a product comment ('|#4# ... |'), the reversibility ('{r}') and
    the protein numbers ('<1,2>')."""
    v = str(value or '').split('|')[0]
    for _ in range(3):
        v = re.sub(r'\s*<[\d,\s]*>\s*$', '', v)
        v = re.sub(r'\s*\{[^{}]*\}\s*$', '', v)
    return re.sub(r'\s+', ' ', v).strip()


def build_brenda(archive=None, out=None):
    """sources/brenda_reactions.tsv from the BRENDA archive: EC number, equation, the papers its entries cite (PMIDs, or the
    stand-in id of a paper known only by its DOI) and BRENDA's reversibility mark ('r' when an entry marks it
    reversible, 'ir' irreversible, else empty), one line per EC number and equation."""
    import brenda_values
    archive, out = Path(archive or BRENDA_ARCHIVE), Path(out or BRENDA_TABLE)
    brenda_values.ARCHIVE = archive
    alias = brenda_values.nopmid_ids()
    rows, marks = defaultdict(set), defaultdict(set)
    for ec, e in brenda_values.entries():
        refs = e.get('reference') if isinstance(e.get('reference'), dict) else {}
        for field in BRENDA_FIELDS:
            for it in e.get(field) or []:
                if not isinstance(it, dict):
                    continue
                eq = brenda_equation(it.get('value'))
                if eq.count(' = ') != 1:
                    continue
                marks[(ec, eq)] |= set(re.findall(r'\{(r|ir)\}', str(it.get('value') or '')))
                papers = set()
                for r in it.get('references') or []:
                    pm = str((refs.get(str(r)) or {}).get('pmid') or '').strip()
                    if pm.isdigit() and pm.strip('0'):
                        papers.add(pm)
                    elif f'{ec}#{r}' in alias:
                        papers.add(alias[f'{ec}#{r}'])
                rows[(ec, eq)] |= papers
    tmp = out.with_name(out.name + '.part')
    with open(tmp, 'w') as f:
        f.write('ec\tequation\tpapers\treversible\n')
        for (ec, eq), papers in sorted(rows.items()):
            rev = 'r' if 'r' in marks[(ec, eq)] else ('ir' if 'ir' in marks[(ec, eq)] else '')
            f.write(f"{ec}\t{eq}\t{' '.join(sorted(papers))}\t{rev}\n")
    tmp.replace(out)
    return out


_brenda = None


def brenda(path=None):
    """BRENDA's substrates and products: {'paper': (paper id, EC) -> [entry], 'ec': EC -> [entry], 'index': {}}; an entry
    is {'ec', 'equation', 'papers', 'reversible', 'sides'}, a side a list of {'name', 'count'}. Read once; built from the archive
    first when the table is missing or older (build_brenda); empty when neither is there."""
    global _brenda
    if _brenda is not None and path is None:
        return _brenda
    p = Path(path or BRENDA_TABLE)
    if path is None and BRENDA_ARCHIVE.exists() and (not p.exists() or p.stat().st_mtime < BRENDA_ARCHIVE.stat().st_mtime
                                                     or 'reversible' not in open(p).readline()):
        build_brenda()
    by_paper, by_ec = defaultdict(list), defaultdict(list)
    if p.exists():
        with open(p) as f:
            next(f)
            for line in f:
                ec, eq, papers, rev = (line.rstrip('\n').split('\t') + ['', '', '', ''])[:4]
                if (ec, eq) in WRONG_BRENDA:
                    continue
                sd = []
                for side in eq.split(' = '):
                    parts = []
                    for x in side.split(' + '):
                        x = x.strip()
                        m = BCOEF.match(x)
                        parts.append({'name': x[m.end():] if m else x, 'count': _num(m.group(1)) if m else 1})
                    sd.append(parts)
                e = {'ec': ec, 'equation': eq, 'papers': papers.split(), 'reversible': rev, 'sides': sd}
                by_ec[ec].append(e)
                for pm in e['papers']:
                    by_paper[(pm, ec)].append(e)
    by_pm = defaultdict(list)
    for (pm, ec), es in by_paper.items():
        by_pm[pm].extend(es)
    # EnzymeMap's names (enzymemap_names) are read for BRENDA's own table; another table (a test's) brings its own or has none
    out = {'paper': by_paper, 'ec': by_ec, 'pm': by_pm, 'index': {}, 'opsin': None, 'emap': None if p == BRENDA_TABLE else {}}
    if path is None or _brenda is None:
        _brenda = out
    return out


_OPSIN = {}  # name -> OPSIN's structure (stored form) for the BRENDA table in use (opsin_names)
# Names OPSIN reads as another compound: 'deuteroporphyrin' (deuteroporphyrin IX, protoporphyrin IX without its vinyl
# groups) as porphine with one deuterium, which a record's bare 'porphyrin', drawn as porphine, then matched as a
# structure with its stereo left open (17567154's ferrochelatase records took 'deuteroporphyrin + Fe2+ = deuteroheme')
OPSIN_MISREAD = re.compile(r'deuteroporphyrin', re.I)


def opsin_names(b, t):
    """OPSIN's reading (structures.opsin, one Java call, every answer cached) of each BRENDA participant name ChEBI does
    not give: to match a participant to the record's substrate or cosubstrate and to compare products, never a published
    structure (a product's structure stays ChEBI's). {} when OPSIN cannot run. A table may bring its own (b['opsin'])."""
    global _OPSIN, _EMAP
    if b.get('opsin') is None:
        import structures
        names = sorted({asked(p['name']) for es in b['ec'].values() for e in es for s in e['sides'] for p in s})
        names = [n for n in names if n and not UNKNOWN.search(n) and not name_compound(n, t)[0]]
        try:
            got = structures.opsin(names) if names else {}
        except RuntimeError:
            got = {}
        b['opsin'] = {n: structures.finish(x)[0] for n, x in got.items() if x and not OPSIN_MISREAD.search(n)}
    _OPSIN, _EMAP = b['opsin'], b.get('emap') or {}  # the names in use are this table's (bpart)
    return _OPSIN


# ---------- EnzymeMap's structures of BRENDA's names ----------
# BRENDA writes many substrates by names that neither ChEBI nor OPSIN gives a structure: peptides in one- and three-letter
# codes with their caps ('N-carbobenzoxy-Ala-Ala-Leu', 'PARVLMEAMR'), glycosides, its own short forms. A record whose paper
# BRENDA has an entry for then found no participant in it. EnzymeMap v2 (E. Heid, D. Probst, W. H. Green and G. K. H.
# Madsen, Chem. Sci. 2023, https://doi.org/10.1039/D3SC02048G; data: Zenodo record 8254726, CC BY 4.0) resolved the names
# of BRENDA 2023.1 to structures and published the table, compound_to_smiles.json: name -> the structures found. It is
# used for one thing: to recognise the record's substrate or cosubstrate among an entry's participants
# (enzymemap_substrate, brenda_names), by the record's own structure, for a name neither ChEBI nor OPSIN gives and
# EnzymeMap gives exactly one structure. The table was made automatically and holds wrong structures (a Gln for the Glu
# of 'AEAA-NH2', benzoic acid for the class 'aromatic acid', sorbitol for 'Fibrinogen'; ENZYMEMAP_MISDRAWN), so it is
# never a published structure, never a product's, it compares no products, and it is asked last of all, of a record no
# route gave a reaction (find()'s last look: brenda_find and brenda_any_ec with emap, brenda_match): it then gives one
# product set or leaves the record as it was, so no record loses or changes a reaction it had. The entry that look would
# take is checked three ways, each of which can only leave the record without it (more_carbon_out, other_bond,
# other_state), and a record whose own structure is another substrate's is not asked (other_compound).
# Its reaction file, with products computed by rules ('suggested'), is not read at all.
ENZYMEMAP = REF / 'enzymemap_compound_to_smiles.json'  # git-ignored like sources/ref; tools/ref_structures.py fetches it
ENZYMEMAP_AFTER = ('no_rhea_reaction', 'substrate_not_in_reactions', 'cosubstrate_not_in_reaction', 'several_reactions',
                   'no_ec_or_uniprot')  # the reasons after which find() asks BRENDA's entries again with EnzymeMap's names
ENZYMEMAP_READ = "read with EnzymeMap's structures"  # in the trace of a reaction found that way (last_look)
MORE_READ = 'by the other names of its cosubstrate'  # ... of a reaction the cosubstrate's other names found (read_more)
WRITTEN_READ = "read with BRENDA's own spellings of the cosubstrate"  # ... and of the look after that (brenda_written)
# BRENDA names whose EnzymeMap structure, read where it had matched a record, is another compound: not used. The table
# holds more of them; the others match no record, since a match is by the record's own structure.
ENZYMEMAP_MISDRAWN = {
    "1-(2',6'-dideoxy-beta-D-ribohexafuranosyl)thymine":
        "drawn with a 2-hydroxyethyl side chain: the 2',5'-dideoxy-erythro-hexofuranosyl compound, which 17309433 measured "
        "too (its compound 10, which so took the line of compound 8)",
}
_enzymemap = None
_EMAP = {}  # BRENDA name -> EnzymeMap's structure as it writes it, for the BRENDA table in use (enzymemap_names)


def enzymemap(path=None):
    """EnzymeMap's table: {BRENDA name: its one structure, as EnzymeMap writes it}, for the names it gives exactly one (a
    name with several candidate structures is left out, as one with none). Read once. The file is fetched from Zenodo
    first when it is not on disk (ref_structures.enzymemap: a fresh checkout); {} with a line on stderr when it cannot be
    had, so that an export without a network still runs: those records then have no reaction until it can."""
    global _enzymemap
    if _enzymemap is not None and path is None:
        return _enzymemap
    import json
    p = Path(path or ENZYMEMAP)
    if path is None and not p.exists():
        try:
            import ref_structures
            ref_structures.enzymemap(p)
        except Exception as e:
            print(f"EnzymeMap's names not used, {p.name} is missing and could not be fetched ({e}): "
                  'python3 tools/ref_structures.py', file=sys.stderr)
    out = {}
    if p.exists():
        with open(p) as f:
            out = {name: v[0] for name, v in json.load(f).items() if isinstance(v, list) and len(v) == 1 and v[0]}
    if path is None:
        _enzymemap = out
    return out


def enzymemap_names(b, t):
    """EnzymeMap's structure of each participant name of the BRENDA table that ChEBI does not give and OPSIN does not read
    (opsin_names), where EnzymeMap gives the name exactly one structure: {name: SMILES}, the name as BRENDA writes it
    without its membrane side. To match a participant to the record's substrate or cosubstrate, nothing else (bpart's
    'emap'). A table may bring its own (b['emap'])."""
    global _EMAP
    if b.get('emap') is None:
        read, table = opsin_names(b, t), enzymemap()
        names = {PLACE.sub('', p['name']).strip() for es in b['ec'].values() for e in es for s in e['sides'] for p in s}
        b['emap'] = {n: table[n] for n in names if n in table and n not in ENZYMEMAP_MISDRAWN and not UNKNOWN.search(n)
                     and not name_compound(asked(n), t)[0] and not read.get(asked(n))}
    else:
        opsin_names(b, t)
    _EMAP = b['emap']
    return _EMAP


def later_look(got):
    """Whether a result is a reaction one of find()'s looks by the other names of the cosubstrate found (MORE_READ,
    WRITTEN_READ): one that may have set a cosubstrate's Mg2+ or Mn2+ aside as the enzyme's activator."""
    return bool(got.get('products')) and any(x in (got.get('products_how') or '') for x in (MORE_READ, WRITTEN_READ))


def last_look(got):
    """Whether a result is a reaction one of find()'s later looks found (its trace says so): with EnzymeMap's structures, by
    the other names of the cosubstrate, or with BRENDA's own spellings of it."""
    return bool(got.get('products')) and any(x in (got.get('products_how') or '') for x in (ENZYMEMAP_READ, MORE_READ, WRITTEN_READ))


BOND = re.compile(r'([A-Z]+)\s*↓\s*([A-Z]+)')  # a scissile bond marked in a peptide written in one-letter codes
LETTERS = re.compile(r'[A-Z]{2,}')


def other_bond(w, got):
    """Whether a reaction cuts a peptide at another bond than the record's own name marks: the name writes the bond
    between one-letter codes ('POMC 165-174 parent peptide (AFPLEF↓KREL)'), every product of the line is written in
    one-letter codes too, and none of them ends with the letters before the mark or begins with the letters after it.
    19819898 measured pepsin on one peptide at two bonds, each its own record (AFPLE↓FKREL and AFPLEF↓KREL), and
    BRENDA's one entry of that peptide, 'POMC (165-174) + H2O = AFPLE + FKREL', matched both by the peptide's structure.
    Asked of the reaction find()'s last look found (EnzymeMap's structures reach the peptides' entries); the entries
    matched in other ways agreed with every such mark when this was written."""
    marks = [m.groups() for k in ('substrate_name', 'substrate_full_name') for m in BOND.finditer(str(w.get(k) or ''))]
    made = [p['name'] for p in got['products']]
    return bool(marks and made) and all(LETTERS.fullmatch(x) for x in made) and not any(
        x.endswith(left) or x.startswith(right) for left, right in marks for x in made)


VOTED = 'same-paper'  # in the smiles_how of a structure that a database's name or compound for the paper's values gave
# (paper, substrate name) of records whose stored structure, read where find()'s last look had matched it, is not the
# record's compound: not asked there. The fix is the structure.
DRAWN_OTHERWISE = {
    ('16262687', 'Polygalacturonate'): "ChEBI draws polygalacturonic acid as the trimer, and the record took the trimer's line",
}
# (paper, substrate name) of records that the last look gave their paper's line of another reaction than the one they
# measured, by their own enzyme name or conditions (the review of 23 Dec 2026): not asked there. A list, not a rule: a record
# with no EC number takes the entries of any EC number that cite its paper, and nearly all of those are its own chemistry,
# also where BRENDA files them under another enzyme's number.
_TERPINOLENE = "terpinolene synthase's line (EC 4.2.3.113) for the paper's two pinene cyclases, which BRENDA files under others"
_TRANSPEPTIDATION = "the hydrolysis, for a record whose conditions say transpeptidation, the peptide moved onto Gly-Gly or Gly-L-Ala"
OTHER_REACTION = {
    ('2768265', '(3R)-linalyl pyrophosphate'): _TERPINOLENE,
    ('23814051', 'Gsp'): "the synthetase's line with ATP, for a record of the enzyme's amidase activity, measured with no ATP",
    ('12627955', 'Ac2KAA'): _TRANSPEPTIDATION, ('12627955', 'αAcKAA'): _TRANSPEPTIDATION,
}


def other_compound(w, paper):
    """Whether the record's structure is not its own compound's as far as CatLog's files can tell, so that find()'s last
    look, which matches by that structure alone, is not asked (paper: paper_names of the record's paper): the record is
    listed (DRAWN_OTHERWISE), or its structure came from a database's name for the paper's values (smiles_how: a
    same-paper database name, the substrate of same-paper SABIO-RK entries) and the paper's records draw another
    substrate name with it, so that the values had paired the record with another substrate of its paper. 22942276's
    stearoyl-arachidonoyl PtdIns4P had UniProt's name of the stearoyl-oleoyl one, itself a record of the paper, and took
    that one's BRENDA line; 11343794's Bz-Amf-Arg-MCA had BRENDA's name of Ac-Phe-Arg-MCA. A name that holds the
    record's own, or is held in it, is the same substrate written out ('5alpha-androstan-17beta-ol-3-one
    (5alpha-dihydrotestosterone)'); two spellings of one substrate that neither holds the other are taken for two
    ('MgATP' beside 'MnATP'), which costs such a record the look and nothing else."""
    import structures
    printed = [str(w.get(k) or '').strip() for k in ('substrate_name', 'substrate_full_name')]
    if (str(w.get('pubmed_id') or ''), printed[0]) in DRAWN_OTHERWISE:
        return True
    key = (w.get('substrate_inchikey') or '')[:25]
    if not key or VOTED not in (w.get('smiles_how') or ''):
        return False
    own = [x for x in (structures.norm(n) for n in printed) if x]
    return any(k[:25] == key for n, drawn in (paper or {}).items() if not any(n in x or x in n for x in own)
               for _, k, _ in drawn)


def enzymemap_structure(smiles):
    """An EnzymeMap structure in the stored form (structures.finish: its largest piece, uncharged), as OPSIN's readings are
    kept; '' for one drawn in several pieces that is no salt of its largest (protonation_of: EnzymeMap writes some names
    as two compounds side by side, and the largest piece of 'reduced phenazine methosulphate' is the dye's cation), for
    a class drawn with '*' and for one RDKit cannot read. struct_same compares it by its InChIKey, which amides and
    ring_tautomer keep, and stereo by both drawings as draw redraws them: not redrawn here, since listing the tautomers
    of one of EnzymeMap's oligonucleotides takes minutes."""
    import structures
    whole = structures.finish(smiles)[0] if smiles and '*' not in smiles else ''
    return whole if whole and ('.' not in smiles or protonation_of(smiles, whole)) else ''


_bnames = {}


def rhea_named(accs, name, t):
    """Of the ChEBI entries a name stands for, the ones Rhea names so (the entry or its pH 7.3 form, the name written
    exactly so but for case), when they are drawn compounds of one formula; else none. Rhea's names are the names of its
    reactions' compounds: ChEBI gives 'ADP' to adenosine 5'-diphosphate and to the tripeptide Ala-Asp-Pro, 'AMP' to
    ampicillin too and 'CDP' to chlordiazepoxide, Rhea only to the nucleotides."""
    import structures
    info = chebi_names()[0]
    n = name.strip().lower()
    got = {a for a in accs if any(t['rname'].get(x, '').strip().lower() == n for x in (a, t['ph'].get(a, a)))}
    forms = {structures.formula(info[a][2]) for a in got if a in info and info[a][2]} - {''}
    return got if len(forms) == 1 else set()


def name_compound(name, t):
    """(ChEBI ID, SMILES) ChEBI gives a name: its names and synonyms written exactly so (else alike after normalizing),
    one compound only (one formula; of a name ChEBI gives to compounds of different formulas, the one Rhea names so:
    rhea_named), the entry with the most stars, then one with a structure (ChEBI's 'D-glucose' has none, its
    'D-glucopyranose', Rhea's form, has), then the name as its own, as its pH 7.3 form; ('', '') when ChEBI does not give
    the name, or gives it to compounds of different formulas none of which Rhea names so."""
    import structures
    k = (id(t), name.strip())
    if k not in _bnames:
        info, by_name, names_of = chebi_names()
        accs = by_name.get(structures.norm(k[1]), set())
        exact = {a for a in accs if any(x.strip().lower() == k[1].lower() for x in names_of.get(a, []))}
        accs = exact or accs
        forms = {structures.formula(info[a][2]) for a in accs if a in info and info[a][2]} - {''}
        if len(forms) > 1:
            accs = rhea_named(accs, k[1], t)
            forms = {structures.formula(info[a][2]) for a in accs if a in info and info[a][2]} - {''}
        got = ('', '')
        if accs and len(forms) <= 1:
            best = max(accs, key=lambda a: (info.get(a, (0, '', ''))[0], bool(info.get(a, (0, '', ''))[2]),
                                            info.get(a, (0, '', ''))[1].strip().lower() == k[1].lower(), -int(a.split(':')[1])))
            acc = t['ph'].get(best, best)
            got = (acc, (info.get(acc) or (0, '', ''))[2] or info.get(best, (0, '', ''))[2])
        _bnames[k] = got
    return _bnames[k]


THYMIDINE = re.compile(r'^T(?=[MDT]P(?:$|-))')  # BRENDA's TMP, TDP, TTP and TDP-sugars: thymidine's nucleotides


def asked(name):
    """A BRENDA participant's name as ChEBI and OPSIN are asked for it: its membrane side cut (PLACE), and its TMP, TDP,
    TTP and TDP-sugars written as thymidine's, 2'-deoxy ('dTDP-glucose'): ChEBI and Rhea give 'TDP' to ribothymidine's
    5-methyl-UDP, while BRENDA writes them for the thymidine nucleotides only ('ATP + thymidine = ADP + TMP', 'TMP + H2O =
    thymidine + phosphate', the TDP-sugars of the dTDP-sugar pathways); its names stay BRENDA's."""
    return THYMIDINE.sub('dT', PLACE.sub('', name).strip())


def bpart(p, t):
    """A BRENDA participant with its ChEBI ID and SMILES (name_compound of its name as asked), as a Rhea participant is,
    and, where ChEBI gives none, OPSIN's reading of its name ('opsin': for matching and comparing only), and where OPSIN
    reads none either EnzymeMap's structure of it ('emap', enzymemap_names: for matching only)."""
    if 'chebi' not in p:
        p['chebi'], p['smiles'] = name_compound(asked(p['name']), t)
    if 'opsin' not in p and _OPSIN:
        p['opsin'] = '' if p['chebi'] else _OPSIN.get(asked(p['name']), '')
    if 'emap' not in p and _EMAP:
        p['emap'] = '' if p['chebi'] or p.get('opsin') else enzymemap_structure(_EMAP.get(PLACE.sub('', p['name']).strip(), ''))
    return p


def struct_same(key, smiles, other):
    """How a structure (the record's InChIKey and SMILES) is another drawing (SMILES): the same InChIKey, or the same
    skeleton with stereo the record leaves open or draws as the other does (same_compound's rule); '' if not."""
    pk = inchikey(other) if other else ''
    if not key or not pk or key[:14] != pk[:14]:
        return ''
    if key[:25] == pk[:25]:
        return 'structure'
    if key[15:25] == 'UHFFFAOYSA' or (smiles and stereo_fits(smiles, other)):
        return 'structure, stereo from the reaction'
    return ''


def record_names(w):
    """The record's printed substrate names, normalized, with their spellings (spellings())."""
    import structures
    own = {str(w.get(k) or '').strip() for k in ('substrate_name', 'substrate_full_name')} - {''}
    return {structures.norm(x) for n in own for x in spellings(n)} - {''}


_tautomers, _carbon_h = {}, {}


def skeleton(smiles):
    """The InChIKey's connectivity block of a structure's neutral form (neutral_key), as a record's own InChIKey is
    taken: ChEBI's pH 7.3 forms are charged, and a charge on a ring nitrogen (FAD(3-)) changes even that block."""
    return neutral_key(smiles)[:14]


def carbon_hydrogens(smiles):
    """The hydrogens on each carbon of a structure (_mol), each carbon known by its place in the bare heavy-atom graph
    (canonical ranks with every bond single and no charge or hydrogen, so two tautomers rank their atoms alike):
    {rank: sorted counts}, None when it cannot be read."""
    if smiles not in _carbon_h:
        from rdkit import Chem
        m, out = _mol(smiles), None
        if m is not None:
            g = Chem.RWMol(m)
            for b in g.GetBonds():
                b.SetBondType(Chem.BondType.SINGLE); b.SetIsAromatic(False)
            for a in g.GetAtoms():
                a.SetIsAromatic(False); a.SetFormalCharge(0); a.SetNumExplicitHs(0); a.SetNoImplicit(True)
                a.SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
            g.UpdatePropertyCache(strict=False)
            ranks, out = Chem.CanonicalRankAtoms(g, breakTies=False, includeChirality=False), defaultdict(list)
            for a, r in zip(m.GetAtoms(), ranks):
                if a.GetAtomicNum() == 6:
                    out[r].append(a.GetTotalNumHs())
            out = {r: sorted(v) for r, v in out.items()}
        _carbon_h[smiles] = out
    return _carbon_h[smiles]


def one_skeleton(w, smiles):
    """The record's structure and another drawing (SMILES) have one skeleton: the InChIKey's first block of both neutral
    forms (skeleton), else of their canonical tautomers (structures.tautomer_key) where no carbon gains or loses a
    hydrogen (carbon_hydrogens): ChEBI's anhydrotetracycline, lawsone drawn as 4-hydroxy-1,2-naphthoquinone and an enol of
    HOPDA drawn at its other oxygen move a hydrogen between oxygens only, while a tautomer that moves one onto or off a
    carbon can be another compound (GAP and DHAP, an aldose and its ketose, the 1,4- and 2,3-dihydro forms of
    N-methylnicotinamide, 15078100's NMeH and OPSIN's reading of BRENDA's name), so a keto and enol form stay apart too
    (barbituric acid, geissoschizine); True when either has no structure."""
    key, pk = (w.get('substrate_inchikey') or '')[:14], skeleton(smiles)
    if not key or not pk or key == pk:
        return True
    import structures
    for s in (w.get('smiles') or '', smiles):
        if s not in _tautomers:
            _tautomers[s] = structures.tautomer_key(s) if s else ''
    return (_tautomers[w.get('smiles') or ''] == _tautomers[smiles] != ''
            and carbon_hydrogens(w.get('smiles') or '') == carbon_hydrogens(smiles) is not None)


# ---------- a record that has only its name ----------
# A record with no structure that is no macromolecule is matched by its printed name alone (named_find; 22 Dec 2026), and a
# record of the earlier version by a structure looked up for its name (site_release.base_products, w['looked_up']). Nothing
# of a paper stands behind such a name, so what a structure of the record's own settles is asked of the name itself.
VIOLOGEN = re.compile(r'viologen', re.I)
STATE = re.compile(r'\b(?:reduced|oxidi[sz]ed)\b', re.I)
REDUCED = re.compile(r'^reduced\s+', re.I)
STATE_LEAD = re.compile(r'^(?:reduced|oxidi[sz]ed)\s+', re.I)
_lone = {}


def lone_names(w):
    """The printed names a record with no structure may be matched by: its substrate names, but no number or label of its
    paper (structures.LABEL: '5', 'compound 20', 'Rp-3') and no name under which the structure lookup refused a hit
    because the printed full name says another compound (smiles_how: 18701463's 'lipid II', whose full name says
    meso-A2pm, is not BRENDA's 'lipid II' either)."""
    import structures
    how = w.get('smiles_how') or ''
    k = (w.get('substrate_name'), w.get('substrate_full_name'), how)
    if k not in _lone:
        refused = set(re.findall(r' for "([^"]+)" \(', how.split('refused, the printed full name says another compound:', 1)[1])
                      ) if 'refused, the printed full name says another compound:' in how else set()
        _lone[k] = [n for n in dict.fromkeys(str(x or '').strip() for x in k[:2])
                    if n and n not in refused and not structures.LABEL.fullmatch(structures._bare_name(n))]
    return _lone[k]


_spelled = {}


def spelled_as(pname, w):
    """A participant's name is one of the record's names (lone_names, in one of their spellings()) as spelled: primes, a
    lone letter in brackets and a count after a bracket kept (structures.spelling; norm's key reads reverse T3 as T3,
    'NAD(P)+' as 'NADP+' and '(phosphate)3' as 'phosphate(3-)'), and for a hydrolase no ester's '-yl' group joined to the
    acid ('phenyl acetate' is not 'phenylacetate': structures.ester_joined)."""
    import structures
    names = lone_names(w)
    k = (tuple(names), structures.hydrolase(w.get('ec_number') or ''))
    if k not in _spelled:
        _spelled[k] = [(structures.spelling(x), x) for n in names for x in spellings(n)]
    bare = PLACE.sub('', pname)
    want = structures.spelling(bare)
    return any(key == want and not (k[1] and structures.ester_joined(x, bare)) for key, x in _spelled[k])


def other_state(side, where, other, w):
    """An entry holds the viologen a lone record was matched by (where) as 'reduced ...' on its other side too
    ('trichloroethene + chloride + methyl viologen = tetrachloroethene + reduced methyl viologen'), and the record's name
    names no state. A viologen named bare is the oxidized acceptor of one assay and the dithionite-reduced donor of the
    next (BRENDA 2026.1 writes reduced methyl viologen as a substrate in 164 equations and as a product in 87; reduced
    2,6-dichlorophenolindophenol in 13 and 548), so the side it is read from would be a guess: this entry gave a 'methyl
    viologen' record tetrachloroethene made from trichloroethene (22 Dec 2026). The same where the entry writes the side
    it was matched on as 'oxidized ...' ('H2 + oxidized methyl viologen = H+ + reduced methyl viologen', which only
    EnzymeMap's structure of that name reaches): the structure looked up for a bare name is the oxidized dye's by
    default, not by anything the record says."""
    import structures
    names = lone_names(w)
    if not any(VIOLOGEN.search(n) for n in names) or any(STATE.search(n) for n in names):
        return False
    bare = lambda n: structures.norm(STATE_LEAD.sub('', n))  # noqa: E731
    mine = {bare(p['name']) for p, x in zip(side, where) if x}
    return any(REDUCED.match(q['name']) and bare(q['name']) in mine for q in other)


def brenda_substrate(p, w, t, names):
    """How a BRENDA participant is the record's substrate: by ChEBI ID or structure (same_compound), else by the printed
    name itself, unless ChEBI draws that name with another skeleton than the record's structure (one_skeleton), and for a
    record with no structure only as it is spelled (spelled_as); else by OPSIN's reading of the participant's name being
    the record's structure (struct_same); '' if not."""
    import structures
    bpart(p, t)
    got = is_substrate(p, w, t) if p['chebi'] else ''
    if got:
        return got
    if structures.norm(PLACE.sub('', p['name'])) in names:
        if not w.get('smiles'):  # the name is all the record has: spelled as printed, and of a compound it can name
            return 'printed name' if spelled_as(p['name'], w) else ''
        return 'printed name' if one_skeleton(w, p['smiles'] or p.get('opsin') or '') else ''
    if p.get('opsin'):
        got = struct_same(w.get('substrate_inchikey') or '', w.get('smiles') or '', p['opsin'])
        return f'{got}, OPSIN reading of the name' if got else ''
    return ''


def enzymemap_substrate(p, w, t):
    """How a BRENDA participant whose name neither ChEBI nor OPSIN gives a structure is the record's substrate: EnzymeMap's
    structure of the name (bpart's 'emap') is the record's structure (struct_same); '' if not. Asked only in find()'s last
    look, and there only where no entry holds the substrate otherwise (brenda_match)."""
    got = struct_same(w.get('substrate_inchikey') or '', w.get('smiles') or '', bpart(p, t).get('emap') or '')
    return f"{got}, EnzymeMap's structure of the name" if got else ''


def brenda_names(name, p, t, paper, emap=False):
    """A printed cosubstrate name is the BRENDA participant p: the same name (or a spelling of it), else as
    names_participant() decides for a participant ChEBI gives an ID, else by OPSIN's reading of the participant's name,
    and with emap (find()'s last look) where OPSIN reads none by EnzymeMap's structure of it."""
    import structures
    bpart(p, t)
    want = structures.norm(PLACE.sub('', p['name']))
    if any(structures.norm(x) == want for x in spellings(name)):
        return True
    if p['chebi']:
        return names_participant(name, p, t, paper)
    read = p.get('opsin') or (p.get('emap') if emap else '')
    if read:  # the structure the paper's records give the name, or ChEBI's for it, is OPSIN's reading of the
        # participant's name (or EnzymeMap's structure of it)
        info = chebi_names()[0]
        drawn = [(key, smi) for _, key, smi in (paper or {}).get(structures.norm(name), ())]
        drawn += [(neutral_key(info[a][2]), info[a][2]) for a in name_ids(name, t) if a in info and info[a][2]]
        return any(key and struct_same(key, smi, read) for key, smi in drawn)
    return False


STATED = re.compile(r'^(reduced|oxidi[sz]ed)\s+(?=\S)', re.I)
ACP = re.compile(r'(?:(?<![A-Za-z])an? )?\[?(?:acyl[- ]carrier[- ]protein|\bACP)\]?$', re.I)  # 'malonyl-[acyl-carrier protein]' -> 'malonyl-'
NUCLEIC = re.compile(r'^\(?([DR]NA)\)?(?:n|\(n\))$')  # the primer or template of a polymerase's line, as BRENDA writes it


def brenda_written(name, p, t, paper):
    """A printed cosubstrate name is the BRENDA participant p as brenda_names() reads it or by the ways BRENDA writes one
    (23 Dec 2026):
    - an amino acid by its code, the L form where it states none ('L-Ala', 'Gly': structures.AA3_NAME, as own_compound
      reads a product's);
    - a dye, a cofactor or a protein with its redox state ('oxidized 2,6-dichlorophenolindophenol', 'reduced methyl
      viologen'): a state the paper prints must be the participant's, and a name that prints none is the oxidized one,
      as the reagent is sold and as a paper names an acceptor, never BRENDA's 'reduced' (a glycolate oxidase record of
      glyoxylate with 'DCIP' read BRENDA's 'glycolate + DCPIP = glyoxylate + reduced DCPIP' backwards, a reduction);
    - a carrier protein by its name and form, as Rhea's participants are read (names_participant: 'horse heart cytochrome c'
      is 'cytochrome c' and 'ferricytochrome c');
    - an acyl carrier protein, or the acyl group it carries, in any notation ('palmitoyl-ACP' and
      'palmitoyl-[acyl-carrier protein]'), 'holo-' said or not, 'apo-' only where both say it;
    - 'NAD(P)H' and 'NAD(P)+' for either cofactor; and 'DNAn' or 'RNAn' for a primer, template or duplex of that acid."""
    import structures
    if brenda_names(name, p, t, paper):
        return True
    own = PLACE.sub('', p['name']).strip()
    code = re.fullmatch(r'([DL]-)?([A-Z][a-z]{2})', own)
    if code:
        full = structures.AA3_NAME.get(code[2])
        return bool(full) and brenda_names(name, {'name': (code[1] or 'L-' if full != 'glycine' else '') + full, 'count': 1}, t, paper)
    if own in ('NAD(P)H', 'NAD(P)+'):
        return any(structures.norm(x) == structures.norm(own.replace('(P)', y)) for x in spellings(name) for y in ('', 'P'))
    said, mine = STATED.match(name), STATED.match(own)
    if mine and (said[1].lower()[:3] == mine[1].lower()[:3] if said else mine[1].lower().startswith('oxi')):
        return brenda_names(name[said.end():] if said else name, {'name': own[mine.end():], 'count': 1}, t, paper)
    if ACP.search(own) and ACP.search(name):
        acyl = [re.sub(r'^holo-?', '', ACP.sub('', x).strip(), flags=re.I) for x in (own, name)]
        return structures.norm(acyl[0]) == structures.norm(acyl[1])
    acid = NUCLEIC.match(own)
    if acid:
        return bool(TEMPLATE[acid[1]].search(name))
    # (ChEBI files 'cytochrome c' as a class, with no structure: the name decides, as for Rhea's protein participants)
    return bool(re.search(r'cytochrome|flavoprotein', own)) and names_participant(name, {**p, 'name': own, 'chebi': ''}, t, paper)


# BRENDA's slips found reading what the cosubstrate's other names newly reached (23 Dec 2026), never read in
WRONG_BRENDA.update({
    ('1.3.99.4', '5alpha-androstane-3,17-dione + 2,6-dichlorophenol-indophenol = 5beta-androst-1-en-3,17-dione + reduced '
                 '2,6-dichlorophenol-indophenol'):
        "5beta written for the product of a 5alpha substrate: 1-dehydrogenation leaves C5 as it is (18031290)",
    ('2.4.1.152', 'GDP-beta-L-fucose + D-lactose = GDP + 3 L-Fuc-alpha-(1->3)-[D-Gal-beta(1->4)]-D-Glc'):
        "3-fucosyllactose written as three of it: the 3 is its locant (26804479)",
    **{('2.4.1.384', f'UDP-alpha-D-glucose + {x} = {x} 4\'-O-{g} + {x} 7-O-{g} + {x} 4\',7-O-{g.replace("glucoside", "diglucoside")} + UDP'):
       "three glucosides written as the products of one reaction of one UDP-glucose: the 4'-O-, the 7-O- and the 4',7-O-di"
       "glucoside are each another reaction (28315700, 24170092, 24893262)"
       for x, g in (('apigenin', 'glucoside'), ('genistein', 'glucoside'), ('apigenin', 'beta-D-glucoside'))},
    ('1.11.1.13', "4-(4-hydroxy-3-methoxy-phenyl)-2-butanone + H2O2 = 4-[6,2'-dihydroxy-5,3'-dimethoxy-5'-(3-oxo-butyl)-biphenyl]-"
                  "butan-2-one + 4-(4-hydroxy-3-methoxyphenyl)-3-buten-2-one + 4-[6,2'-dihydroxy-5,3'-dimethoxy-5'-(3-oxo-butyl)-"
                  "biphenyl]-3-buten-2-one + 3-(3-oxo-butyl)-hexa-2,4-dienedioic acid-1-methyl ester"):
        "four products of vanillylacetone written as those of one reaction of one H2O2 (1592808)",
    **{('1.3.99.4', f'corticosterone + {x} = 1,4-pregnene-17alpha,21-diol-3,20-dione + reduced {x}'):
       "11-deoxycortisol's 1-dehydrogenation product written for corticosterone's, which is 11beta,21-dihydroxy (28288625, "
       "2317517)" for x in ('2,6-dichlorophenol-indophenol', 'acceptor')},
    **{('2.5.1.31', f'isopentenyl diphosphate + {x} diphosphate = C55-polyprenyl diphosphate + C50-polyprenyl diphosphate + '
                    'diphosphate'):
       "two chain lengths written as the products of one reaction of one isopentenyl diphosphate: undecaprenyl "
       "diphosphate synthase adds eight to farnesyl diphosphate, Rhea's reaction of this EC number"
       for x in ('farnesyl', 'geranyl', 'geranylgeranyl', 'neryl')},
})


# Proline written by the template of a primary amino acid (seen on the cosubstrate route's hidden answers, 24 Dec 2026): its
# nitrogen is in the ring, so the oxidation gives 1-pyrroline-2-carboxylate, as Rhea (RHEA:78259, RHEA:27306) and this
# dehydrogenase's dye lines write it, and no 2-oxopentanoate, which is norvaline's product. Never read in
_PROLINE = ("proline oxidized to 2-oxopentanoate and NH3, the template of a primary amino acid: the nitrogen is in the ring, and "
            "the product is 1-pyrroline-2-carboxylate (RHEA:78259)")
WRONG_BRENDA.update({(ec, f'{pro} + H2O + {ox} = {acid} + NH3 + {red}'): _PROLINE for ec, pro, ox, acid, red in (
    ('1.4.3.1', 'D-Pro', 'O2', '2-oxopentanoic acid', 'H2O2'), ('1.4.3.1', 'D-proline', 'O2', '2-oxopentanoic acid', 'H2O2'),
    ('1.4.3.3', 'D-Pro', 'O2', '2-oxopentanoate', 'H2O2'), ('1.4.3.3', 'D-Pro', 'O2', '2-oxopentanoic acid', 'H2O2'),
    ('1.4.3.3', 'D-proline', 'O2', '2-oxopentanoate', 'H2O2'), ('1.4.3.3', 'D-proline', 'O2', '2-oxopentanoic acid', 'H2O2'),
    ('1.4.3.3', 'L-Pro', 'O2', '2-oxopentanoic acid', 'H2O2'), ('1.4.99.6', 'D-proline', 'FAD', '2-oxopentanoic acid', 'FADH2'))})
# BRENDA's slips the blind paper check of 24 Dec 2026 found among the reactions a name alone newly reaches, never read in
WRONG_BRENDA.update({
    ('4.2.3.4', '(3S)-3-fluoro-3-deoxy-D-arabino-heptulosonate 7-phosphate = (6S)-6-fluoro-dehydroquinate + '
                '1-epi-(6S)-6-fluoro-dehydroquinate'):
        "two epimers written as the products of one reaction of one substrate, phosphate left out: 21387027's Pyrococcus "
        "enzyme makes only the (6S) product, and the 1-epimer forms off the enzyme",
    ('2.5.1.18', '7-chloro-4-nitrobenzo-2-oxa-1,3-diazole + GSH = 7-chloro-4-glutathionylbenzo-2-oxa-1,3-diazole'):
        "the product named with its chlorine kept and its nitro group gone: glutathione takes the chloride's place, which "
        "gives the 7-nitro-4-glutathionyl compound and chloride (31878175, 15642643)",
})


_carbon = {}


def carbon(side, t, emap=False):
    """The carbon atoms of one side of a BRENDA equation (its counts as written, '1/2' too), or None when a participant
    has no structure or its count is not a number. emap (more_carbon_out, of the entry find()'s last look would take): a
    participant neither ChEBI nor OPSIN draws is counted by EnzymeMap's structure of its name."""
    from fractions import Fraction
    import structures
    total = Fraction(0)
    for p in side:
        own = bpart(p, t)['smiles'] or p.get('opsin') or ''
        smi = own or (p.get('emap') if emap else '') or ''
        if smi not in _carbon:
            # an EnzymeMap structure is counted as it is stored, not redrawn (_mol, draw): its carbons are the same, and
            # listing the tautomers of one of its oligonucleotides takes minutes
            m = (_mol(smi) if own else structures.mol(smi)) if smi and '*' not in smi else None
            _carbon[smi] = sum(1 for a in m.GetAtoms() if a.GetAtomicNum() == 6) if m is not None else None
        try:
            n = Fraction(str(p['count']))
        except (ValueError, ZeroDivisionError):
            return None
        if _carbon[smi] is None:
            return None
        total += n * _carbon[smi]
    return total


def more_carbon_out(e, i, t):
    """Whether the entry find()'s last look would take (its substrate on side i) has more carbon in its products than in
    its substrates once EnzymeMap's structures are counted too (carbon): the look reaches mostly peptides' entries, where
    BRENDA writes two cleavages as one reaction or a product with a residue too many ('GFSA + H2O = Gly-Phe + Phe-Ser-Ala +
    Gly + Ser-Ala', 'KHLY-4-nitroanilide + H2O = KLHLY + 4-nitroaniline'). Asked of the entry taken, not of each entry
    while they are matched: EnzymeMap's structures are wrong often enough that turning one entry away there would leave
    its rival as the one product set (a daidzein record's 4'-sulfate line, the 7-sulfate line miscounted), while here a
    miscount costs only this record its reaction."""
    c_in, c_out = carbon(e['sides'][i], t, True), carbon(e['sides'][1 - i], t, True)
    return c_in is not None and c_out is not None and c_out > c_in


def brenda_match(entries, w, t, cos, paper, names, both_ways=False, emap=False, unbalanced=None, written=False):
    """The BRENDA entries that hold the substrate on one side only (its products side only when the entry is marked
    reversible or the cosubstrate is there too), every cosubstrate compound on that side and known products on the other,
    with no more carbon in the products than in the substrates where every participant is drawn: (hits, misses), hits =
    [(entry, substrate side, how the substrate matched)]. both_ways (brenda_find's second look for a cofactor): also an
    entry that holds the substrate on its products side without the reversible mark, unless a participant there is
    unknown. emap (find()'s last look, of a record no route gave a reaction): a participant whose name neither ChEBI nor
    OPSIN gives a structure may be the cosubstrate by EnzymeMap's structure of its name, and the substrate too where none
    of these entries holds the substrate otherwise: by its name (also where ChEBI draws that name as another compound than
    the record: one_skeleton), ChEBI's compound or OPSIN's reading. An entry that does
    is the record's, whatever rule turned it away, and EnzymeMap's table, made automatically, is not set against it (it
    draws BRENDA's class 'aromatic acid' as benzoic acid, which gave a benzoate record the class's line as a second
    product set). unbalanced: a list that takes the entries turned away for their carbon alone (brenda_find's rival).
    written (find()'s look after that one): the cosubstrate in BRENDA's own spellings too (brenda_written)."""
    import structures
    holds = (lambda n, p: brenda_written(n, p, t, paper)) if written else lambda n, p: brenda_names(n, p, t, paper, emap)
    later = written or isinstance(cos, More)  # find()'s looks by the other names of the cosubstrate
    held = [[[brenda_substrate(p, w, t, names) for p in s] for s in e['sides']] for e in entries]
    if emap and not any(x for where in held for side in where for x in side) and not any(
            structures.norm(PLACE.sub('', p['name'])) in names for e in entries for s in e['sides'] for p in s):
        held = [[[enzymemap_substrate(p, w, t) for p in s] for s in e['sides']] for e in entries]
    hits, misses = [], Counter()
    for e, where in zip(entries, held):
        sd = e['sides']
        on = [i for i in (0, 1) if any(where[i])]
        if not on:
            continue
        if len(on) == 2:
            misses['substrate_on_both_sides'] += 1
            continue
        i = on[0]
        if i == 0 and (e['ec'], e['equation']) in BACKWARDS:  # written against its measured direction: from the right only
            misses['written_backwards'] += 1
            continue
        need = needed(cos, sd)
        # which state a bare viologen was in: asked of a name alone, and in the last look of a record that names no partner
        # (none either where its cosubstrate is only Mg2+ or Mn2+, set aside as the activator)
        if (w.get('looked_up') or not w.get('smiles') or emap and not need) and other_state(sd[i], where[i], sd[1 - i], w):
            misses['other_redox_state'] += 1
            continue
        if later and dye_unchanged(sd):
            misses['dye_unchanged'] += 1
            continue
        if i == 1 and not need and e.get('reversible') != 'r':  # BRENDA writes substrates = products as studied: the
            # record's substrate among the products is the reverse reaction, taken only when BRENDA marks the entry
            # reversible or the record's cosubstrate is on that side too (a hydrolysis or oxidase run backwards is not)
            if not both_ways or any(UNKNOWN.search(p['name']) for p in sd[1]):
                misses['substrate_among_products'] += 1
                continue
        side = [p for k, p in enumerate(sd[i]) if not (later and where[i][k])]  # as in match(): never the substrate's own
        if any(not any(holds(n, p) for n in alts for p in side) for alts in need):
            misses['cosubstrate_not_in_reaction'] += 1
            continue
        if any(UNKNOWN.search(p['name']) for p in sd[1 - i]):
            misses['unknown_products'] += 1
            continue
        c_in, c_out = carbon(sd[i], t), carbon(sd[1 - i], t)
        if c_in is not None and c_out is not None and c_out > c_in:  # more carbon out than in: alternative products
            # written as one reaction ('Gly-Phe-Leu + H2O = Phe-Leu + Gly-Phe + Gly + Leu', two cleavages) or a
            # misnamed product ('cyclohexanol ... = cyclohexanal ...'), the two errors the paper check of 2026-12-16 found
            misses['products_unbalanced'] += 1
            if unbalanced is not None:
                unbalanced.append(e)
            continue
        hits.append((e, i, next(x for x in where[i] if x)))
    return hits, misses


def ec_candidates(ec, w, t, b, names):
    """The BRENDA entries of an EC number that name the substrate or draw it (by name, ChEBI ID or the skeleton of its
    neutral form), from an index built the first time the EC number is asked."""
    import structures
    idx = b['index'].get(ec)
    if idx is None:
        idx = b['index'][ec] = (defaultdict(set), defaultdict(set), defaultdict(set))
        for k, e in enumerate(b['ec'].get(ec, ())):
            for side in e['sides']:
                for p in side:
                    bpart(p, t)
                    idx[0][structures.norm(PLACE.sub('', p['name']))].add(k)
                    if p['chebi']:
                        for g in group(p['chebi'], t):
                            idx[1][g].add(k)
                        pk = skeleton(p['smiles'])  # neutral, as same_compound compares it
                        if pk:
                            idx[2][pk].add(k)
    found = set()
    for n in names:
        found |= idx[0].get(n, set())
    if w.get('substrate_chebi'):
        for g in group(w['substrate_chebi'], t):
            found |= idx[1].get(g, set())
    if w.get('substrate_inchikey'):
        found |= idx[2].get(w['substrate_inchikey'][:14], set())
    entries = b['ec'].get(ec, [])
    return [entries[k] for k in sorted(found)]


HYDRON = {'CHEBI:15378', 'CHEBI:24636'}  # H+ (and proton), written or left out: no other compound


STEREO_PREFIX = re.compile(r'\((?:\d*[RSEZ](?:,\s*)?)+\)-|\([+-]\)-|\(±\)-|(?<![a-z])(?:dl|d|l|rac|meso|cis|trans)-'
                           r'|(?<![a-z])(?:alpha|beta)-(?=(?:dl|d|l)-)', re.I)


def stereo_free(name):
    """A name with its stereo descriptors left out and nothing else changed but case ('(R)-mevalonate' and 'D-sorbitol'
    read 'mevalonate' and 'sorbitol', 'alpha-D-glucose' 'glucose'; alpha and beta only as an anomer's, before D or L, so
    'alpha-naphthol', 'beta-endorphin' and 'alpha-NAD(P)H' stay as they are; 'NAD(P)H' stays itself, not 'NADPH' as
    structures.norm would read it)."""
    import structures
    return STEREO_PREFIX.sub('', structures.greek(name or '')).strip().lower()


def open_name(name):
    """stereo_free(name) where the name prints no configuration of its own ('mevalonate', 'sorbitol'), else '' ('D-Leu',
    'L-fructose', 'trans-stilbene oxide')."""
    import structures
    free = stereo_free(name)
    return free if free == structures.greek(name or '').strip().lower() else ''


def product_id(p, t):
    """(ChEBI IDs of its group, InChIKey, SMILES, name, name without stereo descriptors, that name only where it prints no
    configuration) of one product, from ChEBI or OPSIN's reading of its name."""
    import structures
    bpart(p, t)
    smi = p['smiles'] if p['smiles'] and '*' not in p['smiles'] else (p.get('opsin') or '')
    name = PLACE.sub('', p['name'])
    return (frozenset(group(p['chebi'], t)) if p['chebi'] else frozenset(), inchikey(smi) if smi else '', smi,
            structures.norm(name), stereo_free(name), open_name(name))


def one_compound(x, y):
    """Two product_id()s are one compound: a ChEBI group in common, else one structure with stereo the one leaves open
    (D-glucose and beta-D-glucose) or a charge, else a ChEBI compound ChEBI does not draw, named with no configuration of
    its own, and a drawn one of its name once stereo descriptors are left out (BRENDA's 'mevalonate', CHEBI:25350, and
    '(R)-mevalonate', 4321764's two entries of one reaction; 'sorbitol' and 'D-sorbitol'), else (neither drawn) one name.
    A name that prints its own configuration is never one compound with another configuration: BRENDA's 'D-Leu' is
    ChEBI's D-leucine residue, drawn with '*', and had joined L-leucine, its 'L-fructose' D-fructose."""
    if x[0] & y[0]:
        return True
    if x[1] and y[1]:
        if x[1][:14] != y[1][:14]:
            return False
        return (x[1][:25] == y[1][:25] or 'UHFFFAOYSA' in (x[1][15:25], y[1][15:25])
                or stereo_fits(x[2], y[2]) or stereo_fits(y[2], x[2]))
    if x[0] and not x[1] and y[1]:
        return x[5] == y[4] != ''
    if y[0] and not y[1] and x[1]:
        return y[5] == x[4] != ''
    return not (x[0] or y[0] or x[1] or y[1]) and x[3] == y[3]


def same_products(a, c, t):
    """Two product sides name the same compounds, H+ aside (one_compound, both ways)."""
    A = [x for x in (product_id(p, t) for p in a) if not x[0] & HYDRON]
    C = [x for x in (product_id(p, t) for p in c) if not x[0] & HYDRON]
    return (len(A) == len(C) and all(any(one_compound(x, y) for y in C) for x in A)
            and all(any(one_compound(y, x) for x in A) for y in C))


def drawn_products(h, t):
    """Whether every product of a BRENDA hit has a structure to publish (draw)."""
    e, i, _ = h
    return all(draw(bpart(p, t)['smiles']) for p in e['sides'][1 - i])


def best_entry(hits, t, key):
    """The hit of one product set that gives the reaction: the first by key, but one whose products are all drawn before
    one that names a compound ChEBI does not draw, which publishes no structure ('D-glucose + NADPH + H+ = sorbitol +
    NADP+' beside '... = D-sorbitol + NADP+'), if it says no less than the first. It then has as many participants
    (7669808's L-leucine line without its H+, another EC number's, has fewer) and gives no compound of either side with
    less stereo ('2-pentanol' beside '(S)-2-pentanol', 'cinnamoyl-CoA' beside 'trans-cinnamoyl-CoA', and as the substrate
    'DL-asparagine' beside 'L-asparagine')."""
    best = max(hits, key=key)
    if drawn_products(best, t):
        return best
    size = lambda h: sum(len(s) for s in h[0]['sides'])
    ids = lambda h: [[product_id(p, t) for p in h[0]['sides'][i]] for i in (h[1], 1 - h[1])]

    def keeps(h):
        """The compounds h and the first one both give a structure (ChEBI's, else OPSIN's reading of the name) have in h all
        the stereo they have in the first one. The structures decide, not the names: 'DL-' states a racemate, and a
        'cinnamoyl-CoA' drawn with its double bond open still has CoA's centres."""
        for xs, ys in zip(ids(h), ids(best)):
            for y in ys:
                same = [x for x in xs if x[1] and x[1][:14] == y[1][:14]]  # y's compound or an isomer of it
                if same and not any(x[1][:25] == y[1][:25] or stereo_fits(y[2], x[2]) for x in same):
                    return False
        return True
    return max([h for h in hits if size(h) >= size(best) and drawn_products(h, t) and keeps(h)] or [best], key=key)


def product_sets(hits, t):
    """The hits grouped by their products (same_products): one group is one reaction however its entries name it."""
    groups = []
    for h in hits:
        e, i, _ = h
        for g in groups:
            if same_products(g[0][0]['sides'][1 - g[0][1]], e['sides'][1 - i], t):
                g.append(h)
                break
        else:
            groups.append([h])
    return groups


def partners(side, w, t, names):
    """What a cofactor reacts with: the participants of its side of a BRENDA entry or a Rhea reaction other than the
    record's substrate itself and H2O (same_products sets H+ aside)."""
    return [p for p in side if not brenda_substrate(p, w, t, names) and 'CHEBI:15377' not in product_id(p, t)[0]]


def held_at(hits, rhea, w, t, names):
    """Of one product set's entries, the ones whose partners are those of the Rhea reaction (its ID) the record was held
    at, on the side that holds the substrate; all of them where none's are, or where Rhea holds the substrate on no one
    side. One product set can be two reactions of a cofactor: glutamate synthase makes L-glutamate from L-glutamine, and
    in a side activity from NH3 (14919, 3350793)."""
    sd = [[dict(p) for p in side] for side in t['reactions'].get(rhea.replace('RHEA:', ''), ())]
    on = [side for side in sd if any(brenda_substrate(p, w, t, names) for p in side)]
    if len(on) != 1:
        return hits
    want = partners(on[0], w, t, names)
    return [h for h in hits if same_products(partners(h[0]['sides'][h[1]], w, t, names), want, t)] or hits


def brenda_unnamed(side, w, t, cos, paper, names, emap, written=False):
    """unnamed() of a BRENDA entry's side, by the tests the entry was matched with (brenda_match: BRENDA's own spellings
    of a cosubstrate too in the look that reads them, written)."""
    holds = (lambda n, p: brenda_written(n, p, t, paper)) if written else lambda n, p: brenda_names(n, p, t, paper, emap)
    return unnamed(side, lambda p: brenda_substrate(p, w, t, names) or (emap and enzymemap_substrate(p, w, t)) or any(
        holds(n, p) for alts in cos for n in alts), t, lambda p: bpart(p, t))


def brenda_find(w, t, cos, paper, ecs, reason, b=None, ec_route=True, both_ways=False, rhea='', emap=False, written=False):
    """BRENDA's part of find(): the products of the one product set its entries of the record's EC number give, first
    the entries that cite the record's paper, then (unless Rhea held the substrate in several reactions, or ec_route is
    False: cofactor_find asks the paper's own entries only) any entry of the EC number: (result, trace),
    result None when no entry holds the substrate with its cosubstrate and known products (the trace says what was
    tried). Two product sets give none (several_reactions; of several EC numbers, an old one split too, an entry under
    another of them counts as a second also where its products hold too much carbon); a partial activity none (partial_reaction).
    both_ways (a cofactor, which names no partner: cofactor_find): a set read only from the right, on BRENDA's reversible
    mark, must also be what the other entries that hold the substrate among their products give, read so without the mark,
    else none. BRENDA writes a dehydrogenase's reaction as the paper studied it, often only as the oxidation, so a paper's
    NADH reaction can stand as 'ribitol + NAD+ = D-ribulose + NADH' beside a side activity marked reversible, which alone
    would be taken (the paper check of 22 Dec, 11272814). An entry that holds the substrate among its substrates as
    written is its reaction, whatever the paper's others write ('ADP + H2O = AMP + phosphate' beside 'ATP + H2O = ADP +
    phosphate').
    rhea (a cofactor again): the Rhea reaction the record was held at, whose partners decide between the entries of the
    one product set (held_at): which partner the cofactor reacted with, the record does not say.
    emap (find()'s last look, for a record no route gave a reaction): the entries read with EnzymeMap's structures of the
    names neither ChEBI nor OPSIN gives (brenda_match). That look gives a reaction or nothing: several product sets, or a
    partial activity, leave the record as it was (result None, and the trace says which).
    written (find()'s look after that one): the entries read with BRENDA's own spellings of the cosubstrate; it too gives a
    reaction or nothing."""
    b = b or brenda()
    if not b['ec']:
        return None, 'no BRENDA table'
    enzymemap_names(b, t)  # OPSIN's readings of BRENDA's names (opsin_names), then EnzymeMap's structures of the rest
    if emap and not b['emap']:
        return None, ''
    names = record_names(w)
    pm = str(w.get('pubmed_id') or '')
    look, said = now_ecs(ecs, t), ec_label(ecs, t)  # an old EC number's entries are under the numbers it is now
    several = len({n for e in ecs for n in t['moved'].get(e) or [e]}) > 1  # several enzymes' numbers: an old one split, or two
    routes = [('paper', f"entries of {said} that cite this paper", [e for ec in look for e in b['paper'].get((pm, ec), ())])]
    if reason != 'several_reactions' and ec_route:
        routes.append(('ec', f"entries of {said}", [e for ec in look for e in ec_candidates(ec, w, t, b, names)]))
    tried = []
    for route, label, entries in routes:
        unbalanced = []
        hits, miss = brenda_match(entries, w, t, cos, paper, names, emap=emap, unbalanced=unbalanced, written=written)
        if not hits:
            if not (emap or written):  # a later look adds nothing to the trace of a record it leaves as it was
                tried.append(f"{label}: {len(entries)} entries, none fits" + (
                    ' ({})'.format(', '.join(f'{k} {v}' for k, v in sorted(miss.items()))) if miss else ''))
            continue
        sets = product_sets(hits, t)  # entries naming the same compounds otherwise are one product set
        if both_ways and len(sets) == 1 and all(i == 1 for _, i, _ in hits):
            either = product_sets(brenda_match(entries, w, t, cos, paper, names, both_ways=True, emap=emap)[0], t)
            sets = either if len(either) > 1 else sets
        # several enzymes' numbers: an entry under another of them that holds the substrate is a rival of the one product set
        # left also where the carbon rule set it aside: a misnamed product says nothing against its enzyme (21081665's
        # polyamine oxidases, EC 1.5.3.11, now five numbers: the back-conversion entries write '3-aminobutanal' for
        # 3-aminopropanal, and the terminal oxidase's line was the one set left)
        rival = next((e for e in unbalanced if several and e['ec'] not in {h[0]['ec'] for h in hits}), None)
        n = len(sets) + bool(rival)
        if emap or written:
            if n > 1 or partial_activity(w):  # nothing such a look can settle: the record stays as it was
                return None, f"{label}: " + (f'{n} product sets' if n > 1 else 'the record measured a partial activity')
            label += f', {WRITTEN_READ},' if written else f', {ENZYMEMAP_READ} of the names neither ChEBI nor OPSIN gives,'
        if n > 1:
            shown = '; '.join(f"'{g[0][0]['equation']}'" for g in sets[:4]) + (' ...' if len(sets) > 4 else '')
            shown += f"; EC {rival['ec']} '{rival['equation']}', set aside for its carbon" if rival else ''
            return none('several_reactions', f'{n} product sets in the {label}: {shown}'), ''
        (group_hits,) = sets
        if rhea:
            held = held_at(group_hits, rhea, w, t, names)
            label += f', with the partners of {rhea},' if len(held) < len(group_hits) else ''
            group_hits = held
        own = [h for h in group_hits if pm in h[0]['papers']] or group_hits  # the paper's own entry first
        e, i, how = best_entry(own, t, lambda h: (sum(len(s) for s in h[0]['sides']), h[0]['equation']))
        if emap and more_carbon_out(e, i, t):
            return None, f"{label}: '{e['equation']}' has more carbon in its products than in its substrates"
        said = partial_activity(w)
        if said:
            return none('partial_reaction', f'the record measured a partial activity ("{said}"); BRENDA\'s {label} give '
                                            'the whole reaction'), ''
        left, right = e['sides'][i], e['sides'][1 - i]
        papers = e['papers']
        cites = (f" (cited for it: {', '.join(papers[:5])}{' ...' if len(papers) > 5 else ''})" if route == 'ec' and papers else '')
        made = [own_compound(bpart(p, t), t) for p in right]
        return {'products': product_list(made), 'reaction': f'{side_text(left)} → {side_text(right)}',
                'products_source': 'brenda', 'rhea_id': '', 'rhea_found_by': '', 'brenda_ec': e['ec'],
                'brenda_found_by': route, 'products_reason': '', 'left': product_list([bpart(p, t) for p in left]),
                'unnamed': brenda_unnamed(left, w, t, cos, paper, names, emap, written),
                'products_how': f"EC {e['ec']} '{e['equation']}'{cites}, one of {len(group_hits)} {label} with these "
                                f"products: the substrate is a participant ({how}) on the {'left' if i == 0 else 'right'} "
                                f"side" + (f"; cosubstrate {w.get('cosubstrate')!r} on that side" if cos else '')
                                + '; products: the other side'}, ''
    return None, '; '.join(tried)


def brenda_any_ec(w, t, cos, paper, b=None, emap=False, written=False):
    """A record with no EC number and no UniProt entry: the one product set of the BRENDA entries (of any EC number)
    that cite its paper and hold its substrate, under brenda_find's rules: (result, trace). emap, written: find()'s last
    looks, as brenda_find's, which give a reaction or nothing."""
    b = b or brenda()
    if not b['ec']:
        return None, 'no BRENDA table'
    enzymemap_names(b, t)
    if emap and not b['emap']:
        return None, ''
    pm = str(w.get('pubmed_id') or '')
    entries = b['pm'].get(pm, [])
    hits, miss = brenda_match(entries, w, t, cos, paper, record_names(w), emap=emap, written=written)
    if not hits:
        return None, '' if emap or written else f"entries that cite this paper: {len(entries)}, none fits" + (
            ' ({})'.format(', '.join(f'{k} {v}' for k, v in sorted(miss.items()))) if miss else '')
    sets = product_sets(hits, t)
    read = f', {WRITTEN_READ},' if written else f', {ENZYMEMAP_READ} of the names neither ChEBI nor OPSIN gives,' if emap else ''
    if (emap or written) and (len(sets) > 1 or partial_activity(w)):
        return None, 'entries that cite this paper: ' + (f'{len(sets)} product sets' if len(sets) > 1
                                                         else 'the record measured a partial activity')
    if len(sets) > 1:
        shown = '; '.join(f"EC {g[0][0]['ec']} '{g[0][0]['equation']}'" for g in sets[:4]) + (' ...' if len(sets) > 4 else '')
        return none('several_reactions', f'{len(sets)} product sets in the entries that cite this paper: {shown}'), ''
    e, i, how = best_entry(sets[0], t, lambda h: (sum(len(x) for x in h[0]['sides']), h[0]['ec'], h[0]['equation']))
    if emap and more_carbon_out(e, i, t):
        return None, f"entries that cite this paper: '{e['equation']}' has more carbon in its products than in its substrates"
    said = partial_activity(w)
    if said:
        return none('partial_reaction', f'the record measured a partial activity ("{said}"); BRENDA gives the whole reaction'), ''
    left, right = e['sides'][i], e['sides'][1 - i]
    made = [own_compound(bpart(p, t), t) for p in right]
    return {'products': product_list(made), 'reaction': f'{side_text(left)} → {side_text(right)}',
            'products_source': 'brenda', 'rhea_id': '', 'rhea_found_by': '', 'brenda_ec': e['ec'], 'brenda_found_by': 'paper',
            'products_reason': '', 'unnamed': brenda_unnamed(left, w, t, cos, paper, record_names(w), emap, written),
            'products_how': f"the record names no EC number: EC {e['ec']} '{e['equation']}', one of {len(sets[0])} entries that cite "
                            f"this paper{read} with these products: the substrate is a participant ({how}) on the "
                            f"{'left' if i == 0 else 'right'} side" + (f"; cosubstrate {w.get('cosubstrate')!r} on that side" if cos else '')
                            + '; products: the other side'}, ''


# ---------- Rhea's class participants and polymers ----------

POLYMER = re.compile(r'^(DNA|RNA)\((?:n|n[+-]\d+)\)$')  # a nucleic acid Rhea writes with its length
TEMPLATE = {'DNA': re.compile(r'DNA|primer|template|duplex|oligo\(?d[ACGTU]|poly\(?d[ACGTU]|\bd[AT]\b'),
            'RNA': re.compile(r'RNA|poly\(?r[ACGU]|oligo\(?r[ACGU]|transcript')}
_class_q = {}


def class_query(smiles):
    """An RDKit query of a class participant's drawing (Rhea's, with '*' for the open part), neutralized like a stored
    structure, each '*' any atom; None if it cannot be read. Rhea draws no class participant as an imidic acid; the
    member's structure is drawn with its amides as amides (_mol). Every drawn atom carries what the drawing gives it and
    nothing more (its degree is the drawing's; only a '*' stands for more): a plain pattern took CTP, with its 2'-hydroxyl,
    for 'a 2'-deoxyribonucleoside 5'-triphosphate', and gave 74 ribonucleotide records of DNA polymerases the dNTP reaction
    (20519499's rCTP, found 24 Dec 2026)."""
    if smiles not in _class_q:
        q = None
        try:
            from rdkit import Chem
            from rdkit.Chem.MolStandardize import rdMolStandardize
            m = Chem.MolFromSmiles(smiles)
            if m is not None:
                m = rdMolStandardize.Uncharger().uncharge(m)
                prm = Chem.AdjustQueryParameters.NoAdjustments()
                prm.makeDummiesQueries = True
                prm.adjustDegree = True
                prm.adjustDegreeFlags = Chem.ADJUST_IGNOREDUMMIES
                q = Chem.AdjustQueryProperties(m, prm)
        except Exception:
            q = None
        _class_q[smiles] = q
    return _class_q[smiles]


def in_class(p, w):
    """The record's structure is a member of a class participant (a drawing with '*' that it holds)."""
    if not p['smiles'] or '*' not in p['smiles'] or not w.get('smiles'):
        return False
    q, m = class_query(p['smiles']), _mol(w['smiles'])
    return q is not None and m is not None and m.HasSubstructMatch(q)


def names_polymer(name, p):
    """A printed cosubstrate names Rhea's nucleic acid participant (DNA(n), RNA(n)): a primer, template, duplex or
    oligonucleotide of that acid."""
    m = POLYMER.match(p['name'])
    return bool(m) and bool(TEMPLATE[m.group(1)].search(name))


def determined(side, other):
    """Every participant of a side is one compound (a drawing with no '*'), or a nucleic acid whose shorter form is on the
    other side (DNA(n) -> DNA(n+1)): no class is written as a product."""
    acids = {POLYMER.match(p['name']).group(1) for p in other if POLYMER.match(p['name'])}
    return all((p['smiles'] and '*' not in p['smiles']) or (POLYMER.match(p['name']) and POLYMER.match(p['name']).group(1) in acids)
               for p in side)


def class_find(w, t, cos, paper, acc, ecs):
    """The last route of a record whose substrate no reaction holds as itself: the one Rhea reaction of its enzyme with
    a class participant its structure belongs to ('a 2'-deoxyribonucleoside 5'-triphosphate' for dCTP), every cosubstrate
    compound (or its DNA or RNA template) on that side, and a fully drawn other side (determined()): the products are
    then those of every member. None when none or several fit."""
    routes = []
    if acc and t['uniprot'].get(acc):
        routes.append(('uniprot', f'UniProt {acc}', t['uniprot'][acc]))
    ec_r = set().union(*(t['ec'].get(e, set()) for e in now_ecs(ecs, t))) if ecs else set()
    if ec_r:
        routes.append(('ec', ec_label(ecs, t), ec_r))
    for route, label, rids in routes:
        hits = []
        for rid in sorted(rids, key=int):
            sd = t['reactions'].get(rid)
            if not sd:
                continue
            on = [i for i in (0, 1) if any(in_class(p, w) for p in sd[i])]
            if len(on) != 1:
                continue
            i = on[0]
            if any(is_substrate(p, w, t) for x in sd for p in x):
                continue  # the substrate drawn itself: the specific routes decided
            if any(not any(names_participant(n, p, t, paper) or names_polymer(n, p) for n in alts for p in sd[i])
                   for alts in needed(cos, sd)):
                continue
            if not determined(sd[1 - i], sd[i]):
                continue
            hits.append((rid, i))
        if not hits:
            continue
        if len(hits) > 1 or partial_activity(w):
            return None
        ((rid, i),) = hits
        cls = next(p['name'] for p in t['reactions'][rid][i] if in_class(p, w))
        left, right = t['reactions'][rid][i], t['reactions'][rid][1 - i]
        return {'products': product_list(right), 'reaction': f'{side_text(left)} → {side_text(right)}', 'products_source': 'rhea',
                'rhea_id': f'RHEA:{rid}', 'rhea_found_by': route, 'brenda_ec': '', 'brenda_found_by': '', 'products_reason': '',
                'products_how': f"Rhea {rid} through {label}: the substrate's structure is a member of its class participant "
                                f"{cls!r}" + (f"; cosubstrate {w.get('cosubstrate')!r} on that side" if cos else '')
                                + '; products: the other side, fully drawn'}
    return None


def carrier_find(w, t, cos, paper, acc, ecs):
    """A macromolecule substrate (a tRNA, cytochrome c, ferredoxin): the one Rhea reaction of its enzyme with a protein or
    polymer participant its printed name names (names_participant's carrier rule: 'tRNACys' is tRNA(Cys)) on one side,
    and every cosubstrate compound on that side. None when none or several fit."""
    name = str(w.get('substrate_full_name') or w.get('substrate_name') or '').strip()
    routes = []
    if acc and t['uniprot'].get(acc):
        routes.append(('uniprot', f'UniProt {acc}', t['uniprot'][acc]))
    ec_r = set().union(*(t['ec'].get(e, set()) for e in now_ecs(ecs, t))) if ecs else set()
    if ec_r:
        routes.append(('ec', ec_label(ecs, t), ec_r))
    for route, label, rids in routes:
        hits = []
        for rid in sorted(rids, key=int):
            sd = t['reactions'].get(rid)
            if not sd:
                continue
            on = [i for i in (0, 1) if any(not p['smiles'] and names_participant(name, p, t, paper) for p in sd[i])]
            if len(on) != 1:
                continue
            i = on[0]
            if any(not any(names_participant(n, p, t, paper) for n in alts for p in sd[i]) for alts in needed(cos, sd)):
                continue
            hits.append((rid, i))
        if not hits:
            continue
        if len(hits) > 1 or partial_activity(w):
            return None
        ((rid, i),) = hits
        left, right = t['reactions'][rid][i], t['reactions'][rid][1 - i]
        return {'products': product_list(right), 'reaction': f'{side_text(left)} → {side_text(right)}', 'products_source': 'rhea',
                'rhea_id': f'RHEA:{rid}', 'rhea_found_by': route, 'brenda_ec': '', 'brenda_found_by': '', 'products_reason': '',
                'products_how': f"Rhea {rid} through {label}: the substrate, a macromolecule, is its participant by name "
                                f"({name!r})" + (f"; cosubstrate {w.get('cosubstrate')!r} on that side" if cos else '')
                                + '; products: the other side'}
    return None


# ---------- the products ----------

def partial_activity(w):
    """The words in a record's printed location or the assay parts of its conditions that say it measured a partial
    activity of its enzyme (PARTIAL), or ''."""
    places = [(e or {}).get('location') or '' for e in (w.get('evidence') or {}).values()]
    places += [x for x in re.split(r';\s*', w.get('conditions') or '') if x.strip() and not AUXILIARY.search(x)]
    return next((m.group(0) for x in places for m in [PARTIAL.search(x)] if m), '')


# The direction a keto-enol tautomerase assay follows, as a record's own text may name it: 'ketonization' makes the enol
# into the keto form, 'enolization' the reverse
TAUTOMERIZATION = re.compile(r'\b(keton|enol)i[sz]ation\b', re.I)
_enol = []


def enols(smiles):
    """The enol groups (C=C-OH, no aromatic bond) of a structure's stored form, or None when it cannot be read."""
    from rdkit import Chem
    if not _enol:
        _enol.append(Chem.MolFromSmarts('[CX3;!a]=[CX3;!a]-[OX2H1]'))
    m = _mol(smiles) if smiles else None
    return len(m.GetSubstructMatches(_enol[0])) if m is not None else None


def against_assay(w, out):
    """The word of the record's own text (its printed location or conditions) that the reaction found for it runs against:
    a keto-enol tautomerization whose one product is the substrate's tautomer (structures.tautomer_key) with more enol
    groups where the record says ketonization, fewer where it says enolization; '' otherwise. 11439086's
    p-hydroxyphenylpyruvate, drawn as the keto acid and measured by its ketonization, took BRENDA's keto -> enol entry. A
    BRENDA product ChEBI does not draw is compared by OPSIN's reading of its name."""
    import structures
    places = [(e or {}).get('location') or '' for e in (w.get('evidence') or {}).values()] + [w.get('conditions') or '']
    said = {m.group(1).lower() for x in places for m in TAUTOMERIZATION.finditer(x)}
    made = [p for p in out['products'] if p.get('chebi') not in HYDRON and PLACE.sub('', p['name']) not in ('H+', 'H(+)')]
    if len(said) != 1 or len(made) != 1 or not w.get('smiles'):
        return ''
    smi = made[0].get('smiles') or (_OPSIN.get(asked(made[0]['name']), '') if out.get('products_source') == 'brenda' else '')
    key = structures.tautomer_key(w['smiles'])
    if not smi or not key or structures.tautomer_key(smi) != key:
        return ''
    a, b, word = enols(w['smiles']), enols(smi), said.pop()
    if a is None or b is None or not ((word == 'keton' and b > a) or (word == 'enol' and b < a)):
        return ''
    return f'{word}ization'


NONE_FIELDS = {'products': [], 'reaction': '', 'products_source': '', 'rhea_id': '', 'rhea_found_by': '', 'brenda_ec': '',
               'brenda_found_by': '', 'sabio_entry': '', 'sabio_found_by': '', 'products_reason': '', 'products_how': ''}


def none(reason, how):
    return {**NONE_FIELDS, 'products': [], 'products_reason': reason, 'products_how': how}


def fields(got):
    """A result as find() gives it, NONE_FIELDS alone: without 'left', the substrate's side drawn as the products are, which
    same_result compares."""
    return {k: got.get(k, v) for k, v in NONE_FIELDS.items()}


def side_text(side):
    return ' + '.join((f"{p['count']} " if p['count'] != 1 else '') + p['name'] for p in side)


# BRENDA's and SABIO-RK's names whose ChEBI or SABIO-RK compound is another one than their equations mean, in lower case,
# with the name ChEBI has the right one under, or '' (22 Dec 2026, from reading the equations that did not balance and
# the products of the export and the site whose ChEBI ID is a class)
MISDRAWN = {
    'diglycine': 'glycylglycine', 'triglycine': 'glycylglycylglycine',  # ChEBI: iminodiacetate, nitrilotriacetate
    '4-nitroanilide': '4-nitroaniline',  # ChEBI: the class of its anilides
    'gal-beta-(1->3)-galnac': 'beta-D-galactosyl-(1->3)-N-acetyl-D-galactosamine',  # ChEBI: the group in a chain
    'sulfur': 'sulfur atom',  # Rhea's sulfur; ChEBI's 'Sulfur' is polysulfur, drawn S3
    'daidzein sulfate': '', 'd-ribose 5-diphosphate': '',  # ChEBI draws another skeleton, and ribitol 5-diphosphate
    'deoxyadenosylcobalamin': '',  # BRENDA's is made from dATP; ChEBI's is coenzyme B12, made from ATP
    'di-n-acetylchitotriose': '', 'd-aldonolactone': '',  # SABIO-RK's IDs: chitotriose's, D-glucono-1,5-lactone's
    'n-succinyl-d-valine': '',  # SABIO-RK draws the cyclic imide
    # 24 Dec 2026, from the balance labels of the reactions the new routes add
    '3-deoxy-d-fructose': '3-deoxyfructose',  # ChEBI lists the name under 3-deoxyglucosone too, SABIO-RK that ID first
    'gallotannin': '',  # a class; ChEBI gives the name to corilagin
    '(phosphate)2': 'diphosphate', '(phosphate)3': 'triphosphate',  # read as phosphate's charge, 'phosphate(3-)'
}


def own_compound(p, t):
    """A BRENDA or SABIO-RK participant (bpart, sabio_side) with the ChEBI ID and SMILES of the compound its name means, as
    a product is published; a copy, for entries are matched and grouped by the participant as it was:
    - a three-letter code ChEBI has as the residue in a chain ('Met', CHEBI:16044, drawn with '*') or not at all ('L-Met',
      'Ala') is the free amino acid, in its pH 7.3 form as 'Leu' and 'L-methionine' are;
    - a name in MISDRAWN is the compound listed there, or none;
    - a drawing in several pieces gives no SMILES (product_list would keep the largest piece: SABIO-RK draws 'Dopamine
      sulfate' as dopamine and sulfuric acid), unless the others are counter-ions or water (protonation_of)."""
    import structures
    acc, smi = p['chebi'], p['smiles']
    code = re.fullmatch(r'([DL]-)?([A-Z][a-z]{2})', p['name'])
    means = MISDRAWN.get(p['name'].lower())
    if code and code[2] in structures.AA3_NAME and ('*' in smi or not acc):
        means = (code[1] or 'L-') + structures.AA3_NAME[code[2]]
    if means is not None:
        acc, smi = name_compound(means, t) if means else ('', '')
    if '.' in smi and not protonation_of(smi, draw(smi)):
        smi = ''
    return {**p, 'chebi': acc, 'smiles': smi}


def product_list(side):
    out = []
    for p in side:
        smi = draw(p['smiles'])  # published as a substrate's structure is stored: amides as amides, lactims as oxo forms
        item = {'name': p['name'], 'chebi': p['chebi'], 'smiles': smi}
        if p['count'] != 1:
            item['count'] = p['count']
        out.append(item)
    return out


def match(rids, w, t, cos, paper):
    """The reactions in rids that hold the substrate on one side only and every cosubstrate compound on that side:
    (hits, misses), hits = [(rid, substrate side, how the substrate matched)], misses = Counter of reasons."""
    hits, misses = [], Counter()
    later = isinstance(cos, More)
    for rid in sorted(rids, key=int):
        sd = t['reactions'].get(rid)
        if not sd:
            continue
        where = [[is_substrate(p, w, t) for p in s] for s in sd]
        on = [i for i in (0, 1) if any(where[i])]
        if not on:
            continue
        if len(on) == 2:
            misses['substrate_on_both_sides'] += 1
            continue
        i = on[0]
        # in find()'s later looks a cosubstrate is never the participant that holds the substrate: carbonic anhydrase's
        # 'CO2; H2CO3' read CO2 by its name 'hydrogencarbonate' as the substrate itself
        side = [p for k, p in enumerate(sd[i]) if not (later and where[i][k])]
        if any(not any(names_participant(n, p, t, paper) for n in alts for p in side) for alts in needed(cos, sd)):
            misses['cosubstrate_not_in_reaction'] += 1
            continue
        hits.append((rid, i, next(x for x in where[i] if x)))
    return hits, misses


# Rhea reactions that are not what a record's enzyme does, or say it less exactly than its paper's BRENDA entry, though its
# EC number or its UniProt entry lists them, or its paper's SABIO-RK entry names them (sabio_rhea): never the answer for
# that paper's records (by PMID), or that UniProt entry's, under that EC number (2026-12-22). A list, not a rule: whether a
# paper's own BRENDA entry should come before Rhea's reaction is the owner's call.
_PKS_CHS = ("chalcone synthase's reaction (EC 2.3.1.74), of the raspberry polyketide synthase's UniProt entry; the record is of "
            "benzalacetone synthase activity")
WRONG_RHEA = {  # (PMID or UniProt accession, EC number, Rhea ID): why
    ('36305861', '2.3.1.99', '15021'): "bamboo's HQT makes only the 3-O esters of quinate (its title, its Figure 1), as its "
                                       "BRENDA entries write it; this reaction makes the 4-O ester",
    ('Q9AU11', '2.3.1.212', '11128'): _PKS_CHS,
    ('B0LDU5', '2.3.1.212', '11128'): _PKS_CHS,
    ('26395841', '2.3.1.215', '35411'): "not wrong but vaguer: it names a class, 'an anthocyanidin 3-O-beta-D-glucoside', where "
                                        "the paper's BRENDA entry names malvidin's",
    ('10320345', '1.2.1.95', '12304'): "aminoadipate-semialdehyde dehydrogenase's (EC 1.2.1.31), without ATP, which the paper's "
                                       "SABIO-RK entry names: yeast's Lys2 reduces aminoadipate with ATP, as Rhea's reaction of "
                                       "this EC number and the paper's BRENDA entry write it",
    **{('11042211', ec, '21636'): "the 4-O-glucoside of 4-coumarate, another enzyme's product (EC 2.4.1.126): this paper's UGT84A "
                                  "enzymes make the glucose esters of the hydroxycinnamic acids (1-O-coumaroylglucose), and only its "
                                  "UGT72E2 and UGT72E3 the 4-O-glucosides (the paper check of 24 Dec)"
       for ec in ('2.4.1.177', '2.4.1.120')},
    ('O82832', '2.5.1.90', '27798'): "octaprenyl diphosphate synthase's, the number this UniProt entry carries: DdsA of Gluconobacter "
                                     "suboxydans is the decaprenyl diphosphate synthase (9692900's title; its BRENDA entry, under EC "
                                     "2.5.1.91, writes seven isopentenyl diphosphate and all-trans-decaprenyl diphosphate)",
    ('A9KSL6', '2.4.1.230', '11176'): "kojibiose phosphorylase's, the number this UniProt entry carries: Cphy_3314 makes alpha-1,3-"
                                      "oligoglucans from beta-D-glucose 1-phosphate (NPC12AF920's abstract: 'a novel inverting "
                                      "phosphorylase that catalyzes reversible phosphorolysis of alpha-1,3-oligoglucans'; BRENDA files "
                                      "the paper under EC 2.4.1.334), no kojibiose",
    ('Q72EJ1', '1.17.1.9', '15985'): "the NAD+ enzyme's: this is the tungsten formate dehydrogenase FdhAB of Desulfovibrio (41787858), a "
                                     "periplasmic enzyme that does not use NAD(H). 1.2.1.2, the number its unreviewed UniProt entry "
                                     "carries, was once every formate dehydrogenase's and is now 1.17.1.9",
}


def wrong_rhea(w, acc, ecs):
    """The Rhea reactions WRONG_RHEA lists for a record's paper or UniProt entry under one of its EC numbers."""
    return {rid for who, ec, rid in WRONG_RHEA if ec in ecs and who in (acc, str(w.get('pubmed_id') or ''))}


def rhea_find(w, t, cos, paper, acc, ecs):
    """The Rhea part of find(): products from the one Rhea reaction of the record's UniProt entry, else of its EC
    number(s), or none with the reason."""
    routes = []
    if acc and t['uniprot'].get(acc):
        routes.append(('uniprot', f'UniProt {acc}', t['uniprot'][acc]))
    look = now_ecs(ecs, t)  # an old EC number's reactions are under the numbers it is now
    ec_r = set().union(*(t['ec'].get(e, set()) for e in look)) if look else set()
    if ec_r:
        routes.append(('ec', ec_label(ecs, t), ec_r))
    if not routes:
        return none('no_rhea_reaction', 'no Rhea reaction for ' + ' or '.join(
            x for x in (f'UniProt {acc}' if acc else '', ec_label(ecs, t) if ecs else '') if x))
    misses, wrong, aside = Counter(), wrong_rhea(w, acc, look), ''
    for route, label, rids in routes:
        hits, miss = match(rids, w, t, cos, paper)
        misses.update(miss)
        if not hits:
            continue
        if len(hits) == 1 and hits[0][0] in wrong:  # not this enzyme's, so not the answer (one of several stays one of them)
            aside = f' but {hits[0][0]}, not its own (WRONG_RHEA)'
            continue
        if len(hits) > 1:  # one reaction or none: two that hold the substrate leave its products (or, with the same
            # products, its stereo: D- and L-glyceraldehyde to glycerol) to a choice the record does not make
            ids = ', '.join(f'RHEA:{rid}' for rid, _, _ in hits[:6]) + (' ...' if len(hits) > 6 else '')
            return none('several_reactions', f'{len(hits)} reactions of {label} hold the substrate ({ids})')
        ((rid, i, sub),) = hits
        said = partial_activity(w)
        if said:
            return none('partial_reaction', f'the record measured a partial activity ("{said}"); Rhea {rid} through {label} '
                                            'is the whole reaction')
        left, right = t['reactions'][rid][i], t['reactions'][rid][1 - i]
        if route == 'ec' and not any(rid in t['ec'].get(e, ()) for e in ecs):  # the number that gave it, of an old one's
            label += ', under EC ' + ', '.join(e for e in look if rid in t['ec'].get(e, ()))
        return {'products': product_list(right), 'reaction': f'{side_text(left)} → {side_text(right)}',
                'products_source': 'rhea', 'rhea_id': f'RHEA:{rid}', 'rhea_found_by': route, 'brenda_ec': '',
                'brenda_found_by': '', 'products_reason': '', 'unnamed': unnamed(left, lambda p: is_substrate(p, w, t) or any(
                    names_participant(n, p, t, paper) for alts in cos for n in alts), t),
                'products_how': f"Rhea {rid} through {label}: the substrate is a participant ({sub}) on the "
                                f"{'left' if i == 0 else 'right'} side" + (
                                    f"; cosubstrate {w.get('cosubstrate')!r} on that side" if cos else '')
                                + '; products: the other side'}
    labels = ' / '.join(label for _, label, _ in routes)
    if misses['cosubstrate_not_in_reaction']:
        return none('cosubstrate_not_in_reaction', f"the reactions of {labels} that hold the substrate do not hold "
                                                    f"the cosubstrate {w.get('cosubstrate')!r}")
    if misses['substrate_on_both_sides']:
        return none('substrate_on_both_sides', f'the substrate is on both sides of the reactions of {labels} that hold it')
    return none('substrate_not_in_reactions', f"the substrate is in none of the {sum(len(r) for _, _, r in routes)} Rhea "
                                               f"reactions of {labels}{aside}")


# BRENDA is asked when Rhea gives no products for one of these reasons; a record Rhea finds on both sides of its
# reactions, or with a partial activity, stays without.
BRENDA_AFTER = ('no_rhea_reaction', 'substrate_not_in_reactions', 'cosubstrate_not_in_reaction', 'several_reactions')


# 7. A hydrolase's test substrate (the owner, 2026-12-19: "Add the rule", after a blind paper check found the cut right
# in all 23 records it judged). Each group as SMARTS whose atom map 1 is the O or N that joins it to the rest.
RELEASE_AFTER = ('no_rhea_reaction', 'substrate_not_in_reactions')
WATER = re.compile(r'^\s*(?:H2O|H_2O|water)\s*$', re.I)
RELEASED_GROUPS = (('4-nitrophenyl', '[$([N+](=O)[O-]),$(N(=O)=O)]-c1ccc(-[OX2,NX3;!R:1])cc1'),
                   ('2-nitrophenyl', '[$([N+](=O)[O-]),$(N(=O)=O)]-c1ccccc1-[OX2,NX3;!R:1]'),
                   ('4-methylcoumarin-7-yl', 'Cc1cc(=O)oc2cc(-[OX2,NX3;!R:1])ccc12'),
                   ('1-naphthyl', 'c1ccc2c(-[OX2,NX3;!R:1])cccc2c1'), ('2-naphthyl', 'c1ccc2cc(-[OX2,NX3;!R:1])ccc2c1'))
# the free group by its own name with Rhea's ChEBI form (ChEBI calls 7-amino-4-methylcoumarin 'coumarin 120')
RELEASED_NAMES = {'Oc1ccc([N+](=O)[O-])cc1': ('4-nitrophenol', 'CHEBI:57917'),
                  'Nc1ccc([N+](=O)[O-])cc1': ('4-nitroaniline', 'CHEBI:17064'),
                  'Oc1ccccc1[N+](=O)[O-]': ('2-nitrophenol', 'CHEBI:57703'),
                  'Cc1cc(=O)oc2cc(N)ccc12': ('7-amino-4-methylcoumarin', 'CHEBI:51771'),
                  'Cc1cc(=O)oc2cc(O)ccc12': ('4-methylumbelliferone', 'CHEBI:17224'),
                  'Oc1cccc2ccccc12': ('1-naphthol', 'CHEBI:10319'), 'Oc1ccc2ccccc2c1': ('2-naphthol', 'CHEBI:10432'),
                  'Nc1cccc2ccccc12': ('1-naphthylamine', 'CHEBI:50450'), 'Nc1ccc2ccccc2c1': ('2-naphthylamine', 'CHEBI:27878')}
# the printed name less the group's token: 'Suc-Ala-Pro-Phe-NA' is Suc-Ala-Pro-Phe, 'ZLysONp' ZLys, '4-nitrophenyl
# butyrate' butyrate
RELEASED_TOKEN = re.compile(r'(?i)(?:[\s-]+(?:p-?NA|NA|[βb]-?NA|beta-?NA|2-?NNap|AMC|MCA|NHMec|pNP|p-?nitroanilide|'
                            r'4-nitroanilide|nitroanilide|7-amido-4-methylcoumarin|4-methyl-?coumaryl-7-amide)|-?(?:ONp|OpNP|pNA))$')
RELEASED_PREFIX = re.compile(r'(?i)^(?:4-nitrophenyl|p-nitrophenyl|p-?NP|2-nitrophenyl|o-nitrophenyl|o-?NP|'
                             r'4-methylumbelliferyl|4-?MU|MUF?|[12]-naphthyl|[βα]-naphthyl|alpha-naphthyl|beta-naphthyl)[\s-]+(?=\S)')
# (PMID, substrate) stored as the D form of a residue the name writes with no D, so L, as the earlier version drew them: not
# cut, since the drawing would name a D-amino acid (2026-12-22; that paper's Ala-, Leu- and Met- ones are drawn L). A list,
# not a rule: refusing the cut wherever an unprefixed residue is drawn D would also drop 19694615's Ac-DEVD-AMC and other
# peptides, whose product is named as printed. What needs fixing is the structures.
DRAWN_D = {('10978616', 'Lys-4-methylcoumaryl-7-amide'), ('10978616', 'Phe-4-methylcoumaryl-7-amide')}
# a polymer ChEBI draws as its repeating unit is not the product ('(1->4)-beta-D-mannan' for beta-D-mannopyranose, 'chitosan'
# for beta-D-glucosamine)
POLYMER_NAME = re.compile(r'(?i)\(\d->\d\)|\bpoly|(?:glyc|mann|gluc|xyl|gal|arabin|fruct|pect)an\b|chitin|chitosan|cellulose|starch|'
                     r'amylose|dextran|inulin|oligo')
CHEBI_KEYS = REF / 'chebi_inchikeys.tsv.gz'  # git-ignored like sources/ref; rebuilt when older than chebi_compact.tsv.gz
_released, _chebi_keys = None, None


def chebi_keys(path=None):
    """InChIKey -> [ChEBI accession] over ChEBI's drawn compounds (structures.chebi), from CHEBI_KEYS, built from
    chebi_compact.tsv.gz first when missing or older (about a minute)."""
    global _chebi_keys
    if _chebi_keys is not None and path is None:
        return _chebi_keys
    import gzip
    p = Path(path or CHEBI_KEYS)
    src = REF / 'chebi_compact.tsv.gz'
    if path is None and src.exists() and (not p.exists() or p.stat().st_mtime < src.stat().st_mtime):
        import structures
        from rdkit import Chem, RDLogger
        RDLogger.DisableLog('rdApp.*')
        tmp = p.with_name(p.name + '.part')
        with gzip.open(tmp, 'wt') as f:
            f.write('chebi\tinchikey\n')
            for acc, (_, _, smi) in structures.chebi()[0].items():
                m = Chem.MolFromSmiles(smi) if smi and '*' not in smi else None
                if m is None or m.GetNumHeavyAtoms() > 120:
                    continue
                try:
                    k = Chem.MolToInchiKey(m)
                except Exception:
                    k = ''
                if k:
                    f.write(f'{acc}\t{k}\n')
        tmp.replace(p)
    keys = defaultdict(list)
    if p.exists():
        with gzip.open(p, 'rt') as f:
            next(f)
            for line in f:
                acc, k = line.rstrip('\n').split('\t')[:2]
                keys[k].append(acc)
    if path is None:
        _chebi_keys = keys
    return keys


def released_patterns():
    """[(group, SMARTS)] and {InChIKey of the free group: (name, ChEBI ID)}, compiled once."""
    global _released
    if _released is None:
        from rdkit import Chem
        _released = ([(g, Chem.MolFromSmarts(s)) for g, s in RELEASED_GROUPS],
                     {Chem.MolToInchiKey(Chem.MolFromSmiles(s)): v for s, v in RELEASED_NAMES.items()})
    return _released


def released_bond(m, x, y):
    """What the bond from the group's O or N (x) joins on the other side (y): 'acyl' (an ester's or amide's carbonyl
    carbon), 'phosphoryl', 'sulfuryl' or 'glycosyl' (a sugar's anomeric carbon); None for anything else (an ether, an
    amine on anything but a carbonyl, a phosphorus that carries a hydrogen)."""
    from rdkit import Chem
    a = m.GetAtomWithIdx(y)
    sym = a.GetSymbol()
    if sym == 'C' and any(b.GetBondType() == Chem.BondType.DOUBLE and b.GetOtherAtom(a).GetSymbol() in 'OS'
                          for b in a.GetBonds()):
        return 'acyl'
    if m.GetAtomWithIdx(x).GetSymbol() != 'O':
        return None
    if sym == 'P' and a.GetTotalNumHs():  # an H-phosphonate ester: ChEBI files one under 'p-nitrophenyl phenyl phosphonate'
        return None  # (CHEBI:91050), and its cut gave records of the phenylphosphonate monoester 'phenyl hydrogen phosphonate'
    if sym in ('P', 'S'):
        return {'P': 'phosphoryl', 'S': 'sulfuryl'}[sym]
    if sym == 'C' and a.IsInRing() and not a.GetIsAromatic() and any(
            n.GetSymbol() == 'O' and n.IsInRing() and n.GetIdx() != x for n in a.GetNeighbors()):
        return 'glycosyl'
    return None


def released_cut(m, x, y):
    """(free group SMILES, rest SMILES) once water cuts the group off at x, its O or N, which y holds; or None. An O is cut
    from the group's own carbon, which takes the new OH, and stays on y as y's OH: the same two compounds as with the bond
    x-y cut, and y, a sugar's anomeric carbon, keeps every bond it has and so its configuration. With the bond x-y taken
    off and a new one put on, the centre came out inverted for about half of all drawings (RDKit reads a centre by the
    order of its atom's bonds, and the new bond is the last): 2-naphthyl beta-D-galactoside gave alpha-D-galactose,
    4-nitrophenyl beta-L-fucoside alpha-L-fucose (23 Dec 2026). An N stays with its group (an anilide gives the aniline),
    and y, a carbonyl carbon, takes the OH."""
    from rdkit import Chem
    rw = Chem.RWMol(m)
    a, b = x, y  # the bond to cut, b the end that takes the OH
    if m.GetAtomWithIdx(x).GetSymbol() == 'O':
        own = [n.GetIdx() for n in m.GetAtomWithIdx(x).GetNeighbors() if n.GetIdx() != y]
        if len(own) != 1:
            return None
        b = own[0]
    rw.RemoveBond(a, b)
    o = rw.AddAtom(Chem.Atom(8))
    rw.AddBond(b, o, Chem.BondType.SINGLE)
    for i in (a, b, o):
        rw.GetAtomWithIdx(i).SetNoImplicit(False)
        rw.GetAtomWithIdx(i).SetNumExplicitHs(0)
    try:
        mol = rw.GetMol()
        Chem.SanitizeMol(mol)
    except Exception:
        return None
    frags = Chem.GetMolFrags(mol, asMols=False, sanitizeFrags=False)
    if len(frags) != 2:
        return None
    rest = next(f for f in frags if y in f)
    side = next(f for f in frags if y not in f)
    pair = [Chem.MolFromSmiles(Chem.MolFragmentToSmiles(mol, f, canonical=True)) for f in (side, rest)]
    return None if None in pair else tuple(Chem.MolToSmiles(p) for p in pair)


# the anomer a name states for a sugar ('pNP-beta-Glc', '4-nitrophenyl alpha-D-xylopyranoside', 'N-acetyl-beta-D-glucosamine'):
# alpha or beta before the sugar's name, its D or L and an N-acetyl between or not; 'beta-naphthyl' is the group, no anomer
ANOMER = re.compile(r'(?<![a-z])(alpha|beta)-?(?:[dl]-)?(?=(?:n-acetyl-?)?(?:glc|gal|man|fuc|xyl|ara|rha|rib|fru|gluc|lyx))')


def anomers(name):
    """The anomers a name states for a sugar: {'alpha'}, {'beta'}, both, or none."""
    import structures
    return {m.group(1) for m in ANOMER.finditer(structures.greek(str(name or '')).lower())}


def released_name(smi, w, bond, t, keys):
    """(name, ChEBI ID, how) of the rest: Rhea's name of its ChEBI entry (by InChIKey, as its pH 7.3 form), else
    ChEBI's own name of that entry (no polymer), else the printed substrate name less the group's token; ('', '', '')
    when none gives one."""
    k = inchikey(smi)
    info = chebi_names()[0]
    accs = [a for a in keys.get(k, []) if a in info and not POLYMER_NAME.search(info[a][1])]
    if accs:
        best = max(accs, key=lambda a: (info[a][0], -int(a.split(':')[1])))
        acc = t['ph'].get(best, best)
        if t['rname'].get(acc):
            return t['rname'][acc], acc, 'Rhea name'
        return info[best][1], best, 'ChEBI name'
    for name in (w.get('substrate_name') or '', w.get('substrate_full_name') or ''):
        n = name.strip()
        if bond == 'acyl' and RELEASED_TOKEN.search(n):
            r = RELEASED_TOKEN.sub('', n).strip(' -')
            if r and r != n:
                return r, '', 'printed name'
        if RELEASED_PREFIX.match(n):
            r = RELEASED_PREFIX.sub('', n).strip()
            r = re.sub(r'oside$', 'ose', r) if bond == 'glycosyl' else r
            if r and r != n:
                return r, '', 'printed name'
    return '', '', ''


ANY_EC = re.compile(r'(?<![\d.])\d+\.(?:[nB]?\d+|-)\.(?:[nB]?\d+|-)\.(?:[nB]?\d+|-)')  # full, partial ('3.4.21.-', '3.-.-.-') or provisional


def only_hydrolases(ec_number, t):
    """Every EC number of a record's field is a hydrolase's (class 3), a partial one ('3.4.21.-') and a provisional one
    ('3.4.22.n14') too, and so is each number an old one is now (now_ecs)."""
    ecs = now_ecs(ANY_EC.findall(ec_number or ''), t)
    return bool(ecs) and all(e.startswith('3.') for e in ecs)


def released_find(w, t, keys=None):
    """7. The products of a hydrolase's test substrate, cut by water at the bond to the group it releases, or None. The
    substrate is cut as products draws it (draw): an anilide or amide drawn as an imidic acid matches no group's pattern
    and has no acyl bond."""
    if not only_hydrolases(w.get('ec_number'), t) or not w.get('smiles'):
        return None
    if (w.get('cosubstrate') or '').strip() and not WATER.match(w['cosubstrate']):
        return None
    if (str(w.get('pubmed_id') or ''), w.get('substrate_name')) in DRAWN_D:
        return None
    from rdkit import Chem
    smi = draw(w['smiles'])
    m = Chem.MolFromSmiles(smi) if smi else None
    if m is None:
        return None
    if '.' in w['smiles'] and not protonation_of(w['smiles'], smi):
        return None  # a drawing in pieces that is no salt: the larger piece alone is not the substrate (Z-Phe-Arg-AMC drawn
        # as Arg-AMC beside Z-Phe was cut into L-arginine, 8576174, 1559982, 14621998; the stoichiometry review of 22 Dec)
    pats, names = released_patterns()
    found = set()
    for group, pat in pats:
        for match in m.GetSubstructMatches(pat):
            x = next((i for i, a in zip(match, pat.GetAtoms()) if a.GetAtomMapNum() == 1), None)
            if x is None:
                continue
            others = [n.GetIdx() for n in m.GetAtomWithIdx(x).GetNeighbors() if not n.GetIsAromatic()]
            if len(others) != 1:
                continue
            bond = released_bond(m, x, others[0])
            got = released_cut(m, x, others[0]) if bond else None
            if not got:
                continue
            if bond == 'glycosyl':
                r = Chem.MolFromSmiles(got[1])
                if r is None or r.GetRingInfo().NumRings() > 1 or sum(a.GetSymbol() == 'C' for a in r.GetAtoms()) > 7:
                    return None  # an oligosaccharide: an endo-acting enzyme may cut inside it
            found.add((group, bond) + got)
    if len({f[2:] for f in found}) != 1:  # no such bond, or bonds that give other products
        return None
    group, bond, free, rest = sorted(found)[0]
    gname, gchebi = names.get(inchikey(free), ('', ''))
    rname, rchebi, how = released_name(rest, w, bond, t, keys if keys is not None else chebi_keys())
    if not (gname and rname):
        return None
    if bond == 'glycosyl':
        # the sugar is drawn as the structure draws it, so a structure of the other anomer than the record's own name states
        # is not the record's compound (SABIO-RK draws its 'p-Nitrophenol alpha-D-xylopyranoside' as the beta-xyloside, and
        # a record so named, its structure looked up, showed beta-D-xylose: 24463512), nor is one that a lookup found with no
        # configuration at all for a name alone (SABIO-RK's flat 'p-Nitrophenol alpha-D-glucopyranoside' gave 'hexopyranose')
        said, made = anomers(w.get('substrate_name')) | anomers(w.get('substrate_full_name')), anomers(rname)
        if said and made and not said & made or w.get('looked_up') and '@' not in rest:
            return None
    label = (w.get('substrate_name') or w.get('substrate_full_name') or '').strip()
    return {'products': [{'name': rname, 'chebi': rchebi, 'smiles': rest}, {'name': gname, 'chebi': gchebi, 'smiles': free}],
            'reaction': f'{label} + H2O → {rname} + {gname}', 'products_source': 'structure', 'rhea_id': '',
            'rhea_found_by': '', 'brenda_ec': '', 'brenda_found_by': '', 'products_reason': '',
            'products_how': f"a hydrolase's test substrate: its {group} group, joined by a {bond} bond, cut off by water "
                            f"(both products drawn from the substrate's structure; the rest named by its {how})"}


# ---------- SABIO-RK ----------

# 8. SABIO-RK's entries for the record's own paper (the owner, 2026-12-20: its reactions go in under SABIO-RK's own
# terms, not CC BY 4.0: SABIO-RK grants a non-exclusive, non-transferable licence for non-commercial use only,
# https://sabiork.h-its.org/ui/terms; the site names SABIO-RK beside each such reaction and says its terms apply).
SABIO_ENTRIES = ROOT / 'sources' / 'sabio_rk_entries.jsonl.gz'  # git-ignored; tools/sabio_values.py downloads it
SABIO_COMPOUNDS = REF / 'sabio_compounds.tsv.gz'  # tools/ref_structures.py builds it from the entries
SABIO_ENTRY_URL = 'https://sabiork.h-its.org/ui/search?q=EntryID:{}'  # opens that one entry (the site links it)
SABIO_AFTER = BRENDA_AFTER + ('no_ec_or_uniprot',)
SABIO_RHEA = 'RheaReactionID'  # the key of an entry's links to Rhea (external_links.reaction): a reaction's four Rhea IDs
RHEA_BY_SABIO = 'sabio'  # rhea_found_by of a Rhea reaction that the SABIO-RK entries of the record's own paper name (sabio_rhea)
WHOLE = re.compile(r'^[1-9]\d*(?:\.0+)?$')  # a whole-number count: never 'n', 'n+1', '0.5' or '0'
# the EC numbers of SABIO-RK's field: '1.1.1.27', a provisional '3.4.22.n14', a partial '1.1.1' or a class digit '3',
# each of a 'Complex 1.1.1.8/3.1.3.21' (a model's lumped step)
SABIO_EC = re.compile(r'\d+(?:\.n?\d+){0,3}')
# A SABIO-RK compound read as another of its compounds (2026-12-22): its 'TDP' (21231) is drawn and annotated as
# ribothymidine's 5-methyl-UDP (ChEBI's 'TDP', CHEBI:61377), while each of its 21 entries pairs it with dTTP (1679),
# thymidine, dTMP or dTDP-glucose: thymidine's dTDP, its compound 1333, as BRENDA's TDP is read (asked). Its 'TMP'
# (1698), thiamine monophosphate, stays: some of its entries are thiamine's (sabio_chebis).
SABIO_READ = {'21231': '1333'}
# SABIO-RK's lines that are not what their paper's enzyme does, by (PMID, SABIO-RK's reaction ID), never read in, as
# WRONG_BRENDA's are not (23 Dec 2026): SABIO-RK files each entry under one of its own reactions, and these stand under
# one their paper did not measure: another enzyme's of the same substrate, or that of another compound. Found by reading
# every reaction that sabio_rhea would show as Rhea's against the record's EC number and BRENDA's entries of it;
# 1554355's line has the slip of 10833462's.
_L_GLYCERATE = ("D-glycerate, the product of hydroxypyruvate reductase (EC 1.1.1.81): L-lactate dehydrogenase makes "
                "L-glycerate of 3-hydroxypyruvate, as it makes L-lactate of pyruvate")
_THREE_OXO = ("the 7-oxo product of 7alpha-hydroxysteroid dehydrogenase: a 3alpha-hydroxysteroid dehydrogenase oxidizes the "
              "3alpha-hydroxyl, as BRENDA's entry of 10833462 and 1554355's own lines of cholate and deoxycholate write it")
_SEVENTEEN = ("another enzyme's line of the same steroid: this 17beta-hydroxysteroid dehydrogenase oxidizes the 17beta-hydroxyl and "
              "reduces the 17-ketone, as the paper's testosterone and androsterone entries and BRENDA's entry of "
              "5alpha-dihydrotestosterone write it (")
WRONG_SABIO = {
    # found by the review of 23 Dec 2026, by the enzyme each reaction is filed under
    ('3276326', '10859'): _SEVENTEEN + "5beta-dihydrotestosterone to testosterone is the 5beta-reductase's, EC 1.3.1.3)",
    ('3276326', '11551'): _SEVENTEEN + "5alpha-dihydrotestosterone to testosterone is a 5alpha-reductase's)",
    ('3276326', '1918'): _SEVENTEEN + "androstenedione to dehydroepiandrosterone is the 3beta-dehydrogenase's, EC 1.1.1.145)",
    ('8304211', '100'): "dihydrofolate reductase's reaction (EC 1.5.1.3) for methylenetetrahydrofolate dehydrogenase, whose substrate is "
                        "the methylene form (EC 1.5.1.5; BRENDA's entry of the paper leaves the products unknown)",
    ('16614057', '148'): "pyruvate, water dikinase's reaction (EC 2.7.9.2) for pyruvate kinase, which takes ADP (EC 2.7.1.40)",
    ('16181493', '8707'): "gibberellin 3beta-dioxygenase's reaction (EC 1.14.11.15), written for the paper's 2beta-dioxygenase (EC "
                          "1.14.11.13) too; the records of the 3beta enzyme have it by their UniProt entry or EC number",
    ('7703235', '426'): _L_GLYCERATE,
    ('8251493', '426'): _L_GLYCERATE,
    ('10833462', '2666'): _THREE_OXO,
    ('1554355', '9897'): _THREE_OXO,
    ('15748706', '1007'): "thiamine monophosphate written for the TMP of thymidylate kinase, thymidine monophosphate",
    **{(pm, rx): "proline oxidized to 2-oxopentanoate and NH3, the template of a primary amino acid, as BRENDA writes it too "
                 "(WRONG_BRENDA, _PROLINE): the product is 1-pyrroline-2-carboxylate"
       for rx, pms in (('6499', ('11754736', '12354107', '15694590', '1670580', '16751595', '17573175', '7989339')),
                       ('10070', ('16233628', '2044840'))) for pm in pms},
    ('17449626', '3641'): "citraconate hydrated to (R)-citramalate alone: the paper's enzyme makes mostly beta-methylmalate of it, "
                          "which its coupled assay measures (the paper check of 24 Dec); a citramalate record has Rhea's reaction",
    ('15051720', '3625'): "protoporphyrin written for the deuteroporphyrin IX its magnesium chelatase was measured with, as "
                          "BRENDA's entry of the paper writes it (the paper check of 22 Dec)",
}

# The sweep of 24 Dec 2026: every reaction that day's build newly showed was read against its record's own fields, and each
# one flagged was judged from its paper by a checker on claude-opus-5-5 (work/reaction_papercheck_20261224b/). These are the
# sources' own lines that name a product the substrate cannot give, or another bond or position than the paper measured.
WRONG_BRENDA.update({
    **{('1.2.4.1', f'{acid} + oxidized 2,6-dichlorophenolindophenol = {aldehyde} + CO2 + reduced 2,6-dichlorophenolindophenol'):
       "an aldehyde written as the product of a decarboxylation that reduces the dye: it is oxidative, and the product is the "
       "acid, as the paper says ('decarboxylation of alpha-ketobutyrate into propionate', NP6E56CB39)"
       for acid, aldehyde in (('2-oxobutanoate', 'propanal'), ('2-oxovalerate', 'butanal'))},
    ('3.2.1.49', '4-nitrophenyl alpha-N-acetylgalactosaminide + H2O = 2-nitrophenol + alpha-N-acetylgalactosamine'):
        "2-nitrophenol written for the group a 4-nitrophenyl glycoside releases (34826537)",
    ('3.4.11.6', '[Arg0]-Met-enkephalin + H2O = Met-enkephalin + de-[Tyr]-Met-enkephalin'):
        "two successive cuts written as one: aminopeptidase B takes the arginine off, giving Met-enkephalin; de-Tyr-Met-"
        "enkephalin comes from Met-enkephalin in a second step (26352190's entry; 24412328 measures the steps apart)",
    ('3.2.1.81', 'neoagarododecaose + H2O = neoagarohexaose + neoagarotetraose + neoagarooctaose'):
        "alternative products written as one reaction, 18 sugar units from a 12-unit substrate (16957270's entry; 17166842's "
        "agarase cuts DP12 into DP8 and DP4 only)",
    ('3.4.21.2', 'benzyloxycarbonyl-L-Leu-Gly-amide + H2O = benzyloxycarbonyl-L-Leu-Gly + NH3'):
        "the C-terminal amide written as the bond cut: chymotrypsin C cuts the Leu-Gly bond, and the paper measured the glycine "
        "amide released (14253410)",
    ('1.4.3.22', 'cystamine + H2O + O2 = 2-mercaptoethanal + H2O2 + NH3'):
        "cysteamine's aldehyde written for cystamine's: the disulfide keeps its other half, and carbon, nitrogen and sulfur do "
        "not balance (NPC161F2FA)",
    ('1.4.3.22', '3-hydroxycadaverine + H2O + O2 = 3-hydroxy-4-aminopentanal + H2O2 + NH3'):
        "a locant slip: oxidizing one end of 1,5-diaminopentan-3-ol leaves 5-amino-3-hydroxypentanal (NPC161F2FA)",
    ('3.4.11.18', 'Met-S-Gly-Phe + H2O = Met + Gly-Phe'):
        "Gly-Phe written for the thiol a thiopeptolide releases: the sulfur stands where glycine's nitrogen would, and the assay "
        "reads that thiol (12849997)",
    ('1.3.1.32', '3-fluoromaleylacetate + NADH = 2-fluoro-3-oxohexanedioic acid + NAD+'):
        "the 5-fluoro substrate's product written for the 3-fluoro one, which keeps its fluorine next to the keto group "
        "(7814320)",
    ('3.6.1.9', "3-aminopyridine 1,N6-ethenoadenine dinucleotide + H2O = 3-aminopyridine riboside + N6-etheneadenosine 5'-phosphate"):
        "a riboside written for the mononucleotide: the pyrophosphatase cuts a dinucleotide into two 5'-mononucleotides "
        "(3009442)",
    # the paper numbers the ring from the side chain: 2-bromo-L-tyrosine is made from, and gives, m-bromophenol
    **{('4.1.99.2', eq): "the bromophenols of 2- and 3-bromo-L-tyrosine exchanged: bromine next to the side chain is meta to "
                         "the hydroxyl, so 2-bromo-L-tyrosine gives 3-bromophenol and 3-bromo-L-tyrosine 2-bromophenol (7262088)"
       for eq in ('2-bromo-L-Tyr + H2O = 2-bromophenol + pyruvate + NH3', '2-bromophenol + pyruvate + NH3 = 2-bromo-L-Tyr + H2O',
                  '3-bromo-L-Tyr + H2O = 3-bromophenol + pyruvate + NH3', '3-bromophenol + pyruvate + NH3 = 3-bromo-L-Tyr + H2O')},
})
WRONG_SABIO[('10028694', '3416')] = ("an alpha-galactosidase's cut of stachyose, raffinose + galactose, written for the paper's "
                                     "invertases, which take the fructose off")
# ... and the ones the sweep held doubtful, where the paper check then held them wrong
_FA = ("the furylacryloyl group written as what angiotensin-converting enzyme takes off: a peptidyl-dipeptidase releases the "
       "C-terminal dipeptide, FA-Phe + Gly-Gly from FA-Phe-Gly-Gly (12935891's four other tripeptides judged from the paper)")
_TWO_CUTS = ("two alternative single cuts written as a double cut with a free Ser-Pro: each molecule is cut at the Pro-X or at "
             "the Phe-Ser bond, one water each (20226173, 11284698)")
WRONG_BRENDA.update({
    ('3.4.22.36', "4-[[4'-(dimethylamino)phenyl]azo]-benzoic acid-YVADAPV-5-[(2'-aminoethyl)-amino]naphthalenesulfonic acid + H2O = "
                  "4-[[4'-(dimethylamino)phenyl]azo]-benzoic acid-YVADAPV + 5-[(2-aminoethyl)-amino]naphthalenesulfonic acid"):
        "the C-terminal EDANS amide written as the bond cut: caspase-1 cuts after the aspartate, YVAD|APV, which is what parts the "
        "quencher from the fluorophore (9054418)",
    **{('3.4.15.1', eq): _FA for eq in (
        '2-furylacryloyl-Phe-Gly-Gly + H2O = 2-furylacrylic acid + Phe-Gly-Gly',
        'N-(3-(2-furyl)acryloyl)-L-Phe-Gly-Gly + H2O = 2-furylacrylic acid + L-Phe-Gly-Gly',
        'N-(3-(2-furyl)acryloyl)-L-Phe-Phe-Arg + H2O = 2-furylacrylic acid + L-Phe-Phe-Arg',
        'N-(3-(2-furyl)acryloyl)-Phe-Ala-Ala + H2O = 2-furylacrylic acid + Phe-Ala-Ala',
        'N-(3-(2-furyl)acryloyl)-Phe-Ala-Gly + H2O = 2-furylacrylic acid + Phe-Ala-Gly',
        'N-(3-(2-furyl)acryloyl)-Phe-Ala-Lys + H2O = 2-furylacrylic acid + Phe-Ala-Lys',
        'N-(3-(2-furyl)acryloyl)-Phe-Ala-Pro + H2O = 2-furylacrylic acid + Phe-Ala-Pro',
        'N-(3-(2-furyl)acryloyl)-Phe-Gly-Gly + H2O = 2-furylacrylic acid + Phe-Gly-Gly',
        'N-(3-(2-furyl)acryloyl)-Phe-Phe-Arg + H2O = 2-furylacrylic acid + Phe-Phe-Arg',
        'N-[3-(2-furyl)acryloyl]-L-Phe-Gly-Gly + H2O = 2-furylacrylic acid + L-Phe-Gly-Gly')},
    ('1.1.99.13', 'D-glucose + 2,6-dichlorophenolindophenol = 2-dehydro-D-glucose + reduced 2,6-dichlorophenolindophenol'):
        "the 2-dehydro sugar written for glucoside 3-dehydrogenase, which needs the C-3 hydroxyl and makes 3-dehydro-D-glucose, as "
        "this EC number's other entry writes it (24585380)",
    ('1.1.1.422', '(S,R)-(+)-ephedrine + NAD+ = (R)-2-methylimino-1-phenylpropan-1-ol + NADH + H+'):
        "the imine of ephedrine dehydrogenase (EC 1.5.1.18) written for pseudoephedrine dehydrogenase, which oxidizes the "
        "hydroxyl to the ketone, (R)-methcathinone (31900306)",
    **{('3.4.24.15', f'Abz-GFSP{x}RQ-EDDnp + 2 H2O = Abz-Gly-Phe + Ser-Pro + {xxx}-Arg-Gln-EDDnp'): _TWO_CUTS
       for x, xxx in (('D', 'Asp'), ('E', 'Glu'), ('I', 'Ile'), ('L', 'Leu'))},
})
_sabio = None


def sabio(entries=None, compounds=None):
    """SABIO-RK's entries by paper, transport entries and WRONG_SABIO's lines left out: {'pm': PMID -> [entry], 'id': entry
    ID -> PMID}. An entry is {'id', 'ec', 'uniprot' (its proteins' accessions), 'reaction_id', 'equation', 'sides', 'rhea'
    (the Rhea IDs it names: SABIO_RHEA)}, a side its Substrate or Product species in the equation's order, each {'name',
    'count', 'cid', 'chebi' (SABIO-RK's ChEBI IDs for the compound, in its order), 'smiles' (its drawings with no '*')}.
    Read once; empty when the files are not there."""
    global _sabio
    if _sabio is not None and entries is None:
        return _sabio
    import gzip, json
    given = entries is not None
    entries, compounds = Path(entries or SABIO_ENTRIES), Path(compounds or SABIO_COMPOUNDS)
    comp = {}
    if compounds.exists():
        with gzip.open(compounds, 'rt') as f:
            next(f)
            for line in f:
                cid, name, _, smiles, chebi = (line.rstrip('\n').split('\t') + [''] * 5)[:5]
                comp[cid] = ([s for s in smiles.split() if '*' not in s],
                             [c if c.startswith('CHEBI:') else f'CHEBI:{c}' for c in chebi.split()])
        for cid, other in SABIO_READ.items():
            if other in comp:
                comp[cid] = comp[other]
    by_pm, by_id = defaultdict(list), {}
    if entries.exists():
        with gzip.open(entries, 'rt') as f:
            for line in f:
                e = json.loads(line)
                rx = e.get('reaction') or {}
                pm = str((e.get('publication') or {}).get('pubmed_id') or '').strip()
                if rx.get('is_transport') or not pm.isdigit() or (pm, str(rx.get('id') or '')) in WRONG_SABIO:
                    continue
                eq = str(rx.get('equation') or '')
                halves = (eq.split(' = ') + [''])[:2]
                sides = []
                for role, text in zip(('Substrate', 'Product'), halves):
                    side = []
                    for s in rx.get('species') or []:
                        c = s.get('compound') or {}
                        if s.get('role') != role or c.get('id') is None:
                            continue
                        v = str(s.get('stoch_value') or '1').strip()
                        smiles, chebi = comp.get(str(c['id']), ([], []))
                        side.append({'name': str(c.get('name') or '').strip(), 'count': int(float(v)) if WHOLE.match(v) else v,
                                     'cid': str(c['id']), 'chebi': chebi, 'smiles': smiles})
                    side.sort(key=lambda p: (text.find(p['name']) % (len(text) + 1)))
                    sides.append(side)
                ed = e.get('enzyme_description') or {}
                links = (e.get('external_links') or {}).get('reaction') or []
                item = {'id': str(e.get('id')), 'ec': str(ed.get('ec_number') or '').strip(),
                        'uniprot': {str(p.get('uniprot_id')).split('-')[0] for p in ed.get('proteins') or [] if p.get('uniprot_id')},
                        'reaction_id': str(rx.get('id') or ''), 'equation': eq, 'sides': sides,
                        'rhea': sorted({str(x.get('value')) for x in links if x.get('key') == SABIO_RHEA
                                        and str(x.get('value') or '').isdigit()}, key=int)}
                by_pm[pm].append(item)
                by_id[item['id']] = pm
    out = {'pm': by_pm, 'id': by_id}
    if not given or _sabio is None:
        _sabio = out
    return out


_sabio_groups, _sabio_chebis, _sabio_named = {}, {}, {}


_labelled = {}


def labelled(smiles):
    """A drawing with an isotope label ([13C], [2H])."""
    if smiles not in _labelled:
        m = _mol(smiles)
        _labelled[smiles] = m is not None and any(a.GetIsotope() for a in m.GetAtoms())
    return _labelled[smiles]


SIGNS = ((re.compile(r'\((?:±|\+/[-−]|\+[-−])\)'), 'rac'), (re.compile(r'\([-−–]\)'), 'minus'))  # norm keeps '+' only


def chebi_named(acc, name, own=False):
    """ChEBI names the entry acc as the printed name does: its name, or (own False) one of its synonyms, alike after
    structures.norm (an acid read as its anion, and the other way round). An optical sign counts: norm drops '-' and
    '±', which made ChEBI's '(-)-aristolochene' SABIO-RK's 'Aristolochene' (the fungal enzyme's is the (+) form)."""
    import structures
    info, _, names_of = chebi_names()
    signs = lambda x: SIGNS[1][0].sub(SIGNS[1][1], SIGNS[0][0].sub(SIGNS[0][1], x))
    acid = lambda x: structures.norm(re.sub(r'ic acid\b', 'ate', signs(x)))
    want = {acid(x) for x in spellings(name)}
    names = [(info.get(acc) or (0, '', ''))[1]] + ([] if own else list(names_of.get(acc, [])))
    return any(acid(x) in want for x in names if x)


def sabio_chebis(p):
    """SABIO-RK's ChEBI IDs for a participant that are the compound it draws and names. An ID ChEBI draws counts when its
    structure has the heavy atoms of SABIO-RK's drawing (structures.formula: a tautomer, a charge, a sugar's ring or open
    chain alike), unless it has the drawing's skeleton with stereo the drawing contradicts (struct_same). Where the IDs
    left hold rival isomers of one skeleton (stereo_clash: SABIO-RK lists cis with trans, alpha with beta, 13-cis with
    all-trans under one name; an isotope-labelled form is another compound unless SABIO-RK draws a label), the one
    ChEBI names as SABIO-RK does (its own name before a synonym: ChEBI lists
    'cellotetraose' among alpha-maltotetraose's synonyms) counts with the IDs its stereo fits (an anomer of it, its form
    with stereo left open), and none of that skeleton when ChEBI names none so. An ID ChEBI does not draw counts as
    listed. SABIO-RK's annotation is sometimes another compound: its 'TMP' of a thymidine 3',5'-bisphosphate
    nucleotidase carries thiamine monophosphate's ID, its 'Cellotetraose' alpha-maltotetraose's first, its drawn
    'trans-3-Octenoyl-CoA' the cis isomer's."""
    k = (p['cid'], tuple(p['chebi']), tuple(p['smiles']), p['name'])
    if k not in _sabio_chebis:
        import structures
        info = chebi_names()[0]
        drawn = {structures.formula(x) for x in p['smiles']} - {''}
        drawings = [(inchikey(x), x) for x in p['smiles']]
        keep, skeletons = [], defaultdict(list)
        for c in p['chebi']:
            smi = (info.get(c) or (0, '', ''))[2]
            if not smi or '*' in smi:
                keep.append(c)
                continue
            ck = inchikey(smi)
            if drawn and structures.formula(smi) not in drawn:
                continue  # another compound
            if labelled(smi) and not any(labelled(x) for x in p['smiles']):
                continue  # a labelled form ('alpha-D-glucose-1,2-((13)C2)', 'dideuterium oxide'): another compound
            if any(dk and ck and dk[:14] == ck[:14] and not struct_same(dk, ds, smi) for dk, ds in drawings):
                continue  # the stereo SABIO-RK's drawing defines is not this entry's
            keep.append(c)
            if ck:
                skeletons[ck[:14]].append((c, ck, smi))
        preferred = []  # of rival isomers, the ones ChEBI names as SABIO-RK does: a product takes one of them
        for ids in skeletons.values():
            clash = lambda a, b: stereo_clash(a[1], a[2], b[2])
            if not any(clash(a, b) for i, a in enumerate(ids) for b in ids[i + 1:]):
                continue  # one isomer, written with more stereo or less
            named = ([x for x in ids if chebi_named(x[0], p['name'], own=True)]
                     or [x for x in ids if chebi_named(x[0], p['name'])])
            fits = {x[0] for x in ids if named and not any(clash(x, n) for n in named)}
            keep = [c for c in keep if c not in {x[0] for x in ids} or c in fits]
            preferred += [x[0] for x in named]
        _sabio_chebis[k], _sabio_named[k] = keep, preferred
    return _sabio_chebis[k]


def sabio_ids(p, t):
    """SABIO-RK's ChEBI IDs for a participant (sabio_chebis), each with its pH 7.3 form and conjugates (group)."""
    k = (id(t), p['cid'], tuple(p['chebi']), tuple(p['smiles']))
    if k not in _sabio_groups:
        _sabio_groups[k] = frozenset(x for c in sabio_chebis(p) for x in group(c, t))
    return _sabio_groups[k]


def sabio_drawings(p):
    """A participant's drawings: SABIO-RK's own, then ChEBI's for each of its ChEBI IDs (sabio_chebis; most of
    SABIO-RK's drawings leave stereo out that its name and ChEBI entry give: ADP, NADH, L-lactate)."""
    info = chebi_names()[0]
    return list(dict.fromkeys(p['smiles'] + [info[c][2] for c in sabio_chebis(p) if c in info and info[c][2] and '*' not in info[c][2]]))


def stereo_clash(key, smiles, other):
    """Two drawings of one skeleton whose stereo disagrees: each defines stereo the other does not draw alike."""
    ok = inchikey(other) if other else ''
    return bool(key and ok and key[:14] == ok[:14] and not struct_same(key, smiles, other)
                and not struct_same(ok, other, smiles))


def sabio_same(p, chebi, key, smiles, t):
    """How a SABIO-RK participant is this compound (its ChEBI ID, InChIKey and SMILES): one of SABIO-RK's ChEBI IDs in
    its group (pH 7.3 form and conjugates), unless SABIO-RK's own drawing has the compound's skeleton with other stereo,
    else one of the participant's drawings by structure (struct_same: stereo the compound's structure leaves open;
    stereo it draws must be drawn alike); ''."""
    if chebi and sabio_ids(p, t) & group(chebi, t) and not any(stereo_clash(key, smiles, x) for x in p['smiles']):
        return 'ChEBI ID'
    if key:
        for s in sabio_drawings(p):
            got = struct_same(key, smiles, s)
            if got:
                return got
    return ''


def sabio_names(name, p, t, paper):
    """A printed cosubstrate name is the SABIO-RK participant p: SABIO-RK's name or a spelling of it (spellings()), a
    name printing no configuration Rhea's way (names_participant), a ChEBI name or synonym of one of its ChEBI IDs, or
    the structure the same paper's records give the name."""
    import structures
    names = spellings(name)
    want = structures.norm(p['name'])
    if any(structures.norm(n) == want for n in names):
        return True
    if not structures.has_stereo(name) or re.match(r'(?:DL|dl|rac)-', name):
        theirs = structures.strip_stereo(re.sub(r'ic acid\b', 'ate', p['name']))
        if any(structures.strip_stereo(re.sub(r'ic acid\b', 'ate', re.sub(r'^(?:DL|dl|rac)-', '', n))) == theirs for n in names):
            return True
    ids = sabio_ids(p, t)
    if ids and any(name_ids(n, t) & ids for n in names):
        return True
    return any(sabio_same(p, chebi, key, smiles, t) for chebi, key, smiles in (paper or {}).get(structures.norm(name), ()))


def sabio_enzyme(e, acc, ecs):
    """The entry is of the record's enzyme: the same UniProt accession where both have one, else, where both have EC
    numbers, one of the entry's (every one its field names: a complex's too) the record's, or a partial one of it
    ('1.1.1', a class digit '3') where one of the record's starts with it; an entry or record with neither is the
    paper's."""
    if acc and e['uniprot']:
        return acc in e['uniprot']
    theirs = SABIO_EC.findall(e['ec'])
    if ecs and theirs:
        return any(x in ecs if x.count('.') == 3 else any(r.startswith(x + '.') for r in ecs) for x in theirs)
    return True


def sabio_chebi(p, t):
    """The ChEBI ID a product is given: of SABIO-RK's ChEBI IDs for it (sabio_chebis), where it listed rival isomers the
    one ChEBI names as SABIO-RK does first, then all; of them the first whose pH 7.3 form Rhea names (Rhea's form of the
    compound), else the pH 7.3 form of the first ChEBI holds; '' when SABIO-RK gives none ChEBI holds."""
    info = chebi_names()[0]
    ids = sabio_chebis(p)
    named = _sabio_named[(p['cid'], tuple(p['chebi']), tuple(p['smiles']), p['name'])]
    for pool in (named, ids):
        forms = [t['ph'].get(c, c) for c in pool if c in info or c in t['rname']]
        if forms:
            return next((c for c in forms if c in t['rname']), forms[0])
    return ''


def sabio_product(p, t):
    """(ChEBI ID, SMILES) of a product: its ChEBI ID (sabio_chebi) with ChEBI's structure of it, else SABIO-RK's own
    drawing; ('', '') when neither draws it (an undrawn or generic participant: Unknown, Peptide, an acceptor)."""
    info = chebi_names()[0]
    acc = sabio_chebi(p, t)
    smi = (info.get(acc) or (0, '', ''))[2] if acc else ''
    if not smi or '*' in smi:
        smi = next((s for s in p['smiles'] if '*' not in s), '')
    return acc, smi


_sabio_carbons = {}


def sabio_carbon(side, t):
    """The carbon atoms of one side of a SABIO-RK entry (its whole-number counts and drawings: sabio_product), or None
    when a participant has no drawing or no whole-number count."""
    total = 0
    for p in side:
        _, smi = sabio_product(p, t)
        if not smi or not isinstance(p['count'], int):
            return None
        if smi not in _sabio_carbons:
            m = _mol(smi)
            _sabio_carbons[smi] = sum(1 for a in m.GetAtoms() if a.GetAtomicNum() == 6) if m is not None else None
        if _sabio_carbons[smi] is None:
            return None
        total += p['count'] * _sabio_carbons[smi]
    return total


def sabio_product_id(p, t):
    """product_id() of a SABIO-RK product, for comparing product sets (one_compound)."""
    import structures
    _, smi = sabio_product(p, t)
    return (sabio_ids(p, t), inchikey(smi) if smi else '', smi, structures.norm(p['name']), stereo_free(p['name']),
            open_name(p['name']))


def sabio_same_products(a, c, t):
    """Two SABIO-RK product sides name the same compounds, H+ aside (one_compound, both ways)."""
    A = [x for x in (sabio_product_id(p, t) for p in a) if not x[0] & HYDRON]
    C = [x for x in (sabio_product_id(p, t) for p in c) if not x[0] & HYDRON]
    return (len(A) == len(C) and all(any(one_compound(x, y) for y in C) for x in A)
            and all(any(one_compound(y, x) for x in A) for y in C))


def sabio_match(entries, w, t, cos, paper, acc, ecs):
    """The SABIO-RK entries of the record's enzyme (sabio_enzyme) that hold its substrate among their substrates and on no
    other side, every cosubstrate compound there too, and products that are all drawn compounds with whole-number counts
    holding no more carbon than the substrates (where every participant is drawn): (hits, misses), hits = [(entry, how
    the substrate matched)]. SABIO-RK writes an entry's reaction as its kinetics were measured: a record whose substrate
    is among an entry's products is not that measurement. A record with no structure is matched by the participant SABIO-RK
    names as the record does (spelled_as)."""
    hits, misses = [], Counter()
    chebi, key, smiles = w.get('substrate_chebi') or '', w.get('substrate_inchikey') or '', w.get('smiles') or ''
    named = not smiles  # the name is all the record has (named_find): a participant SABIO-RK names so, as spelled
    for e in entries:
        if not sabio_enzyme(e, acc, ecs):
            misses['another_enzyme'] += 1
            continue
        where = [[('printed name' if spelled_as(p['name'], w) else '') if named else sabio_same(p, chebi, key, smiles, t)
                  for p in s] for s in e['sides']]
        on = [i for i in (0, 1) if any(where[i])]
        if not on:
            continue
        if len(on) == 2:
            misses['substrate_on_both_sides'] += 1
            continue
        if on == [1]:
            misses['substrate_among_products'] += 1
            continue
        subs, prods = e['sides']
        if (named or w.get('looked_up')) and other_state(subs, where[0], prods, w):
            misses['other_redox_state'] += 1
            continue
        side = [p for k, p in enumerate(subs) if not (isinstance(cos, More) and where[0][k])]  # as in match()
        if any(not any(sabio_names(n, p, t, paper) for n in alts for p in side) for alts in needed(cos, e['sides'])):
            misses['cosubstrate_not_in_reaction'] += 1
            continue
        if not prods or any(not isinstance(p['count'], int) or not sabio_product(p, t)[1] for p in prods):
            misses['products_not_drawn'] += 1
            continue
        c_in, c_out = sabio_carbon(subs, t), sabio_carbon(prods, t)
        if c_in is not None and c_out is not None and c_out > c_in:  # BRENDA's rule (brenda_match): alternative
            # products written as one reaction ('2-Dodecanone ... = Nonyl acetate + Methyl decanoate ...'), a count left
            # out ('2-Acetolactate + CO2 = Pyruvate'), or a product drawn as another compound (its 'Dithioerythritol
            # disulfide' an open dimer)
            misses['products_unbalanced'] += 1
            continue
        hits.append((e, next(x for x in where[0] if x)))
    return hits, misses


def sabio_side(side, t):
    """A SABIO-RK side with each participant's one ChEBI ID and SMILES (sabio_product), as bpart gives BRENDA's."""
    return [{**p, 'chebi': acc, 'smiles': smi} for p in side for acc, smi in [sabio_product(p, t)]]


def sabio_find(w, t, cos, paper, acc, ecs, s=None):
    """8. The one reaction SABIO-RK's entries for the record's own paper give for its substrate (sabio_match), the
    products as SABIO-RK names them: (result, trace), result None when no entry fits; two product sets give none
    (several_reactions), a partial activity none (partial_reaction)."""
    s = s or sabio()
    pm = str(w.get('pubmed_id') or '')
    entries = s['pm'].get(pm, [])
    if not entries:
        return None, 'no SABIO-RK entry for this paper'
    own = re.findall(r'\d+\.\d+\.\d+\.n?\d+', w.get('ec_number') or '') or ecs  # a provisional one ('3.4.22.n14') too
    own = now_ecs(own, t)  # with the numbers an old one is now, under which SABIO-RK may file the entry
    hits, miss = sabio_match(entries, w, t, cos, paper, acc, own)
    if not hits:
        return None, f"{len(entries)} SABIO-RK entries of this paper, none fits" + (
            ' ({})'.format(', '.join(f'{k} {v}' for k, v in sorted(miss.items()))) if miss else '')
    sets = []
    for h in hits:
        for g in sets:
            if sabio_same_products(g[0][0]['sides'][1], h[0]['sides'][1], t):
                g.append(h)
                break
        else:
            sets.append([h])
    if len(sets) > 1:
        shown = '; '.join(f"entry {g[0][0]['id']} '{g[0][0]['equation']}'" for g in sets[:4]) + (' ...' if len(sets) > 4 else '')
        return none('several_reactions', f'{len(sets)} product sets in the SABIO-RK entries of this paper: {shown}'), ''
    # the entries of one product set can hold different isomers of the substrate (L- and D-serine to pyruvate), and a record drawn
    # with its stereo left open fits each: the ones whose substrate the record's own name names, where any is
    printed = [n for n in (w.get('substrate_name'), w.get('substrate_full_name')) if n]
    pick = [h for h in sets[0] if any(sabio_names(n, p, t, None) for n in printed for p in h[0]['sides'][0])] or sets[0]
    e, how = min(pick, key=lambda h: (-sum(len(x) for x in h[0]['sides']), int(h[0]['id']) if h[0]['id'].isdigit() else 0))
    said = partial_activity(w)
    if said:
        return none('partial_reaction', f'the record measured a partial activity ("{said}"); SABIO-RK entry {e["id"]} gives '
                                        'the whole reaction'), ''
    left, right = e['sides']
    made = [own_compound(p, t) for p in sabio_side(right, t)]
    chebi, key, smiles = w.get('substrate_chebi') or '', w.get('substrate_inchikey') or '', w.get('smiles') or ''
    drawn = dict(zip(map(id, left), sabio_side(left, t)))
    return {'products': product_list(made), 'reaction': f'{side_text(left)} → {side_text(right)}',
            'products_source': 'sabio', 'rhea_id': '', 'rhea_found_by': '', 'brenda_ec': '', 'brenda_found_by': '',
            'sabio_entry': e['id'], 'sabio_found_by': 'paper', 'products_reason': '', 'left': product_list(sabio_side(left, t)),
            'unnamed': unnamed(left, lambda p: (sabio_same(p, chebi, key, smiles, t) if smiles else spelled_as(p['name'], w)) or any(
                sabio_names(n, p, t, paper) for alts in cos for n in alts), t, lambda p: drawn[id(p)]),
            'entry': e,  # for sabio_rhea: the Rhea reactions it names, and what its own participants state
            'entries': [h[0] for h in pick],  # ... and the others that could have given the line
            'products_how': f"SABIO-RK entry {e['id']} (reaction {e['reaction_id']}, '{e['equation']}'), one of {len(sets[0])} "
                            f"entries of this paper with these products: the substrate is a participant ({how}) on its "
                            f"substrates' side" + (f"; cosubstrate {w.get('cosubstrate')!r} there too" if cos else '')
                            + '; products: its products'}, ''


def states(q, p, t):
    """Whether a SABIO-RK participant q states the compound that a Rhea participant p is, its configuration too. SABIO-RK
    lists ChEBI IDs for each compound, and one of them in common with Rhea's (pH 7.3 form, conjugates) makes it the same
    compound where Rhea's draws no configuration (pyruvate, a class). But the list often holds the ID of one
    stereoisomer of a compound that SABIO-RK names and draws without a configuration ('3-(4-Hydroxyphenyl)lactate' with
    the (R) acid's, 'Isocitrate' with D-threo-isocitrate's, 'Prostaglandin F2' with prostaglandin F2alpha's, 'Glycerate'
    with D-glycerate's), so a configuration counts as stated only by SABIO-RK's own drawing (its SMILES, as sabio()
    reads the compound) or by its name: Rhea's drawing is that drawing, or ChEBI's compound of that name (name_compound:
    'NADH', 'L-Lactate', 'Testosterone'; of 'Glycerate' the acid drawn without a configuration), with stereo left open
    or drawn alike (struct_same)."""
    smi = draw(p['smiles']) if p['smiles'] else ''
    key = inchikey(smi) if smi else ''
    if (not key or key[15:25] == 'UHFFFAOYSA') and p['chebi'] and sabio_ids(q, t) & group(p['chebi'], t):
        return True
    drawn = [draw(x) for x in q['smiles']] + [draw(name_compound(q['name'], t)[1])]
    return bool(key) and any(x and struct_same(key, smi, x) for x in drawn)


def says_no_more(sides, entry, t):
    """Every compound of a Rhea reaction (sides: the record's side, then the other) is one that a SABIO-RK entry's line
    states on the same side (its substrates, then its products), H+ and H2O aside, with no configuration that the line
    leaves open (states). same_result takes a compound drawn without stereo for any of its stereoisomers, which is right
    between two lines of one paper; here the Rhea reaction comes by SABIO-RK's link alone, and its links join a line that
    leaves a centre open to the reaction of one enantiomer: 'NADH + H+ + 2-Oxobutyrate = NAD+ + 2-Hydroxybutyrate' of two
    D-lactate dehydrogenase papers (EC 1.1.1.28: 1396685, 234418) to Rhea's (2S)-hydroxybutanoate, 'Phenylpyruvate =
    Phenyllactate' of an L-lactate dehydrogenase (8251493) to (R)-3-phenyllactate, the 4-hydroxyphenylpyruvate line of an
    aromatic L-hydroxy acid dehydrogenase (10583384) to the (2R) acid, 'Crotonoyl-CoA + H2O = 3-Hydroxybutanoyl-CoA' of an
    (R)-specific hydratase (16963641) to the (3S) product, 'Prostaglandin D2 = Prostaglandin F2' of an 11-ketoreductase
    (8573067) to prostaglandin F2alpha (found by hiding the reactions records have, and by reading every reaction the
    route first showed: 23 Dec 2026)."""
    aside = HYDRON | {'CHEBI:15377'}
    return all(any(states(q, p, t) for q in theirs) for mine, theirs in zip(sides, entry['sides']) for p in mine
               if p['chebi'] not in aside)


def sabio_rhea(w, t, cos, paper, acc, ecs, got):
    """Rhea's reaction in place of the line a SABIO-RK entry gave a record (got: sabio_find's result), where the entry
    names it: SABIO-RK links an entry's reaction to Rhea's (SABIO_RHEA), and Rhea's reactions are open data (CC BY 4.0),
    while SABIO-RK's terms bind what only SABIO-RK gives. Only where it is the line's own reaction, by the Rhea route's
    rules and by the comparison a cofactor's BRENDA line has with its SABIO-RK line (same_result): the Rhea reaction
    holds the record's substrate on one side only, every cosubstrate compound there too (match), and read from that side
    it makes the line's products, by compound and each in the same number, from partners of the same heavy atoms, H+ and
    H2O aside; and it says no more than the line: no configuration of a compound that the line leaves open
    (says_no_more), which also decides between two reactions an entry names: Rhea's reaction of D-glucose 6-phosphate, not
    the one of its alpha anomer, for a line that states no anomer. One such reaction or none: where two fit (Rhea's
    lipoxygenase reaction with the hydroperoxide's centre stated and with it left open, 18972057), where none holds the
    substrate as the record draws it, where the products or their numbers differ, and for a reaction listed as not the
    enzyme's (WRONG_RHEA), got as it is. Only the entry that gave the line is asked, not the paper's others with the same
    products: 2943270's (S)-1-phenylethanol entry names a Rhea reaction, the (R) entry whose line a racemic record shows
    names none; but where another of them names another reaction that fits as well, there are two, and none is given. A record
    with no structure keeps SABIO-RK's line: Rhea's participants are matched by compound. The result
    is Rhea's (products_source rhea, rhea_found_by RHEA_BY_SABIO, no SABIO-RK entry and so none of its terms), and the
    trace names the entry."""
    e = got.get('entry')
    if not got.get('products') or got.get('products_source') != 'sabio' or not e or not w.get('smiles'):
        return got
    named = lambda x: {rid for rid in x.get('rhea', ()) if rid in t['reactions']}  # the reactions' own IDs, of the four SABIO-RK lists for each
    wrong = wrong_rhea(w, acc, now_ecs(ecs, t))
    hits, _ = match(named(e) - wrong, w, t, cos, paper)
    same = []
    for rid, i, sub in hits:
        left, right = t['reactions'][rid][i], t['reactions'][rid][1 - i]
        own = {'products': product_list(right), 'reaction': f'{side_text(left)} → {side_text(right)}', 'products_source': 'rhea',
               'rhea_id': f'RHEA:{rid}', 'rhea_found_by': RHEA_BY_SABIO, 'brenda_ec': '', 'brenda_found_by': '', 'sabio_entry': '',
               'sabio_found_by': '', 'products_reason': '', 'left': product_list(left),
               'unnamed': unnamed(left, lambda p: is_substrate(p, w, t) or any(
                   names_participant(n, p, t, paper) for alts in cos for n in alts), t),
               'products_how': f"Rhea {rid}, which SABIO-RK entry {e['id']} of this paper names, is the reaction of that "
                               f"entry's line '{got['reaction']}': the substrate is a participant ({sub}) on the "
                               f"{'left' if i == 0 else 'right'} side" + (
                                   f"; cosubstrate {w.get('cosubstrate')!r} on that side" if cos else '')
                               + "; the other side is the line's products, each in the same number, and no compound has a "
                                 f"configuration the line leaves open; Rhea's reaction is shown, and its products. The line: "
                                 f"{got['products_how']}"}
        if same_result(own, got, t) and same_result(got, own, t) and says_no_more((left, right), e, t):
            same.append(own)
    if len(same) != 1:
        return got
    # another entry with the same products can name another reaction that fits as well: the other isomer's, of a substrate the
    # record draws with its stereo open and names as no entry does (11781327's '3-cis-octenoyl-CoA'). Two reactions: none
    for x in got.get('entries', ()):
        for rid, i, _ in match(named(x) - wrong - named(e), w, t, cos, paper)[0]:
            left, right = t['reactions'][rid][i], t['reactions'][rid][1 - i]
            other = {'products': product_list(right), 'left': product_list(left)}
            if same_result(other, got, t) and same_result(got, other, t) and says_no_more((left, right), x, t):
                return none('several_reactions', f"SABIO-RK entries {e['id']} and {x['id']} of this paper, with the same products, name "
                                                 f"two Rhea reactions that fit the record, {same[0]['rhea_id']} and RHEA:{rid}")
    return same[0]


def sabio_links_rhea(pmid, rhea_id, s=None):
    """Whether a SABIO-RK entry of this paper names the Rhea reaction (by its ID or one of its three directed forms'): what
    a record whose reaction was found that way (rhea_found_by RHEA_BY_SABIO) is checked by (tools/recheck.py), since it
    carries no SABIO-RK entry."""
    rid = str(rhea_id or '').replace('RHEA:', '')
    return any(rid in e['rhea'] for e in (s or sabio())['pm'].get(str(pmid), ()))


def find(w, t=None, paper=None, b=None, s=None, more=False):
    """The products of one record (a catlog_wide row: substrate_chebi, substrate_inchikey, smiles, smiles_how,
    cosubstrate, uniprot_id, ec_number, pubmed_id; paper: paper_names() of its paper; b: brenda(); s: sabio()). Returns
    products, reaction, products_source, rhea_id, rhea_found_by, brenda_ec, brenda_found_by, sabio_entry, sabio_found_by,
    products_reason, products_how; with more also 'unnamed', the compounds its reaction needs beside the record's substrate
    and cosubstrate (unnamed; [] for a class participant's reaction and a hydrolase's cut, which are not asked)."""
    got = _find(w, t, paper, b, s)
    return {**fields(got), 'unnamed': got.get('unnamed', []) if got.get('products') else []} if more else fields(got)


def _find(w, t=None, paper=None, b=None, s=None):
    """find() with what its steps pass on ('left', 'entry'). The cosubstrate is read as printed first (ask). A record that
    leaves without a reaction is asked twice more, and each time takes one reaction or stays as it was, its reason too, so
    that no record loses or changes a reaction it has: by the other names its cosubstrates go by (read_more), then, last
    since some say less than another source's line ('NAD(P)H' for NADH, 'DNAn'), in BRENDA's entries by BRENDA's own
    spellings of the cosubstrate (brenda_written)."""
    t = t or tables()
    cos = cosubstrates(w)
    out = ask(w, t, cos, paper, b, s)
    if out['products'] or not cos or out['products_reason'] in ('substrate_on_both_sides', 'partial_reaction'):
        return as_assayed(w, out)
    acc = (w.get('uniprot_id') or '').split('-')[0]
    ecs = re.findall(r'\d+\.\d+\.\d+\.\d+', w.get('ec_number') or '')
    more = read_more(cos, enzyme_metals(acc, ecs, t))
    got = ask(w, t, more, paper, b, s) if more != cos else none('', '')
    if got['products']:
        got['products_how'] = f"{out['products_how']}; then {MORE_READ}: {got['products_how']}"
    elif (ecs or not acc) and out['products_reason'] != 'generic_substrate':  # a macromolecule: Rhea's participants only
        # where the other names made several reactions fit, the record may be either: then only its paper's own entries
        # may decide, as find() asks them after Rhea's several (the review of 23 Dec: an L-lactate record with 'Mg2+' alone
        # had taken one EC line where Rhea holds its NAD+ and its NADP+ reaction)
        reason = 'several_reactions' if 'several_reactions' in (out['products_reason'], got['products_reason']) else out['products_reason']
        got, _ = (brenda_find(w, t, more, paper, ecs, reason, b, written=True) if ecs
                  else brenda_any_ec(w, t, more, paper, b, written=True))
        if got is not None:
            got['products_how'] = f"{out['products_how']}; then BRENDA again: {got['products_how']}"
    return as_assayed(w, got if got and got['products'] else out)


def ask(w, t, cos, paper=None, b=None, s=None):
    """The routes in their order, for a record whose cosubstrates are read as cos: a reaction, or none with the reason."""
    how = w.get('smiles_how') or ''
    acc = (w.get('uniprot_id') or '').split('-')[0]
    ecs = re.findall(r'\d+\.\d+\.\d+\.\d+', w.get('ec_number') or '')
    if not w.get('smiles'):
        if how.startswith('macromolecule or generic'):
            got = carrier_find(w, t, cos, paper, acc, ecs) if acc or ecs else None
            return got or none('generic_substrate', how)
        return named_find(w, t, cos, paper, acc, ecs, b, s)
    if not acc and not ecs:
        got, tried = brenda_any_ec(w, t, cos, paper, b)
        out = got or none('no_ec_or_uniprot', f'no EC number and no UniProt accession; BRENDA: {tried}')
    else:
        out = rhea_find(w, t, cos, paper, acc, ecs)
    if not out['products'] and out['products_reason'] in BRENDA_AFTER and ecs:
        got, tried = brenda_find(w, t, cos, paper, ecs, out['products_reason'], b)
        if got is None:
            out['products_how'] += f'; BRENDA: {tried}'
        else:
            got['products_how'] = f"Rhea: {out['products_how']}; BRENDA: {got['products_how']}"
            out = got
    if not out['products'] and out['products_reason'] == 'substrate_not_in_reactions':  # a class participant
        got = class_find(w, t, cos, paper, acc, ecs)
        if got:
            got['products_how'] = f"{out['products_how']}; then {got['products_how']}"
            out = got
    if not out['products'] and out['products_reason'] in RELEASE_AFTER:  # a hydrolase's test substrate
        got = released_find(w, t)
        if got:
            got['products_how'] = f"{out['products_how']}; then {got['products_how']}"
            out = got
    # last, SABIO-RK's entries for the record's own paper: after every route whose products are open (Rhea's, BRENDA's
    # CC BY 4.0, the substrate's own structure), so its terms bind only what nothing else gives
    if not out['products'] and out['products_reason'] in SABIO_AFTER:
        got, tried = sabio_find(w, t, cos, paper, acc, ecs, s)
        if got is None:
            out['products_how'] += f'; SABIO-RK: {tried}'
        else:
            got = sabio_rhea(w, t, cos, paper, acc, ecs, got)  # Rhea's reaction where the entry names it and it is the same
            got['products_how'] = f"{out['products_how']}; then SABIO-RK: {got['products_how']}"
            out = got
    # last of all, BRENDA's entries once more, read with EnzymeMap's structures of the names neither ChEBI nor OPSIN gives
    # (brenda_match): that table was made automatically, so it is asked only for a record no route gave a reaction, and it
    # gives one product set or leaves the record, its reason too, as it was. Not for a record of the earlier version that
    # carries that version's own SMILES (site_release.base_record's 'database_smiles'): two structures nobody checked
    # against the name would then agree, and that SMILES is often another compound than the record's name (a
    # tetradecanoyl lactone under 'N-3-oxohexanoyl-L-homoserine lactone', Met-Gly-Met-Met under 'Met-Ala-Ser'), nor for a
    # record whose own structure CatLog's files show to be another substrate's (other_compound), nor for one whose paper's
    # line is another reaction than it measured (OTHER_REACTION)
    if (not out['products'] and out['products_reason'] in ENZYMEMAP_AFTER and (ecs or not acc)
            and not w.get('database_smiles') and not other_compound(w, paper)
            and (str(w.get('pubmed_id') or ''), str(w.get('substrate_name') or '').strip()) not in OTHER_REACTION):
        got, tried = (brenda_find(w, t, cos, paper, ecs, out['products_reason'], b, emap=True) if ecs
                      else brenda_any_ec(w, t, cos, paper, b, emap=True))
        if got is not None and other_bond(w, got):
            got, tried = None, f"'{got['reaction']}' cuts another bond than the record's name marks"
        if got is not None:
            got['products_how'] = f"{out['products_how']}; then BRENDA again: {got['products_how']}"
            out = got
        elif tried:
            out['products_how'] += f"; BRENDA again, {ENZYMEMAP_READ}: {tried}"
    return out


def named_find(w, t, cos, paper, acc, ecs, b=None, s=None):
    """A record with no structure that is no macromolecule, by its printed name alone (lone_names): BRENDA's entries that
    write the substrate by that name, as spelled (brenda_substrate, spelled_as), those of its own paper first, then any of
    its EC number (brenda_find; with no EC number and no UniProt entry, the entries of any EC number that cite its paper:
    brenda_any_ec), then SABIO-RK's entries for its own paper that name it so (sabio_find), under the rules a record with
    a structure has: the cosubstrate on that side, known products, one product set or none, and SABIO-RK also where
    BRENDA's entries give several product sets. Rhea is not asked: its participants are matched by compound, and a name
    that found no structure names none. Where nothing fits the record stays no_substrate_structure; several product sets,
    or a partial activity, say so."""
    lone = 'no substrate structure: ' + (w.get('smiles_how') or '')[:200]
    if not lone_names(w):
        return none('no_substrate_structure', lone)
    if ecs:
        got, tried = brenda_find(w, t, cos, paper, ecs, 'no_rhea_reaction', b)
    elif not acc:
        got, tried = brenda_any_ec(w, t, cos, paper, b)
    else:
        got, tried = None, 'no EC number'
    how = f"{lone}; by its printed name, BRENDA: {tried if got is None else got['products_how']}"
    if got is not None and (got['products'] or got['products_reason'] not in SABIO_AFTER):
        return {**got, 'products_how': how}
    own, tried = sabio_find(w, t, cos, paper, acc, ecs, s)  # as find() asks it: also where BRENDA has several product sets
    if own is not None and (own['products'] or got is None):
        return {**own, 'products_how': f"{how}; SABIO-RK: {own['products_how']}"}
    how += f"; SABIO-RK: {tried if own is None else own['products_how']}"
    return {**got, 'products_how': how} if got is not None else none('no_substrate_structure', how)


def as_assayed(w, out):
    """A reaction found for a record, or none where it runs against the direction the record's own text names
    (against_assay): the last word on every route, a cofactor's own paper's entries too (cofactor_find)."""
    said = against_assay(w, out) if out['products'] else ''
    if not said:
        return out
    # the record's drawing and its text name the tautomers the other way round: its compound is on both sides
    made = 'enol' if said.startswith('keto') else 'keto form'
    return none('substrate_on_both_sides', f"{out['products_how']}; but the record says {said}, and this reaction makes "
                                           f"the substrate's {made}: the keto and enol forms are the substrate's "
                                           'tautomers, and its drawing is the one its assay made')


def same_result(a, c, t):
    """Two results are one reaction: the same products, H+ aside (same_products, from each product's name, ChEBI ID and
    structure as stored; ChEBI's own drawing where the stored form is another compound, protonation_of: iron(II) sulfate is
    stored as sulfuric acid), each in the same number (BRENDA's 'GSSG + NADPH = glutathione + NADP+' leaves out the 2,
    237922), and no other partner: where every compound on the substrate's side of both is drawn, their heavy atoms agree,
    H+ and H2O aside (an L-glutamine line is not an NH3 one). A partner ChEBI does not know by its name ('L-Asp') or draws
    as the open chain of the other's ring is no other partner: of the 540 pairs measured on 22 Dec, 27 name theirs
    otherwise, each the same reaction."""
    import structures
    info = chebi_names()[0]

    def part(p):
        smi, own = p.get('smiles') or '', (info.get(p.get('chebi') or '') or (0, '', ''))[2]
        if smi and own and '*' not in own and not protonation_of(own, smi):
            smi = own
        return {'name': p['name'], 'chebi': p.get('chebi') or '', 'smiles': smi, 'opsin': '', 'count': p.get('count', 1)}
    made = [[part(p) for p in r['products']] for r in (a, c)]
    if not same_products(*made, t) or any(not any(p['count'] == q['count'] and same_products([p], [q], t) for q in made[1])
                                          for p in made[0] if p['chebi'] not in HYDRON):
        return False
    used = [sorted('' if '*' in p['smiles'] else structures.formula(p['smiles']) for p in r.get('left', ())
                   if p['chebi'] not in HYDRON | {'CHEBI:15377'}) for r in (a, c)]
    return '' in used[0] + used[1] or used[0] == used[1]


def cofactor_find(w, t, b=None, s=None, rhea=''):
    """The reaction its own paper's entries give a record whose substrate is a cofactor (cofactor) and that names no
    partner, for site_release.base_products (own_line). Where the line holds another compound than the one the record names
    (holds_named), the record's drawing is not its name's: the entries are asked again with ChEBI's compound of the name
    (name_compound). Only there: a record drawn as its partner has the right line already (24864035, an ATP drawn as
    cysteine). Never the EC number's entries or the UniProt entry's reactions: cofactor_substrate, with the trace."""
    import structures
    got = own_line(w, t, b, s, rhea)
    if got['products'] and not holds_named(got, w['substrate_name'], t):
        smi = next((c for _, c in (name_compound(n, t) for n in plain_names(w['substrate_name'])) if c), '')
        smi = structures.finish(smi)[0] if smi else ''
        again = own_line({**w, 'smiles': smi, 'substrate_inchikey': inchikey(smi)}, t, b, s, rhea) if smi else none('', '')
        again['products_how'] = (f"{got['products_how']}; but {got['reaction']!r} does not hold {w['substrate_name']}; asked "
                                 f"with ChEBI's compound of that name: {again['products_how'] or 'none'}")
        got = again
    return got if got['products'] else none('cofactor_substrate', got['products_how'])


def own_line(w, t, b, s, rhea):
    """cofactor_find's one question, of the compound w draws: BRENDA's one product set of the paper's entries (brenda_find,
    both_ways; of entries with different partners, the ones with those of the Rhea reaction the record was held at, rhea),
    or SABIO-RK's (sabio_find) where BRENDA gives none or another reaction. A SABIO-RK entry is the reaction its kinetics
    were measured in, so BRENDA's line (open data) stands for it only where it is the same reaction (same_result; the paper
    check of 22 Dec: of three records whose two lines differed, SABIO-RK's was right in two)."""
    acc, ecs = (w.get('uniprot_id') or '').split('-')[0], re.findall(r'\d+\.\d+\.\d+\.\d+', w.get('ec_number') or '')
    own, tried = (brenda_find(w, t, [], None, ecs, '', b, ec_route=False, both_ways=True, rhea=rhea) if ecs
                  else (None, 'no EC number'))
    sab, why = sabio_find(w, t, [], None, acc, ecs, s)
    own, sab = own or none('', tried), sab or none('', why)
    got = own if own['products'] and (not sab['products'] or same_result(own, sab, t)) else sabio_rhea(w, t, [], None, acc, ecs, sab)
    kept = as_assayed(w, fields(got))
    if kept['products']:
        return kept
    return none('', f"BRENDA: {own['products_how']}; SABIO-RK: {sab['products_how']}"
                    + (f"; {kept['products_how']}" if got['products'] else ''))


WITHHELD = ROOT / 'sources' / 'reaction_withheld.tsv'  # row_id, pmid, checked, why


def fill(out, t=None):
    """Set each record's products fields (catlog.py export). A record with a value listed in WITHHELD shows none, whatever
    route finds one: two separate checks against its paper held the reaction found for it wrong (the owner, 2026-12-23:
    "Show no reaction"), or, since 24 Dec, the record's own conditions or substrate name say it measured another reaction
    and its paper's text says so too (the line's why names which). A line goes once its reaction is put right."""
    t = t or tables()
    papers = paper_names(out)
    # no list here (the authors keep it with their working data): no reaction is withheld
    held = {line.split('\t')[0] for line in WITHHELD.read_text().splitlines()[1:]} if WITHHELD.exists() else set()
    for w in out:
        got = find(w, t, papers.get(str(w['pubmed_id'])))
        if got['products'] and not held.isdisjoint(w.get('row_ids') or ()):
            got = none('paper_disagrees', f"{got['products_how']}; not shown: the paper contradicts it ({WITHHELD.name})")
        w.update(got)


if __name__ == '__main__':
    import json
    path = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'catlog_wide.jsonl')
    rows = [json.loads(line) for line in open(path)]
    fill(rows)
    reasons = Counter(w['products_reason'] for w in rows if not w['products'])
    routes = Counter(f"{w['products_source']} {w['rhea_found_by'] or w['brenda_found_by'] or w['sabio_found_by']}" for w in rows
                     if w['products'])
    print(f'{len(rows)} records: products for {sum(routes.values())} ({dict(routes.most_common())}); '
          f'none: {dict(reasons.most_common())}')
