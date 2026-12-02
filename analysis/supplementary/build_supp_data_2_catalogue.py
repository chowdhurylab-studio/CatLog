"""Supplementary Data 2 of the CatLog paper: the catalogue frozen for this study.

What it writes
  writing/<the folder of the paper files>/supplementary/Supplementary_Data_2_catalogue.zip, holding
    records.csv                  one row per record (140,147): the record's values in catalogue units and, for each
                                 value the paper prints, its printed cell and unit, place in the paper, note, checks,
                                 audit result, comparison with the databases (the result and the databases' names only)
                                 and trail (models, instruction versions)
    limits_and_not_detected.csv  one row per constant printed only as a limit or as not detected (38,806)
    README.txt                   what every column means, what is left out and why, and the totals checked against
                                 the paper, in plain words
  writing/supplementary/out/supp_data_2_manifest.json  input and output hashes and the counts, for the record
  and prints the row counts.

Inputs (read only; texts/ and papers/ are never opened)
  work/paper_freeze_20261116/catlog_wide.jsonl.gz, catlog_bounds.jsonl.gz  the export of the catalogue as frozen
      (paper/evidence/catalog_freeze_20261116/FREEZE.md); the .gz hashes are checked against SHA256_gz.txt there. The
      CSV copies beside them lack the printed cell and place, so the JSONL copies are read.
  work/paper_freeze_20261116/pubmed_years.jsonl.gz and writing/figures/fig3/data/pubmed_years_extra.jsonl, and
      sources/nopmid_refs.tsv at the tag paper-catalog-freeze-20261116: publication years, read as Fig. 2b reads them
      (writing/figures/fig3/extract.py)
  log.tsv at that tag (git show, sha256 checked against FREEZE.md): which audits drew their values at random
  catalog.jsonl at that tag (git show, sha256 checked against FREEZE.md): the time each value was stored, to count the
      values stored before CatLog began recording what the verifier changed, and which values the catalogue holds
  writing/figures/fig3/data/snapshot.json, paper/evidence/catalog_freeze_20261116/catalogue_counts.json and
      work/paper_freeze_20261116/database_compare.json.gz: the paper's counts, checked against what is written
  writing/figures/fig4/v2/evidence/learning/tests.json: the random audits the paper and Supplementary Data 4 count (to
      the log's first 124,753 lines, at 10,276 papers read), checked against this log's own count
  work/code_export/scrub_names.tsv (private, optional): no name it lists may appear in a written cell

What is left out, and why (the handoff's rules: no person's name or e-mail, no publisher text, no database numbers, no
local paths, dates, clock times or commit ids, plain words, no file over 25 MB)
  - Text copied from the papers: each value's printed (quoted) line, article titles and the agents' working notes
    (`reasoning`; only the names of the fields the verifier changed are kept). A quoted passage holding four or more
    words of three or more letters inside notes, conditions, constructs and the UniProt and sequence notes becomes
    "[quoted text left out]", in every quote family (a prime inside it, as in '5'-nucleotidase activity', does not end
    it, nor does a line break or an apostrophe after a letter, as in 'Four of the mutants' activities were not
    detected', when a closing mark that cannot be an apostrophe follows); in the location
    columns such a heading or caption is cut after its first three words of three or more letters and an ellipsis,
    so the place can still be found; a printed cell holding four or more words
    of three or more letters (a constant reported in words: "did not show any detectable activity") keeps its kind,
    place and conditions, and its wording becomes "[worded in the text; left out]". The read-me states this rule from
    the same constants (QUOTE_WORDS, WORD_LETTERS, PLACE_WORDS).
  - Every number from a database: `db_check`, `database_note` and the database row each value was paired with
    (number, factor, entry, label); only the comparison's result and the databases' names are kept. The sequences
    deposited in STRENDA DB (`deposited_sequence`) are left out too.
  - Local file paths (one paper's places named an agent's scratch folder, with the owner's user name), and the authors'
    library files a note names (papers/..., texts/...) or a picture inside a publisher's supplement.
  - `pipeline_commit` (code_version): commit ids of the authors' private repository, as Supplementary Table 1 leaves
    them out.
  - In-house wording in notes, said in plain words (PLAIN below): the dates of corrections made after a value was
    stored ('unit corrected <date> (now read as' becomes 'unit corrected later (now read as'), the internal review
    that set or rejected some UniProt entries ('set by hand (sweep B2, <date>)' becomes 'chosen in a later check'), the
    export's field names (raw_value, raw_unit, metric_note, unit_for_conversion), 'the quote' for the printed line,
    'GLYPH WARNING' and 'censored'.
  - Columns that are constant or repeat another: the unit columns (units are in the column names), temperature in
    kelvin (°C + 273.15), organism_source (always the paper where an organism is given), `paired` and `row_ids`
    (the value ids are per value) and `bound_row_ids` (the second table names its record).
  - To keep the zip under 25 MB (it was 26.3 MB with them), columns that can be recomputed or only explain a link:
    `uniprot_sequence` (UniProt's sequence with the mutations: from the accession and the mutations), the two fold
    numbers of `ratio_check` (from the three values; its outcome is kept), `smiles_how` (how each structure was
    found; it also counts same-paper database values, and the website never publishes it) and `sequence_check` (how
    each mutation was matched; the numbering it matched in is kept).
  Everything else is written as the export has it, codes put into plain words (the maps below); a paper without a
  PMID is named by its DOI, never by CatLog's stand-in id.

Checks (the build stops on any failure)
  input hashes; 140,147 records, ids unique; values per constant 99,572 / 124,883 / 89,154 = 313,609, from 10,060
  papers; records holding 1, 2 and 3 values; 91,008 records with a kcat and a Km from 7,965 papers; what records carry
  (Fig. 2c); values by publication year (Fig. 2b); 38,806 constants not detected or limits by constant and kind from
  4,285 papers (Fig. 2d); database results equal to the export's statuses and to Fig. 2f's table but for the ten
  values FREEZE.md documents; 9,347 values read on page images; reader models; audit marks equal to those recomputed
  from the tag's log, the random audit's totals at the tag and at the paper's cut (12,502, as tests.json), and the one
  value an audit removed that came back (b5d71573f8ac5dcb, no audit mark), and the 34 values kept with the unit
  corrected (13 random, 21 targeted); no cell with a local path, a library file name, a calendar date, a clock time,
  an in-house word of PLAIN, an e-mail address, a name from the names file or a quoted passage of four or more words
  of three or more letters in a cleaned column, found by QUOTED or read as a person reads it (read_quotes: every quote
  family, across a prime, an apostrophe or a line break), the 9 cells whose single-quoted passage steps over a prime
  left out or cut, the 6 whose quoted passage crosses a line break and the 8 whose single-quoted passage steps over an
  apostrophe (mutants') left out; every cell that differs from the zip a run replaces listed, each in a cleaned
  column with a long quoted passage in its old text and the text outside quotes the same; the 33 cells starting with
  '+' or '-' followed by text (a spreadsheet may read them as formulas) and none starting with '=' or '@'; no commit
  id of the trails in any cell and no code_version column; plain column heads and read-me, the read-me with no date
  or commit word, stating Fig. 2a's two counts, Fig. 2c's two uncertainty counts, the audits at the cut, what audits
  did with wrong values, the exception, the quote rule, the location columns it cuts, and the 33 cells with the
  advice to import the CSV files as text; the zip at most 25 MB; and both tables read back from the zip give the same
  totals.

Usage: python3 -I -B writing/supplementary/build_supp_data_2_catalogue.py   (about four minutes)
"""
import collections
import csv
import difflib
import gzip
import hashlib
import io
import itertools
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FREEZE = ROOT / 'work' / 'paper_freeze_20261116'
TAG = 'paper-catalog-freeze-20261116'
OUT_DIR = ROOT / 'writing' / '<the folder of the paper files>' / 'supplementary'
ZIP_PATH = OUT_DIR / 'Supplementary_Data_2_catalogue.zip'
MANIFEST = HERE / 'out' / 'supp_data_2_manifest.json'
NAMES = ROOT / 'work' / 'code_export' / 'scrub_names.tsv'
SNAPSHOT = ROOT / 'writing' / 'figures' / 'fig3' / 'data' / 'snapshot.json'
YEARS_EXTRA = ROOT / 'writing' / 'figures' / 'fig3' / 'data' / 'pubmed_years_extra.jsonl'
COUNTS = ROOT / 'paper' / 'evidence' / 'catalog_freeze_20261116' / 'catalogue_counts.json'
RECORDS_CSV, BOUNDS_CSV = 'records.csv', 'limits_and_not_detected.csv'
MAX_BYTES = 25_000_000
ZIP_TIME = (1980, 1, 1, 0, 0, 0)   # the zip format's earliest time on every member: same bytes on a rebuild, no date shown
TESTS = ROOT / 'writing' / 'figures' / 'fig4' / 'v2' / 'evidence' / 'learning' / 'tests.json'
LOG_CUT = (124753, '736d1fda4b3876acfd28f8b368db540da4b0a415c8bf0d9b943912a596cbab29')   # the paper's cut of log.tsv
AUDIT_EXCEPTION = 'b5d71573f8ac5dcb'   # removed by a random audit, restored later with its unit corrected (log at the tag)
GZ_SHA = {   # work/paper_freeze_20261116/SHA256_gz.txt
    'catlog_wide.jsonl.gz': '92c22a810973ccdee9e55d35a2efe20ffb2ec903d3a8ece4be54e862b534e40c',
    'catlog_bounds.jsonl.gz': '1b011fd9a9d02609bf4653ed015fdd943ad8b8878fd920a9a4cae8f5f40ae5e6',
    'pubmed_years.jsonl.gz': 'c0ae9d522209b1827b9b7980570063ce771cff4f3ada3993b902d7a1959036f9',
    'database_compare.json.gz': 'e7627eb3071f5ae3a318ab20e5e0db78a16fd649c21ba60ecc987567668af51e',
}
LOG_SHA = 'edea03aad11faac9a4bdc12f2ca9a65f4e3a3bcd8f62ae1036a081074395abc9'   # FREEZE.md, log.tsv at the tag
METRICS = (('kcat', 'kcat'), ('Km', 'km'), ('kcat/Km', 'kcat_over_km'))   # constant, column prefix
STANDIN = re.compile(r'NP[0-9A-F]{8}')
csv.field_size_limit(10 ** 9)

# ---------- codes into plain words ----------

EC_FROM = {'paper': 'printed in the paper',
           'databases: the EC they list this value of the paper under': "the databases' EC for this value of the paper",
           "databases: the EC they list this enzyme's other values of the paper under":
               "the databases' EC for this enzyme's other values of the paper", '': ''}
KCAT_OVER_KM_FROM = {'printed': 'printed', '': '', 'derived: kcat / Km of this measurement': 'computed from kcat and Km',
                     'derived: kcat / Km of this measurement; above the physical limit':
                         'computed from kcat and Km; above the physical limit'}
DIFFUSION = {'': '', 'implausible_as_printed': 'physically implausible as printed',
             'near_limit_as_printed': 'near the diffusion limit as printed',
             'paper_claims_super_diffusion': 'above the diffusion limit, as the paper claims', 'plausible': 'plausible'}
STATUS = {'confirmed': 'same number', 'same_number_other_label': 'same number, other name',
          'corrected': 'different number, database judged wrong', 'differs': 'different number',
          'not_compared': 'not compared'}
NEW = ('in no database, paper listed', 'in no database, paper in no database')
PAGE_IMAGE = (('quote_not_in_paper', 'read on the page image'), ('value_not_in_quote', 'read on the page image'),
              ('quote not in the text layer', 'read on the page image'),
              ('the page image prints', 'cell corrected from the page image'))
FIELD_WORDS = {'unit_for_conversion': 'unit used for conversion', 'metric_note': 'note', 'conditions': 'conditions',
               'construct': 'construct', 'raw_unit': 'printed unit', 'variant': 'variant', 'organism': 'organism',
               'protein_ids': 'protein identifiers', 'pH': 'pH', 'temperature_C': 'temperature', 'ec': 'EC number',
               'substrate_full_name': 'substrate full name', 'cosubstrate': 'cosubstrate', 'quote': 'printed line',
               'strain': 'strain', 'raw_value': 'printed cell', 'gene': 'gene', 'enzyme': 'enzyme',
               'location': 'location', 'substrate': 'substrate', 'metric': 'constant', 'uniprot': 'UniProt accession',
               'reasoning': "reader's reasoning", 'limit': 'detection limit', 'censored': 'how it is reported'}
AUDIT = {'kept': 'kept', 'unit corrected': 'kept, unit corrected'}
REPORTED = {'not_detected': 'not detected', '<': 'below', '>': 'above'}
UNCONVERTED = re.compile(r'^limit not converted \(unknown_(?:kcat|km|kcatkm)_unit:(.*)\)$', re.S)
RATIO = re.compile(r'^printed kcat/Km \S+ vs kcat/Km \S+ \((\S+)x; allowed (\S+)x\)( -- outside tolerance, kept as printed)?$')
RATIO_NOT = 'not compared: Km and kcat/Km are printed over different kinds of concentration (mass and molar)'

# ---------- cleaning ----------

LOCAL_PATH = re.compile(r',?\s*/(?:private|Users|tmp|home|var)/[^\s)\]]+')
# a prime after a locant digit (5'-, 2'-deoxy, 2',3'-, 3',8-) belongs to a name and is not a closing quote mark: the
# single-quote patterns step over one followed by '-', a digit, or ',' and a digit (so "'<0.01', unit" still closes
# after the number). Without it a quoted heading beginning '5'-... ended after the 5 and kept its other words (the
# independent check of these files found nine such cells).
PRIME = r"(?<=\d)'(?=[-\d]|,\d)"
CURLY_PRIME = PRIME.replace("'", '’')
LETTER = r'[^\W\d_]'


def apostrophe(o, q):
    """A single mark q after a letter and before a space or line break that is an apostrophe, not the end of a quote, as
    in 'Four of the mutants' activities were not detected', which ended after 'mutants' before (the second independent
    check found eight such cells): a closing mark of its kind that cannot be such an apostrophe follows with no opening
    mark o in between. Marks after a letter and before a space on the way are passed over, being no evidence: a
    possessive in CatLog's own words after a quote ('our unpublished results' (authors' own measurement, ...) must not
    join the two. An opening mark starts a word (at the start, after a space or an opening bracket); a closing mark
    ends one (before the end, a space, or punctuation followed by a space or the end)."""
    opening = rf"(?<![^\s(\[{{]){o}(?=\S)"
    tail = r"""$|[,;:.)\]}!?](?:$|[\s,;:.)\]}!?'’"])"""
    closing = rf"(?:(?<=\S)(?<!{LETTER}){q}(?=\s|{tail})|(?<={LETTER}){q}(?={tail}))"   # not after a letter, before a space
    return rf"(?<={LETTER}){q}(?=\s(?:(?!{opening}|{closing})[\s\S])*{closing})"


APOSTROPHE, CURLY_APOSTROPHE = apostrophe("'", "'"), apostrophe('‘', '’')
# every pattern crosses a line break: "EcIDH (PDB<line break>code 1SJS)" was read as no quote before (the second
# independent check found six such cells); inside a single-quoted passage: an apostrophe before a letter, a prime, or
# an apostrophe after a letter as above
QUOTED = (re.compile(rf"(?<![\w'’‘])'((?:[^']|'(?=\w)|{PRIME}|{APOSTROPHE})+?)(?!{PRIME}|{APOSTROPHE})'(?!\w)"),
          re.compile(r'(?<![\w"])"([^"]+?)"(?![\w"])'),
          re.compile(r'“([^”]+?)”'),
          re.compile(rf"‘((?:[^’]|’(?=\w)|{CURLY_PRIME}|{CURLY_APOSTROPHE})+?)(?!{CURLY_PRIME}|{CURLY_APOSTROPHE})’(?!\w)"),
          re.compile(r'„([^“”]+?)[“”]'), re.compile(r'‚([^‘’]+?)[‘’]'),   # low-9 and angle quotes (none in these
          re.compile(r'«([^»]+?)»'), re.compile(r'‹([^›]+?)›'))           # files; read for every family)
SINGLE_QUOTED = (QUOTED[0], QUOTED[3])
# the quote rule, stated in the read-me from these same numbers: a quoted passage (or a printed cell) holding QUOTE_WORDS
# or more words of WORD_LETTERS or more letters is left out; in the location columns it is cut after its first
# PLACE_WORDS such words
QUOTE_WORDS, WORD_LETTERS, PLACE_WORDS = 4, 3, 3
WORD = re.compile(r'[A-Za-z]{%d,}' % WORD_LETTERS)
NUMBER_WORD = {3: 'three', 4: 'four'}
QUOTE_RULE = f'{NUMBER_WORD[QUOTE_WORDS]} or more words of {NUMBER_WORD[WORD_LETTERS]} or more letters'
QUOTE_OUT, WORDS_OUT = '[quoted text left out]', '[worded in the text; left out]'
EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[A-Za-z]{2,}')
# a cell starting with '+' or '-' followed by text, not a number ('+G212', '+Pi PEPC: ...'): a spreadsheet that opens the
# CSV directly may read it as a formula ('+G212' as cell G212), so the read-me counts them and says to import as text
NUMBER = re.compile(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?')
SIGNED_EXAMPLES = (('mutations', '+G212'), ('preparation', '+Pi PEPC: '))   # the read-me's examples (a cell; a start)


def signed_text(v):
    return v[:1] in ('+', '-') and re.search(r'[^\W_]', v) is not None and NUMBER.fullmatch(v) is None

# in-house wording in the export's notes, said in plain words (applied to every text cell, in this order)
ISO = r'(?:19|20)\d\d-[01]\d-[0-3]\d'
PLAIN = (
    # corrections made after a value was stored (catlog.value_note leads the note with them, dated)
    (re.compile(rf'(^|; )printed cell corrected {ISO} \(was read as '), r'\1printed cell corrected later (was read as '),
    (re.compile(rf'(^|; )unit corrected {ISO} \(now read as '), r'\1unit corrected later (now read as '),
    (re.compile(rf'(^|; )restored by a unit fix {ISO} \(read as '), r'\1removed, then restored with its unit corrected (read as '),
    (re.compile(r'; the note that follows predates it\)'), '; the note that follows was written before this correction)'),
    # UniProt entries set or rejected by an internal review of the catalogue (named and dated in the authors' files)
    (re.compile(rf'\bset by hand \(sweep(?: B\d+)?, {ISO}\)'), 'chosen in a later check'),
    (re.compile(rf'\baccepted by hand \(sweep(?: B\d+)?, {ISO}\)'), 'accepted in a later check'),
    (re.compile(rf'\bnot used \(sweep(?: B\d+)?, {ISO}\)'), 'not used (rejected in a later check)'),
    (re.compile(rf'\bno sequence \(sweep(?: B\d+)?, {ISO}\)'), 'no sequence (left out in a later check)'),
    # files of the authors' library (the paper and its supplement as CatLog holds them) and a picture inside a supplement
    (re.compile(r' \(checked in (?:papers|texts)/[^\s)]+\)'), ''),
    (re.compile(r'\((?:papers|texts)/[^\s,)]+, '), '('),
    (re.compile(r'\bthe quote is the OCR line of texts/[^\s,;)]+\.supp\.txt'), "the printed line comes from the supplement's OCR text"),
    (re.compile(r'\s*\([\w.-]+\.docx, word/media/[\w.-]+\)'), ''),
    (re.compile(r'\bdeposited as image [\w.-]+\.(?:jpe?g|png|gif|tiff?)\b'), 'deposited as an image'),
    (re.compile(r'\bverify\.md rule \d+'), "the verifier's instructions"), (re.compile(r'\bread\.md rule \d+'), "the reader's instructions"),
    # the export's field names and CatLog's own words for its checks
    (re.compile(r'\braw_value\b'), 'printed cell'), (re.compile(r'\braw_unit\b'), 'printed unit'),
    (re.compile(r'\bmetric_note\b'), 'note'), (re.compile(r'\bunit_for_conversion\b'), 'unit used for conversion'),
    (re.compile(r'\bthe quote is the GLYPH-WARNING text layer'), 'the printed line comes from the text layer'),
    (re.compile(r'\b([Tt])he text-layer quote\b'), r"\1he text layer's line"),
    (re.compile(r'\b([Tt])he quote\b(?! glyph)'), r'\1he printed line'),
    (re.compile(r'\bthe GLYPH-WARNING text layer', re.I), 'the text layer'),
    (re.compile(r'\bper the GLYPH WARNING\b', re.I), 'because of a symbol-font error in the text layer'),
    (re.compile(r'\bGLYPH WARNING paper\b', re.I), 'symbol-font error'),
    (re.compile(r'\bGLYPH[- ]WARNING\b', re.I), 'a symbol-font error'),
    (re.compile(r'\bnot censored\b'), 'not a limit'), (re.compile(r'\bthis censored value\b'), 'this limit'),
)
# what no written cell may hold (checked on every row): the authors' library paths and file names, dates, clock times
# and the in-house words PLAIN replaces
FILE_EXT = r'(?:xml|nxml|pdf|txt|json|jsonl|tsv|py|md|html?|csv|gz|zip|docx?|xlsx?|png|emf|jpe?g|gif|tiff?)'
LIBRARY_PATH = re.compile(r'(?<![\w.-])(?:papers|texts|work|sources|enrich|writing|tools|prompts|human_review|paper|'
                          r'site_build|cloudflare|realkcat)/|~/|(?<![\w.-])[\w.-]+/[\w./-]*\.' + FILE_EXT + r'\b'
                          r'|(?<![\w.-])[\w-]+(?:\.[\w-]+)*\.' + FILE_EXT + r'\b', re.I)
MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'
MON3 = 'Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec'
DATE = re.compile(rf'\b{ISO}\b|\b(?:19|20)\d\d/[01]\d/[0-3]\d\b|\b\d{{1,2}}\s+(?:{MONTHS}|{MON3})\.?,?\s+(?:19|20)\d\d\b'
                  rf'|\b(?:{MONTHS}|{MON3})\.?\s+\d{{1,2}},?\s+(?:19|20)\d\d\b|\b(?:{MONTHS})\s+(?:19|20)\d\d\b')
CLOCK = re.compile(r'(?<![\d:.,/])(?:[01]\d|2[0-3]):[0-5]\d(?![\d:])')
IN_HOUSE_CELL = re.compile(r'\bunit ?fix|\b(?:cell|pm|limit)fix\b|\bsweep\b|\b(?:set|accepted) by hand\b|\bpredates it\b|'
                           r'\b(?:raw_value|raw_unit|metric_note|unit_for_conversion|quote_check|verify_note|row_id|'
                           r'measurement_id|pipeline_commit)\b|glyph[- _]?warning|censor|'
                           r'\bthe (?:text-layer )?quote\b(?! glyph)|\+dirty', re.I)


def stop(why):
    sys.exit(f'STOP {why}')


PASSED = []   # every check passed, printed at the end


def same(what, got, want):
    if got != want:
        stop(f'{what}: got {got!r}, expected {want!r}')
    PASSED.append(what)


def plain(s):
    """A cell's in-house wording in plain words (PLAIN)."""
    for rx, new in PLAIN:
        s = rx.sub(new, s)
    return s


def text(v):
    """A text cell: None as empty, no local file path, in-house wording in plain words."""
    return plain(LOCAL_PATH.sub('', '' if v is None else str(v))).strip()


def long_quote(m):
    return len(WORD.findall(m.group(1))) >= QUOTE_WORDS


PRIMED = collections.Counter()   # cleaned cells whose long single-quoted passage holds a prime (each cell counted once)
ANY_PRIME = re.compile(f'{PRIME}|{CURLY_PRIME}')
# cleaned cells whose long quoted passage crosses a line break, and whose long single-quoted passage steps over an
# apostrophe after a letter (each cell counted once; the second independent check: six and eight)
BROKEN, APOSTROPHED = collections.Counter(), collections.Counter()
LINE_BREAK = re.compile(r'[\n\r\x0b\x0c\x1c-\x1e\x85\u2028\u2029]')   # what str.splitlines() splits at
STEPPED = ((QUOTED[0], re.compile(rf"{LETTER}'\s")), (QUOTED[3], re.compile(rf'{LETTER}’\s')))


def unquoted(v):
    """A text cell with every quoted passage of four or more words of three or more letters left out: notes, conditions,
    constructs and places quote footnotes, captions, headings and methods. Short quoted labels ('n.d.', 'Galactose', a
    heading's 'M^-1 × 10^-8 × min^-1') stay. Called once for every cleaned cell (place calls it once)."""
    s, before = text(v), None
    PRIMED['cells'] += any(long_quote(m) and ANY_PRIME.search(m.group(1)) is not None
                           for q in SINGLE_QUOTED for m in q.finditer(s))
    BROKEN['cells'] += any(long_quote(m) and LINE_BREAK.search(m.group(0)) is not None
                           for q in QUOTED for m in q.finditer(s))
    APOSTROPHED['cells'] += any(long_quote(m) and rx.search(m.group(1)) is not None
                                for q, rx in STEPPED for m in q.finditer(s))
    while s != before:   # again until nothing changes: a quote inside a quote leaves the outer one for the next round
        before = s
        for q in QUOTED:
            s = q.sub(lambda m: QUOTE_OUT if long_quote(m) else m.group(0), s)
    return s


def cut(m):
    """A long quoted heading or caption in a place, cut to its first words (at most three of three letters or more) and
    an ellipsis, inside its own quote marks; a first word that is already longer is left out whole."""
    keep, n = [], 0
    for t in m.group(1).split():
        k = len(WORD.findall(t))
        if n + k > PLACE_WORDS:
            break
        keep.append(t)
        n += k
    return m.group(0)[0] + ' '.join(keep) + ' …' + m.group(0)[-1] if keep else QUOTE_OUT


QUOTES_CUT = collections.Counter()


def outside(s):
    """The text outside every quoted passage and marker, to compare two cleanings of one cell."""
    for q in QUOTED:
        s = q.sub('', s)
    return ' '.join(s.replace(QUOTE_OUT, '').split())


def place(v):
    """Where a value is printed. A quoted heading or caption of four or more words is cut to its first words, so the
    place can still be found; where one quote sat inside another and the cut would leave the outer quote's words
    standing, the cell is cleaned as the notes are (unquoted)."""
    full = unquoted(v)
    s, before = text(v), None
    while s != before:
        before = s
        for q in QUOTED:
            s = q.sub(lambda m: cut(m) if long_quote(m) else m.group(0), s)
    return s if outside(s) == outside(full) else full


def printed(v):
    """A printed cell: kept unless it is words of the text (four or more words of three or more letters)."""
    s = text(v)
    return WORDS_OUT if len(WORD.findall(s)) >= QUOTE_WORDS else s


def num(v):
    if v is None or v == '':
        return ''
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        stop(f'not a number: {v!r}')
    return str(v) if isinstance(v, int) else repr(v)


def names(v):
    return '; '.join(str(x) for x in (v or []))


def databases(v):
    return '; '.join('STRENDA DB' if x == 'STRENDA' else str(x) for x in (v or []))


def filled(x):
    return x is not None and x != '' and x != []


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def git_show(path):
    return subprocess.run(['git', '-C', str(ROOT), 'show', f'{TAG}:{path}'], capture_output=True, check=True).stdout


# ---------- columns: head, meaning (the read-me is written from these) ----------

RECORD_HEAD = [
    ('record_id', "Identifier of the record. A record holds one paper's values for one enzyme or variant with one "
                  "substrate in one assay; the table of limits and not-detected constants names a record by it."),
    ('pmid', 'PubMed ID of the paper; empty for papers that have none, which their DOI names.'),
    ('doi', 'DOI of the paper.'),
    ('publication_year', "Year the paper was published: PubMed's, or for a paper without a PubMed ID the year of its "
                         'journal reference.'),
    ('ec_number', 'EC number of the enzyme.'),
    ('ec_number_from', "Where the EC number comes from: printed in the paper; the record's UniProt entry (named); or "
                       'the EC under which the databases list this value, or this enzyme\'s other values, of the paper.'),
    ('enzyme', 'The enzyme as the paper names it; a natural form (isozyme, allele, splice or strain form) is part of '
               'the name, not a variant.'),
    ('gene', 'Gene name, where the paper gives one.'),
    ('organism', "Source organism as the paper names it, a common name such as 'human' given as the binomial."),
    ('strain', 'Strain, cultivar or isolate, where the paper gives one.'),
    ('ncbi_taxon_id', 'NCBI Taxonomy ID of the organism, where one was found.'),
    ('uniprot_accession', 'UniProt accession of the enzyme, where code could choose one.'),
    ('uniprot_how_found', 'How code chose the UniProt entry (an accession, PDB entry or sequence ID printed in the '
                          'paper, or gene, name or EC number with the organism), or why it chose none. Where a later '
                          "check of the catalogue set the entry or turned one down, it says so: 'chosen in a later "
                          "check', 'accepted in a later check' or 'not used (rejected in a later check)'."),
    ('uniprot_candidates', "UniProt entries that fit the paper's evidence equally well, where code could not tell them "
                           'apart; where an accession is given, it is one of them.'),
    ('wild_type', "'yes' for the wild-type enzyme, 'no' for a variant."),
    ('mutations', 'The variant as the paper gives it: point mutations, deletions, chimeras.'),
    ('construct', 'The measured construct, where the paper states one that differs from the whole protein (a '
                  'truncation, a removed signal peptide).'),
    ('preparation', 'How the enzyme was made, as the reader described it (expression host, tags, source).'),
    ('sequence', "Amino-acid sequence of the enzyme as measured: UniProt's canonical sequence with the variant's "
                 'mutations, trimmed to a stated construct; empty where code could not establish it.'),
    ('sequence_basis', 'What the sequence is (the canonical sequence, or the residues of the measured construct), or '
                       'why the sequence is empty.'),
    ('sequence_numbering', "The residue numbering in which every wild-type residue of the paper's mutations matched: "
                           "UniProt's, a PDB chain's, the mature chain's or the paper's printed primers'."),
    ('sequence_from', "Where the sequence comes from when it is not one UniProt entry's: a translated NCBI coding "
                      "sequence, UniParc, or candidates with one identical sequence; 'no sequence (left out in a later "
                      "check)' where a later check found the UniProt entry to be another form than the one measured."),
    ('construct_from_pdb', 'How a PDB chain of the same protein printed in the paper covers the UniProt sequence '
                           '(residues, tags, mutations in the crystal).'),
    ('substrate', 'The substrate as the paper names it.'),
    ('substrate_full_name', 'Full name of the substrate, where the paper abbreviates it.'),
    ('cosubstrate', 'Second substrate or fixed cosubstrate, where there is one.'),
    ('smiles', 'Structure of the substrate as SMILES, where one was found; a protein or other macromolecule gets none.'),
    ('structure_id', 'Identifier of the structure in its source (ChEBI, Rhea, PubChem CID, SABIO-RK compound), or the '
                     'tool that built it.'),
    ('structure_from', "Source of the structure: ChEBI, Rhea, PubChem, SABIO-RK, SKiD, 'deposited' (deposited by the "
                       "paper's authors in STRENDA DB), OPSIN (built from the printed name) or 'peptide' (built from the "
                       "residues). Structures keep their sources' terms."),
    ('substrate_chebi', 'ChEBI ID of the substrate, where the structure came from ChEBI.'),
    ('substrate_inchikey', 'InChIKey of the structure.'),
    ('substrate_pubchem_cid', 'PubChem CID of the structure, where found.'),
    ('ph', 'pH of the assay; empty where the paper prints none.'),
    ('temperature_c', 'Temperature of the assay in °C; empty where the paper prints none.'),
    ('conditions', "Assay conditions that all the record's values share, as the reader summarised them."),
    ('kcat_per_s', 'kcat in s^-1, converted by code from the printed cell and unit.'),
    ('kcat_uncertainty_per_s', 'The ± printed with the kcat, converted the same way.'),
    ('km_mM', 'Km in mM; empty for a Km printed over a mass concentration (see km_mg_per_mL).'),
    ('km_uncertainty_mM', 'The ± printed with the Km, converted the same way.'),
    ('kcat_over_km_per_mM_per_s', 'kcat/Km in mM^-1 s^-1 (multiply by 1,000 for M^-1 s^-1): printed, or computed '
                                  "from the record's kcat and Km where the paper prints none, not even as a limit or "
                                  'as not detected.'),
    ('kcat_over_km_uncertainty_per_mM_per_s', 'The ± printed with a printed kcat/Km, converted the same way.'),
    ('kcat_over_km_printed_or_computed', "'printed', or 'computed from kcat and Km' (with 'above the physical limit' "
                                         'where it exceeds the 10^10 M^-1 s^-1 a printed kcat/Km is held to).'),
    ('km_mg_per_mL', 'Km in mg/mL, for a Km printed over a mass concentration (polymer substrates); never converted '
                     'to mM.'),
    ('kcat_over_km_mL_per_mg_per_s', 'kcat/Km in mL mg^-1 s^-1, for a kcat/Km printed over a mass concentration.'),
    ('kcat_limit_or_not_detected', "The kcat where the paper prints it only as a limit ('<0.01') or as not detected "
                                   '(with the detection limit in brackets where printed), in s^-1. Such constants are '
                                   'never in the value columns; the other table lists each of them.'),
    ('km_limit_or_not_detected', 'The same for the Km, in mM (a limit over a mass concentration names its unit).'),
    ('kcat_over_km_limit_or_not_detected', 'The same for the kcat/Km, in mM^-1 s^-1.'),
    ('kcat_over_km_diffusion_check', 'For a kcat/Km of 10^9 M^-1 s^-1 or more that was checked against its paper: '
                                     "'physically implausible as printed', 'near the diffusion limit as printed', "
                                     "'above the diffusion limit, as the paper claims' or 'plausible'. Values stay "
                                     'as printed.'),
    ('kcat_over_km_check', "Where kcat, Km and kcat/Km are all printed: 'within' where the printed kcat/Km is within "
                           '1.5-fold of kcat ÷ Km (widened by the printed rounding and ±), \'outside, kept as printed\' '
                           "where it is not, or 'not compared' (Km and kcat/Km printed over different kinds of "
                           'concentration).'),
]
VALUE_HEAD = [   # one block per constant, prefixed kcat_, km_ and kcat_over_km_
    ('value_id', 'Identifier of the value; empty where the paper prints none (a computed kcat/Km has none), and then '
                 'every column of the block is empty except the note.'),
    ('printed_cell', 'The cell as printed, with its ±.'),
    ('printed_unit', 'The unit as printed, in the column heading or beside the cell.'),
    ('unit_used_for_conversion', 'The unit code converted from where it differs from the printed one: a heading whose '
                                 "multiplier the numbers must be divided by, or a unit the paper's own numbers show "
                                 'is misprinted.'),
    ('location', 'Where the value is printed: table, figure or section.'),
    ('page_image', "'read on the page image' where code could not match the value to the paper's text and the "
                   "verifier confirmed the cell on the page image, so the printed-line check was waived; 'cell "
                   "corrected from the page image' for one cell first misread from the text."),
    ('note', "CatLog's note on the value: qualifiers (apparent, a fitted model, how the paper reports it), "
             'corrections made after it was stored, and checks; on a computed kcat/Km, notes on that number. A '
             "correction made after the value was stored leads the note ('unit corrected later (now read as ...)', "
             "'printed cell corrected later (was read as ...)' or 'removed, then restored with its unit corrected (read "
             "as ...)') and says when the note that follows was written before it."),
    ('verifier_changed', "What the verifier changed in the reader's reading, separated by semicolons; empty where it "
                         'changed nothing, and for the {before:,} values stored before CatLog recorded these changes.'),
    ('audit', "Where an auditing agent rechecked the value against its paper: 'random audit' (drawn at random) or "
              "'targeted re-check' (a database check called it wrong, or the rest of a paper was rechecked after an "
              "audit found an error there), then 'kept' or 'kept, unit corrected'. {audit_outcome}, with one "
              'exception: {exception} was removed by an audit and restored later with its unit corrected, so it '
              'carries no audit mark.'),
    ('database_comparison', 'How the value compares with what six databases (BRENDA, SABIO-RK, OED, SKiD, STRENDA DB '
                            "and UniProt) list for the same paper: 'same number' "
                            '(within 2%, or equal as the database rounds it, for the same constant, variant and, '
                            "where the database names one, substrate); 'same number, other name' (under another "
                            "substrate, variant or organism); 'different number' (under the same label); 'different "
                            "number, database judged wrong' (agents or code found the database's number wrong against "
                            "the paper); 'in no database, paper listed' (a database lists the paper, not this value); "
                            "'in no database, paper in no database'; 'not compared' (printed over a mass "
                            'concentration).'),
    ('databases', 'The databases whose number gave that result, by name; no database number is given.'),
    ('paper_listed_by', 'The databases that list any kcat, Km or kcat/Km for this paper, by name.'),
    ('read_by', "'reader', or 'verifier (missed values)' for a value the verifier found the reader had missed (that "
                'verifier is then its reader, and another agent verified it).'),
    ('reader_model', "Model the reading agent ran on ('A>B': it switched from A to B during its run)."),
    ('verifier_model', 'Model the verifying agent ran on.'),
    ('reader_instructions', "Version of the reader's instructions: the first 12 characters of the SHA-256 of their "
                            'text; empty where it cannot be known.'),
    ('verifier_instructions', "Version of the verifier's instructions, given the same way."),
    ('task_instructions', 'Version of the task text the agents were given, the same way; empty unless it was '
                          'unchanged from when the paper was taken up.'),
    ('trail_rebuilt', "'yes' where code rebuilt the trail from the agents' logs (values stored before trails were "
                      "kept), 'no' where it was written when the value was stored; empty where there is no trail."),
]
BOUND_HEAD = [
    ('value_id', 'Identifier of the constant.'),
    ('record_id', 'The record of records.csv it joins (same paper, enzyme, variant, substrate and assay); empty where '
                  'it fits no single record.'),
    ('pmid', 'PubMed ID of the paper; empty for papers that have none, which their DOI names.'),
    ('doi', 'DOI of the paper.'),
    ('publication_year', 'As in records.csv; empty where not known.'),
    ('enzyme', 'The enzyme as the paper names it.'),
    ('ec_number', "EC number: the paper's own, else that of its record or of the enzyme's other records of the paper."),
    ('organism', 'Source organism, as in records.csv.'),
    ('uniprot_accession', 'UniProt accession, where code chose one.'),
    ('variant', "'wild type' or the variant as the paper gives it."),
    ('construct', 'The measured construct or preparation, as the reader described it.'),
    ('substrate', 'The substrate as the paper names it.'),
    ('substrate_full_name', 'Full name of the substrate, where the paper abbreviates it.'),
    ('cosubstrate', 'Second substrate or fixed cosubstrate, where there is one.'),
    ('constant', 'kcat, Km or kcat/Km.'),
    ('reported_as', "'not detected' (no activity, or too little to measure), 'below' (printed as < x) or 'above' "
                    '(printed as > x).'),
    ('limit', 'The limit converted by code into catalogue units (kcat s^-1, Km mM, kcat/Km mM^-1 s^-1): the bound, or '
              'for a constant not detected its printed detection limit; empty where none is printed or it could not '
              'be converted.'),
    ('limit_unit', 'Unit of the limit (mg/mL for a Km over a mass concentration).'),
    ('limit_note', 'Why a printed limit was not converted.'),
    ('printed_cell', f'The cell as printed; one holding {QUOTE_RULE} (a report worded in a sentence) reads '
                     "'[worded in the text; left out]'."),
    ('printed_unit', 'The unit as printed.'),
    ('detection_limit_as_printed', 'The detection limit as the paper prints it, for a constant not detected (worded '
                                   'limits left out as in printed_cell).'),
    ('ph', 'pH of the assay; empty where the paper prints none.'),
    ('temperature_c', 'Temperature of the assay in °C; empty where the paper prints none.'),
    ('conditions', 'Assay conditions, as the reader summarised them.'),
    ('note', "CatLog's note, for example how the paper defines its 'n.d.'."),
    ('location', 'Where it is printed: table, figure or section.'),
    ('verifier_changed', "What the verifier changed in the reader's reading, separated by semicolons."),
    ('read_by', 'As in records.csv, as are the trail columns that follow.'),
    ('reader_model', ''), ('verifier_model', ''), ('reader_instructions', ''), ('verifier_instructions', ''),
    ('task_instructions', ''), ('trail_rebuilt', ''),
]
RECORD_COLUMNS = [h for h, _ in RECORD_HEAD] + [f'{p}_{h}' for _, p in METRICS for h, _ in VALUE_HEAD]
BOUND_COLUMNS = [h for h, _ in BOUND_HEAD]
CLEANED = {'uniprot_how_found', 'construct', 'preparation', 'sequence_basis', 'sequence_from',
           'construct_from_pdb', 'conditions', 'note', 'location'} | \
          {f'{p}_{h}' for _, p in METRICS for h in ('location', 'note')}
# identifiers and structures: not read as words by the date, clock and file-name checks
IDENTIFIERS = {'record_id', 'pmid', 'doi', 'sequence', 'smiles', 'substrate_inchikey', 'structure_id', 'value_id'} | \
              {f'{p}_value_id' for _, p in METRICS}
TRAIL = ('read_by', 'reader_model', 'verifier_model', 'reader_instructions', 'verifier_instructions', 'task_instructions')
STAMP = ('read_by', 'reader_model', 'verifier_model', 'read_prompt', 'verify_prompt', 'task_prompt')
COMMITS = set()   # the trails' commit ids (pipeline_commit, left out): checked absent from every written cell

# the verifier's changes are recorded on values stored since CatLog began keeping them: the values stored before the
# first value that carries one, counted from the catalogue at the tag (its sha256 is FREEZE.md's)
CATALOG_SHA = '7281ae4c78bfddf5a39393e0f938a91aae753b4db62fe7ec60852abb369fb961'


def verifier_record():
    h, rows, ids = hashlib.sha256(), [], set()
    with subprocess.Popen(['git', '-C', str(ROOT), 'show', f'{TAG}:catalog.jsonl'], stdout=subprocess.PIPE) as proc:
        for raw in proc.stdout:
            h.update(raw)
            if raw.strip():
                r = json.loads(raw)
                rows.append((str(r.get('checked') or ''), bool(r.get('corrected'))))
                ids.add(r.get('row_id'))
    if proc.returncode:
        stop('git show of catalog.jsonl failed')
    same('sha256 of catalog.jsonl at the tag', h.hexdigest(), CATALOG_SHA)
    first = min(t for t, c in rows if c)
    return {'rows': len(rows), 'first_recorded': first, 'before': sum(t < first for t, _ in rows),
            'changed': sum(c for _, c in rows), 'ids': ids}


# words of the authors' working files that the heads and the read-me must not use (with code versions: no commit word)
IN_HOUSE = re.compile(r'\bmeasurements?\b|row_id|\bmetric\b|provenance|\bstamp|pipeline|censor|db_check|database_check|'
                      r'\bprompt|dbcheck|unitfix|cellfix|recheck\.py|catlog_wide|jsonl|NEW_[ab]|reconstructed|\bjudge\b|'
                      r'stand-in|standin|\bsweep|\block(?:ed)?\b|held[- ]out|\bexport\b|\bdirty\b|\bcommit|\bunit fix|'
                      r'by hand|predates|glyph', re.I)


# ---------- inputs ----------

for name, want in GZ_SHA.items():
    same(f'sha256 of {name}', sha256(FREEZE / name), want)
log_raw = git_show('log.tsv')
same('sha256 of log.tsv at the tag', hashlib.sha256(log_raw).hexdigest(), LOG_SHA)
snapshot = json.loads(SNAPSHOT.read_text(encoding='utf-8'))
counts = json.loads(COUNTS.read_text(encoding='utf-8'))
compare = json.load(gzip.open(FREEZE / 'database_compare.json.gz', 'rt', encoding='utf-8'))
same('snapshot.json is of the frozen export', snapshot['export']['sha256'],
     'e544a0d626682dcc20e34937be6148ef9bafb0e0052fc9936e1b131356553acf')
CHANGES = verifier_record()
same('values in the catalogue at the tag', CHANGES['rows'], 313609)
tests = json.loads(TESTS.read_text(encoding='utf-8'))['snapshot']

# publication years, as Fig. 2b (writing/figures/fig3/extract.py): PubMed's (a later line wins), and for a paper
# without a PMID the year of its reference, when its references give one year
year = {}
for path in (FREEZE / 'pubmed_years.jsonl.gz', YEARS_EXTRA):
    with (gzip.open(path, 'rt', encoding='utf-8') if path.suffix == '.gz' else open(path, encoding='utf-8')) as f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            y = str(r.get('sortpubdate') or r.get('pubdate') or '')[:4]
            if r.get('uid') and y.isdigit():
                year[str(r['uid'])] = int(y)
ref_years = collections.defaultdict(set)
for r in csv.DictReader(io.StringIO(git_show('sources/nopmid_refs.tsv').decode('utf-8')), delimiter='\t'):
    y = str(r.get('year') or '').strip()
    if r.get('paper_id') and y.isdigit() and len(y) == 4:
        ref_years[r['paper_id'].strip()].add(int(y))
standin_year = {p: next(iter(ys)) for p, ys in ref_years.items() if len(ys) == 1}


def year_of(paper):
    y = year.get(paper) if paper.isdigit() else standin_year.get(paper)
    return '' if y is None else str(y)


# audits (catlog.py at the tag: audit_marks, audit_summary, audit_targeted, FOLLOWUP_AUDITS): the latest verdict per
# value; a value any random audit drew counts as random, else it was only re-checked on purpose
TARGETED = ('targeted=dbcheck', 'targeted=paper')
FOLLOWUP_AUDITS = (('17462992', '2026-10-12 12:07', '2026-10-12 12:07'), ('19021757', '2026-10-12 12:07', '2026-10-12 12:07'),
                   ('19001118', '2026-10-12 12:07', '2026-10-12 12:11'), ('23747922', '2026-10-12 12:11', '2026-10-12 14:27'),
                   ('21361343', '2026-10-13 02:03', '2026-10-13 02:04'), ('12591933', '2026-10-14 15:58', '2026-10-14 16:00'))
marks, last, sampled, sampled_at_cut = {}, {}, set(), set()
for i, line in enumerate(io.TextIOWrapper(io.BytesIO(log_raw), encoding='utf-8'), 1):
    f = line.rstrip('\n').split('\t')
    if len(f) < 4 or f[2] not in ('audit_keep', 'audit_drop'):
        continue
    last[f[3]] = (f[2], ' '.join(f[4:]))
    if not (f[-1] in TARGETED or any(f[1] == p and a <= f[0][:16] <= b for p, a, b in FOLLOWUP_AUDITS)):
        sampled.add(f[3])
        if i <= LOG_CUT[0]:
            sampled_at_cut.add(f[3])
    if f[2] == 'audit_keep':
        marks[f[3]] = 'unit corrected' if ' '.join(f[4:]).startswith('unit corrected') else 'kept'
    else:
        marks.pop(f[3], None)
random_audit = {'rechecked': len(sampled), 'removed': sum(last[r][0] == 'audit_drop' for r in sampled),
                'unit corrected': sum(last[r][0] == 'audit_keep' and last[r][1].startswith('unit corrected')
                                      for r in sampled)}
# FREEZE.md: 12,933 values re-checked, 56 dropped as wrong and 2 dropped for their organism label (back under the right
# label, counted apart), 13 kept with the unit corrected
same('random audit at the tag', random_audit, {'rechecked': 12933, 'removed': 58, 'unit corrected': 13})
# the paper and Supplementary Data 4 count the random audits to the log's first 124,753 lines (Fig. 4's cut, at 10,276
# papers read): the same rule on that cut gives their 12,502, a subset of the audits these files mark
same('log lines end only at newlines (so line numbers are the cut)', log_raw.count(b'\r'), 0)
same("sha256 of the log's cut", hashlib.sha256(b''.join(l + b'\n' for l in log_raw.split(b'\n')[:LOG_CUT[0]])).hexdigest(),
     LOG_CUT[1])
same("tests.json's cut", tests['log_lines'], LOG_CUT[0])
same('random audit at the cut (the paper, Supplementary Data 4: 12,502)', (len(sampled_at_cut), tests['values_audited']),
     (12502, 12502))
same('the audits at the cut are among those at the tag', sampled_at_cut <= sampled, True)
PAPERS_READ_AT_CUT = tests['papers_read_at_end']
same('papers read at the cut (the paper: 10,276)', PAPERS_READ_AT_CUT, 10276)
# values an audit removed are not in the catalogue, but for one that came back with its unit corrected
back_after_audit = sorted(r for r, (kind, _) in last.items() if kind == 'audit_drop' and r in CHANGES['ids'])
same('values an audit removed that are in the catalogue', back_after_audit, [AUDIT_EXCEPTION])
same(f'{AUDIT_EXCEPTION} was drawn by a random audit', AUDIT_EXCEPTION in sampled, True)
# an audit that found a value wrong removed it, or kept it with its unit corrected: the values in the catalogue whose
# latest verdict is 'unit corrected', by kind of audit as the audit column names it (checked against what is written)
unit_corrected = collections.Counter('random' if r in sampled else 'targeted' for r in CHANGES['ids']
                                     if marks.get(r) == 'unit corrected')
same("values kept with the unit corrected, all, random, targeted (the independent check: 34, 13, 21)",
     (sum(unit_corrected.values()), unit_corrected['random'], unit_corrected['targeted']), (34, 13, 21))
AUDIT_OUTCOME = ("Values an audit found wrong were removed, or kept with their unit corrected ('kept, unit corrected', "
                 f"{sum(unit_corrected.values())} values: {unit_corrected['random']} from random audits, "
                 f"{unit_corrected['targeted']} from targeted re-checks); removed values are not in these files")
VALUE_HEAD = [(h, m.format(before=CHANGES['before'], quote_rule=QUOTE_RULE, exception=AUDIT_EXCEPTION,
                           audit_outcome=AUDIT_OUTCOME)) for h, m in VALUE_HEAD]

name_rx = []
if NAMES.exists():
    listed = [raw.split('\t')[0].strip() for raw in NAMES.read_text(encoding='utf-8').splitlines()
              if raw.strip() and not raw.lstrip().startswith('#') and raw.split('\t')[0].strip()]
    for group, flags in (([n for n in listed if len(n) <= 3], 0), ([n for n in listed if len(n) > 3], re.I)):
        if group:
            name_rx.append(re.compile(r'(?<![A-Za-z0-9_])(?:' + '|'.join(re.escape(n) for n in sorted(group, key=len, reverse=True))
                                      + r')(?![A-Za-z0-9_])', flags))


# a second reading of quoted passages, independent of QUOTED, as a person reads them, in every quote family (single and
# double, straight and curly, low-9 and angle): a passage opens at a quote mark that starts a word (at the start of the
# cell, after a space or line break, or after an opening bracket) and closes at the next mark of its kind that ends a
# word (before the end of the cell, a space or line break, or punctuation followed by a space or the end), so a prime
# inside a name (5'-, 2',3'-, N'-) neither opens nor closes one and a line break does not end one; a single mark after a
# letter and before a space is an apostrophe, not a closing mark, when a closing mark of its kind that cannot be one
# follows with no opening mark in between ('Four of the mutants' activities were not detected'), marks that can be one
# passed over on the way. The independent checks of these files found nine cells that QUOTED had cut short at a prime,
# then six double-quoted passages across a line break and eight cut short at a plural possessive; no cleaned cell may
# keep such a passage of QUOTE_WORDS or more words.
READ_FAMILIES = {"'": "'", '‘': '’', '"': '"', '“': '”', '„': '“”', '‚': '‘’', '«': '»', '‹': '›'}   # opening: closing
READ_SINGLE = ("'", '‘', '‚')   # families whose closing mark is also an apostrophe
READ_END = r"(?=$|\s|[,;:.)\]}!?](?:$|[\s,;:.)\]}!?'’\"]))"
READ_OPEN = {o: re.compile(r"(?:^|(?<=[\s(\[{]))" + re.escape(o) + r"(?=\S)") for o in READ_FAMILIES}
READ_ANY_OPEN = re.compile(r"(?:^|(?<=[\s(\[{]))([" + ''.join(map(re.escape, READ_FAMILIES)) + r"])(?=\S)")
READ_CLOSE = {o: re.compile(r"(?<=\S)[" + re.escape(c) + "]" + READ_END) for o, c in READ_FAMILIES.items()}


def may_be_apostrophe(s, c):
    """A closing mark after a letter and before a space."""
    return re.match(LETTER, s[c.start() - 1]) is not None and s[c.end():c.end() + 1].isspace()


def read_quotes(s):
    """The quoted passages of a cell as a person reads them (READ_ANY_OPEN to READ_CLOSE of that family)."""
    out, i = [], 0
    while True:
        m = READ_ANY_OPEN.search(s, i)
        if not m:
            return out
        o = m.group(1)
        c = READ_CLOSE[o].search(s, m.end())
        if c and o in READ_SINGLE and may_be_apostrophe(s, c):
            j = c.end()
            while True:   # an apostrophe if a closing mark that cannot be one follows before any opening mark
                after, reopen = READ_CLOSE[o].search(s, j), READ_OPEN[o].search(s, j)
                if after is None or reopen is not None and reopen.start() < after.start():
                    break   # c closes the passage
                if not may_be_apostrophe(s, after):
                    c = after   # the passage goes on to it
                    break
                j = after.end()   # passed over
        if c:
            out.append(s[m.end():c.start()])
        i = c.end() if c else m.end()


def clean_row(row, columns, where):
    """Every cell: no local path or library file, no date or clock time, no in-house word of PLAIN, no e-mail address,
    no listed name, no long quoted passage in a cleaned column (found by QUOTED, or read as a person reads it)."""
    joined = '\x1f'.join(row)
    if re.search(r'/[U]sers/', joined) or '/private/' in joined:
        stop(f'{where}: a local path')
    words = '\x1f'.join('' if c in IDENTIFIERS else v for c, v in zip(columns, row))   # a DOI may hold '2091-11-31'
    for what, rx, s in (('a library path or file name', LIBRARY_PATH, words), ('a calendar date', DATE, words),
                        ('a clock time', CLOCK, words), ('an in-house word', IN_HOUSE_CELL, joined),
                        ('an e-mail address', EMAIL, joined)):
        m = rx.search(s)
        if m:   # the match is shown, but never an e-mail address
            stop(f'{where}: {what}{"" if rx is EMAIL else f" ({m.group(0)!r})"} in '
                 f'{columns[s[:m.start()].count(chr(31))]}')
    for rx in name_rx:
        m = rx.search(joined)
        if m:
            stop(f'{where}: a name from the names file in column {columns[joined[:m.start()].count(chr(31))]}')
    for c, v in zip(columns, row):
        if c in CLEANED and any(long_quote(m) for q in QUOTED for m in q.finditer(v)):
            stop(f'{where}: a quoted passage left in {c}')
        if c in CLEANED and any(len(WORD.findall(p)) >= QUOTE_WORDS for p in read_quotes(v)):
            stop(f'{where}: a quoted passage, read as a person reads it (any quote family, across a prime, an apostrophe '
                 f'or a line break), left in {c}')


# ---------- records ----------

def trail(stamp):
    if not stamp:
        return {h: '' for h in (*TRAIL, 'trail_rebuilt')}
    if stamp.get('pipeline_commit'):   # left out; remembered so no cell may name it
        COMMITS.add(str(stamp['pipeline_commit']).split('+')[0])
    out = {h: text(stamp.get(s)) for h, s in zip(TRAIL, STAMP)}
    out['trail_rebuilt'] = 'yes' if stamp.get('how') == 'reconstructed' else 'no'
    if stamp.get('how') not in (None, 'reconstructed'):
        stop(f'a trail made in an unknown way: {stamp.get("how")!r}')
    return out


def changed(corrected):
    unknown = [k for k in (corrected or {}) if k not in FIELD_WORDS]
    if unknown:
        stop(f'verifier changed an unnamed field: {unknown}')
    return '; '.join(FIELD_WORDS[k] for k in (corrected or {}))


def page_image(q):
    if not q:
        return ''
    for head, words in PAGE_IMAGE:
        if q.startswith(head):
            return words
    stop(f'unknown page-image note: {q[:60]!r}')


def ratio(rc):
    if not rc:
        return '', '', ''
    if rc == RATIO_NOT:
        return '', '', 'not compared'
    m = RATIO.match(rc)
    if not m:
        stop(f'unknown kcat/Km check: {rc[:80]!r}')
    return m.group(1), m.group(2), 'outside, kept as printed' if m.group(3) else 'within'


tally, UNCERTAINTY = collections.Counter(), collections.Counter()
by_year, papers, pair_papers, record_ids = collections.Counter(), set(), set(), set()
carries, statuses, models, audits, top_org = (collections.Counter() for _ in range(5))
standin_papers = set()


def record_row(d):
    paper = d['pubmed_id']
    if not paper.isdigit():
        if not STANDIN.fullmatch(paper) or not d.get('doi'):
            stop(f'{d["measurement_id"]}: a paper without a PMID and a DOI')
        standin_papers.add(paper)
    if d['measurement_id'] in record_ids:
        stop(f'record id twice: {d["measurement_id"]}')
    record_ids.add(d['measurement_id'])
    ev, prov, dbc = d.get('evidence') or {}, d.get('provenance') or {}, d.get('database_check') or {}
    reasoning, audit = d.get('reasoning') or {}, d.get('audit') or {}
    if set(ev) - {m for m, _ in METRICS}:
        stop(f'{d["measurement_id"]}: unknown constant {sorted(ev)}')
    _, _, result = ratio(d.get('ratio_check') or '')
    ec_from = d.get('ec_source') or ''
    ec_from = ec_from if ec_from.startswith('UniProt ') else EC_FROM[ec_from]
    row = {
        'record_id': d['measurement_id'], 'pmid': paper if paper.isdigit() else '', 'doi': text(d.get('doi')),
        'publication_year': year_of(paper), 'ec_number': text(d.get('ec_number')), 'ec_number_from': ec_from,
        'enzyme': text(d.get('enzyme_name')), 'gene': text(d.get('gene')), 'organism': text(d.get('organism')),
        'strain': text(d.get('strain')), 'ncbi_taxon_id': text(d.get('taxon_id')),
        'uniprot_accession': text(d.get('uniprot_id')), 'uniprot_how_found': unquoted(d.get('uniprot_how')),
        'uniprot_candidates': names(d.get('uniprot_candidates')),
        'wild_type': {True: 'yes', False: 'no'}[d['wild_type']], 'mutations': text(d.get('mutation_signature')),
        'construct': unquoted(d.get('construct')), 'preparation': unquoted(d.get('preparation')),
        'sequence': text(d.get('sequence')), 'sequence_basis': unquoted(d.get('sequence_basis')),
        'sequence_numbering': text(d.get('sequence_frame')),
        'sequence_from': unquoted(d.get('sequence_source')), 'construct_from_pdb': unquoted(d.get('sequence_construct')),
        'substrate': text(d.get('substrate_name')), 'substrate_full_name': text(d.get('substrate_full_name')),
        'cosubstrate': text(d.get('cosubstrate')), 'smiles': text(d.get('smiles')),
        'structure_id': text(d.get('smiles_id')), 'structure_from': text(d.get('smiles_source')),
        'substrate_chebi': text(d.get('substrate_chebi')),
        'substrate_inchikey': text(d.get('substrate_inchikey')), 'substrate_pubchem_cid': text(d.get('substrate_pubchem_cid')),
        'ph': num(d.get('ph')), 'temperature_c': num(d.get('temperature_c')), 'conditions': unquoted(d.get('conditions')),
        'kcat_per_s': num(d.get('kcat')), 'kcat_uncertainty_per_s': num(d.get('kcat_err')),
        'km_mM': num(d.get('km')), 'km_uncertainty_mM': num(d.get('km_err')),
        'kcat_over_km_per_mM_per_s': num(d.get('kcat_over_km')),
        'kcat_over_km_uncertainty_per_mM_per_s': num(d.get('kcat_over_km_err')),
        'kcat_over_km_printed_or_computed': KCAT_OVER_KM_FROM[d.get('kcat_over_km_source') or ''],
        'km_mg_per_mL': num(d.get('km_mg_per_ml')), 'kcat_over_km_mL_per_mg_per_s': num(d.get('kcat_over_km_ml_per_mg_s')),
        'kcat_limit_or_not_detected': text(d.get('kcat_bound')).replace('not_detected', 'not detected'),
        'km_limit_or_not_detected': text(d.get('km_bound')).replace('not_detected', 'not detected'),
        'kcat_over_km_limit_or_not_detected': text(d.get('kcat_over_km_bound')).replace('not_detected', 'not detected'),
        'kcat_over_km_diffusion_check': DIFFUSION[d.get('kcat_over_km_flag') or ''],
        'kcat_over_km_check': result,
    }
    if (d.get('kcat_over_km_source') or '').startswith('derived') and 'kcat/Km' in ev:
        if d.get('kcat_over_km_ml_per_mg_s') is None:   # only beside one printed over a mass concentration
            stop(f'{d["measurement_id"]}: a computed kcat/Km beside a printed one in mM^-1 s^-1')
        tally['computed beside a mass-concentration kcat/Km'] += 1
    for metric, p in METRICS:
        e = ev.get(metric)
        note = unquoted(d.get({'kcat': 'kcat_note', 'Km': 'km_note', 'kcat/Km': 'kcat_over_km_note'}[metric]))
        block = {h: '' for h, _ in VALUE_HEAD}
        block['note'] = note
        if e:
            c = dbc.get(metric) or {}
            st = c.get('status')
            if st == 'new':
                comparison = NEW[1] if c.get('paper_not_in_databases') else NEW[0]
            elif st in STATUS:
                comparison = STATUS[st]
                if st == 'not_compared' and c.get('reason') != 'mass_concentration':
                    stop(f'{e["row_id"]}: a printed value not compared for {c.get("reason")!r}')
            else:
                stop(f'{e["row_id"]}: unknown database status {st!r}')
            a = audit.get(e['row_id'])
            if (a[1] if a else None) != marks.get(e['row_id']):
                stop(f'{e["row_id"]}: audit mark {a!r} is not the log\'s {marks.get(e["row_id"])!r}')
            stamp = prov.get(metric)
            block.update({
                'value_id': e['row_id'], 'printed_cell': printed(e.get('raw_value')), 'printed_unit': text(e.get('raw_unit')),
                'unit_used_for_conversion': text(e.get('unit_for_conversion')), 'location': place(e.get('location')),
                'page_image': page_image(e.get('quote_check') or ''),
                'verifier_changed': changed((reasoning.get(metric) or {}).get('corrected')),
                'audit': f"{'random audit' if e['row_id'] in sampled else 'targeted re-check'}: {AUDIT[a[1]]}" if a else '',
                'database_comparison': comparison, 'databases': databases(c.get('sources')),
                'paper_listed_by': databases(c.get('paper_sources')), **trail(stamp)})
            if not block['location']:
                stop(f'{e["row_id"]}: no place in the paper')
            tally[metric] += 1
            statuses[comparison] += 1
            models[block['reader_model'] if stamp else '(no trail)'] += 1
            tally['page image'] += block['page_image'] == 'read on the page image'
            tally['cell corrected from page image'] += block['page_image'] == 'cell corrected from the page image'
            tally['verifier changed'] += bool(block['verifier_changed'])
            tally['printed cell left out'] += block['printed_cell'] == WORDS_OUT
            if a:
                audits[block['audit']] += 1
            if e['row_id'] == AUDIT_EXCEPTION:   # removed by an audit, restored later: no audit mark, the note says so
                same(f'{AUDIT_EXCEPTION} as written (audit, note)', (block['audit'], block['note'].split(' (')[0]),
                     ('', 'removed, then restored with its unit corrected'))
                tally['audit exception written'] += 1
            # a printed ± and a converted uncertainty, as the read-me explains their two counts (Fig. 2c counts the second)
            err = d.get({'kcat': 'kcat_err', 'Km': 'km_err', 'kcat/Km': 'kcat_over_km_err'}[metric])
            cell = block['printed_cell']
            if '±' in cell and err is None:
                after = re.match(r'\s*(\d+(?:\.\d+)?)?', cell.split('±', 1)[1]).group(1)
                mass = {'Km': 'km_mg_per_ml', 'kcat/Km': 'kcat_over_km_ml_per_mg_s'}.get(metric)
                if mass and d.get(mass) is not None:
                    UNCERTAINTY['± not converted: beside a value over a mass concentration'] += 1
                elif after is None and not re.search(r'\d', cell.split('±', 1)[1]):
                    UNCERTAINTY['± not converted: no number after it'] += 1
                elif after is not None and float(after) == 0:
                    UNCERTAINTY['± not converted: reads as zero'] += 1
                else:
                    stop(f'{e["row_id"]}: a printed ± not converted for no reason the read-me gives: {cell!r}')
            elif '±' not in cell and err is not None:
                if not re.search(r'\+/[-−]|⫾', cell):
                    stop(f'{e["row_id"]}: an uncertainty converted from a cell with no ± the read-me names: {cell!r}')
                UNCERTAINTY['converted, printed as +/- or ⫾'] += 1
        row.update({f'{p}_{h}': v for h, v in block.items()})
    n = len(ev)
    tally[f'records with {n}'] += 1
    papers.add(paper)
    by_year[year_of(paper)] += n
    if d.get('kcat') and d.get('km'):
        tally['records with kcat and Km'] += 1
        pair_papers.add(paper)
    tally['records with kcat and Km, mass Km too'] += 'kcat' in ev and 'Km' in ev
    tally['records with ± in a printed cell'] += any('±' in row[f'{p}_printed_cell'] for _, p in METRICS)
    kind = 'wild_type' if d['wild_type'] else 'variant'
    carries[kind] += 1
    for name, field in (('ec_number', 'ec_number'), ('uniprot_entry', 'uniprot_id'), ('sequence', 'sequence'),
                        ('substrate_structure', 'smiles'), ('ph', 'ph'), ('temperature', 'temperature_c'),
                        ('organism', 'organism')):
        carries[name] += filled(d.get(field))
    carries['sequence_and_substrate_structure'] += filled(d.get('sequence')) and filled(d.get('smiles'))
    carries['printed_uncertainty'] += any(d.get(f) is not None for f in ('kcat_err', 'km_err', 'kcat_over_km_err'))
    carries['bound'] += any(filled(d.get(f)) for f in ('kcat_bound', 'km_bound', 'kcat_over_km_bound'))
    carries['printed_line'] += n > 0   # every printed value has its place (checked above); its line is left out
    if filled(d.get('organism')):
        top_org[d['organism']] += 1
    tally['ec printed in the paper'] += ec_from == 'printed in the paper'
    tally['computed kcat/Km'] += row['kcat_over_km_printed_or_computed'].startswith('computed')
    for c in RECORD_COLUMNS:
        if QUOTE_OUT in row[c] or ' …' in row[c] and c.endswith('location'):
            QUOTES_CUT['records: ' + re.sub(r'^(?:kcat_over_km|kcat|km)_(?=location|note)', '', c)] += 1
    tally['Km mass'] += d.get('km_mg_per_ml') is not None
    tally['kcat/Km mass'] += d.get('kcat_over_km_ml_per_mg_s') is not None
    return [row[c] for c in RECORD_COLUMNS]


# ---------- limits and constants not detected ----------

bound_tally, bound_papers, joined = collections.Counter(), set(), 0


def bound_row(b):
    global joined
    paper = b['pubmed_id']
    if not paper.isdigit() and (not STANDIN.fullmatch(paper) or not b.get('doi')):
        stop(f'{b["row_id"]}: a paper without a PMID and a DOI')
    if b['metric'] not in {m for m, _ in METRICS}:
        stop(f'{b["row_id"]}: unknown constant {b["metric"]!r}')
    note = text(b.get('bound_note'))
    m = UNCONVERTED.match(note)
    if m:
        note = f'limit not converted; no conversion for its unit, {m.group(1).strip()}' if m.group(1).strip() else \
            'limit not converted; no unit printed'
    prov = b.get('provenance') or {}
    if len(prov) > 1:
        stop(f'{b["row_id"]}: more than one trail')
    stamp = next(iter(prov.values()), None)
    if b.get('measurement_id') and b['measurement_id'] not in record_ids:
        stop(f'{b["row_id"]}: joins a record that is not in records.csv')
    joined += bool(b.get('measurement_id'))
    row = {'value_id': b['row_id'], 'record_id': text(b.get('measurement_id')), 'pmid': paper if paper.isdigit() else '',
           'doi': text(b.get('doi')), 'publication_year': year_of(paper), 'enzyme': text(b.get('enzyme_name')),
           'ec_number': text(b.get('ec_number')), 'organism': text(b.get('organism')),
           'uniprot_accession': text(b.get('uniprot_id')), 'variant': text(b.get('variant')),
           'construct': unquoted(b.get('construct')), 'substrate': text(b.get('substrate_name')),
           'substrate_full_name': text(b.get('substrate_full_name')), 'cosubstrate': text(b.get('cosubstrate')),
           'constant': b['metric'], 'reported_as': REPORTED[b['censored']], 'limit': num(b.get('bound')),
           'limit_unit': text(b.get('bound_unit')), 'limit_note': note,
           'printed_cell': printed(b.get('raw_value')), 'printed_unit': text(b.get('raw_unit')),
           'detection_limit_as_printed': printed(b.get('limit')), 'ph': num(b.get('ph')),
           'temperature_c': num(b.get('temperature_c')), 'conditions': unquoted(b.get('conditions')),
           'note': unquoted(b.get('metric_note')), 'location': place(b.get('location')),
           'verifier_changed': changed((b.get('reasoning') or {}).get('corrected')), **trail(stamp)}
    bound_tally[(b['metric'], 'not_detected' if b['censored'] == 'not_detected' else 'limit')] += 1
    bound_tally['printed cell left out'] += row['printed_cell'] == WORDS_OUT
    bound_tally['detection limit left out'] += row['detection_limit_as_printed'] == WORDS_OUT
    for c in BOUND_COLUMNS:
        if QUOTE_OUT in row[c] or ' …' in row[c] and c == 'location':
            QUOTES_CUT['limits: ' + c] += 1
    bound_tally['no year'] += not row['publication_year']
    bound_papers.add(paper)
    return [row[c] for c in BOUND_COLUMNS]


# ---------- write ----------

def member(zf, name):
    info = zipfile.ZipInfo(name, date_time=ZIP_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    try:
        info.compress_level = 9   # Python 3.13
    except AttributeError:
        info._compresslevel = 9   # Python 3.12
    return info


SIGNED, SIGNED_SEEN, OTHER_FORMULA = collections.Counter(), collections.defaultdict(set), collections.Counter()


def formula_starts(name, columns, row):
    """Count the cells that a spreadsheet opening the CSV directly may read as a formula: '+' or '-' followed by text
    (the read-me states their number), and '=', '@', a tab or a carriage return first (none may be written)."""
    for c, v in zip(columns, row):
        if signed_text(v):
            SIGNED[(name, c)] += 1
            SIGNED_SEEN[c].add(v)
        elif v[:1] in ('=', '@', '\t', '\r'):
            OTHER_FORMULA[(name, c)] += 1


OUT_DIR.mkdir(parents=True, exist_ok=True)
tmp = ZIP_PATH.with_name(ZIP_PATH.name + '.tmp')
with zipfile.ZipFile(tmp, 'w') as zf:
    with zf.open(member(zf, RECORDS_CSV), 'w', force_zip64=True) as raw, \
            io.TextIOWrapper(raw, encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(RECORD_COLUMNS)
        with gzip.open(FREEZE / 'catlog_wide.jsonl.gz', 'rt', encoding='utf-8') as src:
            for i, line in enumerate(src):
                if line.strip():
                    out = record_row(json.loads(line))
                    clean_row(out, RECORD_COLUMNS, f'records line {i + 1}')
                    formula_starts(RECORDS_CSV, RECORD_COLUMNS, out)
                    w.writerow(out)
    with zf.open(member(zf, BOUNDS_CSV), 'w', force_zip64=True) as raw, \
            io.TextIOWrapper(raw, encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(BOUND_COLUMNS)
        with gzip.open(FREEZE / 'catlog_bounds.jsonl.gz', 'rt', encoding='utf-8') as src:
            for i, line in enumerate(src):
                if line.strip():
                    out = bound_row(json.loads(line))
                    clean_row(out, BOUND_COLUMNS, f'limits line {i + 1}')
                    formula_starts(BOUNDS_CSV, BOUND_COLUMNS, out)
                    w.writerow(out)

    # ---------- checks against the paper's counts ----------
    values = sum(tally[m] for m, _ in METRICS)
    exp = snapshot['export']
    same('records', len(record_ids), exp['records'])
    same('records (catalogue_counts.json)', len(record_ids), counts['records'])
    same('values by constant', {m: tally[m] for m, _ in METRICS}, exp['values_by_metric'])
    same('values', values, 313609)
    same('values (catalogue_counts.json)', values, counts['values'])
    same('papers with values', len(papers), exp['papers'])
    same('papers with values (catalogue_counts.json)', len(papers), counts['papers_with_values'])
    same('records by number of values', {str(k): tally[f'records with {k}'] for k in (1, 2, 3)},
         exp['records_by_number_of_values'])
    same('records by number of values (catalogue_counts.json)', {str(k): tally[f'records with {k}'] for k in (1, 2, 3)},
         counts['records_by_size'])
    same('Fig. 2a records with a kcat and a Km', (tally['records with kcat and Km'], len(pair_papers)),
         (snapshot['a']['records_with_kcat_and_km'], snapshot['a']['papers']))
    same('Fig. 2b values by publication year', {k: v for k, v in sorted(by_year.items())},
         snapshot['b']['values_by_year'])
    same('Fig. 2c what records carry', dict(carries), snapshot['records']['carries'])
    same('top organisms', [[o, n] for o, n in top_org.most_common(15)],
         [[o, n] for o, n, _ in snapshot['records']['top_organisms']])
    same('papers without a PMID (dated by their reference)', len(standin_papers),
         snapshot['b']['papers_dated_by_brenda_reference_year'])
    by_kind = {f'{m}|{k}': bound_tally[(m, k)] for m, _ in METRICS for k in ('limit', 'not_detected')}
    same('Fig. 2d limits and not detected by constant', by_kind, snapshot['bounds']['by_constant_and_kind'])
    same('limits and not detected: papers', len(bound_papers), snapshot['bounds']['papers'])
    nd = sum(v for k, v in by_kind.items() if k.endswith('not_detected'))
    same('not detected and limits', (nd, sum(by_kind.values()) - nd), (counts['not_detected'], counts['limits']))
    st = statuses
    exp_st = compare['values_by_category']
    same('database results against Fig. 2f (same number, other name, paper in no database, not compared)',
         (st['same number'], st['same number, other name'], st[NEW[1]], st['not compared']),
         (exp_st['CONFIRMED'], exp_st['SAME_NUMBER_LABEL_DIFFERS'], exp_st['NEW_a'], exp_st['NO_VALUE']))
    diff = st['different number'] + st['different number, database judged wrong']
    same('the ten values FREEZE.md documents (different number here, in no database in Fig. 2f)',
         (diff - exp_st['DIFFERS'], exp_st['NEW_b'] - st[NEW[0]]), (10, 10))
    same('database results: judged wrong (Results: 4,128)', st['different number, database judged wrong'], 4128)
    same('values read on page images (Results: 9,347)', tally['page image'], 9347)
    same('reader models', {k: models[k] for k in ('claude-opus-5-5', 'claude-opus-5-5>claude-opus-5', 'claude-opus-5',
                                                   'claude-sonnet-5-5', '', '(no trail)')},
         {'claude-opus-5-5': 226224, 'claude-opus-5-5>claude-opus-5': 49201, 'claude-opus-5': 31370,
          'claude-sonnet-5-5': 6708, '': 86, '(no trail)': 20})
    same('kcat/Km computed from kcat and Km (FREEZE.md: 15,057)', tally['computed kcat/Km'], 15057)
    same("values with the verifier's changes recorded", tally['verifier changed'], CHANGES['changed'])
    # the read-me's further counts (the independent check of these files: 91,688 and 92,387)
    same('records with a kcat and a Km, a Km over a mass concentration included', tally['records with kcat and Km, mass Km too'],
         91688)
    same('records with a ± in a printed cell', tally['records with ± in a printed cell'], 92387)
    same('the audit exception written once', tally['audit exception written'], 1)
    same('printed cells of records.csv worded in the text (the read-me: none)', tally['printed cell left out'], 0)
    # the independent check of these files: nine cells whose single-quoted passage the quote pattern had cut short at a
    # prime (5'-, 2'-, 3'-) kept four or more words; the pattern now steps over the prime and leaves them out or cuts them
    same("cleaned cells whose single-quoted passage of four or more words steps over a prime (the independent check: 9)",
         PRIMED['cells'], 9)
    # the second independent check: six cells whose double-quoted passage crosses a line break, and eight whose
    # single-quoted passage ended at the plural possessive mutants'; the patterns now cross both
    same('cleaned cells whose quoted passage of four or more words crosses a line break (the second independent check: 6)',
         BROKEN['cells'], 6)
    same('cleaned cells whose single-quoted passage of four or more words steps over an apostrophe after a letter (the '
         'second independent check: 8)', APOSTROPHED['cells'], 8)
    same("values kept with the unit corrected, as written (random audit, targeted re-check)",
         (audits['random audit: kept, unit corrected'], audits['targeted re-check: kept, unit corrected']),
         (unit_corrected['random'], unit_corrected['targeted']))
    # cells a spreadsheet opening the CSV directly may read as a formula (the read-me: import the CSV files as text)
    same("cells starting with '+' or '-' followed by text, by table and column",
         {f'{n}: {c}': k for (n, c), k in sorted(SIGNED.items())},
         {'limits_and_not_detected.csv: construct': 2, 'records.csv: mutations': 18, 'records.csv: preparation': 13})
    same("cells starting with '+' or '-' followed by text (the independent check: 33)", sum(SIGNED.values()), 33)
    same("cells starting with '=', '@', a tab or a carriage return", sum(OTHER_FORMULA.values()), 0)
    same("the read-me's examples of such cells are in these files ('+G212' a mutation, '+Pi PEPC: ...' a preparation)",
         [any(v.startswith(x) for v in SIGNED_SEEN[c]) for c, x in SIGNED_EXAMPLES], [True, True])
    PASSED.append('every printed ± not converted reads as zero, stands beside a value over a mass concentration or has '
                  'no number after it, and every converted uncertainty without a ± is printed +/- or ⫾ (the read-me)')

    # ---------- the read-me ----------
    def wrap(s, first='', rest='', width=110):
        lines, cur = [], first
        for i, word in enumerate(s.split()):
            if i == 0:
                cur += word
            elif len(cur) + 1 + len(word) > width:
                lines.append(cur)
                cur = rest + word
            else:
                cur += ' ' + word
        lines.append(cur)
        return '\n'.join(lines)

    def paragraphs(*ps):
        return '\n\n'.join(wrap(p) for p in ps)

    def bullets(*bs):
        return '\n'.join(wrap(b, first='- ', rest='  ') for b in bs)

    def columns(head):
        return '\n'.join(h + ('\n' + wrap(m, first='    ', rest='    ') if m else '') for h, m in head)

    ys = sorted(int(y) for y in by_year if y)
    limits = sum(by_kind.values()) - nd
    random_kept = sum(v for k, v in audits.items() if k.startswith('random audit'))
    targeted_kept = sum(v for k, v in audits.items() if k.startswith('targeted'))
    no_db = st[NEW[0]] + st[NEW[1]]
    signed = {c: sum(k for (_, col), k in SIGNED.items() if col == c) for c in ('mutations', 'preparation', 'construct')}
    signed_line = (f"{sum(SIGNED.values())} cells start with '+' or '-' followed by text ({signed['mutations']} "
                   f"mutations such as '{SIGNED_EXAMPLES[0][1]}', {signed['preparation']} preparations such as "
                   f"'{SIGNED_EXAMPLES[1][1]}...' and {signed['construct']} constructs), which a spreadsheet opening a "
                   'CSV file directly may read as a formula: import the CSV files as text.')
    location_columns = (', '.join(f'{p}_location' for _, p in METRICS[:-1]) + f' and {METRICS[-1][1]}_location of '
                        f'{RECORDS_CSV}, and location of {BOUNDS_CSV}')
    sections = [
        'CatLog: the catalogue frozen for this study (Supplementary Data 2)',
        paragraphs(
            "This archive holds CatLog's catalogue as it stood when it was frozen for this study. "
            "The paper's counts of the catalogue are of this snapshot. A value is one number (a kcat, a Km or a "
            "kcat/Km) as a paper prints it. A record holds one paper's values for one enzyme or variant with one "
            'substrate in one assay, so it holds up to three values.'),
        'FILES',
        'records.csv\n' + wrap(
            f'{len(record_ids):,} records, one per row, from {len(papers):,} papers. They hold {values:,} values: kcat '
            f"{tally['kcat']:,}, Km {tally['Km']:,} and kcat/Km {tally['kcat/Km']:,}. Each record gives its values in "
            'catalogue units and, for each value the paper prints, a block of columns (kcat_..., km_..., '
            "kcat_over_km_...) with the printed cell, unit and place, CatLog's note, its checks, its audit result, its "
            'comparison with six databases and its trail: which agents read and verified it, the model each ran on, and '
            'the versions of the instructions in use.', first='    ', rest='    ')
        + '\nlimits_and_not_detected.csv\n' + wrap(
            f'{sum(by_kind.values()):,} constants that a paper tried to measure but prints only as a limit (< x or > x; '
            f'{limits:,}) or as not detected ({nd:,}), from {len(bound_papers):,} papers. They are kept apart from the '
            f"values and are in none of the paper's counts of values. {joined:,} of them join a record of records.csv.",
            first='    ', rest='    '),
        paragraphs('Both files are UTF-8 CSV with a header row. An empty cell means none or not known. A cell that lists '
                   'several items separates them with semicolons.', signed_line),
        'UNITS',
        paragraphs(
            'Code converted every value from its printed cell and unit; no agent typed a value. kcat is in s^-1, Km in mM '
            'and kcat/Km in mM^-1 s^-1 (multiply by 1,000 for M^-1 s^-1). A Km printed over a mass concentration (mg/mL, '
            'for polymer substrates) and its kcat/Km stay in mg/mL and mL mg^-1 s^-1, in columns of their own: '
            f"{tally['Km mass']:,} Km and {tally['kcat/Km mass']:,} kcat/Km.",
            'Where a paper prints no kcat/Km for a record, not even as a limit or as not detected, code computed one from '
            f"the record's kcat and Km: {tally['computed kcat/Km']:,} such kcat/Km are in the kcat/Km column, marked "
            f'computed, and are not among the {values:,} values. In '
            f"{tally['computed beside a mass-concentration kcat/Km']} of these records the paper prints its kcat/Km over "
            'a mass concentration and its Km in molar units; the kcat_over_km_ block then describes the printed kcat/Km, '
            'in kcat_over_km_mL_per_mg_per_s.'),
        'COLUMNS OF records.csv',
        columns(RECORD_HEAD),
        paragraphs('Then three blocks of the same columns, one per constant, named kcat_<column>, km_<column> and '
                   'kcat_over_km_<column> (for example kcat_printed_cell, km_printed_cell and kcat_over_km_printed_cell):'),
        columns(VALUE_HEAD),
        'COLUMNS OF limits_and_not_detected.csv',
        columns(BOUND_HEAD),
        'LEFT OUT, AND WHY',
        bullets(
            "Text copied from the papers. Each value's printed line (the line of the table or text that prints it) is "
            "not given, nor are article titles or the agents' working notes. Inside notes, conditions, constructs and "
            f"the UniProt and sequence notes, a quoted passage holding {QUOTE_RULE} reads '[quoted text left out]'; "
            f'shorter quoted labels, such as a column heading and its unit, stay. In the location columns '
            f'({location_columns}), such a passage (a quoted heading or caption) is cut after its first '
            f'{NUMBER_WORD[PLACE_WORDS]} words of {NUMBER_WORD[WORD_LETTERS]} or more letters and ends in an ellipsis, '
            "or reads '[quoted text left out]' where it cannot be cut so. In "
            f'limits_and_not_detected.csv a printed cell holding {QUOTE_RULE} (a constant reported in a sentence '
            "rather than in a cell) reads '[worded in the text; left out]', as does such a printed detection limit; "
            'the row keeps its kind, place and conditions. No printed cell of records.csv is worded so.',
            "Numbers from the databases. For each value only the result of the comparison and the databases' names are "
            "given, never a database's number or anything computed from one. Sequences that authors deposited in "
            'STRENDA DB are not given.',
            "Local file paths and the authors' files that notes name, the dates and times of the work (a correction or "
            "check made after a value was stored reads 'later'), and columns that repeat another or never change (the "
            'units are in the column names; temperature in kelvin is the °C column plus 273.15).',
            "The version of CatLog's code in use when each value was stored: it names versions of the authors' private "
            "copy of the code, which readers cannot open. The versions of the agents' instructions are given.",
            "To keep this archive under 25 MB, columns that can be recomputed or only explain a link: UniProt's whole "
            'sequence with the mutations (from the accession and the mutations), the fold numbers of the kcat/Km check '
            '(from the three values), and the notes on how each substrate structure was found and how each mutation was '
            'matched to the sequence.'),
        'THE TOTALS CHECKED AGAINST THE PAPER',
        paragraphs("Recounted from these files when they were made. The paper's counts among them equal the paper and "
                   'the files its figures were drawn from, with the one difference given under Fig. 2f; the other '
                   'counts say how they were made.'),
        bullets(
            f'{values:,} values in {len(record_ids):,} records from {len(papers):,} papers: kcat {tally["kcat"]:,}, Km '
            f'{tally["Km"]:,}, kcat/Km {tally["kcat/Km"]:,}. Records holding three values {tally["records with 3"]:,}, '
            f'two {tally["records with 2"]:,} and one {tally["records with 1"]:,}.',
            f"Fig. 2a: {tally['records with kcat and Km']:,} records with both a kcat and a Km in molar units (km_mM), "
            f'from {len(pair_papers):,} papers. With a Km printed over a mass concentration counted too, '
            f"{tally['records with kcat and Km, mass Km too']:,} records hold both a kcat and a Km.",
            f'Fig. 2b: the values of each publication year, {ys[0]} to {ys[-1]}, year by year.',
            f"Fig. 2c: records carrying an organism {carries['organism']:,}, a substrate structure "
            f"{carries['substrate_structure']:,}, a pH {carries['ph']:,}, an EC number {carries['ec_number']:,} "
            f"({tally['ec printed in the paper']:,} printed in the paper), a temperature {carries['temperature']:,}, a "
            f"printed uncertainty converted with its value {carries['printed_uncertainty']:,}, a UniProt entry "
            f"{carries['uniprot_entry']:,} and a sequence {carries['sequence']:,}; every printed value has its place in "
            'the paper. The uncertainty count is of the uncertainty columns; '
            f"{tally['records with ± in a printed cell']:,} records show a ± in a printed cell. The two differ because "
            'a printed ± that reads as zero, stands beside a value printed over a mass concentration or has no number '
            'after it is not converted, while a few converted uncertainties are printed as +/- or ⫾.',
            f"Fig. 2d: not detected {nd:,} and limits {limits:,}; kcat {by_kind['kcat|not_detected']:,} and "
            f"{by_kind['kcat|limit']:,}, Km {by_kind['Km|not_detected']:,} and {by_kind['Km|limit']:,}, kcat/Km "
            f"{by_kind['kcat/Km|not_detected']:,} and {by_kind['kcat/Km|limit']:,}.",
            f"Fig. 2f, over all {values:,} values: same number {st['same number']:,}; same number, other name "
            f"{st['same number, other name']:,}; different number {diff:,}, of which the database judged wrong "
            f"{st['different number, database judged wrong']:,}; in no database {no_db:,} (paper listed "
            f"{st[NEW[0]]:,}, paper in no database {st[NEW[1]]:,}); not compared {st['not compared']:,}. Fig. 2f "
            f"counts {exp_st['DIFFERS']:,} values as a different number and {exp_st['NEW_b']:,} as in no database "
            'with the paper listed: for ten values a check against the paper found a database number that the '
            'automatic comparison had not matched to them, and Fig. 2f, drawn from that comparison, counts them as in '
            'no database.',
            f"{tally['page image']:,} values that the verifier confirmed on page images where code could not match "
            f"them to the paper's text, and {tally['cell corrected from page image']} cell corrected from a page image.",
            f"Reader models: Claude Opus 5.5 alone {models['claude-opus-5-5']:,} values; Opus 5.5 switching to Opus 5 "
            f"during the run {models['claude-opus-5-5>claude-opus-5']:,}; Opus 5 {models['claude-opus-5']:,}; Claude "
            f"Sonnet 5.5 {models['claude-sonnet-5-5']:,}; a trail that names no model {models['']:,}; no trail "
            f"{models['(no trail)']:,} (one paper).",
            f"Audits: {random_kept:,} values in these files carry a random audit's result and {targeted_kept:,} a "
            "targeted re-check's. These marks cover every audit until the catalogue was frozen, by which time the "
            f"random audits had rechecked {random_audit['rechecked']:,} values. The paper and Supplementary Data 4 "
            f'count the {len(sampled_at_cut):,} of them rechecked by the time {PAPERS_READ_AT_CUT:,} papers had been '
            f'read, a little earlier; Supplementary Data 4 lists each of those with its verdict. {AUDIT_OUTCOME}, '
            f'except {AUDIT_EXCEPTION}: an audit removed it and it came back later with its unit corrected, so it '
            'carries no audit mark.'),
        paragraphs("The compilation is released under CC BY 4.0. Structures keep their sources' terms (structure_from "
                   "names each structure's source). The papers' texts are their publishers' and are not included."),
    ]
    readme = '\n\n'.join(sections) + '\n'
    same('values over a mass concentration (FREEZE.md: 874 Km, 629 kcat/Km)', (tally['Km mass'], tally['kcat/Km mass']),
         (874, 629))
    # the read-me states what the build counts, in exact words
    flat = ' '.join(readme.split())
    for what, want in (
            ("Fig. 2a's count with a molar Km", f"{tally['records with kcat and Km']:,} records with both a kcat and a Km "
                                                'in molar units'),
            ("Fig. 2a's count with a mass-concentration Km too",
             f"{tally['records with kcat and Km, mass Km too']:,} records hold both a kcat and a Km"),
            ("Fig. 2c's converted uncertainties", f"printed uncertainty converted with its value {carries['printed_uncertainty']:,}"),
            ('the records with a ± in a printed cell', f"{tally['records with ± in a printed cell']:,} records show a ± in "
                                                       'a printed cell'),
            ('the random audits to the freeze', f"random audits had rechecked {random_audit['rechecked']:,} values"),
            ("the paper's random audits and Supplementary Data 4",
             f'count the {len(sampled_at_cut):,} of them rechecked by the time {PAPERS_READ_AT_CUT:,} papers had been read'),
            ('the audit exception', f'except {AUDIT_EXCEPTION}: an audit removed it'),
            ("the quote rule (the builder's)", f'a quoted passage holding {QUOTE_RULE} reads'),
            ("the printed-cell rule (the builder's)", f'printed cell holding {QUOTE_RULE} (a constant reported in a '
                                                      'sentence'),
            ('the location columns where a long quoted heading is cut', f'In the location columns ({location_columns}), '
                                                                        'such a passage'),
            ("the cells starting with '+' or '-' followed by text, and to import the CSV files as text", signed_line)):
        if want not in flat:
            stop(f'the read-me does not state {what}: {want!r}')
        PASSED.append(f'the read-me states {what}')
    same("the read-me says, in the audit column and in the totals, that a value an audit found wrong was removed or kept "
         "with its unit corrected (34: 13 random, 21 targeted)", flat.count(AUDIT_OUTCOME + ', '), 2)
    for what, rx in (('a printed ± count', re.compile(r'printed ± [\d,]+')),
                     ("'In places' for the location columns", re.compile(r'\bIn places\b')),
                     ('a claim that every value an audit found wrong was removed',
                      re.compile(r'found wrong were removed and are not')),
                     ('a quote rule other than the builder\'s', re.compile(r'(?:four|4) or more words(?! of three or more letters)')),
                     ('a calendar date', DATE), ('a clock time', CLOCK),
                     ('a library path', re.compile(r'(?<![\w.-])(?:papers|texts|work|sources|enrich|writing|tools|prompts|'
                                                   r'human_review|site_build|cloudflare|realkcat)/|~/'))):
        m = rx.search(flat)
        if m:
            stop(f'the read-me holds {what}: {m.group(0)!r}')
        PASSED.append(f'the read-me holds no {what.removeprefix("a ")}')
    zf.writestr(member(zf, 'README.txt'), readme.encode('utf-8'))

# ---------- the heads and read-me in plain words ----------
for h in RECORD_COLUMNS + BOUND_COLUMNS:
    if IN_HOUSE.search(h):
        stop(f'an in-house word in the head {h!r}')
same('no code version column (commit ids are left out)', [h for h in RECORD_COLUMNS + BOUND_COLUMNS if 'code_version' in h], [])
bad = sorted({m.group(0) for m in IN_HOUSE.finditer(readme)})
same('in-house words in the read-me', bad, [])
if EMAIL.search(readme) or any(rx.search(readme) for rx in name_rx) or re.search(r'/[U]sers/', readme):
    stop('the read-me holds an e-mail address, a listed name or a local path')

size = tmp.stat().st_size
if size > MAX_BYTES:
    stop(f'the zip is {size:,} bytes, over {MAX_BYTES:,}')

# ---------- read the tables back from the zip ----------
HEX = re.compile(r'\b[0-9a-f]{7,40}\b')
commit_prefixes = {c[:k] for c in COMMITS for k in range(7, len(c) + 1)}
same('commit ids remembered from the trails (all of 12 characters)', (len(COMMITS) > 0, {len(c) for c in COMMITS}),
     (True, {12}))
back = {}
with zipfile.ZipFile(tmp) as zf:
    same('members', sorted(zf.namelist()), sorted([RECORDS_CSV, BOUNDS_CSV, 'README.txt']))
    same('member times (no date)', {i.date_time for i in zf.infolist()}, {ZIP_TIME})
    for name, head in ((RECORDS_CSV, RECORD_COLUMNS), (BOUNDS_CSV, BOUND_COLUMNS)):
        with zf.open(name) as raw, io.TextIOWrapper(raw, encoding='utf-8', newline='') as fh:
            r = csv.reader(fh)
            same(f'{name} head', next(r), head)
            rows, width, commits_named, signed_back = 0, set(), 0, 0
            per = collections.Counter()
            for row in r:
                rows += 1
                width.add(len(row))
                signed_back += sum(signed_text(v) for v in row if v[:1] in ('+', '-'))
                for tok in HEX.findall('\x1f'.join(row)):   # no commit id of the trails, at any length, in any cell
                    commits_named += tok in commit_prefixes if len(tok) <= 12 else tok[:12] in COMMITS
                if name == RECORDS_CSV:
                    for _, p in METRICS:
                        per[p] += bool(row[head.index(f'{p}_value_id')])
                else:
                    per[row[head.index('reported_as')]] += 1
            same(f'{name} row width', width, {len(head)})
            same(f'{name}: cells naming a commit id of the trails', commits_named, 0)
            same(f"{name}: cells starting with '+' or '-' followed by text, read back", signed_back,
                 sum(k for (n, _), k in SIGNED.items() if n == name))
            back[name] = (rows, dict(per))
same('records read back', back[RECORDS_CSV], (len(record_ids), {'kcat': tally['kcat'], 'km': tally['Km'],
                                                                 'kcat_over_km': tally['kcat/Km']}))
same('limits and not detected read back', back[BOUNDS_CSV][0], sum(by_kind.values()))


# ---------- the cells that differ from the zip this run replaces ----------
# every one is listed (with the read-me lines that differ). Each must be in a cleaned column, its old text must hold a
# quoted passage of QUOTE_WORDS or more words as this build reads quotes (QUOTED or read_quotes), and the text outside
# quoted passages must be the same, so a change to how quotes are read changes nothing else. The second independent
# check's fix changed 14 cells (records 49267-49268 and 101112-101115 uniprot_how_found, limits 8546-8553 note); a rerun
# of the same builder changes none. Printed only: the zip and the manifest stay the same on a rerun.
def holds_long_quote(v):
    return any(long_quote(m) for q in QUOTED for m in q.finditer(v)) or \
        any(len(WORD.findall(p)) >= QUOTE_WORDS for p in read_quotes(v))


CHANGED, README_CHANGED = [], None
if ZIP_PATH.exists():
    with zipfile.ZipFile(ZIP_PATH) as was_zf, zipfile.ZipFile(tmp) as now_zf:
        for name in (RECORDS_CSV, BOUNDS_CSV):
            with was_zf.open(name) as ra, now_zf.open(name) as rb:
                was_rows = csv.reader(io.TextIOWrapper(ra, encoding='utf-8', newline=''))
                now_rows = csv.reader(io.TextIOWrapper(rb, encoding='utf-8', newline=''))
                head = next(now_rows)
                if next(was_rows, None) != head:
                    stop(f'{name}: the zip this run replaces has other columns')
                for rn, (was, now) in enumerate(itertools.zip_longest(was_rows, now_rows), start=2):
                    if was is None or now is None:
                        stop(f'{name}: the zip this run replaces has {"fewer" if was is None else "more"} rows')
                    for c, u, v in zip(head, was, now):
                        if u != v:
                            CHANGED.append((name, rn, c, u, v))
                            if c not in CLEANED or not holds_long_quote(u) or outside(u) != outside(v):
                                stop(f'{name} row {rn} {c}: changed other than by leaving out a long quoted passage: '
                                     f'{u!r} -> {v!r}')
        README_CHANGED = list(difflib.unified_diff(was_zf.read('README.txt').decode('utf-8').splitlines(),
                                                   readme.splitlines(), 'README.txt replaced', 'README.txt', lineterm='', n=0))
    PASSED.append(f'cells that differ from the zip this run replaces: {len(CHANGED)}, each in a cleaned column, a quoted '
                  f'passage of {QUOTE_RULE} left out of its old text and nothing else changed (listed above); read-me '
                  f'{"unchanged" if not README_CHANGED else "changed (listed above)"}')
else:
    PASSED.append('no earlier zip to compare with')
tmp.replace(ZIP_PATH)

manifest = {
    'built_by': 'writing/supplementary/build_supp_data_2_catalogue.py',
    'output': str(ZIP_PATH.relative_to(ROOT)), 'bytes': ZIP_PATH.stat().st_size, 'sha256': sha256(ZIP_PATH),
    'inputs': {**{f'work/paper_freeze_20261116/{k}': v for k, v in GZ_SHA.items()}, f'{TAG}:log.tsv': LOG_SHA,
               f'{TAG}:log.tsv, first {LOG_CUT[0]} lines': LOG_CUT[1],
               str(YEARS_EXTRA.relative_to(ROOT)): sha256(YEARS_EXTRA),
               str(TESTS.relative_to(ROOT)): sha256(TESTS),
               f'{TAG}:sources/nopmid_refs.tsv': hashlib.sha256(git_show('sources/nopmid_refs.tsv')).hexdigest()},
    'records': len(record_ids), 'values': {m: tally[m] for m, _ in METRICS}, 'papers_with_values': len(papers),
    'limits_and_not_detected': {'rows': sum(by_kind.values()), 'by_constant_and_kind': by_kind,
                                'papers': len(bound_papers), 'joined_to_a_record': joined,
                                'printed_cells_worded_in_text_left_out': bound_tally['printed cell left out'],
                                'detection_limits_worded_in_text_left_out': bound_tally['detection limit left out'],
                                'rows_without_publication_year': bound_tally['no year']},
    'database_results': dict(statuses), 'page_image': tally['page image'], 'reader_models': dict(models),
    'audit_results_in_file': dict(audits), 'random_audit_at_the_tag': random_audit,
    'random_audit_at_the_papers_cut': {'rechecked': len(sampled_at_cut), 'papers_read': PAPERS_READ_AT_CUT,
                                       'log_lines': LOG_CUT[0]},
    'audit_exception': AUDIT_EXCEPTION,
    'records_with_kcat_and_km': {'km_in_molar_units': tally['records with kcat and Km'],
                                 'km_over_a_mass_concentration_too': tally['records with kcat and Km, mass Km too']},
    'records_with_a_converted_uncertainty': carries['printed_uncertainty'],
    'records_with_a_plus_minus_in_a_printed_cell': tally['records with ± in a printed cell'],
    'values_where_printed_plus_minus_and_converted_uncertainty_differ': dict(UNCERTAINTY),
    'values_with_verifier_changes': tally['verifier changed'],
    'verifier_changes_recorded': {'first_value_carrying_one_stored': CHANGES['first_recorded'],
                                  'values_stored_before': CHANGES['before']},
    'quoted_passages_left_out': dict(QUOTES_CUT),
    'cleaned_cells_whose_single_quoted_passage_steps_over_a_prime': PRIMED['cells'],
    'cleaned_cells_whose_quoted_passage_crosses_a_line_break': BROKEN['cells'],
    'cleaned_cells_whose_single_quoted_passage_steps_over_an_apostrophe': APOSTROPHED['cells'],
    'values_kept_with_the_unit_corrected': {'random audit': unit_corrected['random'],
                                            'targeted re-check': unit_corrected['targeted']},
    'cells_starting_with_plus_or_minus_then_text': {f'{n}: {c}': k for (n, c), k in sorted(SIGNED.items())},
    'printed_cells_worded_in_text_left_out': {'records': tally['printed cell left out'],
                                              'limits_and_not_detected': bound_tally['printed cell left out']},
    'commit_ids_checked_absent': len(COMMITS),
    'names_checked': bool(name_rx),
    'checks_passed': len(PASSED) + 1,   # and the per-cell checks of every written row
}
MANIFEST.parent.mkdir(parents=True, exist_ok=True)
MANIFEST.write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')

print(f'{ZIP_PATH.relative_to(ROOT)}  {ZIP_PATH.stat().st_size:,} bytes')
print(f'  {RECORDS_CSV}: {back[RECORDS_CSV][0]:,} rows, {len(RECORD_COLUMNS)} columns; values kcat {tally["kcat"]:,}, '
      f'Km {tally["Km"]:,}, kcat/Km {tally["kcat/Km"]:,} = {values:,}; papers {len(papers):,}')
print(f'  {BOUNDS_CSV}: {back[BOUNDS_CSV][0]:,} rows, {len(BOUND_COLUMNS)} columns; not detected {nd:,}, limits '
      f'{sum(by_kind.values()) - nd:,}; papers {len(bound_papers):,}; joined to a record {joined:,}')
print(f'  README.txt: {len(readme.splitlines())} lines')
print(f'  names file checked: {"yes" if name_rx else "no (not found)"}; printed cells worded in the text left out: '
      f'{bound_tally["printed cell left out"]:,} (limits table), {tally["printed cell left out"]:,} (records)')
print(f'  {MANIFEST.relative_to(ROOT)}')
if README_CHANGED is None:
    print('cells that differ from the zip this run replaced: no earlier zip')
else:
    print(f'cells that differ from the zip this run replaced ({len(CHANGED)}; spreadsheet rows, the head is row 1):')
    for name, rn, c, u, v in CHANGED:
        print(f'  {name} row {rn} {c}\n    was: {u!r}\n    now: {v!r}')
    print('read-me lines that differ from the zip this run replaced:' + ('' if README_CHANGED else ' none'))
    for line in README_CHANGED:
        print(f'  {line}')
PASSED.append('every written cell: no local path, library file name, calendar date, clock time, in-house word, e-mail '
              'address or listed name; no quoted passage of ' + QUOTE_RULE + " in a cleaned column, found by the quote "
              "patterns or read as a person reads it, in any quote family, across a prime (5'-, 2',3'-), an apostrophe "
              "(mutants') or a line break")
print(f'checks passed ({len(PASSED)}):')
for what in PASSED:
    print(f'  ok  {what}')
