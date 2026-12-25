#!/usr/bin/env python3
"""ChEBI's SMILES without their ring N-H (tools/ref_structures: short_of_hydrogens, molfile_mol, whole_drawing;
structures.cached_redrawn): ChEBI's flat files print the SMILES of guanine, hypoxanthine, 8-oxo-dGMP, the porphyrins and
others without the ring N-H ('Nc1nc(=O)c2ncnc2n1', C5H3N5O) that the molfile and the InChI of the same row hold. Where
RDKit can still read such a SMILES it is another compound, and build_chebi draws the entry whole only where the molfile is
the compound of the row's InChIKey and differs from the SMILES in hydrogens alone; any other disagreement (stereo,
charges, metals as RDKit and ChEBI's InChI perceive them) keeps the SMILES. Where RDKit cannot read it (histidine's
'...c1cncn1'), the entry is always drawn whole. Whole is the molfile, ChEBI's own drawing; the InChI, which does not say
which nitrogen holds the hydrogen, only where the molfile is not that compound, bonds a metal the InChI takes off, or
draws a guanine's N-H on the nitrogen away from the C=O. Enrich asks again a cached structure whose entry is now drawn
otherwise.

    python3 tools/test_chebi_hydrogens.py

Offline: the stub rows below; find_smiles and refuted_all read ChEBI from sources/ref, with the entries tested drawn
as the test sets them.
"""
import contextlib, gzip, io, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import ref_structures as R  # noqa: E402
import structures as S  # noqa: E402
from rdkit import Chem  # noqa: E402
from rdkit.Chem import AllChem  # noqa: E402

GUANINE_SHORT = 'Nc1nc(=O)c2ncnc2n1'  # CHEBI:16235 as ChEBI's structures.tsv.gz prints it (releases 256 to 258)
GUANINE = 'Nc1nc2[nH]cnc2c(=O)[nH]1'  # its molfile as RDKit reads it, and Rhea's drawing of CHEBI:16235
GUANINE_KEY = 'UYTPUPDQBNUYGX-UHFFFAOYSA-N'  # the row's standard_inchi_key
GUANINE_MOLFILE = '''
  Ketcher 03131712202D 1   1.00000     0.00000     0

 11 12  0     0  0            999 V2000
    0.4744    0.4091    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    0.4744   -0.5909    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
   -0.3915    0.9091    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    1.4256    0.7181    0.0000 N   0  0  0  0  0  0  0  0  0  0  0  0
   -0.3915   -1.0909    0.0000 N   0  0  0  0  0  0  0  0  0  0  0  0
    2.0133   -0.0909    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    1.4256   -0.8999    0.0000 N   0  0  0  0  0  0  0  0  0  0  0  0
   -1.2576   -0.5909    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
   -2.1236   -1.0909    0.0000 N   0  0  0  0  0  0  0  0  0  0  0  0
   -0.3915    1.9091    0.0000 O   0  0  0  0  0  0  0  0  0  0  0  0
   -1.2576    0.4091    0.0000 N   0  0  0  0  0  0  0  0  0  0  0  0
  1  2  2  0     0  0
  1  3  1  0     0  0
  1  4  1  0     0  0
  2  5  1  0     0  0
  2  7  1  0     0  0
  3 11  1  0     0  0
  3 10  2  0     0  0
  4  6  2  0     0  0
  5  8  2  0     0  0
  7  6  1  0     0  0
 11  8  1  0     0  0
  8  9  1  0     0  0
M  END
'''  # ChEBI's own molfile of guanine (release 256)
HIS_UNREADABLE = 'N[C@@H](Cc1cncn1)C(=O)O'  # CHEBI:15971, L-histidine, as ChEBI prints it: RDKit cannot kekulize the ring
HIS = 'N[C@@H](Cc1c[nH]cn1)C(=O)O'  # its molfile: 1H-imidazol-4-yl, as ChEBI names it
HIS_INCHI = 'InChI=1S/C6H9N3O2/c7-5(6(10)11)1-4-2-8-3-9-4/h2-3,5H,1,7H2,(H,8,9)(H,10,11)/t5-/m0/s1'
HIS_BY_INCHI = 'N[C@@H](Cc1cnc[nH]1)C(=O)O'  # RDKit's reading of that InChI: the N-H on the other ring nitrogen
HIS_KEY = 'HNDVDQJCIGZPNO-YFKPBYRVSA-N'
HIS_MOLFILE = '''
  Marvin  07280814352D          

 11 11  0  0  0  0            999 V2000
   -0.7145    0.4125    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    0.0000    0.8250    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    0.7145    0.4125    0.0000 C   0  0  2  0  0  0  0  0  0  0  0  0
   -0.7145   -0.4125    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    0.7145   -0.4125    0.0000 N   0  0  0  0  0  0  0  0  0  0  0  0
   -1.4991    0.6674    0.0000 N   0  0  0  0  0  0  0  0  0  0  0  0
   -1.9839    0.0000    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
   -1.4990   -0.6675    0.0000 N   0  0  0  0  0  0  0  0  0  0  0  0
    1.4289    1.6500    0.0000 O   0  0  0  0  0  0  0  0  0  0  0  0
    1.4290    0.8250    0.0000 C   0  0  0  0  0  0  0  0  0  0  0  0
    2.1433    0.4126    0.0000 O   0  0  0  0  0  0  0  0  0  0  0  0
  6  1  1  0  0  0  0
  1  2  1  0  0  0  0
  2  3  1  0  0  0  0
  3 10  1  0  0  0  0
  4  1  2  0  0  0  0
  8  4  1  0  0  0  0
  3  5  1  1  0  0  0
  7  6  2  0  0  0  0
  7  8  1  0  0  0  0
 10  9  2  0  0  0  0
 11 10  1  0  0  0  0
M  END
'''  # ChEBI's own molfile of L-histidine (release 256)
MEG_UNREADABLE = 'CO[C@H]1[C@@H](O)[C@H](n2cnc3c(=O)nc(N)nc32)O[C@@H]1CO'  # CHEBI:70867, 3'-O-methylguanosine, as printed
MEG_N3H = 'CO[C@H]1[C@@H](O)[C@H](n2cnc3c(=O)nc(N)[nH]c32)O[C@@H]1CO'  # its molfile: the N-H away from the C=O, as CpG's
MEG_BY_INCHI = 'CO[C@H]1[C@@H](O)[C@H](n2cnc3c(O)nc(=N)[nH]c32)O[C@@H]1CO'  # RDKit's reading of its InChI
MEG = 'CO[C@H]1[C@@H](O)[C@H](n2cnc3c(=O)[nH]c(N)nc32)O[C@@H]1CO'  # as every other guanine is stored, N1-H
MEG_KEY = 'UYARPHAXAJAZLU-KQYNXXCUSA-N'
MEG_INCHI = ('InChI=1S/C11H15N5O5/c1-20-7-4(2-17)21-10(6(7)18)16-3-13-5-8(16)14-11(12)15-9(5)19/h3-4,6-7,10,17-18H,2H2,1H3,'
             '(H3,12,14,15,19)/t4-,6-,7-,10-/m1/s1')
FORMYCIN_SHORT = 'O=c1ncnc2c([C@@H]3O[C@H](CO)[C@@H](O)[C@H]3O)nnc12'  # CHEBI:42654, formycin B, as printed: RDKit reads it
FORMYCIN_OFF = 'O=c1nc[nH]c2c([C@@H]3O[C@H](CO)[C@@H](O)[C@H]3O)n[nH]c12'  # its molfile, the N-H away from the C=O
FORMYCIN_BY_INCHI = 'O=c1[nH]cnc2c([C@@H]3O[C@H](CO)[C@@H](O)[C@H]3O)[nH]nc12'
FORMYCIN_KEY = 'MTCJZZBQNCXKAP-KSYZLYKTSA-N'
FORMYCIN_INCHI = ('InChI=1S/C10H12N4O5/c15-1-3-7(16)8(17)9(19-3)5-4-6(14-13-5)10(18)12-2-11-4/h2-3,7-9,15-17H,1H2,(H,13,14)'
                  '(H,11,12,18)/t3-,7-,8-,9+/m1/s1')
URATE_UNREADABLE, URATE_BONDED = 'Oc1nc([O][Na])c2nc(O)nc2n1', 'Oc1nc([O][Na])c2nc(O)[nH]c2n1'  # CHEBI:143125, sodium urate
URATE_KEY = 'NAFSTSRULRIERK-UHFFFAOYSA-M'
URATE_INCHI = 'InChI=1S/C5H4N4O3.Na/c10-3-1-2(7-4(11)6-1)8-5(12)9-3;/h(H4,6,7,8,9,10,11,12);/q;+1/p-1'
URATE_BY_INCHI = '[Na+].[O-]c1nc(O)nc2[nH]c(O)nc12'
IMETIT_UNREADABLE, IMETIT = 'N=C(N)SCCc1cncn1.[H+].[H+]', 'N=C(N)SCCc1c[nH]cn1.[H+].[H+]'  # CHEBI:64157: loose protons
IMETIT_KEY = 'PEHSVUKQDJULKE-UHFFFAOYSA-P'
IMETIT_INCHI = 'InChI=1S/C6H10N4S/c7-6(8)11-2-1-5-3-9-4-10-5/h3-4H,1-2H2,(H3,7,8)(H,9,10)/p+2'
OXO_DGMP_SHORT = 'Nc1nc(=O)c2nc(=O)n([C@H]3C[C@H](O)[C@@H](COP(=O)([O-])[O-])O3)c2n1'  # CHEBI:63224, 8-oxo-dGMP(2-)
OXO_DGMP = 'Nc1nc2c([nH]c(=O)n2[C@H]2C[C@H](O)[C@@H](COP(=O)([O-])[O-])O2)c(=O)[nH]1'
OXO_DGMP_KEY = 'AQIVLFLYHYFRKU-VPENINKCSA-L'


def molfile(smi):
    """A molfile of smi with 2D coordinates and wedges, as ChEBI writes one."""
    m = Chem.MolFromSmiles(smi)
    AllChem.Compute2DCoords(m)
    Chem.WedgeMolBonds(m, m.GetConformer())
    return Chem.MolToMolBlock(m)


def key(smi):
    return Chem.MolToInchiKey(Chem.MolFromSmiles(smi))


def row(smiles, molfile_text, inchikey, inchi=''):
    return {'smiles': smiles, 'molfile': molfile_text, 'standard_inchi_key': inchikey, 'standard_inchi': inchi}


L_ALA, D_ALA = 'C[C@@H](N)C(=O)O', 'C[C@H](N)C(=O)O'
DRAWINGS = [  # (what, ChEBI's row, the drawing build_chebi stores in place of its SMILES; None: the SMILES stays)
    ("guanine (CHEBI:16235): ChEBI's SMILES lacks N1-H and N9-H, its molfile holds them",
     row(GUANINE_SHORT, GUANINE_MOLFILE, GUANINE_KEY), GUANINE),
    ("8-oxo-dGMP(2-) (CHEBI:63224): a charged entry with stereocentres, two ring N-H short",
     row(OXO_DGMP_SHORT, molfile(OXO_DGMP), OXO_DGMP_KEY), OXO_DGMP),
    ('a SMILES that is the compound of the InChIKey stays', row(GUANINE, GUANINE_MOLFILE, GUANINE_KEY), None),
    ("a SMILES that differs from the molfile only in stereo stays (RDKit and ChEBI's InChI can perceive stereo otherwise)",
     row(L_ALA, molfile(D_ALA), key(D_ALA)), None),
    ("a molfile that is not the compound of the row's InChIKey is not taken",
     row(GUANINE_SHORT, molfile('Nc1nc(=O)[nH]c2nc[nH]c12'), GUANINE_KEY), None),
    ('a SMILES missing an atom, not only hydrogens, stays (guanine for guanine hydrochloride)',
     row(GUANINE_SHORT, molfile(GUANINE + '.Cl'), key(GUANINE + '.Cl')), None),
    ("a SMILES of the compound's conjugate base stays (another charge, not hydrogens lost)",
     row('O=C([O-])c1ccccc1', molfile('O=C(O)c1ccccc1'), key('O=C(O)c1ccccc1')), None),
    ("a SMILES missing the molfile's isotope label too stays",
     row(GUANINE_SHORT, molfile('Nc1nc2[nH][13cH]nc2c(=O)[nH]1'), key('Nc1nc2[nH][13cH]nc2c(=O)[nH]1')), None),
    ("formycin B (CHEBI:42654), short of hydrogens: its molfile draws the N-H away from the C=O, so its InChI is read",
     row(FORMYCIN_SHORT, molfile(FORMYCIN_OFF), FORMYCIN_KEY, FORMYCIN_INCHI), FORMYCIN_BY_INCHI),
    ('a row with no InChIKey stays', row(GUANINE_SHORT, GUANINE_MOLFILE, ''), None),
    ('a row with no molfile stays', row(GUANINE_SHORT, '', GUANINE_KEY), None),
]


def redraw(r):
    """The drawing build_chebi stores in place of a SMILES RDKit reads, or None where that SMILES stays."""
    m = Chem.MolFromSmiles(r['smiles'])
    return Chem.MolToSmiles(R.whole_drawing(r)[0]) if R.short_of_hydrogens(m, r) else None


def stored(smi):
    """A drawing as find_smiles stores it."""
    return S.as_ring_tautomer(*S.as_amides(S.finish(smi)[0], []))[0]


def build(rows):
    """build_chebi over stub flat files: rows = [(accession, smiles, molfile, inchikey, inchi)]; returns the compact
    table's accession -> smiles."""
    tables = {
        'compounds.tsv.gz': [{'id': str(i), 'chebi_accession': a, 'stars': '3', 'ascii_name': a, 'name': a}
                             for i, (a, *_) in enumerate(rows)],
        'structures.tsv.gz': [{'compound_id': str(i), 'default_structure': 'true', 'smiles': s, 'molfile': mf,
                               'standard_inchi_key': k, 'standard_inchi': inchi} for i, (_, s, mf, k, inchi) in enumerate(rows)],
        'names.tsv.gz': [], 'relation.tsv.gz': []}
    stream, ref = R.stream_tsv, R.REF
    with tempfile.TemporaryDirectory() as d:
        R.REF = Path(d)
        (R.REF / 'chebi_pH7_3_mapping.tsv').write_text('')
        R.stream_tsv = lambda name: iter(tables[name])
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                R.build_chebi()
        finally:
            R.stream_tsv, R.REF = stream, ref
        with gzip.open(Path(d) / 'chebi_compact.tsv.gz', 'rt') as f:
            next(f)
            return {x[0]: x[3] for x in (line.rstrip('\n').split('\t') for line in f)}


def drawn(acc, smi):
    """Draw a ChEBI entry as smi in the table structures reads (as a rebuilt table would), so the test does not depend
    on whether sources/ref has been rebuilt; returns the old drawing."""
    info = S.chebi()[0]
    old = info[acc]
    info[acc] = (old[0], old[1], smi)
    S._entry_now.clear()
    return old


def main():
    bad = []
    for what, r, want in DRAWINGS:
        got = redraw(r)
        if got != want:
            bad.append(f'short_of_hydrogens, {what}: {got!r}, expected {want!r}')
    imidazole = ('c1cncn1', 'InChI=1S/C3H4N2/c1-2-5-3-4-1/h1-3H,(H,4,5)')  # RDKit cannot kekulize it: rebuilt from the InChI
    table = build([('CHEBI:16235', GUANINE_SHORT, GUANINE_MOLFILE, GUANINE_KEY, 'InChI=1S/C5H5N5O/c6-5-9-3-2(4(11)10-5)7-1-8-3'
                                                                              '/h1H,(H4,6,7,8,9,10,11)'),
                   ('CHEBI:16977', L_ALA, molfile(L_ALA), key(L_ALA), 'InChI=1S/C3H7NO2/c1-2(4)3(5)6/h2H,4H2,1H3,(H,5,6)/t2-/m0/s1'),
                   ('CHEBI:16069', imidazole[0], '', '', imidazole[1]),
                   ('CHEBI:15971', HIS_UNREADABLE, HIS_MOLFILE, HIS_KEY, HIS_INCHI),
                   ('molfile of D-histidine', HIS_UNREADABLE, molfile('N[C@H](Cc1c[nH]cn1)C(=O)O'), HIS_KEY, HIS_INCHI),
                   ('neither', HIS_UNREADABLE, '', '', ''),
                   ('CHEBI:70867', MEG_UNREADABLE, molfile(MEG_N3H), MEG_KEY, MEG_INCHI),
                   ('no InChI', MEG_UNREADABLE, molfile(MEG_N3H), MEG_KEY, ''),
                   ('CHEBI:143125', URATE_UNREADABLE, molfile(URATE_BONDED), URATE_KEY, URATE_INCHI),
                   ('CHEBI:64157', IMETIT_UNREADABLE, molfile(IMETIT), IMETIT_KEY, IMETIT_INCHI)])
    # an unreadable SMILES takes its molfile's drawing, loose protons and all; its InChI's where there is no molfile, it is
    # another compound, it bonds a metal the InChI takes off, or it draws a guanine's N-H away from the C=O; and stays as
    # ChEBI prints it where the row has neither
    drawings = (('CHEBI:16235', GUANINE), ('CHEBI:16977', L_ALA), ('CHEBI:16069', 'c1c[nH]cn1'), ('CHEBI:15971', HIS),
                ('molfile of D-histidine', HIS_BY_INCHI), ('neither', HIS_UNREADABLE), ('CHEBI:70867', MEG_BY_INCHI),
                ('no InChI', MEG_N3H), ('CHEBI:143125', URATE_BY_INCHI), ('CHEBI:64157', IMETIT))
    for acc, want in drawings:
        if table.get(acc) != want:
            bad.append(f'build_chebi: {acc} {table.get(acc)!r}, expected {want!r}')

    if stored(table['CHEBI:70867']) != MEG:
        bad.append(f"3'-O-methylguanosine is stored {stored(table['CHEBI:70867'])}, expected N1-H as every other guanine")

    # enrich asks again a structure stored otherwise than its entry is now drawn, once the table is rebuilt, not before
    old = drawn('CHEBI:16235', GUANINE)
    how = 'ChEBI CHEBI:16235 "guanine" (3 stars), exact name/synonym'
    short = {'smiles': S.finish(GUANINE_SHORT)[0], 'id': 'CHEBI:16235', 'route': 'chebi', 'how': how}
    whole = {'smiles': S.finish(GUANINE)[0], 'id': 'CHEBI:16235', 'route': 'chebi', 'how': how}
    rhea = {'smiles': S.finish(GUANINE)[0], 'id': 'CHEBI:16235', 'route': 'rhea', 'how': 'Rhea CHEBI:16235 "guanine"'}
    old_his, old_meg, old_nea = drawn('CHEBI:15971', HIS), drawn('CHEBI:70867', MEG_BY_INCHI), drawn('CHEBI:87370', 'CCN=C(C)O')
    his = {'smiles': HIS_BY_INCHI, 'id': 'CHEBI:15971', 'route': 'chebi', 'how': 'ChEBI CHEBI:15971 "L-histidine" (3 stars), exact name/synonym'}
    asked = [
        ('a guanine stored from the short SMILES', short, True), ('a guanine stored whole', whole, False),
        ("Rhea's guanine", rhea, False),
        ("a short drawing under OPSIN's name for its route (no ChEBI entry to compare)", {**short, 'id': 'OPSIN', 'route': 'opsin'}, False),
        ("a structure of another route that carries a ChEBI ID (a STRENDA deposit)", {**short, 'route': 'strenda'}, False),
        ("histidine stored from its InChI, the N-H on the other nitrogen", his, True),
        ('histidine as ChEBI draws it', {**his, 'smiles': HIS}, False),
        ('a two-star ChEBI result', {**his, 'route': 'chebi_2star'}, True),
        ("a SABIO-RK compound of the same paper drawn by ChEBI's entry", {**his, 'route': 'sabio_paper'}, True),
        ("a SABIO-RK name drawn by ChEBI's entry", {**his, 'route': 'sabio_name'}, True),
        ('a Rhea participant Rhea does not draw: the ChEBI table draws it', {**his, 'route': 'rhea'}, True),
        ("a Rhea result stored otherwise than Rhea now draws it", {**rhea, 'smiles': short['smiles']}, True),
        ('an entry ChEBI has withdrawn', {**his, 'id': 'CHEBI:0'}, False),
        ("an entry its InChI draws as a lactim, stored as the lactam", {**whole, 'smiles': MEG, 'id': 'CHEBI:70867'}, False),
        ("an entry its InChI draws as an imidic acid, stored as the amide", {**whole, 'smiles': 'CCNC(C)=O', 'id': 'CHEBI:87370'}, False),
        ('a result set by hand', {**his, 'how': 'ChEBI CHEBI:15971 "L-histidine" (3 stars), set by hand (2026-10-12)'}, False)]
    for what, e, want in asked:
        if S.cached_redrawn(e) != want:
            bad.append(f'cached_redrawn, {what}: {not want}, expected {want}')
    drawn('CHEBI:16235', GUANINE_SHORT)
    if S.cached_redrawn(rhea):
        bad.append("cached_redrawn: a Rhea-route guanine is compared with Rhea's drawing, not the ChEBI table's")
    drawn('CHEBI:16235', GUANINE)
    pp_short = 'C=CC1=C(C)c2cc3nc(cc4nc(cc5nc(cc1n2)c(C)c5CCC(=O)[O-])C(CCC(=O)[O-])=C4C)c(C)c3C=C'  # CHEBI:57306 as ChEBI prints it
    pp = 'C=CC1=C(C)c2cc3[nH]c(cc4nc(cc5[nH]c(cc1n2)c(C)c5CCC(=O)[O-])C(CCC(=O)[O-])=C4C)c(C)c3C=C'  # its molfile, and Rhea's
    old_pp = drawn('CHEBI:57306', pp)
    if not S.cached_redrawn({'smiles': S.finish(pp_short)[0], 'id': 'CHEBI:57306', 'route': 'chebi', 'how': ''}):
        bad.append("cached_redrawn: protoporphyrin stored neutralized from ChEBI's short protoporphyrin(2-) not asked again")
    got = S.refuted_all({'short': short, 'whole': whole}, {'short': ('guanine', ''), 'whole': ('guanine', '')})
    if got != {'short'}:
        bad.append(f'refuted_all with a rebuilt table: {sorted(got)}, expected short only')
    # the drawing passes still ask what no ChEBI entry covers: a SABIO-RK lactim (ring_tautomer) and imidic acid (amides)
    own = {'lactim': {'smiles': 'Cn1ccc(O)nc1=O', 'id': 'SABIO compound 0', 'route': 'sabio_name', 'how': ''},
           'imidic': {'smiles': 'CCN=C(C)O', 'id': 'SABIO compound 0', 'route': 'sabio_name', 'how': ''},
           'oxo': {'smiles': 'Cn1ccc(=O)[nH]c1=O', 'id': 'SABIO compound 0', 'route': 'sabio_name', 'how': ''}}
    got = S.refuted_all(own, {k: (k, '') for k in own})
    if got != {'lactim', 'imidic'}:
        bad.append(f'refuted_all, SABIO-RK drawings: {sorted(got)}, expected the lactim and the imidic acid')
    r = S.find_smiles(['guanine', ''], pmid='0', text='-')
    if (r['route'], r['id'], r['smiles']) != ('chebi', 'CHEBI:16235', S.finish(GUANINE)[0]):
        bad.append(f'find_smiles(guanine) with a rebuilt table: {r["route"]} {r["id"]} {r["smiles"]}')
    elif S.refuted_all({'g': r}, {'g': ('guanine', '')}):
        bad.append('refuted_all: the structure find_smiles now stores is asked again')
    drawn('CHEBI:16235', GUANINE_SHORT)  # the table as ChEBI's SMILES left it: nothing to ask yet
    if S.cached_redrawn(short) or S.refuted_all({'short': short}, {'short': ('guanine', '')}):
        bad.append('cached_redrawn: asked again before the table draws guanine whole')
    drawn('CHEBI:16235', old[2]); drawn('CHEBI:57306', old_pp[2]); drawn('CHEBI:15971', old_his[2])
    drawn('CHEBI:70867', old_meg[2]); drawn('CHEBI:87370', old_nea[2])

    for line in bad:
        print('FAIL', line)
    total = len(DRAWINGS) + len(drawings) + 1 + len(asked) + 1 + 1 + 1 + 1 + 2 + 1
    print(f'{total - len(bad)} of {total} ok')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
