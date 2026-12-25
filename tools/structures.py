"""Substrate structure: one neutral, single-component SMILES per catalog substrate, or a blank with the reason.

find_smiles() tries a fixed order of sources; the first hit wins:
   1. macromolecule / generic-name regex  -> blank, 'no single structure'
   2. peptide builder + OPSIN             (residues written out; L unless the paper prints D)
   3. Rhea                                (participants of the enzyme's own reactions, by EC or UniProt)
   4. ChEBI 3-star, exact name/synonym    (local)
   5. SABIO-RK, same paper                (compound of the value-matched same-paper entries, by vote)
   6. SABIO-RK compound name              (5, 6: ChEBI's entry where SABIO-RK draws another stereoisomer of the entry it
                                           lists under that name: sabio_chebi_entry)
   7. PubChem name                        (network, cached; OPSIN overrides a different connectivity)
   8. OPSIN systematic name
   9. ChEBI 2-star
  10. SKiD Unique_substrates              (last: often lacks stereo)
Names, each route trying them in this order: the given names (substrate_full_name, substrate), the paper's own
definition of an abbreviation (Schwartz-Hearst on the paper text) and the same-paper database name chosen by vote.
A compound's number in its paper ('3', 'compound 46') is never looked up. A structure found under any name but the
printed full name is refused when that full name says it is another compound (full_name_refutes: a residue, nucleobase or
sugar swapped, or OPSIN's one-piece reading of the full name with other heavy atoms).
Abbreviations are paper-local ('SA' is shikimate in one paper, salicylic acid in another): cache results under
f'{pmid}|{name}'. Every result says where it came from, which name was used and what was assumed. A stored structure
draws its amides as amides (amides: RDKit reads an InChI's amide as an imidic acid) and its aromatic lactims and imines as
oxo and amino forms (ring_tautomer: a nucleobase, pterin or flavin read from an InChI), with the same InChIKey.
Tables: sources/ref/ (python3 tools/ref_structures.py). Lookup cache (PubChem, OPSIN): enrich/structure_lookups.json.
Network failure raises RuntimeError and is never cached as 'not found'. An OPSIN answer given while PubChem refused
carries 'pubchem_skipped' and is recomputed by the next enrich (provisional()).
"""
import os
import csv, gzip, hashlib, json, re, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem, RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize

RDLogger.DisableLog('rdApp.*')
csv.field_size_limit(sys.maxsize)
ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / 'sources' / 'ref'
DB_VALUES = ROOT / 'sources' / 'db_values.tsv'
CACHE = ROOT / 'enrich' / 'structure_lookups.json'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from contact import UA  # noqa: E402  (the client name; a contact address only from .env)
GREEK = {'α': 'alpha', 'β': 'beta', 'γ': 'gamma', 'δ': 'delta', 'ε': 'epsilon', 'ω': 'omega', 'Δ': 'delta', 'κ': 'kappa',
         'λ': 'lambda', 'μ': 'mu'}

# ---------- names ----------


def greek(s):
    for g, w in GREEK.items():
        s = s.replace(g, w)
    return s


def norm(s):
    """Match key: Greek letters as words, markup and punctuation removed, '6-P' read as 6-phosphate."""
    s = re.sub(r'<[^>]+>', '', greek(s or ''))  # ChEBI names carry <i>, <sup>
    s = re.sub(r'(\d)-P\b', r'\1-phosphate', s).lower().replace('sulph', 'sulf')
    return re.sub(r'[^a-z0-9+]', '', s)


def has_stereo(name):
    """True when a name prints a configuration: D/L/DL/rac/meso, alpha/beta, R/S, E/Z, (+)/(-), cis/trans."""
    n = greek(name or '')
    return bool(re.search(r'(?<![A-Za-z])(?:[DdLl]|DL|dl|rac|meso|alpha|beta|[RS]|\((?:\d*[RSEZ](?:,\s*)?)+\)|\([+-]\)|\(±\)|cis|trans)-', n)
                or re.search(r'(?<![A-Za-z])(?:alpha|beta)(?=[A-Z ])', n))


def _no_stereo(name):
    """A name in lower case with its configuration descriptors and ring-form words removed, nothing else."""
    n = greek(name or '').lower()
    n = re.sub(r'\((?:\d*[rsez](?:,\s*)?)+\)-|\([+-]\)-|\(±\)-|(?<![a-z])(?:dl|d|l|rac|meso|alpha|beta|aldehydo|keto|cis|trans)-', '', n)
    n = re.sub(r'o?(?:pyran|furan)os', 'os', n)  # glucopyranose -> glucose, fructofuranose -> fructose
    return re.sub(r'(\d)-p\b', r'\1-phosphate', n)


def strip_stereo(name):
    """Match key with configuration descriptors and ring-form words removed (for the descriptor-free Rhea pass)."""
    return norm(_no_stereo(name))


def is_abbrev(name):
    n = (name or '').strip()
    return bool(n) and len(n) <= 20 and not re.search(r'\s', n) and (
        sum(c.isupper() for c in n) >= 2 or (re.search(r'\d', n) and re.search(r'[A-Z]', n)))


def lone_abbreviation(name):
    """A name that stands alone (find_smiles' name_only) is an abbreviation: is_abbrev's own test."""
    return is_abbrev(name)


def sh_match(abbr, cand):
    """Schwartz-Hearst: every letter/digit of the abbreviation appears in order in the candidate, the first one
    at the start of a word."""
    a = [c for c in abbr.lower() if c.isalnum()]
    c = cand.lower()
    i, j = len(a) - 1, len(c) - 1
    while i >= 0:
        while j >= 0 and (c[j] != a[i] or (i == 0 and j > 0 and c[j - 1].isalnum())):
            j -= 1
        if j < 0:
            return False
        i -= 1; j -= 1
    return True


def paper_abbrev(text, abbr, max_words=8):
    """The paper's own definition of an abbreviation: '<full name> (ABBR)' in the text, the shortest preceding
    phrase that passes Schwartz-Hearst. Most frequent definition over all occurrences; '' if none or a tie."""
    if not text or not abbr or len(abbr) > 20:
        return ''
    want = re.sub(r'\s+', '', abbr)
    found = Counter()
    for m in re.finditer(r'\(\s*([^()]{1,24}?)\s*[;,)]', text):
        if re.sub(r'\s+', '', m.group(1)) != want:
            continue
        words = text[max(0, m.start() - 300):m.start()].split()[-max_words:]
        for k in range(1, len(words) + 1):
            cand = ' '.join(words[-k:]).strip(' ,;:')
            if re.search(r'[.;:]\s', cand):
                break
            if cand and norm(cand) != norm(abbr) and sh_match(abbr, cand):
                found[cand] += 1
                break
    top = found.most_common(2)
    if not top or (len(top) > 1 and top[1][1] == top[0][1] and norm(top[1][0]) != norm(top[0][0])):
        return ''
    return top[0][0]


# ---------- RDKit ----------
_unch = rdMolStandardize.Uncharger()
_lfc = rdMolStandardize.LargestFragmentChooser()


def mol(smi):
    try:
        return Chem.MolFromSmiles(smi) if smi and '*' not in smi else None
    except Exception:
        return None


TRANSITION = set(range(21, 31)) | set(range(39, 49)) | set(range(57, 81)) | set(range(89, 113))  # d- and f-block metals


def finish(smi):
    """(stored SMILES, notes): RDKit largest fragment, then neutralized. ('', []) if RDKit cannot read it or it is a
    lone uncharged atom with unpaired electrons."""
    m = mol(smi)
    if m is None:
        return '', []
    if m.GetNumAtoms() == 1 and m.GetAtomWithIdx(0).GetNumRadicalElectrons() and not Chem.GetFormalCharge(m):
        return '', []  # an element's name read as its atom: OPSIN's "oxygen" is [O], so is SABIO-RK's O2 InChI (15582992)
    notes = []
    frags = Chem.GetMolFrags(m, asMols=True)
    if len(frags) > 1:
        metal = lambda x: any(a.GetAtomicNum() in TRANSITION for a in x.GetAtoms())
        if metal(m) and not metal(_lfc.choose(m)) and sum(any(a.GetAtomicNum() == 6 for a in f.GetAtoms()) for f in frags) >= 2:
            return '', ['a metal complex drawn as separate pieces: its largest piece is a ligand, not the compound']  # ferrocenium was cyclopentadiene
        m = _lfc.choose(m); notes.append('largest fragment of a salt/hydrate/mixture')
    before = Chem.MolToSmiles(m)
    m = _unch.uncharge(m)
    out = Chem.MolToSmiles(m)
    if out != before:
        q = Chem.GetFormalCharge(m)
        notes.append('neutralized' + (f' (net charge {q:+d} remains)' if q else ''))
    return out, notes


_imidic = []  # SMARTS of an imidic acid, then of an imidothioic acid: HO-C=N, HS-C=N (a plain double bond, not aromatic)
_amides = {}
AMIDES_NOTE = 'imidic acids drawn as amides (same InChIKey)'


def amides(smi):
    """smi with each imidic acid drawn as its amide (HO-C=N as O=C-NH, HS-C=N as S=C-NH; one per carbon, so carbamic acid
    keeps its OH), or smi itself when it has none or the drawing would change its standard InChIKey. RDKit draws a
    structure it reads from an InChI with the amide's hydrogen on the oxygen, since the InChI leaves a mobile hydrogen's
    place open: SABIO-RK's InChIs (sabio_structure) and the ChEBI entries tools/ref_structures.py rebuilt from their InChI
    where RDKit cannot read ChEBI's own SMILES (N-acetyl-L-histidine, CHEBI:16437, prints its imidazole with no [nH]) gave
    'CC(O)=N[C@@H](...)', nitrocefin '...N=C(O)Cc3cccs3...'. The InChIKey is the amide's either way, so only the drawing
    changes. A lactim in a ring is drawn as its lactam (allantoin, hydantoins, pyroglutamate), but not in an aromatic ring
    (the uracil of ChEBI's UDP-GlcNAc stays 'n3ccc(O)nc3=O'): moving that hydrogen alone leaves the ring's amine drawn as
    an imine where the InChI's drawing had one (ChEBI's GTP 'N=c1nc(O)c2...' would read 'N=c1[nH]c(=O)c2...'), which only
    a tautomer model would settle. Nor where the drawing defines the C=N's E/Z, as no drawing read from an InChI does:
    ChEBI draws such a form on purpose (phenylthioacetohydroximic acid 'O/N=C(\\S)Cc1ccccc1', entries it names as imidic
    acids), and standard InChI leaves that geometry out, so the InChIKey would not say what the redrawing lost."""
    if smi in _amides:
        return _amides[smi]
    m = mol(smi) if smi and '=' in smi and 'N' in smi else None
    if not _imidic:
        _imidic.extend(Chem.MolFromSmarts(f'[{x}X2H1+0]-[CX3]=[NX2+0]') for x in ('O', 'S'))
    used, hits = set(), []
    for p in (_imidic if m is not None else ()):
        for x, c, n in m.GetSubstructMatches(p):
            if c not in used and n not in used and m.GetBondBetweenAtoms(c, n).GetStereo() == Chem.BondStereo.STEREONONE:
                used |= {c, n}; hits.append((x, c, n))
    out = smi
    if hits:
        rw = Chem.RWMol(m)
        for x, c, n in hits:
            rw.GetBondBetweenAtoms(x, c).SetBondType(Chem.BondType.DOUBLE)
            rw.GetBondBetweenAtoms(c, n).SetBondType(Chem.BondType.SINGLE)
            for i in (x, n):
                rw.GetAtomWithIdx(i).SetNumExplicitHs(0); rw.GetAtomWithIdx(i).SetNoImplicit(False)
        try:
            new = rw.GetMol(); Chem.SanitizeMol(new)
            drawn = Chem.MolToSmiles(new)
            k = Chem.MolToInchiKey(m)
            if k and Chem.MolToInchiKey(Chem.MolFromSmiles(drawn)) == k:
                out = drawn
        except Exception:
            pass
    _amides[smi] = out
    return out


def as_amides(smi, notes):
    """(smi, notes) for a structure find_smiles stores: amides drawn as amides (amides), with a note when that changed it."""
    drawn = amides(smi)
    return (drawn, notes + [AMIDES_NOTE]) if drawn != smi else (smi, notes)


# RDKit 2025.09's own heteroatom H shifts (the 1,3 to 1,11 'heteroatom H shift' transforms of its tautomer catalog) with N,
# O or S at both ends and ring atoms between them: a hydrogen moves only between a ring's nitrogens and its exocyclic N, O
# and S, never onto or off a carbon (keto and enol, imine and enamine are other compounds to standard InChI) and never
# through an amide or amidine outside a ring (a polyglutamate's or a peptide's would list thousands of tautomers)
RING_SHIFTS = '''// name<TAB>SMARTS (tools/structures.py ring_tautomer)
1,3 aromatic heteroatom H shift f\t[#7+0!H0]-[#6R1]=[O,#7X2+0]
1,3 aromatic heteroatom H shift r\t[O,#7+0;!H0]-[#6R1]=[#7+0X2]
1,3 heteroatom H shift\t[#7+0,S,O;!H0]-[#7X2R,#6R]=[#7+0,#16,#8]
1,5 aromatic heteroatom H shift\t[#7+0,#16,#8;!H0]-[#6R,#7R]=[#6R]-[#6R,#7R]=[#7+0,#16,#8;H0]
1,5 aromatic heteroatom H shift f\t[#7+0,#16,#8;!H0]-[#6R,nX2]=[#6R,nX2]-[#6R,#7X2R]=[#7X2+0,S,O]
1,5 aromatic heteroatom H shift r\t[#7+0,S,O;!H0]-[#6R,#7X2R]=[#6R,nX2]-[#6R,nX2]=[#7+0,#16,#8]
1,7 aromatic heteroatom H shift f\t[#7+0,#8,#16;!H0]-[#6R,#7X2R]=[#6R,#7X2R]-[#6R,#7X2R]=[#6R]-[#6R,#7X2R]=[#7X2+0,S,O]
1,7 aromatic heteroatom H shift r\t[#7+0,S,O;!H0]-[#6R,#7X2R]=[#6R]-[#6R,#7X2R]=[#6R,#7X2R]-[#6R,#7X2R]=[NX2,S,O]
1,9 aromatic heteroatom H shift f\t[#7+0,O;!H0]-[#6R,#7X2R]=[#6R,#7X2R]-[#6R,#7X2R]=[#6R,#7X2R]-[#6R,#7X2R]=[#6R,#7X2R]-[#6R,#7X2R]=[#7+0,O]
1,11 aromatic heteroatom H shift f\t[#7+0,O;!H0]-[#6R,nX2]=[#6R,nX2]-[#6R,nX2]=[#6R,nX2]-[#6R,nX2]=[#6R,nX2]-[#6R,nX2]=[#6R,nX2]-[#6R,nX2]=[#7X2+0,O]
'''
RING_TAUTOMER_NOTE = 'aromatic lactims and imines drawn as oxo and amino forms (same InChIKey)'
READ_BACK_NOTE = ('an N-H read back from the InChI onto a six-membered ring beside a five-membered one drawn as its canonical '
                  'form (same InChIKey)')
_ring_q = {}
_ring_te = []
_ring_tautomers = {}


def _ring_query(k):
    if not _ring_q:
        _ring_q.update({x: Chem.MolFromSmarts(s) for x, s in (
            ('lactim', '[O,S;X2;H1;+0]-c:[n;X2;+0]'), ('imine', '[N;X2;+0]=!@c'),
            ('lactam', '[#7;R;!H0;+0]~[#6;R]=!@[O,S]'), ('amine', '[#7;!R;!H0;+0]-[#6;R]~[#7;R;H0;+0;X2]'),
            ('annular', '[#7;r5;!H0;+0]@[#6;R2]@[#7;r6]'))})
    return _ring_q[k]


def _ring_enumerator():
    """RDKit's tautomer enumerator with RING_SHIFTS only (RDKit reads transforms from a file: one in the temp folder,
    named by its content)."""
    if not _ring_te:
        path = Path(tempfile.gettempdir()) / f'catlog_ring_shifts_{hashlib.sha256(RING_SHIFTS.encode()).hexdigest()[:12]}.tsv'
        if not path.exists() or path.read_text() != RING_SHIFTS:
            part = path.with_name(f'{path.name}.{os.getpid()}.part')
            part.write_text(RING_SHIFTS)
            os.replace(part, path)
        p = rdMolStandardize.CleanupParameters()
        p.tautomerTransformsFile = str(path)
        _ring_te.append(rdMolStandardize.TautomerEnumerator(p))
    return _ring_te[0]


def _ring_key(t):
    """How a tautomer ranks, the highest first: RDKit's own tautomer score; among its ties more lactams (a ring N-H beside a
    ring C=O or C=S: guanine's and hypoxanthine's N1-H, a pterin's N3-H, where RDKit's own tie-break, the SMILES, gave
    guanosine's N3-H and folate's N1-H), then more exocyclic amines beside a pyridine-type ring N (cytosine's and
    flucytosine's N1-H, not their N3-H; isoguanine's N3-H, as ChEBI and Rhea draw it, not the N1-H of isoguanosine in
    water, so that a compound ChEBI or Rhea draws with no lactim is drawn alike when it reaches CatLog as one), then more
    N-H on a five-membered ring's N beside a ring-fusion atom that is bonded to a six-membered ring's N (a purine's N9-H,
    not its N7-H; a pyrazolo[3,4-d]pyrimidine's N1-H, not its N2-H): every other term ties the two, and the SMILES had
    drawn xanthine and 2,6-diaminopurine 7H, oxypurinol 2H, while ChEBI names these 9H and 1H and Rhea draws them so. Of
    ChEBI's entries drawn without a lactim or imine whose drawing read back from their InChI has one, the lactam term
    brings to ChEBI's drawing the rings RDKit's tie-break draws otherwise. A tuple compared in Python, not one number for
    RDKit's PickCanonical, which takes a C++ int: RDKit's score scaled into one overflows it for a molecule of about nine
    benzene rings (SABIO-RK's dyes 28364 and 28365), and the error kept their imines."""
    n = lambda k: len(t.GetSubstructMatches(_ring_query(k)))
    return rdMolStandardize.TautomerEnumerator.ScoreTautomer(t), n('lactam'), n('amine'), n('annular')


def _read_back_nh(m):
    """The aromatic six-membered-ring N-H atoms of m beside a ring-fusion atom of an aromatic five-membered ring whose
    nitrogens are all pyridine-type (no N-H, no substituent): where RDKit draws a structure from its InChI with the
    five-membered ring quinoid, the 3H-purine of a free 6-aminopurine ('Nc1nc[nH]c2ncnc1-2': adenine, zeatin, kinetin,
    N6-benzyladenine; ChEBI names and Rhea draws them 9H) and the pyridine N-H of 7-azaindoles and 7-deazapurines
    ('c[nH]c3nccc-3': venetoclax's azaindole, ruxolitinib's pyrrolopyrimidine). A nucleoside's N9 carries its sugar, so
    it is never one."""
    ri, out = m.GetRingInfo(), set()
    five = [r for r in ri.AtomRings() if len(r) == 5 and all(m.GetAtomWithIdx(i).GetIsAromatic() for i in r)]
    for r in five:
        ns = [m.GetAtomWithIdx(i) for i in r if m.GetAtomWithIdx(i).GetAtomicNum() == 7]
        if not ns or any(a.GetDegree() != 2 or a.GetTotalNumHs() or a.GetFormalCharge() for a in ns):
            continue
        for i in r:
            for a in m.GetAtomWithIdx(i).GetNeighbors():
                if (a.GetAtomicNum() == 7 and a.GetIsAromatic() and a.GetTotalNumHs() and not a.GetFormalCharge()
                        and ri.IsAtomInRingOfSize(a.GetIdx(), 6) and a.GetIdx() not in r
                        and m.GetBondBetweenAtoms(a.GetIdx(), i).IsInRing()):
                    out.add(a.GetIdx())
    return out


def ring_tautomer(smi):
    """smi with its aromatic lactims and imines drawn as oxo and amino forms, or smi itself when it has none, when they
    cannot be (N1-methyladenine and cyclic ADP-ribose's N1-linked adenine are imines, ABTS an azine), or when the drawing
    would change its standard InChIKey or draw fewer stereocentres and E/Z bonds (a tautomer inverts or adds none, and
    standard InChI leaves out the E/Z of a C=N whose hydrogen can move: ChEBI names some imines with their (Z)). RDKit
    draws an InChI's nucleobases, pterins and flavins with the hydrogens where the InChI leaves them open, as it does
    amides: ChEBI's entries that tools/ref_structures.py rebuilt from their InChI (GTP 'N=c1nc(O)c2...', the uracil of
    UTP and UDP-sugars 'n3ccc(O)nc3=O', FMN, dGTP, TTP, IMP) and SABIO-RK's InChIs (cytidines 'N=c1ccn(R)c(O)n1', folates);
    Rhea's own file draws inosine 'c(O)ncnc'. Moving one hydrogen in such a ring can leave another of its atoms an imine
    (a Kekule form of GTP's guanine with its lactim as lactam is the 2-imino tautomer), so the drawing is RDKit's canonical
    choice (_ring_key) among the tautomers that move hydrogens only between N, O and S through ring atoms (RING_SHIFTS)
    and only within the ring systems holding a lactim (HO-c:n, HS-c:n), an imine on an aromatic carbon or a free base's
    six-membered-ring N-H beside a five-membered ring with no N-H (_read_back_nh: RDKit draws the InChI of adenine, zeatin
    or kinetin as the 3H-purine 'Nc1nc[nH]c2ncnc1-2'), with their exocyclic N, O and S: a side chain, a sugar or another
    ring stays as drawn. Only the tautomers that keep smi's standard InChIKey and draw as many stereocentres and E/Z bonds
    are ranked: standard InChI calls some tautomers RDKit lists another compound (acodazole's amine with its quinoline
    N-H), and a tie that ranked such a one first had kept acodazole's imine. Kept only with fewer lactims and imines than
    smi, or as many and fewer such N-H (an obligatory imine, as in 3-substituted adenines, is not moved about); a molecule
    whose tautomers RDKit cannot all list within its limits keeps its drawing. For ChEBI's entries drawn without a lactim
    or imine whose drawing read back from their InChI has one, this draws the rings as ChEBI does but in a few charged
    entries."""
    if smi in _ring_tautomers:
        return _ring_tautomers[smi]
    out, m = smi, mol(smi)
    try:
        cs = ({h[1] for k in ('lactim', 'imine') for h in m.GetSubstructMatches(_ring_query(k))} | _read_back_nh(m)
              if m is not None else ())
        if cs:
            systems = []  # fused ring systems
            for ring in m.GetRingInfo().AtomRings():
                ring = set(ring)
                for s in [s for s in systems if len(s & ring) > 1]:
                    systems.remove(s); ring |= s
                systems.append(ring)
            zone = set().union(*[s for s in systems if s & cs])
            zone |= {nb.GetIdx() for i in zone for nb in m.GetAtomWithIdx(i).GetNeighbors() if nb.GetSymbol() in ('N', 'O', 'S')}
            res = _ring_enumerator().Enumerate(m)
            if res.status == rdMolStandardize.TautomerEnumeratorStatus.Completed:
                atoms = lambda x: [(a.GetSymbol(), a.GetTotalNumHs(), a.GetFormalCharge()) for a in x.GetAtoms()]
                bonds = lambda x: {(b.GetBeginAtomIdx(), b.GetEndAtomIdx()): b.GetBondType() for b in x.GetBonds()}
                a0, b0 = atoms(m), bonds(m)
                keep = [t for t in res.tautomers if len(atoms(t)) == len(a0)
                        and all(i in zone for i, x in enumerate(atoms(t)) if x != a0[i])
                        and all(i in zone and j in zone for (i, j), x in bonds(t).items() if x != b0.get((i, j)))]
                k, n0 = Chem.MolToInchiKey(m), stereo_count(smi)

                def same(t):  # smi's own compound to standard InChI, drawing as many stereocentres and E/Z bonds
                    s = Chem.MolToSmiles(t)
                    x = mol(s)
                    return s if x is not None and Chem.MolToInchiKey(x) == k and stereo_count(s) == n0 else ''
                ranked = [(_ring_key(t), s) for t in keep if k for s in [same(t)] if s]
                top = max((r for r, _ in ranked), default=None)
                drawn = min((s for r, s in ranked if r == top), default=smi)  # as PickCanonical: the best, then the least SMILES
                new = mol(drawn) if drawn != smi else None
                forms = lambda x: (sum(len(x.GetSubstructMatches(_ring_query(k))) for k in ('lactim', 'imine')),
                                   len(_read_back_nh(x)))  # fewer lactims and imines, else as many and fewer read-back N-H
                if new is not None and forms(new) < forms(m):
                    out = drawn
    except Exception:
        out = smi
    _ring_tautomers[smi] = out
    return out


def as_ring_tautomer(smi, notes):
    """(smi, notes) for a structure find_smiles stores: aromatic lactims and imines drawn as oxo and amino forms, and a
    free base's N-H read back onto its six-membered ring drawn as its canonical form (ring_tautomer), with a note saying
    which when that changed it."""
    drawn = ring_tautomer(smi)
    if drawn == smi:
        return smi, notes
    m = mol(smi)
    lactim = m is not None and any(m.HasSubstructMatch(_ring_query(k)) for k in ('lactim', 'imine'))
    return drawn, notes + [RING_TAUTOMER_NOTE if lactim else READ_BACK_NOTE]


def key(smi, n=25):
    """InChIKey of the stored (neutral, largest-fragment) form; n=14 compares connectivity only."""
    s, _ = finish(smi)
    try:
        return Chem.MolToInchiKey(Chem.MolFromSmiles(s))[:n] if s else ''
    except Exception:
        return ''


def formula(smi):
    """Heavy atoms of the stored (largest-fragment) form, e.g. 'C9O4'; '' if RDKit cannot read it. Hydrogens and charge
    are left out, so H2S, HS- and S2-, or a sugar's ring and open-chain forms, count as one compound."""
    s, _ = finish(smi)
    m = Chem.MolFromSmiles(s) if s else None
    if m is None:
        return ''
    c = Counter(a.GetSymbol() for a in m.GetAtoms() if a.GetAtomicNum() > 1)
    return ''.join(f'{e}{c[e]}' for e in sorted(c))


def stereo_count(smi):
    """Stereocentres and double bonds whose configuration the stored form defines."""
    m = mol(finish(smi)[0])
    if m is None:
        return 0
    return sum(1 for _, c in Chem.FindMolChiralCenters(m, includeUnassigned=True, useLegacyImplementation=False) if c != '?') + \
        sum(1 for b in m.GetBonds() if b.GetStereo() not in (Chem.BondStereo.STEREONONE, Chem.BondStereo.STEREOANY))


_te = None


def tautomer_key(smi):
    """Connectivity (the InChIKey's first block) of RDKit's canonical tautomer of the stored form: 8-oxo-dATP drawn as its
    6-imino tautomer and as 8-oxo-adenine are one compound."""
    global _te
    if _te is None:
        _te = rdMolStandardize.TautomerEnumerator()
    m = mol(finish(smi)[0])
    try:
        return Chem.MolToInchiKey(_te.Canonicalize(m))[:14] if m is not None else ''
    except Exception:
        return ''


def defined_stereo(smi):
    m = mol(smi)
    return bool(m) and any(c != '?' for _, c in Chem.FindMolChiralCenters(m, includeUnassigned=True, useLegacyImplementation=False))


# ---------- lookup cache + network ----------
_cache = None


def cache():
    global _cache
    if _cache is None:
        _cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    return _cache


def save_cache():
    if _cache is not None:
        CACHE.parent.mkdir(exist_ok=True)
        tmp = CACHE.with_name(f'{CACHE.name}.{os.getpid()}.tmp')  # per process: two enrich runs can save at once
        tmp.write_text(json.dumps(_cache, indent=0, ensure_ascii=False))
        tmp.replace(CACHE)


_refused = set()  # hosts that refused this run (429/503 twice, or PubChem's own throttle at Black)
_waited = set()  # hosts we already paused for once this run
_gap = {}  # host -> seconds between requests, set from PubChem's X-Throttling-Control (0.25 s until it says otherwise)
GAP = {'Green': 0.25, 'Yellow': 1.0, 'Red': 4.0}  # PubChem allows 5 requests/s and 400/min per user; Yellow/Red = nearing it
LEVELS = ['Green', 'Yellow', 'Red', 'Black']


def throttle(headers):
    """Worst level in PubChem's X-Throttling-Control header ('Request Count status: Green (0%), Request Time status:
    Green (0%), Service status: Green (10%)'): 'Green', 'Yellow', 'Red' or 'Black'; '' when absent (other hosts, and
    the front end's own 429, which carries no such header)."""
    found = re.findall(r'status:\s*(green|yellow|red|black)\b', str((headers or {}).get('X-Throttling-Control') or ''), re.I)
    return max((s.capitalize() for s in found), key=LEVELS.index, default='')


def pace(host, headers):
    """Follow PubChem's own throttle: slower on Yellow and Red, and no more requests this run on Black (blocked)."""
    level = throttle(headers)
    if level == 'Black':
        _refused.add(host)
    elif level:
        _gap[host] = GAP[level]


def get(url, timeout=60):
    """Bytes, or None for a definite 'no such record' (400/404). Network trouble raises RuntimeError. A host that answers
    429 or 503 (rate limit; 503 'ServerBusy' is PubChem's own throttle answer) twice is not asked again this run (the
    first gets one pause, Retry-After honored up to 120 s): retrying every name cost 12 s each and kept PubChem's block
    going for hours (two enrich runs at once, 2026-10-09); those names stay uncached and are tried on the next run."""
    host = urllib.parse.urlsplit(url).netloc
    if host in _refused:
        raise RuntimeError(f'{host} refused earlier in this run (rate limit): not asked again until the next run')
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                out = r.read()
                pace(host, r.headers)
            time.sleep(_gap.get(host, 0.25))  # <= 4 requests per second while PubChem says Green
            return out
        except urllib.error.HTTPError as e:
            pace(host, e.headers)
            if e.code in (400, 404):
                time.sleep(_gap.get(host, 0.25))
                return None
            if e.code in (429, 503) and host not in _waited and host not in _refused:  # one pause per run: a 429 can
                _waited.add(host)  # be a passing load spike (2026-10-10: one on the run's first request left 1,142 uncached)
                ra = str(e.headers.get('Retry-After') or '')
                time.sleep(min(120, int(ra)) if ra.isdigit() else 30)
                _gap[host] = max(_gap.get(host, 0.25), 1.0)  # then carry on at 1 request/s
                continue
            if e.code in (429, 503) or host in _refused:
                _refused.add(host)
                raise RuntimeError(f'{host} answered {e.code} (rate limit): not asked again this run')
            time.sleep(2 * (attempt + 1))
        except Exception:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f'lookup failed: {url}')


def pubchem(name):
    """PubChem name -> list of {CID, SMILES, ConnectivitySMILES, InChIKey, Title} (cached; [] = no compound)."""
    k = 'pubchem|' + name
    if k not in cache():
        raw = get('https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/' + urllib.parse.quote(greek(name), safe='') +
                  '/property/SMILES,ConnectivitySMILES,InChIKey,Title/JSON')
        props = json.loads(raw).get('PropertyTable', {}).get('Properties', []) if raw else []
        cache()[k] = props
        save_cache()
    return cache()[k]


def provisional(entry):
    """True for a find_smiles result to recompute: an OPSIN answer given while PubChem refused (flagged; older ones are
    those whose name PubChem never answered, since route 7 asks PubChem for every name before OPSIN when it can)."""
    entry = entry or {}
    if entry.get('pubchem_skipped'):
        return True
    m = re.search(r'\[name "(.*?)" = ', entry.get('how', '')) if entry.get('route') == 'opsin' else None
    return bool(m) and 'pubchem|' + m.group(1) not in cache()


def opsin_spelling(name):
    """The name as OPSIN is asked it. OPSIN reads 'thio' after a substituent as an oxygen of the parent replaced by
    sulfur, and puts the substituent on carbon: BRENDA's "5'-deoxy-5'-butylthioadenosine" (15911263) became a
    5'-C-butyl 2'-thioadenosine. After 'L-deoxy', 'L-Rthio' and 'L-R-sulfanyl' are the group R-S- at L: 'L-Rsulfanyl'."""
    return re.sub(r"(?P<l>\d+['′]*)-deoxy-(?P<m>(?:.*?-)?)(?P=l)-(?P<r>.+?yl[)\]]?)-?(?:thio|sulfanyl)(?=[a-z])",
                  lambda x: f"{x['l']}-deoxy-{x['m']}{x['l']}-{x['r']}sulfanyl", name)


def opsin(names):
    """Local OPSIN 2.9.0, one Java call for all names not cached: {name: SMILES or ''}."""
    names = [n for n in dict.fromkeys(n.strip() for n in names if n and n.strip())]
    asked = {n: opsin_spelling(n) for n in names}
    todo = [n for n in dict.fromkeys(asked.values()) if 'opsin|' + n not in cache()]
    if todo:
        jar = REF / 'opsin.jar'
        if not jar.exists():
            raise RuntimeError(f'{jar} missing: run python3 tools/ref_structures.py')
        try:
            out = subprocess.run(['java', '-jar', str(jar), '-osmi'], input='\n'.join(re.sub(r'\s+', ' ', n) for n in todo) + '\n',
                                 capture_output=True, text=True, timeout=600)
        except (OSError, subprocess.SubprocessError) as e:
            raise RuntimeError(f'OPSIN failed: {e}')
        lines = out.stdout.split('\n')
        if out.returncode != 0 or len(lines) < len(todo):
            raise RuntimeError(f'OPSIN failed: {out.stderr[-300:]}')
        for i, n in enumerate(todo):
            cache()['opsin|' + n] = lines[i].strip()
        save_cache()
    return {n: '' if odd_sulfur(cache()['opsin|' + asked[n]]) else cache()['opsin|' + asked[n]] for n in names}


def opsin_ready(names):
    """One OPSIN run (in parts of 1,500 names) for all that find_smiles(name_only=True) will ask OPSIN about these names:
    each name's candidate spellings (lookup_names), these without a trailing bracket (_bare_name), and the peptide
    builder's written-out name. The lookups after it start no Java of their own. A name is_abbrev calls an abbreviation
    is left out: alone it is asked only among its enzyme's Rhea participants. Returns how many names OPSIN was asked."""
    ask = set()
    for name in names:
        if not name or lone_abbreviation(name) or MACRO.search(name) or GENERIC.search(name):
            continue
        for n, _ in lookup_names([name]):
            ask.update((n, _bare_name(n)))
            try:
                pn = peptide_name(n)
            except Exception:
                pn = None
            if pn:
                ask.add(pn[0])
    todo = sorted(n for n in ask if n and len(n) < 400 and 'opsin|' + opsin_spelling(n) not in cache())
    for i in range(0, len(todo), 1500):
        opsin(todo[i:i + 1500])
    return len(todo)


def odd_sulfur(smi):
    """A reading with hydrogen on a sulfur bonded twice more is no compound: OPSIN reads 12742017's loose
    "2'-deoxy-3'-thiacytidine" by keeping the 3'-OH on the ring sulfur. Treated as no reading."""
    m = mol(smi)
    return bool(m) and any(a.GetSymbol() == 'S' and a.GetTotalNumHs() and a.GetDegree() > 1 and not a.GetFormalCharge()
                           for a in m.GetAtoms())


# ---------- local tables (lazy) ----------
_chebi = _rhea = _sabio = _skid = None


def chebi():
    """info: acc -> (stars, name, smiles); by_name: norm -> {acc}; names_of: acc -> [names]; conj: acc -> {acc}."""
    global _chebi
    if _chebi is None:
        if not (REF / 'chebi_compact.tsv.gz').exists():
            raise RuntimeError(f'{REF}/chebi_compact.tsv.gz missing: run python3 tools/ref_structures.py')
        info, by_name, names_of, conj = {}, defaultdict(set), defaultdict(list), defaultdict(set)
        with gzip.open(REF / 'chebi_compact.tsv.gz', 'rt') as f:
            next(f)
            for line in f:
                acc, stars, name, smi = line.rstrip('\n').split('\t')[:4]
                info[acc] = (int(stars or 0), name, smi)
                by_name[norm(name)].add(acc); names_of[acc].append(name)
        with gzip.open(REF / 'chebi_names.tsv.gz', 'rt') as f:
            next(f)
            for line in f:
                acc, name = line.rstrip('\n').split('\t')[:2]
                by_name[norm(name)].add(acc); names_of[acc].append(name)
        for line in open(REF / 'chebi_conj.tsv'):
            a, b = line.split('\t')[:2]
            if a.startswith('CHEBI:'):
                conj[a].add(b); conj[b].add(a)
        _chebi = (info, by_name, names_of, conj)
    return _chebi


def rhea():
    """ec -> {participant}, uniprot -> {participant}, participant -> Rhea name, participant -> Rhea SMILES."""
    global _rhea
    if _rhea is None:
        rxn, ec2p, uni2p, rname, rsmi = {}, defaultdict(set), defaultdict(set), {}, {}
        with open(REF / 'rhea_participants.tsv') as f:
            next(f)
            for line in f:
                rid, _, chebis, ecs = (line.rstrip('\n').split('\t') + ['', '', '', ''])[:4]
                rxn[rid.replace('RHEA:', '')] = {c for c in chebis.split(';') if c.startswith('CHEBI:')}
                for e in re.findall(r'\d+\.\d+\.\d+\.\d+', ecs):
                    ec2p[e] |= rxn[rid.replace('RHEA:', '')]
        for line in open(REF / 'rhea2ec.tsv'):
            f = line.rstrip('\n').split('\t')
            if len(f) == 4 and f[2] in rxn:
                ec2p[f[3]] |= rxn[f[2]]
        for line in open(REF / 'rhea2uniprot_sprot.tsv'):
            f = line.rstrip('\n').split('\t')
            if len(f) == 4 and f[2] in rxn:
                uni2p[f[3]] |= rxn[f[2]]
        for line in open(REF / 'chebiId_name.tsv'):
            a, n = (line.rstrip('\n').split('\t') + [''])[:2]
            rname[a] = n.strip()
        for line in open(REF / 'rhea-chebi-smiles.tsv'):
            a, s = (line.rstrip('\n').split('\t') + [''])[:2]
            rsmi[a] = s
        _rhea = (ec2p, uni2p, rname, rsmi)
    return _rhea


# SABIO-RK compounds whose InChI and SMILES both draw another compound than they name, with no ChEBI ID to set them right:
# read with no drawing, so a lookup goes on to its other routes (2026-12-22). Its 'Aspartic acid-p-nitroanilide' is drawn as
# the urea N-[(4-nitrophenyl)carbamoyl]-beta-alanine; the aminopeptidase substrate of 15668014 and 9546047 is aspartic
# acid's alpha-anilide, as OPSIN reads its printed name. Its "3'-NADPH" (20796) is drawn with the phosphate on the 2'
# carbon, so 7727397's, 14503879's and 2064995's 3'-NADPH had NADPH's structure and NADPH's reactions (23 Dec 2026).
SABIO_WRONG = {'28012', '20796'}


def sabio():
    """compound id -> (name, [InChI], [SMILES], [ChEBI ID]); norm name -> {compound id}; entry id -> [(compound id, name,
    keyed)]. A compound of SABIO_WRONG has no InChI and no SMILES."""
    global _sabio
    if _sabio is None:
        comp, by_name, entry = {}, defaultdict(set), defaultdict(list)
        if not (REF / 'sabio_compounds.tsv.gz').exists():  # no SABIO-RK download here (README: Reactions): its routes find nothing
            _sabio = (comp, by_name, entry)
            return _sabio
        with gzip.open(REF / 'sabio_compounds.tsv.gz', 'rt') as f:
            next(f)
            for line in f:
                cid, name, inchi, smi, chebis = (line.rstrip('\n').split('\t') + [''] * 5)[:5]
                inchi, smi = ('', '') if cid in SABIO_WRONG else (inchi, smi)
                comp[cid] = (name, inchi.split(), smi.split(), [c if c.startswith('CHEBI:') else f'CHEBI:{c}' for c in chebis.split()])
                by_name[norm(name)].add(cid)
        with gzip.open(REF / 'sabio_entry_substrates.tsv.gz', 'rt') as f:
            next(f)
            for line in f:
                eid, cid, name, keyed = line.rstrip('\n').split('\t')
                entry[eid].append((cid, name, keyed == '1'))
        _sabio = (comp, by_name, entry)
    return _sabio


def skid():
    global _skid
    if _skid is None:
        import openpyxl
        _skid = defaultdict(set)
        x = ROOT / 'sources' / 'skid' / 'Main_dataset_v1.xlsx'
        if x.exists():
            rows = openpyxl.load_workbook(x, read_only=True)['Unique_substrates'].iter_rows(values_only=True)
            next(rows)
            for smi, n, *_ in rows:
                if smi and n:
                    _skid[norm(str(n))].add(str(smi).strip())
    return _skid


# ---------- routes: each returns None or {'smiles', 'id', 'how'} (+ 'notes') ----------

MACRO = re.compile(r'\b(t?RNA|DNA|tRNA\w*|protein|albumin|casein|collagen|gelatin|hemoglobin|haemoglobin|cytochrome|ferredoxin|flavodoxin|'
                   r'thioredoxin|histone|immunoglobulin|\w*cellulose|\w*xylan|\w*mannan|\w*glucan|starch|glycogen|chitin|chitosan|pectin|heparin|dextran|amylose|'
                   r'amylopectin|xyloglucan|hyaluronan|hyaluronate|hyaluronic acid|peptidoglycan|lignin|pullulan|inulin|polyphosphate|'
                   r'oligonucleotide|acyl-carrier|peptide\]|\[.*peptide|more|substrate|rRNA|mRNA|prothrombin|plasminogen|'
                   r'tubulin|VAMP-?\d*|ubiquitin|insulin|myoglobin|factor [IVX]+a?|acceptor|ferricytochrome|ferrocytochrome|flavoprotein|'
                   r'residues?\s*\(?\d+\s*[-–]\s*\d+|(?-i:[ACDEFGHIKLMNPQRSTVWY]{16,})|(?-i:[Pp]oly(?:[A-Z(]|\s|-))|(?-i:[A-Za-z]*ACP))\b', re.I)  # a protein stretch ('residues 1-109')
# or a 16+ residue sequence (the peptide builder stops at 15): SABIO-RK's compound 'Protein' or 'p65' is no structure for them;
# an acyl carrier protein written ACP ('benzoyl-holoACP': 24992697's 'benzoyl-ACP' was built as Bz-Ala-Cys-Pro);
# a polymer written 'poly(A)', 'poly-L-lysine', 'poly guluronic acid', 'polyG' (the sweep of 2026-12-05: polyguluronate had
# poly(guanylic acid)'s structure through the abbreviation, poly-L-lysine L-lysine's, a 35-nt poly(A) ApApA's)

AA3_NAME = {'Ala': 'alanine', 'Arg': 'arginine', 'Asn': 'asparagine', 'Asp': 'aspartic acid', 'Cys': 'cysteine',
            'Gln': 'glutamine', 'Glu': 'glutamic acid', 'Gly': 'glycine', 'His': 'histidine', 'Ile': 'isoleucine',
            'Leu': 'leucine', 'Lys': 'lysine', 'Met': 'methionine', 'Phe': 'phenylalanine', 'Pro': 'proline',
            'Ser': 'serine', 'Thr': 'threonine', 'Trp': 'tryptophan', 'Tyr': 'tyrosine', 'Val': 'valine'}
# Spelling variants that resolved most of the top unresolved database names (measured 2026-10-07 on the 500 most
# common unresolved names: N-alpha +499 values, 3-letter amino acids +310, p-/o-nitrophenyl +169, -oside ring +161).
REWRITES = [
    ('N-alpha -> N2', lambda n: re.sub(r'N-?(?:alpha|\u03b1)-', 'N2-', n)),
    ('3-letter amino acid -> name', lambda n: re.sub(r'^([LD])-(' + '|'.join(AA3_NAME) + r')$', lambda m: m.group(1) + '-' + AA3_NAME[m.group(2)], n)),
    ('p-/o-/m- -> 4-/2-/3-', lambda n: re.sub(r'\b([pomPOM])-(nitrophenyl|aminophenyl|chlorophenyl|methylphenyl|nitroanilide)',
                                           lambda m: {'p': '4-', 'o': '2-', 'm': '3-'}[m.group(1).lower()] + m.group(2), n)),
    ('pNP/oNP -> nitrophenyl', lambda n: re.sub(r'\b([pPoO])NP[- ]', lambda m: ('4' if m.group(1).lower() == 'p' else '2') + '-nitrophenyl ', n)),
    ('-oside -> -opyranoside', lambda n: re.sub(r'\b(D-|L-)?(gluc|galact|mann|xyl|fuc|rhamn)oside\b', lambda m: (m.group(1) or '') + m.group(2) + 'opyranoside', n, flags=re.I)),
    ('N,N,N-trimethyl-4-amino -> 4-trimethylammonio', lambda n: re.sub(r'\bN,N,N-trimethyl-(\d+)-amino', r'\1-trimethylammonio', n)),
    ('butyraldehyde -> butanal', lambda n: re.sub(r'(propion|butyr|valer)aldehyde\b', lambda m: {'propion': 'propanal', 'butyr': 'butanal', 'valer': 'pentanal'}[m.group(1).lower()], n, flags=re.I)),
]


NAME_STOP = {'acid', 'reduced', 'oxidized', 'oxidised', 'form', 'salt', 'sodium', 'potassium', 'lithium', 'hydrate', 'free',
             'alpha', 'beta', 'gamma', 'delta', 'epsilon', 'omega', 'dimethyl'}  # shared by unrelated names: not evidence


def rewrites(name):
    """[(variant, rule)] for a name, applying every rule in turn (rules can combine, e.g. p-nitrophenyl ...oside)."""
    out, cur = [], name
    for rule, f in REWRITES:
        v = f(cur)
        if v != cur:
            out.append((v, rule)); cur = v
    return out
GENERIC = re.compile(r'^(?:an? |the )|^(?:mono|di|tri)acylglycerols?$|^(?:fatty acids?|acyl-coas?|lipids?|phospholipids?|ceramides?|'
                     r'sphingomyelins?|phosphatidyl\w+|lysophosphatidyl\w+|glycerophospholipids?|triglycerides?|oligosaccharides?|'
                     r'polysaccharides?|peptides?|polypeptides?|amino acids?|sugars?|alcohols?|aldehydes?|ketones?|esters?)$', re.I)


def group(acc, conj, depth=2):
    g, frontier = {acc}, {acc}
    for _ in range(depth):
        frontier = {y for x in frontier for y in conj.get(x, ())} - g
        g |= frontier
    return g


def rhea_parts(ec='', uniprot=''):
    ec2p, uni2p, _, _ = rhea()
    parts = set()
    for e in re.findall(r'\d+\.\d+\.\d+\.\d+', ec or ''):
        parts |= ec2p.get(e, set())
    for a in re.findall(r'[A-Z0-9]{6,10}', uniprot or ''):
        parts |= uni2p.get(a, set())
    return parts


def rhea_hit(name, ec='', uniprot='', loose=False):
    """A participant of the enzyme's Rhea reactions whose name (or a ChEBI name/synonym of it or of its conjugate
    acid/base) equals the name. loose=True compares names with configuration descriptors removed, so the reaction
    supplies the stereo. Exactly one molecule must match. Returns (hit or None, reason)."""
    info, by_name, names_of, conj = chebi()
    _, _, rname, rsmi = rhea()
    parts = rhea_parts(ec, uniprot)
    if not parts:
        return None, 'no Rhea reactions for this EC/UniProt'
    hits = set()
    # a name ChEBI gives to different compounds counts only as a participant's own name, not as a synonym: ChEBI lists
    # '3-(4-hydroxyphenyl)pyruvate' as a synonym of 3-phenylpyruvate (CHEBI:18005), so PMID 12234181's
    # p-hydroxyphenylpyruvate got phenylpyruvate from EC 1.4.1.20's reaction
    # (by formula: ring and open-chain forms or tautomers of one compound, as ChEBI files fructose 6-phosphate, share it)
    ambiguous = len({formula(info[a][2]) for a in by_name.get(norm(name), ()) if a in info and mol(info[a][2])} - {''}) > 1
    own = lambda x: [rname.get(x, ''), info.get(x, (0, ''))[1]]
    if not loose:
        k = norm(name)
        accs = set() if ambiguous else by_name.get(k, set())
        for p in parts:
            g = group(p, conj)
            if accs & g or any(norm(n) == k for x in g for n in own(x)):
                hits.add(p)
    else:
        k = strip_stereo(name)
        for p in parts:
            if any(strip_stereo(n) == k for x in group(p, conj) for n in own(x) + ([] if ambiguous else names_of.get(x, []))):
                hits.add(p)
    hits = {p for p in hits if mol(rsmi.get(p) or info.get(p, (0, '', ''))[2])}
    if not hits:
        return None, f'no match among {len(parts)} Rhea participants'
    if len({key(rsmi.get(p) or info[p][2]) for p in hits}) != 1:
        return None, f'ambiguous among Rhea participants {sorted(hits)}'
    p = sorted(hits)[0]
    smi = rsmi.get(p) or info[p][2]
    notes = []
    if loose or (not has_stereo(name) and has_stereo(rname.get(p, '')) and defined_stereo(smi)):
        notes.append('stereo/anomer from the Rhea reaction (the name used prints none)')
    src = ' and '.join(x for x in (f'EC {ec}' if ec else '', f'UniProt {uniprot}' if uniprot else '') if x)
    return {'smiles': smi, 'id': p, 'how': f'Rhea {p} "{rname.get(p, "")}", a participant of the reactions of {src}', 'notes': notes,
            'ph73': True}, ''


def chebi_hit(name, min_stars=3):
    """Exact (normalized) ChEBI name or synonym, stars >= min_stars; the top-star hits must be one molecule."""
    info, by_name, _, _ = chebi()
    accs = [a for a in by_name.get(norm(name), ()) if a in info and info[a][0] >= min_stars and finish(info[a][2])[0]]
    if not accs:
        return None
    top = max(info[a][0] for a in accs)
    best = sorted(a for a in accs if info[a][0] == top)
    if len({key(info[a][2]) for a in best}) != 1:
        return None
    return {'smiles': info[best[0]][2], 'id': best[0], 'how': f'ChEBI {best[0]} "{info[best[0]][1]}" ({top} stars), exact name/synonym'}


def _inchi(smi):
    m = mol(finish(smi)[0]) if smi else None
    try:
        return Chem.MolToInchi(m) if m is not None else ''
    except Exception:
        return ''


def inchi_read_back(smi):
    """A structure as its standard InChI reads back in RDKit, so that two drawings of one compound's tautomers come out
    alike; '' when it has none."""
    inchi = _inchi(smi)
    try:
        back = Chem.MolFromInchi(inchi) if inchi else None
    except Exception:
        back = None
    return Chem.MolToSmiles(back) if back is not None else ''


def stereo_layers(smi):
    """The stereo of a structure's standard InChI: {atom: '+' or '-'} (the /m inversion applied), {bond: '+' or '-'}, and
    whether it is absolute (/s1); centres and bonds it leaves open are left out. Read from the InChI, not the drawing, so
    that tautomers compare alike: RDKit draws a SABIO-RK InChI's amides as imidic acids. An InChI of several components
    (a metal bonded to the compound) gives none: each component numbers its atoms from 1 and has its own inversion flag."""
    inchi = _inchi(smi)
    atoms, bonds, inverted, absolute = {}, {}, False, False
    if '.' in (inchi.split('/') + ['', ''])[1]:
        return atoms, bonds, absolute
    for layer in (inchi or '').split('/')[2:]:
        if layer[:1] == 'i':
            break  # the isotopic layer, with stereo of its own
        if layer[:1] == 't':
            atoms = dict(re.findall(r'(\d+)([-+])', layer[1:]))
        elif layer[:1] == 'b':
            bonds = dict(re.findall(r'(\d+-\d+)([-+])', layer[1:]))
        elif layer[:1] == 'm':
            inverted = layer[1:] == '1'
        elif layer[:1] == 's':
            absolute = layer[1:] == '1'
    if inverted:
        atoms = {a: '+' if p == '-' else '-' for a, p in atoms.items()}
    return atoms, bonds, absolute


def stereo_contradicts(smi, other):
    """The stereo elements two structures of one skeleton both define, and define otherwise (another stereoisomer, not
    the same compound drawn with more or less stereo): ['bond 11-3', 'atom 22', ...]; [] when none. Also [] when one is
    the other with stereo left open (products.stereo_fits, either way, on both as their InChIs read back): InChI numbers
    the atoms of a symmetric skeleton by each structure's own stereo, so one number can name mirror-image atoms of the two
    (SABIO-RK's dioctanoyl PIP3, 33351, is ChEBI's CHEBI:84238 with two inositol centres open; review of 21 Dec)."""
    (ta, ba, sa), (tb, bb, sb) = stereo_layers(smi), stereo_layers(other)
    out = [f'bond {b}' for b, p in ba.items() if bb.get(b, p) != p]
    out += [f'atom {a}' for a, p in ta.items() if tb.get(a, p) != p] if sa and sb else []
    if out:
        import products
        a, b = inchi_read_back(smi), inchi_read_back(other)
        if a and b and (products.stereo_fits(a, b) or products.stereo_fits(b, a)):
            return []
    return out


def sabio_chebi_entry(cid, drawing):
    """The ChEBI entry to draw SABIO-RK compound cid by in place of SABIO-RK's own drawing, or '': of the ChEBI IDs it lists
    that are the compound it draws and names (products.sabio_chebis, as the products route reads them: heavy atoms of its
    SMILES, no isotope label it does not draw, of rival isomers the one ChEBI names as SABIO-RK does), the ones ChEBI draws
    and names as SABIO-RK names the compound (products.chebi_named), when they are one structure and either the drawing
    (its InChI's) has other heavy atoms than its SMILES, or they have the drawing's skeleton and every one has stereo the
    drawing contradicts (stereo_contradicts). SABIO-RK's 'CDP' (1302) carries chlordiazepoxide's InChI beside CDP's
    SMILES, ChEBI ID, PubChem and KEGG IDs; its chlorophylls' InChIs leave out the Mg (a standard InChI disconnects a
    metal, and the largest piece is the ligand), its 'Nitric oxide' InChI is nobelium; where none of its ChEBI IDs has its
    SMILES's heavy atoms (its '1,5-Anhydro-D-fructose' SMILES is a hydrate) its InChI stays. Its 'Cellotetraose' (5941)
    draws alpha-maltotetraose under ChEBI's cellotetraose, its 'N-Acetyl-D-mannosamine' (1583) the L sugar, its
    'Dextromethorphan' levomethorphan. Its 'Aristolochene' stays its (+) form: ChEBI files that name as a synonym of
    both enantiomers, so neither rival counts."""
    import products  # its reading of SABIO-RK's ChEBI IDs, so a compound's structure and its reactions agree
    name, _, smis, chebis = sabio()[0].get(str(cid), ('', [], [], []))
    if not (chebis and drawing):
        return ''
    info = chebi()[0]
    kept = products.sabio_chebis({'cid': str(cid), 'chebi': chebis, 'smiles': [s for s in smis if '*' not in s], 'name': name})
    named = [c for c in kept if c in info and info[c][2] and '*' not in info[c][2] and products.chebi_named(c, name)]
    other = len(smis) == 1 and formula(smis[0]) not in ('', formula(drawing))  # its InChI and its SMILES: two compounds
    dk = key(drawing)
    pick = named if other else [c for c in named if dk and key(info[c][2])[:14] == dk[:14]]
    if pick and len({key(info[c][2]) for c in pick}) == 1 and (other or all(stereo_contradicts(drawing, info[c][2]) for c in pick)):
        return pick[0]
    return ''


def sabio_structure(cid):
    """SABIO-RK's drawing of a compound (its InChI, else its SMILES), or ChEBI's structure of the entry it lists under its
    name where its own drawing is another stereoisomer of that entry, or its InChI another compound than its SMILES
    (sabio_chebi_entry)."""
    comp, _, _ = sabio()
    name, inchis, smis, _ = comp.get(str(cid), ('', [], [], []))
    hit = None
    if len(inchis) == 1:
        m = Chem.MolFromInchi(inchis[0])
        if m is not None:
            hit = {'smiles': Chem.MolToSmiles(m), 'id': f'SABIO compound {cid}', 'how': f'SABIO-RK compound {cid} "{name}" (InChI)'}
    if hit is None and len(smis) == 1 and mol(smis[0]):
        hit = {'smiles': smis[0], 'id': f'SABIO compound {cid}', 'how': f'SABIO-RK compound {cid} "{name}" (SMILES)'}
    acc = sabio_chebi_entry(cid, hit['smiles']) if hit else ''
    if acc:
        stars, cname, smi = chebi()[0][acc]
        drawn = 'InChI' if hit['how'].endswith('(InChI)') else 'SMILES'
        why = 'another stereoisomer' if formula(smi) == formula(hit['smiles']) else 'another compound than its SMILES'
        return {'smiles': smi, 'id': acc, 'how': f'ChEBI {acc} "{cname}" ({stars} stars), listed by SABIO-RK compound {cid} '
                f'"{name}" under that name; SABIO-RK\'s own drawing ({drawn}) is {why}'}
    return hit


def sabio_name_in(how):
    """The SABIO-RK compound's name a result's 'how' quotes ('SABIO-RK compound 5941 "Cellotetraose" ...', also after a
    ChEBI entry drawn in its place), else its first quoted name."""
    m = re.search(r'SABIO-RK compound \d+ "([^"]+)"', how or '') or re.search(r'"([^"]+)"', how or '')
    return m.group(1) if m else ''


def sabio_name_hit(name):
    _, by_name, _ = sabio()
    outs = [s for s in (sabio_structure(c) for c in sorted(by_name.get(norm(name), ()))) if s]
    if outs and len({key(o['smiles']) for o in outs}) == 1:
        return outs[0]
    return None


def pubchem_hit(name):
    props = [p for p in pubchem(name) if p.get('SMILES')]
    if not props:
        return None
    p = props[0]
    if len({key(q['SMILES'], 14) for q in props}) > 1:
        return None  # the name maps to compounds of different connectivity: ambiguous, take none
    how = f'PubChem CID {p.get("CID")} "{p.get("Title", "")}" for the name ({len(props)} CID{"s" if len(props) > 1 else ""}'
    how += ', same connectivity, first taken)' if len(props) > 1 else ')'
    return {'smiles': p['SMILES'], 'id': f'CID {p.get("CID")}', 'how': how, 'n_cids': len(props), 'title': p.get('Title', '')}


def skid_hit(name):
    s = skid().get(norm(name), set())
    if len(s) == 1 and mol(next(iter(s))):
        return {'smiles': next(iter(s)), 'id': 'SKiD', 'how': 'SKiD Unique_substrates structure (stereo often missing)'}
    return None


# ---------- peptides ----------
FULL = {'ala': 'alanine', 'arg': 'arginine', 'asn': 'asparagine', 'asp': 'aspartic acid', 'cys': 'cysteine', 'gln': 'glutamine',
        'glu': 'glutamic acid', 'gly': 'glycine', 'his': 'histidine', 'ile': 'isoleucine', 'leu': 'leucine', 'lys': 'lysine',
        'met': 'methionine', 'phe': 'phenylalanine', 'pro': 'proline', 'ser': 'serine', 'thr': 'threonine', 'trp': 'tryptophan',
        'tyr': 'tyrosine', 'val': 'valine'}
ACYL = {'ala': 'alanyl', 'arg': 'arginyl', 'asn': 'asparaginyl', 'asp': 'alpha-aspartyl', 'cys': 'cysteinyl', 'gln': 'glutaminyl',
        'glu': 'alpha-glutamyl', 'gly': 'glycyl', 'his': 'histidyl', 'ile': 'isoleucyl', 'leu': 'leucyl', 'lys': 'lysyl', 'met': 'methionyl',
        'phe': 'phenylalanyl', 'pro': 'prolyl', 'ser': 'seryl', 'thr': 'threonyl', 'trp': 'tryptophyl', 'tyr': 'tyrosyl', 'val': 'valyl'}
ONE = dict(zip('ARNDCQEGHILKMFPSTWYV', ['ala', 'arg', 'asn', 'asp', 'cys', 'gln', 'glu', 'gly', 'his', 'ile', 'leu', 'lys', 'met', 'phe',
                                         'pro', 'ser', 'thr', 'trp', 'tyr', 'val']))
NPRE = r'(?:n(?:-?(?:alpha|a))?-)?'  # a cap on the alpha-amino group: 'N-', 'N-alpha-' (18342021's 'N-α-Z-D-Arg-...'), 'Na-'
NCAP = [(NPRE + r'(?:acetyl|ac)', 'N-acetyl'), (NPRE + r'(?:succinyl|suc)', 'N-succinyl'), (NPRE + r'(?:glutaryl|glt)', 'N-glutaryl'),
        (NPRE + r'(?:benzyloxycarbonyl|carbobenzoxy|cbz|z)', 'N-benzyloxycarbonyl'),
        (NPRE + r'(?:(?:tert-|t-)?butyloxycarbonyl|tert-butoxycarbonyl|boc)', 'N-tert-butoxycarbonyl'),
        (NPRE + r'(?:benzoyl|bz)', 'N-benzoyl'), (NPRE + r'(?:formyl|for|f)', 'N-formyl'), (r'h', '')]
CCAP = [(r'p-nitroanilide|4-nitroanilide|pna|p-na|nitroanilide', '4-nitroanilide'),  # '7-amino-4-methylcoumarin' after a
        # residue is its amide too: 30472839's 'N-acetyl-Gly-Arg-Arg-7-amino-4-methylcoumarin' was not read, so 'GRR-AMC'
        # was built without the acetyl
        (r'7-ami[dn]o-4-methylcoumarin|4-methylcoumarin[ -]7-amide|4-methyl-?coumaryl-7-amide|4-methyl-7-coumarylamide|'
         r'amino-?methylcoumarin|amc|mca', '4-methylcoumarin-7-ylamide'),
        (r'7-ami[dn]o-4-trifluoromethylcoumarin|4-trifluoromethylcoumarin[ -]7-amide|afc', '4-trifluoromethylcoumarin-7-ylamide'),
        (r'2-naphthylamide|beta-naphthylamide|betana|2na|nap', '2-naphthylamide'),
        (r'methyl ester|o-methyl ester|ome', 'methyl ester'), (r'ethyl ester|oet', 'ethyl ester'), (r'nh2|amide', 'amide'), (r'oh', '')]


def peptide_name(name, residues=False):
    """'Ala-Ala-Phe-p-nitroanilide', 'AAF-pNA', 'Suc-AAPF-pNA', 'Z-Gly-Pro-Arg-AMC' -> (OPSIN-readable name,
    L assumed?). One-letter codes only with a cap. None when the name is not a plain (capped) peptide.
    residues=True: the residues and caps as written ('N-succinyl ala-ala-pro-phe 4-nitroanilide'), also for a peptide
    that is not built (a capped C-terminal Glu)."""
    rest = re.sub(r'\s+', ' ', greek(name.strip()))
    rest = re.sub(r'\s*(?:[.·•]\s*\d*\s*(?:HCl|HBr|TFA|AcOH)|,?\s+(?:di)?hydro(?:chloride|bromide))$', '', rest,
                  flags=re.I)  # a salt: 18342021's S-2765 'N-α-Z-D-Arg-Gly-Arg-4-nitroanilide.2HCl'
    ncap = ''
    for pat, val in NCAP:
        m = re.match(rf'(?:{pat})-(?=(?:[DL]-)?[A-Z])', rest, re.I)
        if m and not re.match(r'(?:[DL]-)?(?:' + '|'.join(k.capitalize() for k in FULL) + r')\b', rest):
            ncap, rest = val, rest[m.end():]
            break
    pglu = bool(re.match(r'(?:L-)?(?:pGlu|pyro-?Glu)-|pyroglutamyl-', rest, re.I))
    rest = re.sub(r'^(?:L-)?(?:pGlu|pyro-?Glu)-|^pyroglutamyl-', '', rest, flags=re.I)
    hippuryl = bool(re.match(r'hippuryl-', rest, re.I))
    rest = rest[9:] if hippuryl else rest
    ccap = ''
    for pat, val in CCAP:
        m = re.search(rf'[\s-](?:{pat})$', rest, re.I)
        if m:
            ccap, rest = val, rest[:m.start()]
            break
    toks, res = rest.split('-'), []
    if all(re.fullmatch(r'(?:[DL]-)?[A-Z][a-z]{2}', t) or t in ('D', 'L') for t in toks):
        cfg = ''
        for t in toks:
            if t in ('D', 'L'):
                cfg = t; continue
            m = re.fullmatch(r'(?:([DL])-)?([A-Z][a-z]{2})', t)
            if m.group(2).lower() not in FULL:
                return None
            res.append((m.group(1) or cfg or '', m.group(2).lower())); cfg = ''
    elif re.fullmatch(r'[ACDEFGHIKLMNPQRSTVWY]{2,15}', rest) and (ncap or ccap):
        res = [('', ONE[c]) for c in rest]
    elif re.fullmatch(r'(?:[ACDEFGHIKLMNPQRSTVWY]-){1,14}[ACDEFGHIKLMNPQRSTVWY]', rest) and (ncap or ccap) \
            and not re.match(r'[DL]-', rest):
        res = [('', ONE[c]) for c in rest.split('-')]  # a leading 'L-' or 'D-' is a configuration or Leu/Asp: 25192005's
        # 'L-R-amc' is L-arginine 7-amido-4-methylcoumarin, not Leu-Arg-AMC
    else:
        return None
    if pglu:
        res = [('L', 'pglu')] + res
    if hippuryl:
        ncap, res = 'N-benzoyl', [('', 'gly')] + res
    if residues:
        return f"{ncap} {'-'.join(a for _, a in res)} {ccap}" if res else None
    if not res or (len(res) == 1 and not (ccap or ncap)) or res[-1][1] == 'pglu':
        return None
    if res[-1][1] in ('glu', 'asp') and ccap:
        return None  # C-terminal Asp/Glu with a cap: alpha or side-chain linkage is not stated
    assumed = any(c == '' for c, a in res if a != 'gly')

    def acyl(c, a):
        return '5-oxo-L-prolyl' if a == 'pglu' else (ACYL[a] if a == 'gly' else f'{c or "L"}-{ACYL[a]}')
    c, a = res[-1]
    last = FULL[a] if a == 'gly' else f'{c or "L"}-{FULL[a]}'
    if ccap == 'amide':
        if a in ('asp', 'glu'):
            return None
        last = last[:-1] + 'amide' if last.endswith('ine') else (last + 'amide' if a == 'trp' else None)
        if last is None:
            return None
        tail = ''
    else:
        tail = f' {ccap}' if ccap else ''
    body = ''.join(acyl(*r) + '-' for r in res[:-1]) + last
    body = re.sub(r'(glycyl|L-\w+yl|D-\w+yl|5-oxo-L-prolyl)-(glycyl|glycine)', r'\1\2', body)
    if ncap and ccap == 'amide' and len(res) == 1:  # OPSIN puts the cap of 'N-benzoyl-L-argininamide' on the amide nitrogen
        ncap = ('1-' if a == 'pro' else 'Nalpha-') + ncap[2:]  # (4472038's Bz-Arg-NH2); proline's alpha nitrogen is its ring's 1
    out = ncap + ('-' if ncap and body[0] in 'LD5' else '') + body + tail
    return out, assumed


# ---------- same-paper database names ----------
_db = {}


def close(a, b):
    return abs(a - b) <= 0.02 * max(a, b) or f'{a:.2g}' == f'{b:.2g}'


def db_index(path):
    p = str(path)
    if p not in _db:
        idx = defaultdict(list)
        if not os.path.exists(path):  # no database table yet (tools/db_values.py builds it): no same-paper names
            _db[p] = idx
            return idx
        with open(path) as f:
            next(f)
            for line in f:
                s = line.rstrip('\n').split('\t')  # source, pmid, ec, metric, value, substrate, organism, comment
                if len(s) > 7:
                    m = re.match(r'SABIO (\d+)', s[7]) if s[0] == 'SABIO-RK' else None
                    idx[(s[1], s[3])].append((s[0], float(s[4]), s[5].strip(), m.group(1) if m else ''))
        _db[p] = idx
    return _db[p]


def sabio_compound_of(entry_id, species):
    """The substrate compound of a SABIO-RK entry: the one the parameter names, else the only (keyed) substrate."""
    subs = sabio()[2].get(entry_id, [])
    if species:
        c = [s for s in subs if s[1] == species]
    else:
        c = [s for s in subs if s[2]] or subs
    return c[0][0] if len({s[0] for s in c}) == 1 else ''


def same_paper_names(pmid, substrate, values, db_values_path=DB_VALUES):
    """Database rows (BRENDA, SABIO-RK, OED, SKiD) of the same paper and metric whose value matches one of this
    substrate's catalog values (within 2%), reduced to one name and one SABIO-RK compound by vote: the winner must
    cover more than half of the catalog values that matched anything, with no tie.
    substrate: the catalog's name for it (only quoted in 'how'). values: [(metric, value)] of the catalog rows of this
    substrate in this paper. Returns {'name', 'name_sources', 'name_votes', 'sabio', 'sabio_votes', 'matched',
    'n_values', 'how'}; name/sabio are '' when nothing wins. Pass the result to find_smiles(db_rows=...)."""
    idx = db_index(db_values_path)
    vn, vs, label, srcs, matched = Counter(), Counter(), {}, defaultdict(set), 0
    for metric, value in values:
        try:
            value = float(value)
        except (TypeError, ValueError):
            continue
        names, comps = set(), set()
        for src, v, sub, eid in idx.get((str(pmid), metric), []):
            if not close(v, value):
                continue
            if sub:
                names.add(norm(sub)); label.setdefault(norm(sub), sub); srcs[norm(sub)].add(src)
            if eid:
                c = sabio_compound_of(eid, sub)
                comps.add(c or '?')
        if names or comps:
            matched += 1
        vn.update(names); vs.update(comps - {'?'})

    def pick(v):
        top = v.most_common(2)
        if not top or top[0][1] * 2 <= matched or (len(top) > 1 and top[1][1] == top[0][1]):
            return '', 0
        return top[0]
    n, nk = pick(vn)
    c, ck = pick(vs)
    out = {'name': label.get(n, ''), 'name_sources': ', '.join(sorted(srcs.get(n, ()))), 'sabio': c, 'matched': matched,
           'n_values': len(values)}
    out['how'] = f'"{substrate}" in {"PMID " if str(pmid).isdigit() else "paper "}{pmid}: ' + (
        f'same-paper database name "{out["name"]}" ({out["name_sources"]}; {nk} of {matched} value-matched catalog values)'
        if n else f'no same-paper database name won the vote ({matched} of {len(values)} values matched)')
    if c:
        out['how'] += f'; SABIO-RK compound {c} ({ck} of {matched})'
    out['name_votes'], out['sabio_votes'] = nk, ck
    return out


# ---------- the lookup ----------

_strenda = None


def strenda_hit(pmid, names):
    """A structure the paper's own authors deposited in STRENDA DB for this compound name (sources/strenda_compounds.tsv)."""
    global _strenda
    if _strenda is None:
        _strenda = {}
        p = ROOT / 'sources' / 'strenda_compounds.tsv'
        if p.exists():
            for line in open(p):
                f = line.rstrip('\n').split('\t')
                if len(f) > 3 and f[0] != 'pmid':  # header; ids may be stand-ins (NP...) for papers with no PMID
                    _strenda[(f[0], norm(f[2]))] = (f[3], f[1], f[5], f[6])
    for n in names:
        hit = _strenda.get((str(pmid), norm(n))) if n else None
        if hit:
            return {'smiles': hit[0], 'id': f'STRENDA {hit[1]}' + (f' / {hit[2]}' if hit[2] else ''),
                    'how': f'deposited by the paper\'s authors in STRENDA DB ({hit[1]}) for "{n}"'}
    return None


LABEL = re.compile(r'(?:(?:compound|substrate|peptide|cpd\.?)\s*)?\d+[a-z]?|(?:[RS][pc]){1,2}(?:/(?:[RS][pc]){1,2})*-\d+[a-z]?',
                   re.I)  # the paper's number for a compound, also with its stereo label ('Sp-1', 'Rp/Sp-3', 'RpRc-4': 20701311)
QUALIFIERS = {'racemic', 'compound', 'complex', 'mixture', 'isomer', 'peptide', 'substrate', 'analog', 'analogue', 'labeled',
              'labelled', 'form'}


def _words(x):
    return {t for t in re.findall(r'[a-z0-9]{4,}', greek(x or '').lower()) if t not in NAME_STOP}


def _bare_name(n):
    return re.sub(r'\s*\([^()]*\)\s*$', '', n or '').strip()  # 'pantetheine (2)', 'ATP (Mn2+ complex)'


def _is_full(n):
    """A name spelled out in words (not 'Np-Pan (34)', 'racemic OMVR', 'compound 12')."""
    return any(w[1:].islower() and w.lower() not in QUALIFIERS for w in re.findall(r'[A-Za-z]{4,}', greek(n or '')))  # not RpRc


def _related(db_name, printed, spelled=True, loose=True):
    """A database's name and a printed name share a word (or (loose) one word contains the other, or they differ by a
    typo: pantheteine), one name contains the other (ATP in MgATP, testosterone in (6,6-2H2)testosterone), or (spelled)
    the database's name abbreviates the printed one (ATP: adenosine triphosphate). NADH and NADPH are not related."""
    import difflib
    a, b = _words(db_name), _words(printed)
    na, nb = norm(db_name), norm(_bare_name(printed))
    if a & b or loose and any(len(x) >= 5 and len(y) >= 5 and (x in y or y in x) for x in a for y in b):
        return True
    if len(na) >= 3 and len(nb) >= 3 and (na in nb or nb in na):
        return True
    if loose and any(len(x) >= 6 and len(y) >= 6 and difflib.SequenceMatcher(None, x, y).ratio() >= 0.85 for x in a for y in b):
        return True
    return spelled and _is_full(printed) and is_abbrev(db_name) and sh_match(db_name, _bare_name(printed))


def printed_fit(smi, db_name, own_names, either=False):
    """Is a structure found under a database's name (db_name) the compound the paper names (own_names: the printed
    names, the paper's definitions)? Its molecular formula is that of OPSIN's reading of a printed name, when OPSIN
    reads one; otherwise db_name is related to a printed full name (_related), or no full name is printed.
    either=True (a SABIO-RK compound, curated per entry; a hit found under an abbreviation): refused only when OPSIN
    reads a printed name with other heavy atoms (hydrogens left out: OPSIN reads 3010873's 'N-ethyldibenzopyrazine
    ethylsulfate' as the dihydro base). A related name does not save it: SABIO-RK's structure can be garbled (12514023's
    bicyclo[3.2.0]heptenone; 21352863's 4-biphenylcarbaldehyde is 4-acetylbiphenyl) or another compound (12665427's
    acetylthiocholine got acetylcholine)."""
    names = [n for n in own_names if n]
    read = [x for x in opsin(names + [_bare_name(n) for n in names]).values() if x]
    if either:
        f = {formula(x) for x in read} - {''}
        return not f or formula(smi) in f
    f = {mformula(x) for x in read} - {''}
    full = [n for n in names if _is_full(n)]
    return mformula(smi) in f if f else (any(_related(db_name, n) for n in full) or not full)


def other_substrate(db_name, own_names, paper_names):
    """db_name is another compound the paper prints (a substrate or co-substrate of other rows) and unrelated to this
    one's printed names: the value vote paired that compound's values (25296188's acceptors got D-glucose). A shared
    word only, not a word inside another: 'phosphate' in 'bisphosphate' gave 11779234's deuterated DHAP its FBP."""
    own = [n for n in own_names if n]
    others = {norm(x) for x in paper_names} - {norm(n) for n in own}
    return norm(db_name) in others and not any(_related(db_name, n, spelled=False, loose=False) for n in own)


def mformula(smi):
    """Molecular formula of the stored (neutral, largest-fragment) form, hydrogens included: ring and open-chain
    sugars agree, NADH and NADPH or farnesol and farnesal do not. '' if RDKit cannot read it."""
    from rdkit.Chem.rdMolDescriptors import CalcMolFormula
    s, _ = finish(smi)
    m = Chem.MolFromSmiles(s) if s else None
    return CalcMolFormula(m) if m is not None else ''


# ---------- an ester is not its acid, nor a locant another ----------
# norm() drops spaces and primes, so 'phenyl acetate' (the ester) and 'phenylacetate' (the acid) share a key, as do
# 2-hydroxychalcone and 2'-hydroxychalcone; a database can drop the space too (SABIO-RK files 16407305's and 15716038's
# esterase substrates as its compounds 'Phenylacetate' and '1-Naphthylbutanoic acid')
ACID_WORD = re.compile(r'[a-z]+(?:ate|ite)\b|[a-z]+ic acid\b')
NOT_CARBON_ACID = re.compile(r'(?:di|tri|pyro|thio|hydrogen)?(?:phosphate|sulfate|sulphate|nitrate|nitrite|nitronate|'
                             r'borate|carbonate|arsenate|selenate|sulfite)\b|glucosinolate')
ON_THE_ACID = re.compile(r"(?:alpha|beta|gamma|delta|epsilon|omega|[NOS]|Se|N\d+|O\d+|Nalpha|Nepsilon)'?-")
LOCANT_DIGITS = re.compile(r"\d+['′]*")


def yl_marks(name):
    """Where a name puts an '-yl' group before the name of a carbon acid, keyed by position in norm(name): 'S' with a space
    between (the ester: 'phenyl acetate'), 'J' joined (the acid the group substitutes: 'phenylacetate',
    '(4-chlorophenyl)acetate'), 'H' with a hyphen (either). A space before '...ic acid' is the acid spelt loosely
    ('3,4-dihydroxyphenyl propionic acid'), and so is one after a group whose locant is on the acid ('alpha-keto-beta-methyl
    valerate', '3-O-methyl gallate'); phosphate, sulfate, carbonate and the like have no carbon the group could take."""
    s0 = greek(name or '')
    s = s0.lower()
    out = {}
    for m in re.finditer(r'yl(\s+|-|\))?(?=[a-z])', s):
        rest = s[m.end():]
        w = ACID_WORD.match(rest)
        if not w or NOT_CARBON_ACID.match(rest):
            continue
        sep = m.group(1) or ''
        kind = 'H' if sep == '-' else ('S' if sep.strip() == '' and sep else 'J')
        loc = re.search(r"([A-Za-z0-9'\u03b1-\u03c9]+-)?[A-Za-z]+$", s0[:m.start() + 2])
        if kind == 'S' and (w.group(0).endswith(' acid') or loc and loc.group(1) and ON_THE_ACID.fullmatch(loc.group(1))):
            continue
        out[len(norm(s[:m.start() + 2]))] = kind
    return out


def ester_joined(a, b):
    """a writes an ester ('naphthyl acetate', 'phenyl acetate') with the same letters, locants aside, as b writes the acid
    that the '-yl' group substitutes ('1-naphthylacetic acid', 'phenylacetate'): two compounds of one formula."""
    canon = lambda x: LOCANT_DIGITS.sub('', re.sub(r'(yl[a-z]+)ic acid\b', r'\1ate', greek(x or '').strip(), flags=re.I))
    ca, cb = canon(a), canon(b)
    if norm(ca) != norm(cb):
        return False
    ma, mb = yl_marks(ca), yl_marks(cb)
    return any(ma[i] == 'S' and mb[i] == 'J' for i in ma.keys() & mb.keys())


def _primes(s):
    return re.sub('[\u2032\u2019\u2018`\u02b9]', "'", (s or '').replace('\u2033', "''"))


def locants_differ(a, b):
    """The same name but for its locant digits or primes: '2-' and '1-bromopropane', '4-' and '3-hydroxyoctanoate',
    "2'-deoxy-2'-fluoro-" and "2'-deoxy-2-fluoroadenosine" (norm() drops the prime too)."""
    ca, cb = (re.sub(r'pyrophosphate', 'diphosphate', _primes(greek(x or '')).strip().lower()) for x in (a, b))
    la, lb = LOCANT_DIGITS.findall(ca), LOCANT_DIGITS.findall(cb)
    return bool(la) and la != lb and LOCANT_DIGITS.sub('#', ca) == LOCANT_DIGITS.sub('#', cb)


def hydrolase(ec):
    """The enzyme hydrolyses (EC 3), or its EC is not known."""
    classes = set(re.findall(r'(?<![\d.])([1-7])\.(?:\d+|-)', ec or ''))
    return not classes or '3' in classes


def named_isomer(smi, printed, ec='', looked_up='', filed=(), db_name=''):
    """A structure is another compound than the paper's when a name it came under differs from the paper's only in its
    locant digits or primes, or joins to the acid an '-yl' group the other name writes as an ester, and OPSIN reads the
    printed full name (else a printed name) with no reading of the structure's connectivity. looked_up, filed: the name
    a lookup was given and the hit's names under that name's key (norm drops spaces and primes), every one of them
    unlike it: ChEBI's 1-naphthylacetate came for '1-naphthyl acetate' in 8 esterase papers, SABIO-RK's phenylacetic
    acid for 'phenyl acetate' in 13, ChEBI's 2'-hydroxychalcone for 22302521's 2-hydroxychalcone; or some of them, when a
    printed full name other than the name looked up reads as another compound (ChEBI files o-aminoacetophenone as
    '2-aminoacetophenone' too, and NP53A1EB2C prints 2-amino-1-phenylethan-1-one; MTA is also ChEBI's
    '5-Methylthioadenosine', and OPSIN misreads 5'-methylthioadenosine). db_name: a database's
    name, set against each printed name: 16779705's naphthyl acetate had SABIO-RK's 1-naphthylacetic acid, 23003572's
    1-naphthyl butanoate BRENDA's 2-naphthyl butanoate, 28928379's 2-bromopropane 1-bromopropane. printed: the printed
    names. For an enzyme that is not a hydrolase the space alone does not make an ester: 10583384's aromatic
    2-hydroxyacid dehydrogenase oxidizes 'Phenyl lactate', phenyllactate. Returns the reason, or ''."""
    ester = hydrolase(ec)
    clash = lambda a, b: (f'"{b}" is "{a}" with other locants' if locants_differ(a, b) else
                          f'"{b}" is the acid of the ester "{a}"' if ester and ester_joined(a, b) else '')
    names = [n for n in printed if n]
    found = [clash(looked_up, x) for x in filed] if looked_up else []
    why = next((c for p in names if p.lower() != db_name.lower() for c in [clash(p, db_name)] if c), '') if db_name else ''
    if not (any(found) or why):
        return ''
    tk = tautomer_key(smi)
    full = full_names(names) or names

    def other(by):  # OPSIN reads these printed names, and no reading has the structure's connectivity
        read = [x for x in opsin(by + [_bare_name(n) for n in by]).values() if x] if by and tk else []
        return bool(read) and tk not in {tautomer_key(x) for x in read}

    if found and all(found) and other(full):
        return f'{found[0]}, and OPSIN reads the printed name as another compound'
    # the hit's names spell both isomers: a printed full name other than the name looked up decides (NP53A1EB2C's
    # 2-amino-1-phenylethan-1-one; not 18342331's '5′-methylthioadenosine (MTA)', the name looked up printed again)
    rest = [f for f in full if norm(_bare_name(f)) != norm(_bare_name(looked_up))]
    if any(found) and other(rest):
        return f'{next(c for c in found if c)}, and OPSIN reads the printed full name as another compound'
    if why and other(full):
        return f'{why}, and OPSIN reads the printed name as another compound'
    return ''


def filed_names(hit, route, n, loose=False):
    """The names of a lookup's hit that matched the name n (norm's key, which spaces do not change): a ChEBI entry's
    names, a Rhea participant's and its conjugates', a SABIO-RK compound's. loose: also the names rhea_hit's
    descriptor-free pass matched (strip_stereo's key), Rhea's own names of the conjugates among them."""
    if route in ('chebi', 'chebi_2star', 'rhea') and str(hit.get('id', '')).startswith('CHEBI:'):
        info, _, names_of, conj = chebi()
        accs = group(hit['id'], conj) if route == 'rhea' else [hit['id']]
        names = [x for a in accs for x in names_of.get(a, []) + [info.get(a, (0, ''))[1]]]
        if route == 'rhea':
            names += [rhea()[2].get(a, '') for a in (sorted(accs) if loose else [hit['id']])]
    elif route == 'sabio_name':
        names = re.findall(r'SABIO-RK compound \d+ "([^"]+)"', hit.get('how', ''))
    else:
        return []
    return [x for x in dict.fromkeys(names) if x and (norm(x) == norm(n) or loose and route == 'rhea'
                                                      and strip_stereo(x) == strip_stereo(n))]


# ---------- a name that stands alone ----------
# The earlier version's records (tools/site_release.py base_products) carry a substrate name and nothing else of their
# paper: no second printed name, no text, no values a database could be matched by. find_smiles(name_only=True) looks such
# a name up with what a paper would have settled left out or checked by the name itself (22 Dec 2026; each kind below was
# a wrong answer when the structures of records that have one were hidden and looked up again).

def spelling(name, loose=False):
    """A name as a hit for it must be filed: norm()'s key (case, Greek letters, spaces, hyphens, commas and brackets aside;
    a subscript or a charge read with or without its brackets, 'H(2)O', 'NAD(+)'), and (loose) its configuration descriptors
    and ring-form words left out as strip_stereo leaves them, but with what norm drops and another compound differs by
    kept: primes (reverse T3, 3,3',5'-triiodothyronine, is not T3's '3,3',5-'), a lone letter in brackets after a name
    ('NAD(P)+' is NAD+ or NADP+, not 'NADP(+)'), a count after a bracket ('(phosphate)3' is three units, not ChEBI's
    'phosphate(3-)') and a minus at the end, which is a charge as a plus is ('O2-', 'O2.-' and 'O2(-)' are superoxide, not
    the 'O2' norm reads: under superoxide dismutase the name took dioxygen, its reaction's other participant)."""
    s = _primes(re.sub(r'<[^>]+>', '', greek(name or ''))).strip()
    s = s.replace('\u2212', '-').replace('\u2013', '-').replace('\u207b', '-')
    s = _no_stereo(s) if loose else re.sub(r'(\d)-p\b', r'\1-phosphate', s.lower())
    s = s.replace('sulph', 'sulf').replace('[', '(').replace(']', ')').replace('{', '(').replace('}', ')')
    s = re.sub(r'\(([.\u2022\u00b7]?\d*[+-])\)', r'\1', s)  # a charge in brackets is that charge: 'phosphate(3-)', 'nad(+)'
    s = re.sub(r'\)\s?(n|\d+)(?![a-z0-9+-])', r')#\1', s)  # a count after a bracket
    s = re.sub(r'(?<=[a-z])\(([a-z])\)', r'~\1~', s)  # a lone letter in brackets after a name: either with it or without
    s = re.sub(r'(?<=[a-z0-9)])[.\u2022\u00b7]?-$', '!', s)  # a minus that ends the name: the anion's charge
    return re.sub(r"[^a-z0-9+'#~!]", '', s)


def chebi_isomer(name, smi):
    """ChEBI's own entry of this name (its name, case aside, not a synonym) where its drawing is another stereoisomer
    than smi (the same skeleton, stereo both define and define otherwise: stereo_contradicts): its ChEBI ID, else ''."""
    info, by_name, _, _ = chebi()
    mine, want = key(smi, 14), (name or '').strip().lower()
    for a in sorted(by_name.get(norm(name), ())):
        _, own, other = info.get(a, (0, '', ''))
        if own.strip().lower() == want and other and mine and key(other, 14) == mine and stereo_contradicts(smi, other):
            return a
    return ''


def lone_refutes(hit, route, n, ec=''):
    """Why a hit for a name that stands alone (find_smiles' name_only) is another compound than the name says, or '':
    - its drawing is in pieces that are no salt's (products.protonation_of): the name was read as two compounds, and the
      largest would be kept (OPSIN's '2-mercaptoethanol glutathione disulfide' as glutathione disulfide);
    - none of the names it matched under is spelled as the name (spelling: primes, 'NAD(P)', a count after a bracket, a
      minus at its end: 'O2-' is not the 'O2' of superoxide dismutase's reaction), or
      each joins to the acid an '-yl' group the name writes as an ester (ester_joined, for a hydrolase as named_isomer has
      it);
    - ChEBI gives the name itself to another stereoisomer (chebi_isomer): 'Nerol' took geraniol, a participant of the
      enzyme's reaction, through geraniol's synonym '(E)-nerol' read without its descriptor (rhea_hit's loose pass)."""
    smi = hit['smiles']
    if '.' in smi:
        import products
        if not products.protonation_of(smi, finish(smi)[0]):
            return 'drawn in pieces that are no salt: the name read as two compounds'
    filed = filed_names(hit, route, n, loose=True)
    if filed:
        ester = hydrolase(ec)
        # a name the hit is filed under may add a charge the name leaves out ('Gln' is ChEBI's 'gln(-)'), never lack the name's
        same = lambda a, c: a == c or a == c + '!'  # noqa: E731
        if not any((same(spelling(x), spelling(n)) or route == 'rhea' and same(spelling(x, True), spelling(n, True)))
                   and not (ester and ester_joined(n, x)) for x in filed):
            return (f'filed as "{filed[0]}", another spelling than the name (primes, a bracket\'s letter or count, a charge at '
                    'its end, an ester\'s space)')
    other = chebi_isomer(n, smi)
    if other:
        return f'ChEBI gives the name itself to another stereoisomer ({other})'
    return ''


# ---------- the printed full name decides ----------
# Building blocks a name can name, by kind: an amino-acid residue, a nucleobase (or its nucleoside), the pyridine base of a
# dinucleotide, a sugar. Patterns read the lower-case name and start a word ('alanyl', not phenylalanyl's alanyl).
BLOCKS = {
    'residue': [('Phe', r'phenylalan(?:ine|yl)'), ('Ile', r'isoleuc(?:ine|yl)'), ('Nle', r'norleuc(?:ine|yl)'),
                ('Nva', r'norval(?:ine|yl)'), ('A2pm', r'diaminopimel(?:ic|ate|oyl|yl)'), ('Orn', r'ornith(?:ine|yl)'),
                ('Hse', r'homoser(?:ine|yl)'),  # 18627130's 'CBZ-HSL' (homoserine lactone) was built as Cbz-His-Ser-Leu
                ('Ala', r'alan(?:ine|yl)'), ('Arg', r'argin(?:ine|yl)'), ('Asn', r'asparagin(?:e|yl)'),
                ('Asp', r'aspart(?:ic|ate|yl)'), ('Cys', r'cystein(?:e|yl)'), ('Gln', r'glutamin(?:e|yl)'),
                ('Glu', r'glutam(?:ic|ate|yl)'), ('Gly', r'glyc(?:ine|yl)'), ('His', r'histid(?:ine|yl)'), ('Leu', r'leuc(?:ine|yl)'),
                ('Lys', r'lys(?:ine|yl)'), ('Met', r'methion(?:ine|yl)'), ('Pro', r'prol(?:ine|yl)'), ('Ser', r'ser(?:ine|yl)'),
                ('Thr', r'threon(?:ine|yl)'), ('Trp', r'tryptoph(?:an|yl)'), ('Tyr', r'tyros(?:ine|yl)'), ('Val', r'val(?:ine|yl)')],
    'base': [('hypoxanthine', r'hypoxanth|inosin'), ('xanthine', r'xanth(?:ine|osine|yl)'), ('adenine', r'adenin|adenos|adenyl'),
             ('guanine', r'guanin|guanos|guanyl'), ('cytosine', r'cytosin|cytid'), ('uracil', r'uracil|urid'),
             ('thymine', r'thymin|thymid'), ('thionicotinamide', r'thionicotinamid'), ('nicotinamide', r'nicotinamid'),
             ('nicotinate', r'nicotin(?:ate|ic)')],
    'sugar': [('glucose', r'glc(?![a-z])|glcnac|gluco(?:s|py|fu)'), ('galactose', r'gal(?![a-z])|galnac|galacto(?:s|py|fu)'),
              ('mannose', r'man(?![a-z])|mannac|manno(?:s|py|fu)'), ('fructose', r'fru(?![a-z])|fructo(?:s|py|fu)'),
              ('xylose', r'xyl(?![a-z])|xylo(?:s|py|fu)'), ('arabinose', r'ara(?![a-z])|arabino(?:s|py|fu)'),
              ('fucose', r'fuc(?![a-z])|fuco(?:s|py)'), ('rhamnose', r'rha(?![a-z])|rhamno(?:s|py)')],
}
RESIDUE_CODES = {**{k: k for k in AA3_NAME}, 'Orn': 'Orn', 'Nle': 'Nle', 'Nva': 'Nva', 'A2pm': 'A2pm', 'Dpm': 'A2pm', 'DAP': 'A2pm'}


def blocks(name):
    """{(kind, block)}: the building blocks a name names ('L-Ala-gamma-D-Glu-meso-A2pm' -> the residues Ala, Glu, A2pm).
    A residue after 'des' is one the compound lacks: ChEBI calls angiotensin III '[des-Asp1]-angiotensin II'."""
    text = re.sub(r'(?<![A-Za-z])[Dd]es-?[\[(]?(?:[A-Z][a-z]{2}|[A-Za-z]+yl)\d*[\])]?', ' ', greek(name or ''))
    out = {(kind, b) for kind, table in BLOCKS.items() for b, pat in table if re.search(rf'(?<![a-z])(?:{pat})', text.lower())}
    return out | {('residue', RESIDUE_CODES[c]) for c in re.findall(rf'(?<![A-Za-z])({"|".join(RESIDUE_CODES)})(?![a-z])', text)}


def holds(smi, part):
    """The stored form of smi holds every heavy atom and bond of part's (OPSIN read part of a name: 'uridine
    5'-diphosphate-N-acetylglucosamine' as UDP, 'cytidine 5'-monophosphate-N-acetylneuraminic acid' as Neu5Ac)."""
    a, b = mol(finish(smi)[0]), mol(finish(part)[0])
    return bool(a and b and a.HasSubstructMatch(b))


def hit_names(route, hit_id, how, n):
    """Every name a hit is known by: the name it was found under, and a ChEBI entry's names and synonyms (its conjugate
    acids and bases too) and Rhea's name, else the one name its source gives (PubChem's title with that title's ChEBI
    synonyms, a SABIO-RK compound's name, the peptide written out)."""
    info, by_name, names_of, conj = chebi()
    out = [n]
    if str(hit_id).startswith('CHEBI:'):
        rname = rhea()[2]
        return out + [x for a in group(hit_id, conj) for x in names_of.get(a, []) + [info.get(a, (0, ''))[1], rname.get(a, '')] if x]
    first = re.findall(r'"([^"]+)"', how or '')[:1] if route != 'opsin_over_pubchem' else []  # its PubChem title is not OPSIN's
    out += first
    if route == 'pubchem' and first:
        out += [x for a in by_name.get(norm(first[0]), ()) for x in names_of.get(a, [])]
    return out


def printed_full(given):
    """The printed full name full_name_refutes compares with: substrate_full_name when a second name is printed, else ''."""
    return given[0] if len(given) > 1 and not LABEL.fullmatch(_bare_name(given[0])) else ''


def of_full(n, why, given):
    """The name n is the printed full name itself, or a spelling of it (a rewrite)."""
    full = printed_full(given)
    return bool(full) and (norm(n or '') == norm(full) or (why or '').endswith(f'from "{full}"'))


# a peptide written in one-letter codes: 8 or more residues (shorter capital runs are abbreviations as often: DMAPP,
# NADPH, SAICAR, SEPHCHC), and two residues written in three-letter codes
SEQUENCE = re.compile(r'(?:peptide\s+)?[ACDEFGHIKLMNPQRSTVWY]{8,}(?:-NH2|-OH)?')
RESIDUES = re.compile(rf'(?<![A-Za-z])(?:{"|".join(AA3_NAME)})-(?:[DL]-)?(?:{"|".join(AA3_NAME)})(?![a-z])')
CONFIG = re.compile(r'(?<![A-Za-z])(?:DL|[DLRSEZ])(?=-)')  # a configuration prefix ('D-', 'DL-'): capitals, not an abbreviation


def full_names(given):
    """The printed names that spell the compound out (stray_names compares a hit for another printed name with them):
    a name in words, also one is_abbrev calls an abbreviation only for its configuration prefix ('2-keto-D-gluconate',
    'L-3-hydroxybutyrate', 'DL-phosphinothricin'; not 'deamino-NADP', whose PubChem record is NADPH), a name longer than
    20 characters, and a peptide written residue by residue that the peptide builder reads, or in 8 one-letter codes or
    more ('Tyr-Gly-Ala-Phe-Met', 'KVATVQSKMSD', 'peptide SGKGPRQITA'; not 'cyclo-L-Trp-L-His', whose first PubChem record
    is the D-Trp isomer). Not a compound's number in its paper ('peptide 19 (HPFHL)'), nor a short name with no word in
    it: is_abbrev misses a lowercase-led abbreviation, so 28323896's 'dP' would switch off its own guard and get ChEBI's
    Asp-Pro (24401123's 'pTp' got p-terphenyl)."""
    return [n for n in given if not LABEL.fullmatch(_bare_name(n)) and (
        _is_full(n) and not is_abbrev(CONFIG.sub('', n)) or len(n) > 20 or SEQUENCE.fullmatch(n)
        or RESIDUES.search(n) and peptide_name(n))]


def chebi_aliases(accs):
    """Every ChEBI name and synonym of the entries and of their conjugate acids and bases (one compound, as stored)."""
    info, _, names_of, conj = chebi()
    return [x for a0 in accs for a in group(a0, conj) for x in names_of.get(a, []) + [info.get(a, (0, ''))[1]] if x]


ALKYL = {'methyl', 'ethyl', 'propyl', 'butyl', 'diethyl', 'dipropyl', 'dibutyl'}  # substituents of countless compounds, as
# NAME_STOP's 'dimethyl': 24214982's 'UXX' (a xylan oligosaccharide with a 4-O-methyl group) got PubChem's adenosine urea
# with a methyl, 21315388's dECP (diethyl coumaryl phosphate) diethyl (cyanomethyl)phosphonate
PHOSPHATE_OF = re.compile(r"^(?:[dl]-|[dl]-myo-|myo-)?([a-z]{4,})\s+(?:\d['′]*-)?(?:mono|di|tri|tetra)?phosphate$")


def parent_clash(full, names):
    """A printed full name '<parent> <locant>-<n>phosphate' with a one-word parent, and a hit whose names give that ending
    only to other one-word parents and never name that parent: two compounds whose names share only the phosphate
    (33283177's remdesivir 5'-triphosphate got ribavirin 5'-triphosphate under 'RTP', 17616624's D-myo-inositol
    monophosphate ChEBI's inosine 5'-monophosphate under 'IMP'; SABIO-RK's compound 'IMP', whose names stray_names does not
    judge, still gives it)."""
    of = lambda x: (PHOSPHATE_OF.match(greek(x or '').strip().lower()) or [None, ''])[1]
    mine = {of(f) for f in full} - {''}
    theirs = {of(x) for x in names} - {''}
    return bool(mine and theirs) and not mine & theirs and not any(p in greek(x).lower() for p in mine for x in names)


def stray_names(names, n, why, given, smi=''):
    """A hit for a printed short name (an abbreviation, a label) is another compound when it shares no word with the
    printed names that spell the compound out (full_names; an alkyl group is no shared word, nor a phosphate ending of two
    different parents: parent_clash), is not one of them with another spelling (90% alike: 25049233's
    bisnorcholesta-1,4-diene-22-oyl CoA is PubChem's bisnorchola-1,4-dien-22-oyl-CoA), and does not have the connectivity
    of OPSIN's reading of one with no less stereo (17158155's L-dC is PubChem's torcitabine, whose L OPSIN's reading of
    L-2'-deoxycytidine lacks; a FAGLA record with no L-Leu loses to OPSIN's reading): 'HP' is His-Pro but
    hydroxypyruvate in PMID 25296650, 'Z-GGPP' a Cbz peptide but geranylgeranyl diphosphate in 12680756, 'BAA' bromoacetic
    acid but benzoyl-arginine amide in 20469888, 'KG' Lys-Gly but 2-keto-D-gluconate in 31261738, 'PPT' podophyllotoxin
    but DL-phosphinothricin in 27694229, 'S03' a drug in PubChem but the peptide KVATVQSKMSD in 14561748.
    names: the hit's names (a ChEBI entry's with its conjugate acid's and base's; an acid's name is read as its anion's:
    21640851's D,D-diaminopimelate is ChEBI's 'DD-2,6-diaminopimelic acid'); n, why: the name it was found under and what
    that name is (only a printed name is judged); given: the printed names; smi: the hit's structure. A PubChem record
    titled with the printed short name itself is judged too: PubChem's 'FdUTP' is 2'-fluoro-dUTP, its 'Deamino-NADP'
    NADPH (19879316, 11311853)."""
    import difflib
    full = full_names(given)
    if not (full and why.startswith('given name') and n not in full):
        return False
    anion = lambda x: _words(re.sub(r'ic acid\b', 'ate', re.sub(r'ous acid\b', 'ite', greek(x or '').lower()))) - ALKYL
    if set().union(*(anion(f) for f in full)) & set().union(*(anion(x) for x in names)) and not parent_clash(full, names):
        return False
    if any(min(len(a), len(b)) >= 6 and difflib.SequenceMatcher(None, a, b).ratio() >= 0.9
           for a in {norm(x) for x in names} for b in {norm(_bare_name(f)) for f in full}):
        return False
    read = [x for x in opsin(full + [_bare_name(f) for f in full]).values() if x and '.' not in x and key(x, 14)]
    return not (smi and any(key(x, 14) == key(smi, 14) and stereo_count(smi) >= stereo_count(x) for x in read))


def cached_stray(e, n, why, given):
    """stray_names for a cached find_smiles result e, with the names find_smiles judged it by (a ChEBI entry's, a PubChem
    title's, the peptide written out); False for a route stray_names does not judge."""
    route, how = e.get('route'), e.get('how', '')
    smi = e.get('smiles', '')
    if route in ('chebi', 'chebi_2star'):
        names = chebi_aliases([e.get('id', '')])
    elif route == 'peptide':
        m = re.match(r'peptide written out as "(.*?)", converted by OPSIN', how)
        names = [m.group(1)] if m else []
    elif route in ('pubchem', 'opsin_over_pubchem'):
        m = re.match(r'PubChem CID \S+ "(.*)" for the name \(', how) if route == 'pubchem' else \
            re.search(r'PubChem gave CID \S+ "(.*)", a different connectivity\)', how)
        title = m.group(1) if m else ''
        if norm(title) == norm(n):  # a record titled with the printed name itself: nothing to compare, so the check
            return False  # refuses it by default; three cached before the PubChem check of 2026-10-12 are right (10913258's
            # Abz-SDK(Dnp)P-OH, 35427646's Ac-WEHD-AFC, 3893542's Suc-Val-Pro-Phe-SBzl) and stay; a new lookup still refuses
            # one (PubChem's 'FdUTP' is 2'-fluoro-dUTP, its 'Deamino-NADP' NADPH)
        names = [title] + chebi_aliases(chebi()[1].get(norm(title), ())) if m else []
        if route == 'opsin_over_pubchem':  # judged by PubChem's own structure, which OPSIN's then replaced
            props = [p for p in cache().get('pubchem|' + n, []) if p.get('SMILES')]
            smi = props[0]['SMILES'] if props else ''
            names = names if smi else []
    else:
        return False
    return bool(names) and stray_names(names, n, why, given, smi)


def full_name_refutes(smi, route, hit_id, how, n, why, given):
    """Why the printed full name says a structure found under another name is another compound, or ''. given: the
    printed names (substrate_full_name first); n, why: the name the structure was found under and what that name is.
    The full name decides when
      - it names a building block (an amino-acid residue, a nucleobase, a sugar) that no name of the hit names, while the
        hit's names name another of that kind: 18701463's meso-A2pm lipid II got ChEBI's L-Lys lipid II under "lipid II",
        three papers' nicotinamide hypoxanthine dinucleotide (deamino-NAD+) ChEBI's nicotinate adenine dinucleotide, two
        papers' p-nitrophenyl glucoside PubChem's galactoside under "pNPG", and same-paper database names gave
        18296439's Z-Pro-Arg-AMC a Z-Phe-Arg-AMC, 2016264's Boc-Ile-Gly-Arg-AMC a Boc-Ala-Pro-Arg-AMC;
      - OPSIN reads it in one piece with other heavy atoms than the hit's, and the hit does not hold that reading (OPSIN
        read part of the name): 17160532's fructosyl valine got Phe-Val under "FV", 22222309's 2-deoxy-D-ribose Asp-Arg
        under "DR", 24401123's guanosine 3',5'-bisphosphate the 2',3'-cyclic phosphate under "pGp". Not for a name that
        writes out residues, compared residue by residue above: OPSIN reads "N-methoxysuccinyl" as N-methoxy, N-succinyl
        (19913635), while PubChem's MeOSuc-Ala-Ala-Arg-pNA is right; nor for a hit filed under a near spelling of the full
        name, which OPSIN can misread ('aminopteroylglutamic acid' is ChEBI's 4-aminopteroylglutamic acid, aminopterin);
      - the hit is OPSIN's own reading of another name and OPSIN reads the full name as another isomer of the same molecular
        formula (canonical tautomers compared): the printed full name decides between two readings of one parser, which
        guesses on a trivial name: 'Azatyrosine' (11006270) as an N-amino carbamic acid, 'oxalocrotonate' (21434666) as an
        anhydride, '3-cis-hexenoyl-CoA' (376522) as hex-2-enoyl-CoA, '2′-fucosyllactose' (17459873) and
        'o-nitrophenyl-beta-D-galactopyranoside 6-phosphate' (10906347) as C-glycosides. Not for a hit from a database: OPSIN
        draws a sugar's ring form open and reads epoxyeicosatrienoic acids with other double bonds."""
    full = printed_full(given)
    if not (full and smi and n) or of_full(n, why, given):
        return ''  # the full name itself, or a spelling of it
    names = hit_names(route, hit_id, how, n)
    bf, bh = blocks(full), set().union(*(blocks(x) for x in names))
    kinds = sorted({k for k, _ in bf - bh} & {k for k, _ in bh - bf})
    if kinds:
        return '; '.join(f"the full name names the {k} {', '.join(sorted(b for kk, b in bf - bh if kk == k))}, the hit "
                         f"{', '.join(sorted(b for kk, b in bh - bf if kk == k))}" for k in kinds)
    import difflib
    if any(k == 'residue' for k, _ in blocks(n)):
        return ''
    read = [x for x in opsin([full, _bare_name(full)]).values() if x and '.' not in x and formula(x)]
    same = [x for x in read if mformula(x) == mformula(smi)] if route in ('opsin', 'opsin_over_pubchem') else []
    if same and tautomer_key(smi) not in {tautomer_key(x) for x in same}:
        return f'OPSIN reads the full name as another {mformula(smi)} isomer than "{n}"'
    if any(difflib.SequenceMatcher(None, norm(f), norm(x)).ratio() >= 0.95 for f in {full, _bare_name(full)} for x in names):
        return ''
    if read and formula(smi) not in {formula(x) for x in read} and not any(holds(smi, x) for x in read):
        return f'OPSIN reads the full name as {formula(read[0])}, the hit is {formula(smi)}'
    return ''


def rebuilt(e, n, why, given):
    """A cached find_smiles result e (found under the name n, which is why) that the peptide builder now gives otherwise:
    a peptide n is no longer written out as, or as another structure (25192005's 'L-R-amc' was Leu-Arg-AMC, 4472038's
    'Bz-Arg-NH2' had its benzoyl on the amide nitrogen), or another structure that route 2 now builds, with find_smiles'
    own checks, from the printed names or the name the result was found under (30472839's 'N-acetyl-Gly-Arg-Arg-
    7-amino-4-methylcoumarin', whose 'GRR-AMC' lacked the acetyl; 17107951's database name 'Leu-4-methylcoumaryl-7-amide',
    whose SKiD structure was Z-Leu-NH2), also where nothing was found (19819873's 'KKAYQLEHTFQGLL-NH2' beside 'Endokinin C').
    The paper's other definitions are not known here: a result built from one is asked again only when its own name
    changes."""
    route, smi0 = e.get('route'), e.get('smiles', '')
    if not given or route == 'strenda' or MACRO.search(given[0]) or GENERIC.search(given[0]):
        return False
    if route == 'peptide':
        built = peptide_name(n)
        new = opsin([built[0]]).get(built[0]) if built else ''
        if not new or key(new) != key(smi0):
            return True
    more = [(n, why)] if n not in given and why.startswith(('paper definition', 'same-paper database name')) else []
    cands = lookup_names(given, more)
    own = [c for c, w in cands if not w.startswith('same-paper') and ', rewritten' not in w]
    refused = set()
    for c, w, pname, _, smi in peptide_route(cands, given, own):
        smi = finish(smi)[0]
        if not smi or w.startswith('same-paper') and not printed_fit(smi, c, own):
            continue
        ik = key(smi)
        if ik in refused and not of_full(c, w, given) or full_name_refutes(
                smi, 'peptide', 'OPSIN', f'peptide written out as "{pname}", converted by OPSIN', c, w, given):
            refused.add(ik)
            continue
        return ik != key(smi0)
    return False


def cached_isomer(e, n, why, given, ec=''):
    """named_isomer for a cached find_smiles result e, with the pairs of names find_smiles compares (n, why: the name it
    was found under and what that name is)."""
    if not (e.get('smiles') and n):
        return ''
    return named_isomer(e['smiles'], given + ([n] if why.startswith('paper definition') else []), ec, n,
                        filed_names(e, e.get('route'), n), n if why.startswith('same-paper') else '')


def cached_sabio(e):
    """A cached result of a SABIO-RK route (same paper, or the compound's name) whose compound sabio_structure now draws
    otherwise: SABIO-RK's own drawing, or ChEBI's entry in its place (sabio_chebi_entry), whichever it was not; or a
    compound now read with no drawing (SABIO_WRONG)."""
    if e.get('route') not in ('sabio_paper', 'sabio_name') or not e.get('smiles'):
        return False
    m = re.match(r'SABIO compound (\d+)$', e.get('id', '')) or re.search(r'SABIO-RK compound (\d+) ', e.get('how', ''))
    if m and m.group(1) in SABIO_WRONG:
        return True
    got = sabio_structure(m.group(1)) if m else None
    return bool(got) and got['id'] != e.get('id')


def cached_amide(e):
    """A cached result, of any route, stored with an imidic acid that find_smiles now draws as the amide (amides)."""
    return bool(e.get('smiles')) and amides(e['smiles']) != e['smiles']


def cached_ring_tautomer(e):
    """A cached result, of any route, stored with an aromatic lactim or imine that find_smiles now draws as its oxo or
    amino form (ring_tautomer)."""
    return bool(e.get('smiles')) and ring_tautomer(e['smiles']) != e['smiles']


_entry_now = {}


def cached_redrawn(e):
    """A cached result of a ChEBI entry (its id) stored otherwise than find_smiles now stores that entry: Rhea's drawing for
    the Rhea route where Rhea draws it, else the ChEBI table's, which tools/ref_structures.py draws from ChEBI's molfile
    where ChEBI's SMILES cannot be read or lacks hydrogens (histidine's N-H had been on the other ring nitrogen, guanine
    two hydrogens short), or which ChEBI has corrected since. Nothing before the table is rebuilt; a result set by hand
    stays."""
    acc, route, how = e.get('id') or '', e.get('route'), e.get('how') or ''
    if (route not in ('chebi', 'chebi_2star', 'rhea', 'sabio_name', 'sabio_paper') or not acc.startswith('CHEBI:')
            or not e.get('smiles') or 'set by hand' in how):
        return False
    k = (acc, route == 'rhea')
    if k not in _entry_now:
        drawn = (rhea()[3].get(acc) if route == 'rhea' else '') or chebi()[0].get(acc, (0, '', ''))[2]
        smi = finish(drawn)[0] if drawn else ''
        _entry_now[k] = as_ring_tautomer(*as_amides(smi, []))[0] if smi else ''
    return bool(_entry_now[k]) and _entry_now[k] != e['smiles']


def refuted_all(cached, names, ecs=None):
    """The keys of cached find_smiles results that the rules now refuse or the peptide builder now writes otherwise
    (catlog.py enrich asks them again): full_name_refutes, stray_names (cached_stray), rebuilt, named_isomer
    (cached_isomer), a SABIO-RK compound now drawn otherwise (cached_sabio), a structure stored with imidic acids
    (cached_amide), with aromatic lactims or imines (cached_ring_tautomer) or otherwise than its ChEBI entry is now drawn
    (cached_redrawn). cached: key -> result; names: key -> the printed names (substrate_full_name, substrate); ecs:
    key -> the EC number(s) find_smiles is given. One OPSIN call reads every name concerned."""
    ecs = ecs or {}
    found = {}
    for k, e in cached.items():
        given = list(dict.fromkeys(str(n).strip() for n in names.get(k, ()) if n and str(n).strip()))
        how = e.get('how', '')
        m = re.search(r'\[name "(.*?)" = (.*?)\](?:;|$)', how) if e.get('route') != 'sabio_paper' else None
        n, why = (sabio_name_in(how), 'same-paper SABIO-RK compound') if e.get('route') == 'sabio_paper' else m.groups() if m else ('', '')
        if given and (e.get('smiles') and n or e.get('route') == 'none'):  # no structure: rebuilt alone can ask it again
            found[k] = (given, n, why)
    opsin([x for given, n, why in found.values() for f in dict.fromkeys(given + full_names(given) + [n]) if f for x in (f, _bare_name(f))]
          + [b[0] for given, n, why in found.values() for c, _ in lookup_names(given, [(n, why)]) for b in [peptide_name(c)] if b])
    return {k for k, (given, n, why) in found.items()
            if n and len(given) > 1 and norm(n) != norm(given[0]) and (
                full_name_refutes(cached[k]['smiles'], cached[k].get('route'), cached[k].get('id', ''), cached[k].get('how', ''), n, why, given)
                or cached_stray(cached[k], n, why, given))
            or rebuilt(cached[k], n, why, given) or cached_isomer(cached[k], n, why, given, ecs.get(k, '')) or cached_sabio(cached[k])} \
        | {k for k, e in cached.items() if cached_amide(e) or cached_ring_tautomer(e) or cached_redrawn(e)}


def pep_fits(smi, n, own):
    """A peptide built from a name other than a printed full name (an abbreviation, the same-paper database name) has
    the residues of a printed name written as a peptide and the formula of OPSIN's one-piece reading of a printed name:
    19362172's 'Ac-DCVC' is N-acetyl-S-(1,2-dichlorovinyl)-L-cysteine, not Ac-Asp-Cys-Val-Cys; 9756878's database name
    was the paper's other peptide. OPSIN reads 29336553's loose Z-..-AMC names in 3 pieces: no evidence. own: the printed
    names and the paper's definitions."""
    others = [o for o in own if o != n]
    seqs = {peptide_name(o, residues=True) for o in others} - {None}
    read = [x for x in opsin(others).values() if x and '.' not in x]
    return (not seqs or peptide_name(n, residues=True) in seqs) and (not read or mformula(smi) in {mformula(x) for x in read})


def peptide_route(cands, given, own):
    """find_smiles' route 2: (name, what it is, written-out name, L assumed?, OPSIN's structure) for each candidate name,
    in order, that the peptide builder writes out, OPSIN reads and the name checks let through (stray_names; pep_fits for a
    name that is not a printed full name)."""
    full = full_names(given)
    peps = [(n, why, peptide_name(n)) for n, why in cands]
    peps = [(n, why, p) for n, why, p in peps if p]
    op = opsin([p[0] for _, _, p in peps]) if peps else {}
    for n, why, (pname, assumed) in peps:
        if op.get(pname) and not stray_names([pname], n, why, given, op[pname]) and (n in full or pep_fits(op[pname], n, own)):
            yield n, why, pname, assumed, op[pname]


def lookup_names(given, more=()):
    """find_smiles' candidate names: the printed names, then more [(name, what it is)] (the paper's definitions, the
    same-paper database name), then their spellings (rewrites), without repeats or a compound's number in its paper."""
    cands = [(n, 'given name') for n in given] + list(more)
    cands += [(v, f'{why}, rewritten ({rule}) from "{n}"') for n, why in list(cands) for v, rule in rewrites(n)]
    seen, out = set(), []
    for n, why in cands:
        if n not in seen and not LABEL.fullmatch(n):  # a label ('3', '3a', 'compound 46') names nothing outside its paper:
            seen.add(n); out.append((n, why))  # 29513982's '3' got ChEBI's tridecaprenyl diphosphate(3-)
    return out


def find_smiles(names, ec='', uniprot='', pmid='', text='', db_rows=None, paper_names=(), name_only=False):
    """names: [substrate_full_name, substrate] as printed (blanks allowed). ec: the enzyme's EC number(s) (row, else
    UniProt). uniprot: accession. pmid/text: the paper (text is read from texts/<pmid>.txt when not given), used for
    the paper's own abbreviation definitions. db_rows: same_paper_names(...) for this substrate, or None.
    The votes pair values, not compounds (25296188's quinone acceptors got D-glucose, 21876794's NADPH NADH, 10544015's
    xylose lactose, 22263579's nitrate sulfite), so a database's name or SABIO-RK compound is never another substrate
    the paper prints (paper_names: every substrate and co-substrate name of its catalog rows), and a structure found
    under a database's name must have the molecular formula of OPSIN's reading of the paper's own name (when OPSIN
    reads it), else share a word with the printed full name; a same-paper SABIO-RK compound needs one of the two.
    A structure found under any other name than the printed full name is never one that full name refutes
    (full_name_refutes), nor one whose names differ from the paper's only in locants or in an ester's space
    (named_isomer), and one refused under one name is refused under every other but the full name itself.
    name_only: the name stands alone, with no paper behind it (a record of the earlier version: no text, no second
    printed name, no database values; tools/site_release.py base_products). Then nothing is asked over the network, so
    PubChem never (route 7 is left out, not waited for), nor SKiD (route 10), no paper's text is read, a name is_abbrev
    calls an abbreviation is looked up only among the participants of the enzyme's own Rhea reactions (route 3: no paper
    defines it here), and a hit the name itself says is another compound is refused (lone_refutes), as a printed full
    name would have done.
    Returns {'smiles', 'id', 'route', 'how'} (+ 'n_cids' for PubChem); smiles is '' with the reason when nothing fits."""
    given = list(dict.fromkeys(str(n).strip() for n in names if n and str(n).strip()))
    if not given:
        return {'smiles': '', 'id': '', 'route': 'none', 'how': 'no name'}
    if MACRO.search(given[0]) or GENERIC.search(given[0]):
        return {'smiles': '', 'id': '', 'route': 'macromolecule', 'how': f'macromolecule or generic name ("{given[0]}"): no single structure'}
    if name_only:
        pmid, text, db_rows = '', ' ', None
    if pmid:  # 1. the structure the authors themselves deposited for this paper
        hit = strenda_hit(pmid, given)
        if hit:
            smi, notes = finish(hit['smiles'])
            if smi and printed_fit(smi, '', given, either=True):  # a deposit can be a copy-paste: 28684981's chloro-, bromo-
                # and fluoro-2-hydroxymuconate were all deposited with the halogen-free parent's SMILES
                smi, notes = as_ring_tautomer(*as_amides(smi, notes))
                return {'smiles': smi, 'id': hit['id'], 'route': 'strenda', 'how': hit['how'] + ''.join(f'; {x}' for x in notes)}
    if not text and pmid:
        tp = [ROOT / 'texts' / f'{pmid}.txt', ROOT / 'texts' / f'{pmid}.supp.txt']
        text = '\n'.join(p.read_text(errors='replace') for p in tp if p.exists())
    more = []
    for n in given:
        d = paper_abbrev(text, n) if is_abbrev(n) else ''
        if d:
            more.append((d, f'paper definition of "{n}"' + (f' ({"PMID" if str(pmid).isdigit() else "paper"} {pmid})' if pmid else '')))
    if db_rows and db_rows.get('name') and not other_substrate(db_rows['name'], given, paper_names):
        more.append((db_rows['name'], f'same-paper database name ({db_rows["name_sources"]}; {db_rows["name_votes"]} of '
                                      f'{db_rows["matched"]} value-matched catalog values)'))
    cands = lookup_names(given, more)  # spelling variants last, so a name as printed always wins; 24814884's 'compound 46'
    # is no PubChem DO264
    paper_stereo = any(has_stereo(n) for n, why in cands if not why.startswith('same-paper'))

    own = [n for n, w in cands if not w.startswith('same-paper') and ', rewritten' not in w]
    fits_printed = lambda smi, name, either=False: printed_fit(smi, name, own, either)
    refused, refused_keys = [], set()  # hits the printed full name says are another compound (full_name_refutes), named
    # if nothing fits; a structure refused under one name is refused under every other but the full name itself: SABIO-RK
    # files 3 papers' deamino-NAD+ (nicotinamide hypoxanthine dinucleotide) as nicotinate adenine dinucleotide, the
    # structure ChEBI's names gave away

    def isomer(smi, hit, route, n, why):  # named_isomer: the name looked up against the names the hit matched under,
        # and a database's name against the printed names
        why = why or ''
        return named_isomer(smi, given + ([n] if why.startswith('paper definition') else []), ec, n or '',
                            filed_names(hit, route, n) if n else [], n if n and why.startswith('same-paper') else '')

    def done(hit, route, n=None, why=None, extra=None):
        smi, notes = finish(hit['smiles'])
        if not smi:
            return None
        if why and why.startswith('same-paper') and not fits_printed(smi, n):
            return None
        ik = key(smi)
        no = ('the structure refused above' if ik and ik in refused_keys and not of_full(n, why, given) else
              full_name_refutes(smi, route, hit['id'], hit['how'], n, why, given) or isomer(smi, hit, route, n, why)
              or (lone_refutes(hit, route, n, ec) if name_only and n else ''))
        if no:
            refused.append(f'{hit["id"]} for "{n}" ({no})'); refused_keys.add(ik)
            return None
        if hit.get('ph73'):
            notes = [x.replace('neutralized', 'neutralized from the pH 7.3 form', 1) for x in notes]
        # the checks above judged the drawing as its source gave it; only the stored drawing has its amides as amides and
        # its aromatic lactims and imines as oxo and amino forms
        smi, notes = as_ring_tautomer(*as_amides(smi, (extra or []) + hit.get('notes', []) + notes))
        how = hit['how'] + (f' [name "{n}" = {why}]' if n else '') + ''.join(f'; {x}' for x in notes)
        out = {'smiles': smi, 'id': hit['id'], 'route': route, 'how': how}
        if 'n_cids' in hit:
            out['n_cids'] = hit['n_cids']
        return out

    lone_abbrev = name_only and lone_abbreviation(given[0])  # only the enzyme's own Rhea reactions say what it stands for
    # 2. peptides, built from their residues
    for n, why, pname, assumed, smi in ([] if lone_abbrev else peptide_route(cands, given, own)):
        r = done({'smiles': smi, 'id': 'OPSIN', 'how': f'peptide written out as "{pname}", converted by OPSIN'}, 'peptide', n, why,
                 ['L assumed (configuration not printed)'] if assumed else [])
        if r:
            return r
    # 3. Rhea: the enzyme's own reactions
    if ec or uniprot:
        for n, why in cands:
            hit, _ = rhea_hit(n, ec, uniprot)
            if not hit and not paper_stereo and not has_stereo(n):
                hit, _ = rhea_hit(n, ec, uniprot, loose=True)
            r = done(hit, 'rhea', n, why) if hit else None
            if r:
                return r
    if lone_abbrev:
        no = f'; refused: {"; ".join(dict.fromkeys(refused))}' if refused else ''
        return {'smiles': '', 'id': '', 'route': 'none', 'how': f'"{given[0]}" is an abbreviation with no paper to define it: asked '
                'only among the participants of the Rhea reactions of its enzyme' + ('' if ec or uniprot else ' (no EC or UniProt)') + no}

    def stray(hit, n, why):  # a ChEBI hit: its names and synonyms ('SOPC', 'DMF' hit a phospholipid and dimethylformamide)
        return stray_names(chebi_aliases([hit['id']]), n, why, given, hit['smiles'])

    # 4. ChEBI 3-star
    for n, why in cands:
        hit = chebi_hit(n, 3)
        if hit and stray(hit, n, why):
            continue
        r = done(hit, 'chebi', n, why) if hit else None
        if r:
            return r
    # 5. SABIO-RK compound of the same paper's value-matched entries
    if db_rows and db_rows.get('sabio'):
        hit = sabio_structure(db_rows['sabio'])
        sname = sabio_name_in(hit['how']) if hit else ''
        if hit and (other_substrate(sname, given, paper_names) or not fits_printed(hit['smiles'], sname, either=True)):
            hit = None  # another substrate of the paper (11779234's deuterated DHAP got its FBP), or neither the formula nor a
            # word of the printed name (12514023's bicyclo[3.2.0]heptenone: SABIO's structure is garbled)
        smi = finish(hit['smiles'])[0] if hit else ''
        ik = key(smi) if smi else ''
        no = ('the structure refused above' if ik and ik in refused_keys and not of_full(sname, '', given) else
              full_name_refutes(smi, 'sabio_paper', hit['id'], hit['how'], sname, 'same-paper SABIO-RK compound', given)
              or isomer(smi, hit, 'sabio_paper', sname, 'same-paper SABIO-RK compound')) if hit else ''
        if no:
            refused.append(f'{hit["id"]} "{sname}" ({no})'); refused_keys.add(ik)
            hit = None
        if hit:
            hit['how'] += f', the substrate of the same-paper SABIO-RK entries whose values match ({db_rows["sabio_votes"]} of {db_rows["matched"]} values)'
            r = done(hit, 'sabio_paper')
            if r:
                return r
    # 6. SABIO-RK compound name
    for n, why in cands:
        hit = sabio_name_hit(n)
        if hit and not fits_printed(hit['smiles'], n, True):
            continue  # SABIO-RK's structure for the name can be garbled (26261304's 4-biphenylcarbaldehyde: 4-acetylbiphenyl)
        r = done(hit, 'sabio_name', n, why) if hit else None
        if r:
            return r
    # 7. PubChem, with OPSIN as a connectivity check
    op = opsin([n for n, _ in cands])
    pubchem_down = False
    for n, why in ([] if name_only else cands):
        try:
            hit = pubchem_hit(n)
        except RuntimeError:  # rate-limited or down: try OPSIN below; otherwise stay uncached and ask PubChem next run
            pubchem_down = True; continue
        if hit:  # PubChem's title can be a drug name (16788056's PGF2alpha is "Dinoprost"): its ChEBI synonyms count too
            titles = [hit['title']] + chebi_aliases(chebi()[1].get(norm(hit['title']), ()))
        if not hit or stray_names(titles, n, why, given, hit['smiles']) or (is_abbrev(n) and not fits_printed(hit['smiles'], n, True)):
            continue  # an abbreviation PubChem reads as another compound than the paper's full name (12852784's BNPP)
        if op.get(n) and key(op[n], 14) and key(op[n], 14) != key(hit['smiles'], 14):
            r = done({'smiles': op[n], 'id': 'OPSIN', 'how': f'OPSIN systematic name (PubChem gave {hit["id"]} "{hit["title"]}", '
                                                         f'a different connectivity)'}, 'opsin_over_pubchem', n, why)
        else:
            r = done(hit, 'pubchem', n, why)
        if r:
            if pubchem_down:  # an earlier name went unanswered (refused): provisional, recomputed when PubChem answers
                r['pubchem_skipped'] = True
            return r
    # 8. OPSIN
    for n, why in cands:
        if op.get(n):
            r = done({'smiles': op[n], 'id': 'OPSIN', 'how': 'OPSIN systematic name'}, 'opsin', n, why)
            if r:
                if pubchem_down:  # PubChem never had its say (it can win with another name or its stereo): provisional,
                    r['pubchem_skipped'] = True  # catlog.py enrich recomputes it on a run where PubChem answers
                return r
    if pubchem_down:
        raise RuntimeError('PubChem unavailable: retried next run')  # never settle for a weaker route in its place
    # 9. ChEBI 2-star, 10. SKiD (not for a name alone: with no printed full name to hold it to, its entry for
    # '11beta,17alpha,21-trihydroxypregn-4-ene-3,20-dione acetate', cortisol without the acetate, went through)
    for route, fn in (('chebi_2star', lambda n: chebi_hit(n, 2)), ('skid', skid_hit)):
        for n, why in ([] if name_only and route == 'skid' else cands):
            hit = fn(n)
            if hit and route == 'chebi_2star' and stray(hit, n, why):
                continue
            if hit and route == 'skid' and not fits_printed(hit['smiles'], n, True):
                continue  # SKiD's entry can be another compound (19464995's C21 pregnanediol was a C19 ketone): when OPSIN
                # reads a printed name, the heavy atoms must agree, as for a SABIO-RK compound
            r = done(hit, route, n, why) if hit else None
            if r:
                return r
    tried = '; '.join(f'"{n}" ({why})' for n, why in cands) or (
        ', '.join(f'"{n}"' for n in given) + ' (a number in the paper, not looked up)')
    rh = '' if (ec or uniprot) else ' (no EC or UniProt, so no Rhea)'
    no = (f'; refused, the {"name itself" if name_only else "printed full name"} says another compound: '
          f'{"; ".join(dict.fromkeys(refused))}') if refused else ''
    return {'smiles': '', 'id': '', 'route': 'none', 'how': f'no structure source matched: {tried}{rh}{no}'}
