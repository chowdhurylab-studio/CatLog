"""A reaction line as the site writes it (2026-12-21): the Full data's reaction_display (site_release.reaction_display,
at build), a record page's line (cloudflare/pages.py record_xrefs, at stage) and, in the same rules in JavaScript, Browse
(cloudflare/app/catlog-static.js reactionDisplayText; cloudflare/test_reactions.mjs holds the two to each other).

Each name as its database writes it, except that a charge is raised and a formula's digits are lowered:
- Rhea's charge in brackets: 'NAD(+)' -> 'NAD⁺', 'Mg(2+)' -> 'Mg²⁺', 'sulfate(2-)' -> 'sulfate²⁻';
- the bare sign BRENDA and SABIO-RK write: an element's ion, whose digit before the sign is its charge ('H+' -> 'H⁺',
  'Fe3+' -> 'Fe³⁺', 'Cl-' -> 'Cl⁻'); a formula, whose one digit before the sign is its count and a second one the
  charge ('NH4+' -> 'NH₄⁺', 'HCO3-' -> 'HCO₃⁻', 'SO42-' -> 'SO₄²⁻', 'Fe(CN)63-' -> 'Fe(CN)₆³⁻'); a bracketed ion
  ('[Fe(CN)6]3-' -> '[Fe(CN)₆]³⁻'); and a name ending in a capital or a bracket, a cation ('NAD+' -> 'NAD⁺',
  'thio-NAD(P)+' -> 'thio-NAD(P)⁺'). A sign after a space ('mannose +', a database's slip) stays as written, and so
  does a name the sign reads two ways (the branch review of 2026-12-21, R4): O, N or a halogen with a digit ('O2-' is
  superoxide or oxide, 'N3-' azide or nitride, 'I3-' triiodide), a formula that is not all elements ('MgATP2-',
  'ATP4-': the digit is no count; 'MgADP-' too, a name's '-' being a hyphen as often, 'DL-Ornithine,
  2-(difluoromethyl)-') and a lone digit after a bracket inside a formula ('Fe(CN)3-'); after a bracketed group that is
  the whole formula, a lone digit is its charge ('(SeO3)2-' -> '(SeO₃)²⁻');
- an ion a name ends with is raised alike ('reduced Fe3+' -> 'reduced Fe³⁺');
- a side of the membrane stays as written after the charge ('Mg(2+)(out)' -> 'Mg²⁺(out)', 'H+[side 1]' -> 'H⁺[side 1]',
  'Na+/in' -> 'Na⁺/in');
- a name that is a formula has its digits lowered ('H2O' -> 'H₂O', 'NH4(+)' -> 'NH₄⁺');
- the characters the databases spell in ASCII, as Rhea's own HTML names write them (the readability review of
  2026-12-21, ascii-to-symbols, as its checker fixed it, and the build review of 2026-12-22): alpha, beta,
  gamma, epsilon, zeta and omega not followed by a small letter as α β γ ε ζ ω ('alpha-D-glucose' -> 'α-D-glucose',
  'IXalpha' -> 'IXα'; 'betaine' stays), written together too ("betabeta'-methylene" -> "ββ'-methylene"); Delta and
  DELTA as Δ, delta as Δ (the double bond) before a digit, a bracketed digit, a space and a digit, or a capital, else δ
  ('delta-valerolactone' -> 'δ-valerolactone', 'DELTA1-piperideine' -> 'Δ1-piperideine'); a locant Δ takes in brackets
  raised ('Delta(1)-' -> 'Δ¹-', 'Delta(12,14)' -> 'Δ¹²,¹⁴'), a bare digit after it left on the line; Rhea's photon
  'hnu' as hν; '<->' as ↔ ('(1<->1)'); '--' between two letters in square brackets as — ('[NADPH--hemoprotein
  reductase]'), elsewhere as written (a hyphen typed twice: '3-L--tyrosyl-tRNAPhe'); an optical sign before a hyphen,
  not after a letter, digit or ']', as (−) or (±) ('(-)-menthone', '(+/-)-', '(+-)-'); and a locant ChEBI writes in
  brackets after N, O, S or P at a name's start or after a non-letter, before a hyphen or comma or a bracket closed
  before one, raised with its primes ('N(6)-' -> 'N⁶-', "N(6')-" -> "N⁶'-", "N'(8)-" -> "N'⁸-", 'P(1),P(4)-' ->
  'P¹,P⁴-', '(N(2),N(7))-' -> '(N²,N⁷)-'), a Greek one joined ('N(omega)-' -> 'Nω-'). BRENDA's bare locants ('N6-',
  'C4 (P4-P1)') stay as written;
- a glycosidic linkage's arrow as the site writes arrows ('(1->4)' -> '(1→4)').
"""
import re

TO_SUP_CHARGE = str.maketrans('0123456789+-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻')
TO_SUB = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')
COUNT = re.compile(r'(?:\d+|\d*n|\(n[+-]\d+\)) (?=\S)')  # '2 H(+)', 'n ATP'
# a transported compound's side of the membrane: Rhea's 'Mg(2+)(out)', BRENDA's 'H+[side 1]', 'H+ [side 2]', 'Na+/in'
PLACE = re.compile(r'(?:\((?:in|out)\)| ?\[side \d+\]|/(?:in|out))$')
CHARGE = re.compile(r'\((\d*)([+-])\)$')  # Rhea's: 'NAD(+)', 'Mg(2+)', 'sulfate(2-)'
FORMULA = re.compile(r'(?:[A-Z][a-z]?\d*|\((?:[A-Z][a-z]?\d*)+\)\d*)+')  # H2O, CO2, NH4, FMNH2, Fe(CN)6
ELEMENT_ION = re.compile(r'([A-Z][a-z]?)(\d?)([+-])')  # H+, Na+, Fe3+, Cl-, Se2-
FORMULA_ION = re.compile(r'(.*?)(\d*)([+-])')  # NH4+, HCO3-, SO42-, Fe(CN)63-, NAD+, NAD(P)+
BRACKET_ION = re.compile(r'\[(.+)\](\d?)([+-])')  # [Fe(CN)6]3-
NAME_CATION = re.compile(r'(.*[A-Z)])\+')  # thio-NAD+, 2',3'-cNADP+, N6-(2-aminoethyl)-NAD+
GROUP = re.compile(r'\((?:[A-Z][a-z]?\d*)+\)')  # a bracketed group that is the whole formula: (SeO3), (VO4)
SYMBOL = re.compile(r'[A-Z][a-z]?')
ELEMENTS = frozenset('''H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr
Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl
Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og'''.split())
# an element whose symbol, a digit and a sign read two ways: 'O2-' superoxide or oxide, 'N3-' azide or nitride, 'I3-'
SEVERAL_READINGS = frozenset({'O', 'N', 'F', 'Cl', 'Br', 'I'})
# the characters the databases spell in ASCII (symbols())
GREEK = {'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'epsilon': 'ε', 'zeta': 'ζ', 'omega': 'ω'}
GREEK_WORD = re.compile(r'(alpha|beta|gamma|delta|epsilon|zeta|omega|Delta|DELTA)'
                        r'(?=(?:alpha|beta|gamma|delta|epsilon|zeta|omega|Delta|DELTA)*(?![a-z]))')
DOUBLE_BOND = re.compile(r'\(\d|\d| \d|[A-Z]')  # what follows a small delta that is the double bond's Δ
DASH = re.compile(r'(?<=[A-Za-z])--(?=[A-Za-z][^\[\]]*\])')  # inside square brackets
ROTATION = re.compile(r'(?<![A-Za-z0-9\]])\((-|\+/-|\+-)\)(?=-)')
HETERO_LOCANT = re.compile(r"(?<![A-Za-z0-9])([NOSP]'*)\((?:(\d{1,2})|([αβγδεζω]))('*)\)(?='*\)?[-,])")
DELTA_LOCANT = re.compile(r'Δ\((\d+(?:,\d+)*)\)')
TO_SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')


def lowered(text):
    """A formula's digits as subscripts; any other name as written."""
    return text.translate(TO_SUB) if FORMULA.fullmatch(text) and re.search(r'\d', text) else text


def raised(digits, sign):
    """A charge as a superscript; a charge of 1 has no digit."""
    return (digits.lstrip('1') + sign).translate(TO_SUP_CHARGE)


def elements_only(text):
    """Whether every capital of a formula starts an element's symbol ('MgATP' has A and T: a name, not a formula)."""
    return all(symbol in ELEMENTS for symbol in SYMBOL.findall(text))


def bare_charge(text):
    """(name, raised charge) for a name a database writes with a bare charge sign, else None (also for a name the sign
    reads two ways: it stays as written)."""
    m = ELEMENT_ION.fullmatch(text)
    if m:
        if m.group(2) and m.group(1) in SEVERAL_READINGS:
            return None
        return m.group(1), raised(m.group(2), m.group(3))
    m = BRACKET_ION.fullmatch(text)
    if m and FORMULA.fullmatch(m.group(1)) and elements_only(m.group(1)):
        return f'[{lowered(m.group(1))}]', raised(m.group(2), m.group(3))
    m = FORMULA_ION.fullmatch(text)
    if m and m.group(1) and FORMULA.fullmatch(m.group(1) + m.group(2)) and elements_only(m.group(1)):
        digits = m.group(2)
        if m.group(1)[-1] in ')]' and len(digits) == 1:
            if not GROUP.fullmatch(m.group(1)):
                return None  # 'Fe(CN)3-': a count or a charge, as written
            count, charge = '', digits  # '(SeO3)2-': the bracketed group's charge
        else:
            count, charge = (digits[:-1], digits[-1]) if len(digits) >= 2 else (digits, '')
        return lowered(m.group(1) + count), raised(charge, m.group(3))
    m = NAME_CATION.fullmatch(text)
    if m:
        return m.group(1), raised('', '+')
    return None


def greek(m):
    word = m.group(1)
    if word in ('Delta', 'DELTA'):
        return 'Δ'
    if word == 'delta':
        return 'Δ' if DOUBLE_BOND.match(m.string, m.end()) else 'δ'
    return GREEK[word]


def symbols(text):
    """A name's body with the characters the databases spell in ASCII written as such (the module's docstring)."""
    if text == 'hnu':
        return 'hν'
    text = GREEK_WORD.sub(greek, text).replace('<->', '↔')
    text = DASH.sub('—', text)
    text = ROTATION.sub(lambda m: '(−)' if m.group(1) == '-' else '(±)', text)
    text = HETERO_LOCANT.sub(lambda m: m.group(1) + (m.group(3) or m.group(2).translate(TO_SUP)) + m.group(4), text)
    return DELTA_LOCANT.sub(lambda m: 'Δ' + m.group(1).translate(TO_SUP), text)


def name(part):
    """One compound of a side, as the site writes it."""
    count = COUNT.match(part)
    lead, text = (count.group(0), part[count.end():]) if count else ('', part)
    place = PLACE.search(text)
    tail, text = (place.group(0), text[:place.start()]) if place else ('', text)
    charge = CHARGE.search(text)
    if charge:
        text, sign = lowered(text[:charge.start()]), raised(charge.group(1), charge.group(2))
    else:
        bare = bare_charge(text)
        if not bare and ' ' in text:
            # the ion a name ends with (the branch review's R4: BRENDA's 'cellobiose + Fe3+ → ... + reduced Fe3+' wrote
            # Fe³⁺ on one side only)
            head, last = text.rsplit(' ', 1)
            ion = bare_charge(last)
            bare = (f'{head} {ion[0]}', ion[1]) if ion else None
        text, sign = bare if bare else (lowered(text), '')
    return f'{lead}{symbols(text).replace("->", "→")}{sign}{tail}'


def display(reaction):
    """A reaction line ('A + B → C + D') as the site writes it; '' for none."""
    if not reaction:
        return ''
    return ' → '.join(' + '.join(name(p) for p in side.split(' + ')) for side in str(reaction).split(' → '))


def key(reaction):
    """A reaction as Browse, rx= and Stats count it (the readability review of 2026-12-21, one-row-per-reaction): its
    line as the site writes it, each side's names sorted, so lines the site writes alike, terms in any order within a
    side, are one reaction ('ATP + D-glucose → ...' and 'D-glucose + ATP → ...'; Rhea's 'NAD(+)' and BRENDA's 'NAD+'),
    while H⁺, counts, sides of the membrane, case and direction keep them apart. The app's reactionKey is its twin. ''
    for none."""
    shown = display(reaction)
    return ' → '.join(' + '.join(sorted(side.split(' + '))) for side in shown.split(' → ')) if shown else ''
