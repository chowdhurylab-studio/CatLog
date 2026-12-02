"""Source data for the paper's figures, as Nature Methods asks: one Excel workbook per figure with a graph (Figs 2 to 5,
Extended Data Figs 1 and 2) that holds every number the figure draws, by panel, in plain words. Each workbook opens on a
'Read me' sheet that says what every sheet and column holds. 'Source data' lists the numbers panel by panel; a panel that
draws many marks (a cloud of dots, a stack over years or steps, a row of bins) gets a sheet of its own as a table.

Where the numbers come from. Each figure's build writes its drawn numbers to a numbers.tsv beside it and stops when one
differs from its files. This script reads those files and works out only what a numbers.tsv does not list, from the
module the figure's own build uses:
  Fig. 2     writing/figures/site_derived/fig2f_databases/: f and g from numbers.tsv (g's bins as a table, checked
             against the panel's own module); a to e from build_fig2_preview.py, imported (it reads
             writing/figures/fig3/v2/data/, checks it at import and writes nothing unless run as a script): a's dots (one
             per record), b's values by year and enzyme class, c's shares, d's counts and e's species by enzyme class.
  Fig. 3     writing/figures/comparisons/reviewed/fig3_designs/v3_final/numbers.tsv, once its header has a panel and a
             value column (else it is skipped with a line saying so); three panels, a to c, and b's dots as rows of their
             own, each checked against the file.
  Fig. 4     writing/figures/site_derived/fig4_designs/final/numbers.tsv: a, the counts of b to d, and d's steps (a
             table). b's and c's curves are not listed there: they are worked out as that build draws them, from the
             checked builder it imports (writing/figures/site_derived/fig4_errors/build_fig4_preview.py, which computes
             and checks at import and writes nothing), and checked against the marks that build read back off its PNG.
             Those read-back rows are checks of the picture, not numbers it draws, and are left out. d's applied-back
             column for the limits rule sums to every act of that rule on a paper first read before it, while the
             Results cite only the acts of its own run over the papers already read (both are in numbers.tsv): the Read
             me says so in one line, and the build stops unless the column, numbers.tsv, the checked builder and the
             Results' Fig. 4d paragraph (writing/manuscript/results.md, read only) agree with that line.
  Fig. 5     writing/figures/site_derived/fig5_values/numbers.tsv; d's cells named by their three-letter residues only
             (the pair of one-letter codes after them is dropped, since such a pair can read as a person's initials).
  ED Fig. 1  writing/figures/comparisons/reviewed/judging_numbers.tsv; beside each "x of n" of c, the drawn share and its
             95% Wilson interval, worked out again here and checked against the file.
  ED Fig. 2  writing/figures/site_derived/ed_conditions/numbers.tsv.
Left out everywhere: axis ticks and other marks of scale, numbers given only in a legend or not drawn, the judging
models' names (the owner, 30 Nov 2026), file and field names. No database's number is listed, only CatLog's values and
counts.

Before anything is written, every text cell of every sheet is checked: no person's name (the private names list
work/code_export/scrub_names.tsv, when it is there), no e-mail address, no file or folder path, date, clock time, commit
id or field name, no AI model's name other than the compared Opus 5.5, no account, usage or cost, none of the words the
paper avoids; and each Read me must hold the lines a workbook requires (Fig. 4: why d's total differs from the
Results). Each workbook must stay under 25 MB. Every member of each .xlsx is stamped at one fixed time and the times
openpyxl writes into the workbook's properties (created and modified) are taken out, as the builds of Supplementary
Data 3 and 4 do, so two runs write the same bytes; the build stops if any workbook's properties still hold a date or any
member a time stamp, before anything is written.

Run:  python3 -I -B writing/handoff_build/make_source_data.py      (a few seconds)
Writes writing/<the folder of the paper files>/source_data/Source_Data_<figure>.xlsx and prints the rows of each sheet.
"""
import bisect
import csv
import inspect
import io
import math
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
FIGS = ROOT / 'writing' / 'figures'
OUT = ROOT / 'writing' / '<the folder of the paper files>' / 'source_data'
NAMES_FILE = ROOT / 'work' / 'code_export' / 'scrub_names.tsv'
FIG2 = FIGS / 'site_derived' / 'fig2f_databases'                 # Fig. 2's build (build_fig2_preview.py) and numbers.tsv
FIG3 = FIGS / 'comparisons' / 'reviewed' / 'fig3_designs' / 'v3_final' / 'numbers.tsv'
FIG4 = FIGS / 'site_derived' / 'fig4_designs' / 'final' / 'numbers.tsv'
FIG4_BUILDER = FIGS / 'site_derived' / 'fig4_errors'             # build_fig4_preview.py, the checked builder Fig. 4 imports
FIG5 = FIGS / 'site_derived' / 'fig5_values' / 'numbers.tsv'
ED1 = FIGS / 'comparisons' / 'reviewed' / 'judging_numbers.tsv'
ED2 = FIGS / 'site_derived' / 'ed_conditions' / 'numbers.tsv'
RESULTS = ROOT / 'writing' / 'manuscript' / 'results.md'        # the paper's Results, read only: what Fig. 4d's note names
MAX_BYTES = 25_000_000                   # no file over 25 MB
STAMP = (1980, 1, 1, 0, 0, 0)            # the time on every member of an .xlsx (a zip), the format's earliest: two runs,
                                         # the same bytes (the workbook's own times are taken out: pin)


# ---------------------------------------------------------------------------------------------------------------------
# Reading the numbers files
def stop(what):
    raise SystemExit(f'make_source_data: {what}')


def same(what, got, want):
    if got != want:
        stop(f'{what}: {got!r} != {want!r}')


def table(path):
    """A numbers.tsv as dicts with lower-case keys."""
    with open(path, encoding='utf-8', newline='') as f:
        return [{(k or '').strip().lower(): (v or '').strip() for k, v in d.items() if k}
                for d in csv.DictReader(f, delimiter='\t')]


def header(path):
    with open(path, encoding='utf-8', newline='') as f:
        return [h.strip().lower() for h in next(csv.reader(f, delimiter='\t'), [])]


VALUE = ('value', 'value as drawn', 'drawn')        # the column holding the number as drawn, in the figures' files
KIND = ('drawn_as', 'on the art')                  # the column saying how it is drawn, where a file has one
SOURCE = ('source', 'source (paths from this folder)')


def first(d, keys):
    return next((d[k] for k in keys if d.get(k)), '')


SCALE = re.compile(r'axis tick|tick label|axis scale|scale \(not data\)|\(not data\)|gridline|axis limit|\btick\b', re.I)
NOT_PANELS = ('legend', 'scale', 'axis', 'input', 'all')
NOT_KINDS = ('legend', 'tick', 'key tick', 'axis tick', 'read back')


def drawn(rows):
    """The rows that hold a number the figure draws: not a legend's, a tick's or another mark of scale, not a check read
    back off the picture, not one marked as not drawn, not an empty one."""
    out = []
    for d in rows:
        panel, kind = d.get('panel', '').lower(), first(d, KIND).lower()
        words = ' '.join((d.get('row', ''), d.get('part', ''), d.get('label', ''), d.get('what', '')))
        if panel in NOT_PANELS or 'not drawn' in panel or 'not drawn' in kind or kind in NOT_KINDS:
            continue
        if SCALE.search(words) or SCALE.search(first(d, SOURCE)) or 'read back' in words.lower():
            continue
        if first(d, VALUE):
            out.append(d)
    return out


FIELD = re.compile(r'\s*\([^()]*_[^()]*\)')                     # a bracket holding a field name: (measured_here_at_this_scale)
JUDGE = re.compile(r',?\s*\(?(?:Fable 5\.2|Opus 5\.5) judges?\)?', re.I)   # a judging model's name (the owner, 30 Nov 2026)
METRIC = {'kcat_over_km': 'kcat/Km', 'km': 'Km', 'kcat': 'kcat'}


def plain(text):
    """A label in the paper's words: no field name in brackets, no judging model, kcat/Km and Km spelled as in the paper,
    and 'printed' said as 'written on the figure', which is what the figures' files mean by it."""
    s = JUDGE.sub('', FIELD.sub('', str(text or '')))
    s = re.sub(r'\bFable 5\.2\b:?\s*', '', s)
    s = re.sub(r'\bkcat_over_km\b', 'kcat/Km', s)
    s = re.sub(r'\b(km|kcat)\b(?=[:,])', lambda m: METRIC[m.group(1)], s)
    s = re.sub(r'\s*\(printed, in the title\)', ' (in the title)', s)
    s = re.sub(r'\s*\(printed\)', ' (written on the figure)', s)
    return re.sub(r'\s{2,}', ' ', s).strip(' ,')


def label(d):
    """A row's words: what is drawn, after the row of the panel it stands in and the part of the panel ('rows', the
    default part, is not named)."""
    row, part, what = d.get('row', ''), d.get('part', ''), d.get('label', '') or d.get('what', '')
    if part and part.lower() != 'rows':
        what = f'{part[:1].upper()}{part[1:]}, {what}'
    return plain(f'{row}: {what}' if row else what)


NUMBER = re.compile(r'[-−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?')


def number(value, unit=''):
    """A value as a number where it is one (thousands commas dropped, a % sign moved to the unit), else as written."""
    if isinstance(value, (int, float)):
        return value, unit
    s = str(value).strip()
    if not NUMBER.fullmatch(s):
        return s, unit
    pct = s.endswith('%')
    s = s.rstrip('%').replace(',', '').replace('−', '-')
    return (float(s) if '.' in s else int(s)), (unit or ('%' if pct else ''))


def wilson(x, n, z=1.959963984540054):
    """The share x/n and its 95% Wilson score interval."""
    p = x / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, centre - half), min(1.0, centre + half)


def int_of(text):
    return int(str(text).replace(',', ''))


# ---------------------------------------------------------------------------------------------------------------------
# One workbook
class Book:
    """One figure's workbook: the rows of 'Source data', its table sheets and its read-me notes."""

    def __init__(self, name, figure, title, counts):
        self.name, self.figure, self.title, self.counts = name, figure, title, counts
        self.rows, self.tables, self.notes, self.must = [], [], [], []

    def add(self, panel, what, value, unit=''):
        v, u = number(value, unit)
        self.rows.append([panel, what, v, u])

    def table(self, sheet, title, headings, meanings, rows):
        """A sheet of its own. meanings: (column or columns, what they mean) for the read-me, every heading covered."""
        same(f'{self.figure}, sheet {sheet}: it has rows', bool(rows), True)
        same(f'{self.figure}, sheet {sheet}: every row as long as the heading', {len(r) for r in rows}, {len(headings)})
        self.tables.append((sheet, title, headings, meanings, rows))

    def note(self, topic, text):
        self.notes.append((topic, text))

    def must_say(self, why, *parts):
        """A line the Read me must hold, with every one of parts in it: check() stops when no line does."""
        self.must.append((why, parts))


MAIN_COLUMNS = [
    ('Panel', "The panel's letter on the figure; two letters where one number serves both panels."),
    ('What is drawn', 'The mark or text that shows the number, in plain words: a bar or a part of one, a dot, the end of a '
                      'line, a count written on the figure.'),
    ('Value', 'The number as the figure draws it: counts in full, shares and medians as drawn.'),
    ('Unit', 'What the number is in, where the words before it do not say: % for a percentage, s-1 for a kcat, mM for a Km '
             'and so on.'),
]
GENERAL = ('All panels', 'Axis ticks and other marks of scale are left out. Numbers the legend gives but the figure does '
                         'not draw are in the legend.')


def sheets(book):
    """Every sheet of the workbook as (name, rows, bold rows, column widths, rows to freeze, wrap from row): what write()
    puts in and check() reads."""
    own = [s[0] for s in book.tables]
    tables_said = (f'; the sheets {", ".join(own[:-1])} and {own[-1]} hold the marks of their panels as tables'
                   if len(own) > 1 else f'; the sheet {own[0]} holds the marks of its panel as a table' if own else '')
    readme, bold = [[f'Source data for {book.figure}: {book.title}'], [book.counts], []], {0}

    def head(a, b):
        bold.add(len(readme))
        readme.append([a, b])

    head('Sheet', 'What it holds')
    readme.append(['Read me', 'This sheet: what every sheet and column holds.'])
    readme.append(['Source data', 'Every number the figure draws, panel by panel' + (
        ', apart from the marks in the sheets below.' if own else '.')])
    for sheet, title, *_ in book.tables:
        readme.append([sheet, title])
    readme.append([])
    head('Column', 'What it means')
    for h, m in MAIN_COLUMNS:
        readme.append([f'Source data: {h}', m])
    for sheet, _, headings, meanings, _ in book.tables:
        for h, m in meanings:
            readme.append([f'{sheet}: {h}', m])
    readme.append([])
    head('Notes', '')
    for topic, text in [GENERAL] + book.notes:
        readme.append([topic, text])
    out = [('Read me', readme, bold, [34, 112], None, 1)]
    main = [[f'{book.figure}: every number the figure draws, by panel{tables_said}. {book.counts}'], [],
            [h for h, _ in MAIN_COLUMNS]] + book.rows
    out.append(('Source data', main, {0, 2}, [8, 92, 18, 12], 'A4', None))
    for sheet, title, headings, _, rows in book.tables:
        widths = [max(12, min(30, len(h) * 0.6 + 4)) for h in headings]
        out.append((sheet, [[title], [], list(headings)] + [list(r) for r in rows], {0, 2}, widths, 'A4', 2))
    return out


# Words and strings no cell may hold: a file or folder, a date or clock time, a field name, a judging model, the words the
# paper avoids (writing/supplementary/build_supplementary.py checks the Supplementary Tables for the same)
MONTH = r'(?:January|February|March|April|May|June|July|August|September|October|November|December)'
MON = r'(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)'
BANNED = re.compile(
    r'\.(?:jsonl?|tsv|py|csv|md|png|xlsx|pdf|txt|zip|gz|docx|html|ai)\b|/Users/|\bwork/|paper/evidence|'
    r'\.\./|~/|\b(?:writing|figures|sources|texts|papers|tools|data|evidence|enrich|cloudflare|human_review)/|'
    r'\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2} ' + MONTH + r'\b|' + MONTH + r' \d{1,2}\b|' + MONTH + r',? (?:19|20)\d\d\b|'
    r'\b\d{1,2} ' + MON + r'\b|\b' + MON + r'\.? \d{1,2}\b|\b\d{1,2}:\d{2}\b|'
    r'\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b|'                       # a commit id
    r'\w_\w|\bFable\b|\b(?:Sonnet|Haiku|GPT|Gemini|Llama)\b|\bclaude-|\bClaude\b(?! Opus 5\.5)|\bOpus\b(?! 5\.5)|'
    r'\bjudg\w*\W{1,3}(?:by )?(?:Claude|Opus)\b|\bOpus 5\.5\W{1,3}(?:as )?(?:an? )?judg|'   # a model named as a judge
    r'\busage\b|\blog ?ins?\b|\bquota\b|\btokens?\b|\bweekly\b|\$\s?\d|\bcosts?\b|\baccounts?\b(?! for)|'
    r'\bmeasurements?\b|(?<!protein )(?<!UniProt )(?<!database )\bentr(?:y|ies)\b|\bdata points?\b|\bpipeline\b|'
    r'\bfirst pass\b|earlier version|\bold catalog|\brealkcat\b|\bsnapshot\b|\bexport\b|\bfreeze\b|\bread back\b|'
    r'\bblock\b|\bpreview\b', re.I)
EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')


def names_list():
    """The private list of people's names (name<TAB>label lines), each as a whole-word, case-sensitive pattern."""
    if not NAMES_FILE.exists():
        print('names list not found: checked for e-mail addresses only')
        return []
    names = [ln.split('\t')[0].strip() for ln in NAMES_FILE.read_text(encoding='utf-8').splitlines()
             if ln.strip() and not ln.startswith('#')]
    return [re.compile(r'\b' + re.escape(n) + r'\b') for n in names if n]


def check(book, names):
    """Stop when a text cell of any sheet holds a person's name, an e-mail address or a banned string, or when the Read me
    lacks a line the workbook must hold (Book.must_say)."""
    built = sheets(book)
    texts = {c for _, rows, *_ in built for r in rows for c in r if isinstance(c, str)}
    bad = sorted(t for t in texts if BANNED.search(t) or EMAIL.search(t) or any(p.search(t) for p in names))
    if bad:
        stop(f'{book.figure}: cells that may not stand in a source data file: {bad[:8]}')
    readme = [c for r in built[0][1] for c in r if isinstance(c, str)]
    for why, parts in book.must:
        if not any(all(p in line for p in parts) for line in readme):
            stop(f'{book.figure}: the Read me must say {why}, in one line holding {parts}')
        print(f'{book.figure}: the Read me says {why}')
    return len(texts)


RUN_TIME = re.compile(rb'<dcterms:(created|modified)\b[^>]*>[^<]*</dcterms:\1>')   # the times openpyxl writes in
DATE_IN_PROPERTIES = re.compile(                                                    # what dateless() looks for there
    r'<(?:\w+:)?(?:created|modified|lastPrinted)\b|W3CDTF|<vt:(?:date|filetime)\b|'   # a date property or a date type
    r'\d{4}-\d\d-\d\d|\b\d{1,2}:\d\d\b|\b\d{1,2} ' + MONTH + r'\b|' + MONTH + r',? \d{1,4}\b|'  # a date or clock time
    r'\b\d{1,2} ' + MON + r'\b|\b' + MON + r'\.? \d{1,4}\b', re.I)
TIME_STAMP = re.compile(rb'(?:19|20)\d\d-\d\d-\d\dT\d\d:\d\d')                      # a time stamp, in any member


def pin(data):
    """The .xlsx again, every member stamped at one time and no date in the workbook's properties: openpyxl writes the
    times the workbook was made and saved into docProps/core.xml (dcterms:created and dcterms:modified), and both are
    taken out, as the builds of Supplementary Data 3 and 4 do."""
    src, out = zipfile.ZipFile(io.BytesIO(data)), io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for info in src.infolist():
            body = src.read(info.filename)
            if info.filename == 'docProps/core.xml':
                body = RUN_TIME.sub(b'', body)
            member = zipfile.ZipInfo(info.filename, date_time=STAMP)
            member.compress_type, member.external_attr = zipfile.ZIP_DEFLATED, info.external_attr
            z.writestr(member, body)
    return out.getvalue()


def dateless(figure, data):
    """Stop unless the .xlsx reads back whole, every member carries STAMP, and the workbook's properties (every member
    under docProps/, core.xml among them) read as XML and hold no date: no created, modified or last-printed time, no
    date type, no date or clock time in any form. No other member may hold a time stamp either."""
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        same(f'{figure}: the first damaged member', z.testzip(), None)
        names = z.namelist()
        same(f'{figure}: the times of the members', sorted({i.date_time for i in z.infolist()}), [STAMP])
        props = sorted(n for n in names if n.startswith('docProps/'))
        same(f"{figure}: the workbook's properties are there", 'docProps/core.xml' in props, True)
        for n in props:
            body = z.read(n)
            try:
                ElementTree.fromstring(body)
            except ElementTree.ParseError as e:
                stop(f"{figure}: the workbook's properties ({n}) no longer read as XML: {e}")
            same(f"{figure}: dates in the workbook's properties ({n})", DATE_IN_PROPERTIES.findall(body.decode('utf-8')),
                 [])
        same(f'{figure}: members holding a time stamp', [n for n in names if TIME_STAMP.search(z.read(n))], [])


def build(book):
    """The workbook as bytes, checked (dateless, under 25 MB), and its sheets' counts for the line write() prints."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    wb.remove(wb.active)
    counts = []
    for name, rows, bold, widths, freeze, wrap_from in sheets(book):
        ws = wb.create_sheet(name)
        for r in rows:
            ws.append(r)
        for i in bold:
            for c in ws[i + 1]:
                c.font = Font(bold=True)
        if wrap_from is not None:                    # the read-me's lines, and a table's headings
            for row in ws.iter_rows(min_row=wrap_from + 1, max_row=ws.max_row if name == 'Read me' else wrap_from + 1):
                for c in row:
                    c.alignment = Alignment(wrap_text=True, vertical='top')
        if name == 'Source data':                    # long labels wrap in their column
            for (c,) in ws.iter_rows(min_row=4, min_col=2, max_col=2):
                c.alignment = Alignment(wrap_text=True, vertical='top')
        for i, w in enumerate(widths):
            ws.column_dimensions[get_column_letter(i + 1)].width = w
        if freeze:
            ws.freeze_panes = freeze
        counts.append(f'{name} {len(rows) - (0 if name == "Read me" else 3):,}')
    wb.properties.creator = 'CatLog'
    buf = io.BytesIO()
    wb.save(buf)
    data = pin(buf.getvalue())
    dateless(book.figure, data)
    if len(data) >= MAX_BYTES:
        stop(f'{book.figure}: {len(data):,} bytes, over 25 MB')
    return data, counts


def write(book, data, counts):
    path = OUT / f'Source_Data_{book.name}.xlsx'
    path.write_bytes(data)
    print(f'{book.figure}: {"; ".join(counts)} (data rows; Read me in lines) -> {path.relative_to(ROOT)} '
          f'({len(data) / 1e6:.2f} MB)')


# ---------------------------------------------------------------------------------------------------------------------
# Fig. 2
def fig2():
    sys.path.insert(0, str(FIG2))
    import build_fig2_preview as P              # Fig. 2's build: reads and checks its data at import, writes nothing
    fp, f3 = P.factor_panel, P.fig3_panels      # g's module and a's drawing module, as the build imports them
    book = Book('Fig2', 'Fig. 2', 'What CatLog holds, and its values against six databases.',
                'Counts are of the frozen catalogue.')
    name, classes = P.CLASS_NAME, list(P.CLASSES)
    same('Fig. 2: the enzyme classes, in the order of the key', classes, ['1', '2', '3', '4', '5', '6', '7', 'none'])
    # What this script says of a, checked against the build's own code: grey dots with a line round the densest half of
    # four classes (build(1, out, contours=True); panel_a's outlines), the histogram behind each line, and the jitter
    outlined = ('2', '1', '3', '4')
    same('Fig. 2a: drawn as grey dots with lines', 'build(1, out, contours=True)' in inspect.getsource(P), True)
    same('Fig. 2a: lines round four classes', "for c in ('2', '1', '3', '4'):" in inspect.getsource(P.panel_a), True)
    line_src = inspect.getsource(P.density_line)
    same("Fig. 2a: each line's histogram, smoothing and share",
         all(s in line_src for s in ('np.arange(KM0, KM1 + 1e-9, 0.1)', 'gaussian_filter(h, 2.5)', 'share=0.5')), True)
    same('Fig. 2a: jitter, diffusion band and lines of equal kcat/Km', (f3.JITTER, f3.DIFFUSION, f3.ISO_STEP), (0.2, (5, 6), 2))

    # a: one dot per record with both constants
    n = len(P.KCAT)
    same("Fig. 2a: the records in a's title", n, P.SNAP['a']['records_with_kcat_and_km'])
    book.add('a', 'Records with both a kcat and a Km, one grey dot each (the count in the title)', n, 'records')
    book.add('a', 'Of them, records outside the axes, drawn on the frame', P.BEYOND, 'records')
    group = P.GROUP['class'].tolist()
    for c in classes:
        k = sum(1 for g in group if g == c)
        book.add('a', f'{name[c]}: records among the dots' + (', a line round the densest half of them' if c in outlined else ''),
                 k, 'records')
    dots = [[k, m, name[c]] for k, m, c in zip(P.KCAT.tolist(), P.KM.tolist(), group)]
    book.table('a dots', f'Panel a: one dot per record that has both a kcat and a Km ({n:,} records)',
               ['kcat (s-1)', 'Km (mM)', 'Enzyme class'],
               [('kcat (s-1)', "The record's kcat in s-1, as CatLog stores it (code converts the paper's printed cell)."),
                ('Km (mM)', "The record's Km in mM, as CatLog stores it."),
                ('Enzyme class', "The class of the record's EC number (its first digit), or No EC number. The panel draws "
                                 "every dot in grey and a line round the densest half of the " +
                 ', '.join(name[c] for c in sorted(outlined)[:-1]) + f' and {name[sorted(outlined)[-1]]}.')],
               dots)

    # b: values by publication year, stacked by class
    years = [[y] + [int(P.LAYERS[c][i]) for c in classes] for i, y in enumerate(P.YEARS)]
    years = [r + [sum(r[1:])] for r in years]
    same('Fig. 2b: every value is drawn', sum(r[-1] for r in years), P.VALUES)
    book.table('b by year', 'Panel b: values by the publication year of their paper, stacked by enzyme class',
               ['Publication year'] + [name[c] for c in classes] + ['All values'],
               [('Publication year', "The year the record's paper was published (every year from the first to the last)."),
                (f'{name[classes[0]]} to {name[classes[-1]]}',
                 "Values (kcat, Km and kcat/Km) from that year's papers whose record's EC number is in this class, or that "
                 "have none; the areas stack from the bottom in the order of these columns."),
                ('All values', 'The top of the stack. The axis is drawn in thousands of values.')],
               years)

    # c: the share of records that carry each item
    records = P.RECORDS
    for item, key, origin in P.HAS:
        k = P.CARRIES[key]
        parts = ([('printed in the paper (filled dot)', P.ECF['paper']), ('printed or linked by code (open dot)', k)]
                 if origin == 'both' else
                 [('printed in the paper (filled dot)' if origin == 'printed' else 'linked by code (open dot)', k)])
        for how, count in parts:
            book.add('c', f'{item}, {how}: records', count, 'records')
            book.add('c', f'{item}, {how}: share of all records', round(100 * count / records, 2), '%')
    book.add('c', 'All records (100%)', records, 'records')

    # d: how a constant is printed
    for what, count in P.PRINTED_AS:
        book.add('d', f'{what} (filled dot)', count, 'constants')

    # e: the six species with the most records, stacked by class
    species = [[o] + [int(by.get(c, 0)) for c in classes] for o, by in P.ORGANISMS]
    species = [r + [sum(r[1:])] for r in species]
    book.table('e species', 'Panel e: records of the six species with the most records, stacked by enzyme class',
               ['Species'] + [name[c] for c in classes] + ['All records'],
               [('Species', 'The species by its binomial name, every spelling of it counted under it (the figure writes it '
                            'shortened, as H. sapiens).'),
                (f'{name[classes[0]]} to {name[classes[-1]]}',
                 "Records of the species whose EC number is in this class, or that have none; the bar stacks from the left "
                 "in the order of these columns."),
                ('All records', "The bar's length. The axis is drawn in thousands of records.")],
               species)

    # f and g: numbers.tsv; g's bins to a table, checked against the panel's own module (factor_panel)
    kinds = [lab for _, lab, _ in fp.KINDS]
    want = {round(fp.centre(b), 2): {lab: dict(parts).get(v, 0) for v, lab, _ in fp.KINDS} for b, parts in fp.STACK.items()}
    bins = []
    for d in drawn(table(FIG2 / 'numbers.tsv')):
        m = re.fullmatch(r'papers in the bin at 10\^(-?\d+\.\d\d) \(bar: (.+)\)', d['label'])
        if d['panel'] != 'g' or not m:                       # f counts values; g's title, values and papers
            unit = '' if first(d, VALUE).endswith('%') else 'papers' if d['label'].startswith('papers') else 'values'
            book.add(d['panel'], label(d), first(d, VALUE), unit)
            continue
        mid, parts = float(m.group(1)), m.group(2)
        counts = {k: int(h.group(1)) if (h := re.search(r'(?:^|, )' + re.escape(k) + r' (\d+)(?=, |$)', parts)) else 0
                  for k in kinds}
        same(f'Fig. 2g: the words of the bin at 10^{mid:.2f}', ', '.join(f'{k} {v}' for k, v in counts.items() if v), parts)
        same(f'Fig. 2g: the bin at 10^{mid:.2f}, as the panel stacks it', counts, want.get(mid))
        same(f'Fig. 2g: the bin at 10^{mid:.2f} adds up', sum(counts.values()), int_of(first(d, VALUE)))
        bins.append([mid, round(mid - fp.BIN / 2, 2), round(mid + fp.BIN / 2, 2), float(f'{10 ** mid:.4g}')]
                    + [counts[k] for k in kinds] + [sum(counts.values())])
    same('Fig. 2g: every bar of the panel is a row', sorted(r[0] for r in bins), sorted(want))
    book.table('g bins', 'Panel g: papers per bin of database value ÷ CatLog value, stacked by what the check found',
               ['Bin middle, log10 of database value ÷ CatLog value', 'Bin from, log10', 'Bin to, log10',
                'Database value ÷ CatLog value at the bin middle'] + kinds + ['Papers in the bin (bar height)'],
               [('Bin middle, log10 of database value ÷ CatLog value',
                 "Where the bar stands: the middle of a bin 0.02 wide, on a log10 scale of a database's number over "
                 "CatLog's value for the same paper and constant; every power of ten is the middle of a bin."),
                ('Bin from, log10 and Bin to, log10', "The bin's edges: from (included) to (not included)."),
                ('Database value ÷ CatLog value at the bin middle', '10 raised to the bin middle, to four figures: 0.001 '
                                                                   "is a database number a thousand times smaller than CatLog's."),
                (f'{kinds[0]} to {kinds[-1]}', 'Papers in the bin whose checked number got this finding; the bar stacks '
                                              'from the bottom in the order of these columns.'),
                ('Papers in the bin (bar height)', 'The five together. A paper counts once per bin and finding.')],
               sorted(bins))

    book.note('Words', 'A value is one number: a kcat, a Km or a kcat/Km. A record is one enzyme or variant with one '
                       'substrate in one assay of one paper, holding up to three values.')
    book.note('Panel a', f'The axes run from 10^{P.KM0} to 10^{P.KM1} mM (Km) and from 10^{P.KCAT0} to 10^{P.KCAT1} s-1 '
                         f'(kcat); the {P.BEYOND:,} records outside them are drawn on the frame. For drawing only, each dot is '
                         "moved at random by at most a fifth of its last digit's place (24.7 by at most 0.02; one fixed "
                         "seed), so that rounded values do not stack. Each coloured line encloses the densest half of one "
                         "class's dots: a 2-D "
                         'histogram of them in bins of 0.1 decade on both axes, smoothed with a Gaussian of 0.25 decade and '
                         'cut at the level that holds half of the smoothed count. The grey diagonal lines (equal kcat/Km, '
                         'every hundredfold) and the grey band (the diffusion limit, 10^8 to 10^9 M-1 s-1) are guides, not '
                         'data.')
    book.note('Panel c', f'Each dot is the share of all {records:,} records that carry the item: filled where the paper '
                         'prints it, open where code links it. The EC number has both dots, joined by a line: printed in '
                         'the paper, and printed or linked by code.')
    book.note('Panel d', 'How each constant is printed in its paper: as a number (a value), as not detected, or as a limit '
                         '(< or >). The axis is logarithmic.')
    book.note('Panel f', "Each database's bar holds CatLog's compared values from the papers that database lists, so a "
                         'value can stand in several bars, and its percentages are of that bar. All values counts each '
                         'value once.')
    book.note('Panel g', "Only database numbers 1.5-fold or more from CatLog's value were checked.")
    return book


# ---------------------------------------------------------------------------------------------------------------------
# Fig. 3
def fig3():
    head = header(FIG3) if FIG3.exists() else []
    if 'panel' not in head or not any(k in head for k in VALUE):
        print(f'Fig. 3: not ready (its numbers file {FIG3.relative_to(ROOT)} has no header with panel and value columns '
              'yet); skipped')
        return None
    book = Book('Fig3', 'Fig. 3', "CatLog against Opus 5.5 and EnzyExtract's database on papers people reviewed.",
                'Counts are of the test on the papers people reviewed.')
    looked_up, splits, dots = {}, 0, 0
    for d in drawn(table(FIG3)):
        panel, value, exact = d['panel'], first(d, VALUE), d.get('exact', '')
        row = re.sub(r'^(.*?) (?:block|comparison): ', r'\1 comparison, ', d.get('row', ''))
        what = d.get('what', '')
        if panel == 'c':
            what = f'wrong numbers of the kind "{what}"'
        what = re.sub(r': (values|share of)', r', \1', what).replace('the block label', "the heading of the comparison's rows")
        text = plain(f'{row}: {what}' if row else what)
        xn = re.fullmatch(r'([\d,]+) of ([\d,]+)', value)
        if xn:
            looked_up[row] = (int_of(xn.group(1)), int_of(xn.group(2)))
        ci = re.fullmatch(r'([\d.]+)% \(([\d.]+) to ([\d.]+)\)', value)
        if 'Wilson' in what and ci:
            p, lo, hi = wilson(*looked_up[row])
            same(f'Fig. 3{panel}, {row}: the share and its 95% Wilson interval, as drawn',
                 tuple(ci.groups()), (f'{100 * p:.1f}', f'{100 * lo:.1f}', f'{100 * hi:.1f}'))
            book.add(panel, f'{row}: share people also found wrong (the dot)', ci.group(1), '%')
            book.add(panel, f'{row}: 95% Wilson interval, low end (the line)', ci.group(2), '%')
            book.add(panel, f'{row}: 95% Wilson interval, high end (the line)', ci.group(3), '%')
            splits += 1
            continue
        book.add(panel, text, value)
        if panel == 'b' and 'the count over the dot' in what:
            m = re.fullmatch(r'(\d+)/(\d+) = ([\d.]+)% \(the dot\)', exact)
            same(f'Fig. 3b, {row}: the dot, as the file gives it', bool(m) and int(m.group(1)) == int_of(value), True)
            x, n = int(m.group(1)), int(m.group(2))
            same(f'Fig. 3b, {row}: the share', f'{100 * x / n:.4f}', m.group(3))
            book.add(panel, f'{row}: share of the {n:,} papers compared (the dot)', round(100 * x / n, 3), '%')
            dots += 1
    same("Fig. 3: three panels, no people's look-up (it left the figure on 1 December 2026), and b's dots added",
         (splits, dots > 0, not any('d' in re.split(r'[, ]+', d['panel']) for d in drawn(table(FIG3))),
          {'a', 'b', 'c'} <= {p for d in drawn(table(FIG3)) for p in re.split(r'[, ]+', d['panel']) if p}),
         (0, True, True, True))
    book.note('Sources', "Opus 5.5 is Claude Opus 5.5 at maximum effort, one session per paper, given a two-line request. "
                         "EnzyExtract's database is its released database, compared on records with a kcat.")
    book.note('Panel a', 'Each share is of Right + Misprint kept as printed + Wrong number for that source. Other (values '
                         'reprinted from other papers, listed twice, given as limits or undecided) is left out for both '
                         'sources.')
    book.note('Panel b', 'Each dot is the share of the papers compared that hold at least one wrong number from that '
                         'source; the count is written over the dot.')
    book.note('Panel c', 'The wrong numbers of panel a, by kind.')
    return book


# ---------------------------------------------------------------------------------------------------------------------
# Fig. 4
B_LAYERS = [('known', 'From checking databases against papers'), ('people', 'People'), ('with', 'People with an agent'),
            ('agents', 'Checking agents'), ('code', 'Code checks')]          # bottom to top, as the build stacks them
ONE_RULE = 'Record < x, > x and not-detected values'                         # d's pale block, named so on the figure
ONE_RULE_ID = 'RA10'                                                         # its id in the checked builder
ALL_BACK = "applied back by the one rule's pass over earlier papers"         # numbers.tsv: its every act applied back ...
IN_RUN = ALL_BACK + ' for these values alone'                                # ... and those of its own run, which the
                                                                             # Results cite
D_STEP = re.compile(r'step ([\d,]+) to ([\d,]+) papers read: in place \(other 15, one rule\); applied back \(other 15, one '
                    r'rule\), acts per 100 papers')


def results_citing(panel):
    """The paragraphs of the paper's Results (read only; comments left out) that cite a panel, as one text."""
    if not RESULTS.exists():
        where = RESULTS.relative_to(ROOT) if RESULTS.is_relative_to(ROOT) else RESULTS
        stop(f'the Results are needed to check what they cite of {panel}: {where} not found')
    text = re.sub(r'<!--.*?-->', ' ', RESULTS.read_text(encoding='utf-8'), flags=re.S)
    found = [p for p in re.split(r'\n\s*\n', text) if panel in p]
    same(f'the Results cite {panel}', bool(found), True)
    return '\n\n'.join(found)


def fig4():
    rows = table(FIG4)
    said = {d['what']: first(d, VALUE) for d in rows if first(d, KIND) != 'read back'}
    back = {d['what'][len('read back off fig4.png: '):]: first(d, VALUE).split(' (read')[0]
            for d in rows if first(d, KIND) == 'read back'}
    sys.path[:0] = [str(FIGS), str(FIG4_BUILDER)]
    import build_fig4_preview as B              # the checked builder Fig. 4 imports: computes and checks, writes nothing
    now, rule_at = B.NOW, B.RULE_AT
    book = Book('Fig4', 'Fig. 4', 'Errors found and the rules they became.',
                f'Counts in a are of the frozen catalogue; b to d stop at {now:,} papers read.')
    same('Fig. 4: where b to d stop', int_of(said['papers read where b to d stop']), now)

    steps = []
    for d in drawn(rows):
        m = D_STEP.fullmatch(d['what'])
        if d['panel'] != 'd' or not m:
            book.add(d['panel'], label(d), first(d, VALUE))
            continue
        lo, hi = int_of(m.group(1)), int_of(m.group(2))
        per = re.fullmatch(r'([\d.]+), ([\d.]+); ([\d.]+), ([\d.]+)', first(d, VALUE)).groups()
        c = re.search(r'counts (\d+), (\d+); (\d+), (\d+) in (\d+) papers', first(d, SOURCE)).groups()
        counts, width = [int(x) for x in c[:4]], int(c[4])
        same(f'Fig. 4d, step {lo:,} to {hi:,}: its papers', hi - lo, width)
        same(f'Fig. 4d, step {lo:,} to {hi:,}: per 100 papers, as drawn', [f'{100 * x / width:.1f}' for x in counts], list(per))
        steps.append([lo, hi, width] + counts + [float(x) for x in per])
    same('Fig. 4d: times with the rule in place, and applied back (the totals written on the panel)',
         (sum(s[3] + s[4] for s in steps), sum(s[5] + s[6] for s in steps)),
         (int_of(said['times a rule in place when the paper was read acted on it']),
          int_of(said['times a rule written after the paper was read acted on it'])))
    same('Fig. 4d: the one rule and the other 15, in place and applied back (the legend draft)',
         [sum(s[i] for s in steps) for i in (3, 4, 5, 6)],
         [int_of(said[k]) for k in ('the other 15 in place', 'the one rule in place', 'the other 15 applied back',
                                    "applied back by the one rule's pass over earlier papers")])
    for s in steps:
        for side, total in (('above', s[3] + s[4]), ('below', s[5] + s[6])):
            key = f'step {s[0]:,}-{s[1]:,} {side}'
            if key in back:
                same(f'Fig. 4d, read back off the picture: {key}', f'{100 * total / s[2]:.1f}', back[key])

    # b: the rules in force, stacked by who found the error, from the 12th paper read (as the final build draws them)
    start = int_of(said["b's stack starts at this paper read, as the checked builder's"])
    at = sorted({start, now} | {p for p, _ in B.ENTRY if p > start})

    def in_force(g, x):
        return sum(1 for p, gg in B.ENTRY if gg == g and p <= x)

    b_rows = [[x] + [in_force(g, x) for g, _ in B_LAYERS] for x in at]
    b_rows = [r + [sum(r[1:])] for r in b_rows]
    same("Fig. 4b: rules in force where the stack starts", b_rows[0][-1], int_of(said['rules in force there']))
    same('Fig. 4b: each layer at the end, as written on the panel', b_rows[-1][1:-1],
         [int_of(said['rules from checking databases against papers'])] +
         [int_of(said[f'rules from errors found by {w}']) for w in ('people', 'people with an agent', 'checking agents',
                                                                     'code checks')])
    checked = 0
    for key, want in back.items():
        m = re.fullmatch(r'the stack at ([\d,]+) papers read', key)
        if m:
            x = int_of(m.group(1))
            same(f'Fig. 4b, read back off the picture: {key}', sum(in_force(g, x) for g, _ in B_LAYERS), int_of(want))
            checked += 1
        m = re.fullmatch(r'the top of the (\w+) layer at the end', key)
        if m:
            top = sum(in_force(g, now) for g, _ in B_LAYERS[:[g for g, _ in B_LAYERS].index(m.group(1)) + 1])
            same(f'Fig. 4b, read back off the picture: {key}', top, int_of(want))
            checked += 1
    same("Fig. 4b: read-back marks checked", checked >= 3, True)
    book.table('b rules', 'Panel b: rules in force by papers read, stacked by who found the error each answers',
               ['Papers read'] + [w for _, w in B_LAYERS] + ['All rules'],
               [('Papers read', f'Where the stack changes: the papers read when a rule came in, from the {start}th paper '
                                f'read (where the panel starts) to the {now:,}th (where it ends).'),
                (f'{B_LAYERS[0][1]} to {B_LAYERS[-1][1]}', 'Rules in force at that point, by who found the error each '
                                                         'answers; the layers stack from the bottom in the order of these '
                                                         'columns.'),
                ('All rules', 'The top of the stack.')],
               b_rows)

    # c: papers whose misprinted unit header was caught, by when each was first read
    late = {p for p, x in B.AFTER.items() if B.POS[p] < rule_at}           # first read before the rule, caught after it
    before = sorted(B.BEFORE.values())
    after = sorted(x for p, x in B.AFTER.items() if p not in late)
    same('Fig. 4c: papers caught before the rule; first read after it and caught; the rule',
         (len(before), len(after), rule_at),
         (int_of(said['papers caught before the rule']), int_of(said['papers first read after the rule and caught']),
          int_of(said['papers read at the rule (the line, at its place on the axis)'])))
    checked = 0
    for key, want in back.items():
        for pattern, xs in ((r'papers caught by ([\d,]+) papers read', after),
                            (r'the step before the rule at ([\d,]+) papers read', before)):
            m = re.fullmatch(pattern, key)
            if m:
                same(f'Fig. 4c, read back off the picture: {key}', bisect.bisect_right(xs, int_of(m.group(1))), int_of(want))
                checked += 1
    same('Fig. 4c: read-back marks checked', checked >= 2, True)
    c_rows = ([[x, i + 1, 'before the rule'] for i, x in enumerate(before)] +
              [[x, i + 1, 'after the rule'] for i, x in enumerate(after)])
    book.table('c catches', 'Panel c: papers whose misprinted unit header was caught, each where it was caught',
               ['Papers read when caught', 'Papers caught so far (the curve)', 'First read'],
               [('Papers read when caught', "Where the curve steps up: the papers read when this paper's misprinted unit "
                                            'header was caught.'),
                ('Papers caught so far (the curve)', "The curve's height from this paper on; it counts again from 0 at "
                                                     'the rule.'),
                ('First read', f'Whether the paper was first read before the rule (the open curve on the left: '
                               f'{len(before)} of the {rule_at:,} papers read before it) or after it (the filled curve: '
                               f'{len(after)} of the {now - rule_at:,} read after it).')],
               c_rows)

    # d's applied-back column for the one rule against the Results: the column holds every act of that rule on a paper
    # first read before it (one act per paper); the Results cite only the acts of its own run over the papers already
    # read. numbers.tsv lists both and the checked builder computes both; the Read me says why they differ (below).
    same("Fig. 4d: the one rule, as the checked builder names it", ''.join(t for t, _ in B.LABEL[ONE_RULE_ID]), ONE_RULE)
    one_back, in_run = sum(s[6] for s in steps), int_of(said[IN_RUN])
    same('Fig. 4d: the one rule applied back: the column, numbers.tsv, the checked builder',
         (one_back, len(B.READ_BEFORE[ONE_RULE_ID])), (int_of(said[ALL_BACK]), one_back))
    same("Fig. 4d: of them, the acts of the rule's own run over the papers already read: numbers.tsv, the checked builder",
         in_run, len(B.READ_BEFORE[ONE_RULE_ID] & B.CENSORED_PASS))
    other = one_back - in_run
    same("Fig. 4d: some acts applied back fell outside the rule's own run", 0 < other < one_back, True)
    cited = results_citing('Fig. 4d')
    same(f"Fig. 4d: the Results cite {in_run:,} (the rule's own run), not the column's {one_back:,}",
         (f'{in_run:,}' in cited, f'{one_back:,}' in cited), (True, False))
    print(f'Fig. 4d: {ONE_RULE} applied back {one_back:,} times (the column, numbers.tsv and the checked builder agree); '
          f'{in_run:,} in its own run over the papers already read, as the Results cite; {other} outside it')

    book.table('d steps', 'Panel d: times the 16 rules and flags acted, by step of papers read',
               ['Papers read, from', 'Papers read, to', 'Papers in the step',
                'In place: the other 15 (times)', f'In place: {ONE_RULE} (times)',
                'Applied back: the other 15 (times)', f'Applied back: {ONE_RULE} (times)',
                'In place: the other 15 (per 100 papers)', f'In place: {ONE_RULE} (per 100 papers)',
                'Applied back: the other 15 (per 100 papers)', f'Applied back: {ONE_RULE} (per 100 papers)'],
               [('Papers read, from and Papers read, to', 'The span of the step in the reading: steps of 500 papers, '
                                                          f'the last one shorter ({steps[-1][2]} papers).'),
                ('Papers in the step', 'Papers read in the step.'),
                ('In place and Applied back (times)', 'Times a rule acted on a paper of the step: in place when the rule '
                                                      'was written before the paper was read (above the line), applied '
                                                      'back when it was written after (below the line). The figure draws '
                                                      f'one rule, {ONE_RULE}, apart from the other 15 rules and flags.'),
                ('In place and Applied back (per 100 papers)', 'The same per 100 papers of the step, as drawn (one '
                                                               'decimal).')],
               steps)
    book.note('Panel a', "Each of CatLog's values counts once: under audits when an audit found it, else under searches "
                         'when a search for the same error did, else under unit and label checks (a fixed order, not the '
                         "order in time). In the databases counts each database value CatLog's reading corrects once.")
    book.note('Panel c', f'The rule came in at {rule_at:,} papers read (the vertical line), and the filled curve runs from '
                         f'there to {now:,}. The rule also caught {len(late)} papers first read before it; c leaves them '
                         'out and d counts them as applied back.')
    book.note('Panel d', 'The 16 rules and flags that acted on ten or more papers. Its totals count times, not papers.')
    book.note('Panel d and the Results',
              f'In d steps, the applied-back times of {ONE_RULE} add up to {one_back:,}. The Results cite {in_run:,} of '
              'them: the times this rule acted when it was run over the papers already read. The other '
              f'{other} came when earlier papers were read again for other reasons after the rule was written.')
    book.must_say(f"why d's applied-back total for {ONE_RULE} ({one_back:,}) differs from the {in_run:,} the Results cite",
                  f'add up to {one_back:,}', f'The Results cite {in_run:,}', f'The other {other} ')
    return book


# ---------------------------------------------------------------------------------------------------------------------
# Fig. 5 and the Extended Data figures
def fig5():
    book = Book('Fig5', 'Fig. 5', 'What the checked values show.', 'Counts are of the frozen catalogue.')
    for d in drawn(table(FIG5)):
        # d's cells name a substitution twice, by three-letter residues and by a pair of one-letter codes in brackets:
        # the pair is dropped, since it can read as a person's initials, and the three-letter names say the same
        text = re.sub(r'\b([A-Z][a-z]{2} → [A-Z][a-z]{2}) \([A-Z]{2}\)', r'\1', label(d))
        book.add(d['panel'], text, first(d, VALUE), d.get('unit', ''))
    book.note('Dots', 'Dots on an axis mark medians.')
    book.note('Panel d', 'Each cell counts the variants that change one wild-type residue (its row) into one new residue '
                         '(its column). Cells not listed hold no variant and are drawn white; the diagonal is drawn grey.')
    return book


def ed1():
    book = Book('Extended_Data_Fig1', 'Extended Data Fig. 1', 'How each value in the test was decided, and checks on '
                                                              'the judges.', 'Counts are of the test on the papers people '
                                                                             'reviewed.')
    n_c = 0
    for d in drawn(table(ED1)):
        if d['panel'] != 'c':
            book.add(d['panel'], label(d), first(d, VALUE))
            continue
        x, n = (int(v) for v in re.fullmatch(r'(\d+) of (\d+)', first(d, VALUE)).groups())
        given = tuple(float(v) for v in re.fullmatch(r'([\d.]+) \(([\d.]+) to ([\d.]+)\)', first(d, SOURCE)).groups())
        same(f'Extended Data Fig. 1c, {d["row"]}: the share and its 95% Wilson interval', given,
             tuple(round(v, 4) for v in wilson(x, n)))
        book.add('c', f'{d["row"]}: agreeing, of those checked (written on the figure)', f'{x:,} of {n:,}')
        book.add('c', f'{d["row"]}: share agreeing (the dot)', given[0], 'share')
        book.add('c', f'{d["row"]}: 95% Wilson interval, low end (the line)', given[1], 'share')
        book.add('c', f'{d["row"]}: 95% Wilson interval, high end (the line)', given[2], 'share')
        n_c += 1
    same('Extended Data Fig. 1c: its checks', n_c > 0, True)
    book.note('Panel a', 'A diagram of the steps; it draws no numbers.')
    book.note('Panel c', 'Each dot is the share agreeing, from 0 to 1, and its line the 95% Wilson interval.')
    return book


def ed2():
    book = Book('Extended_Data_Fig2', 'Extended Data Fig. 2', 'Assay temperature, substrate size and units as printed.',
                'Counts are of the frozen catalogue.')
    for d in drawn(table(ED2)):
        book.add(d['panel'], label(d), first(d, VALUE), d.get('unit', ''))
    book.note('Panels a and b', 'Left: for each row, the median (dot) and the 10th to 90th percentile (line). Right: a '
                                'histogram of series, with its median as a dot on the axis.')
    book.note('Panel c', 'Values by the unit their paper prints: a filled dot for the unit CatLog stores, an open dot for a '
                         'unit code converts.')
    return book


def main():
    sys.path.append(__import__('site').getusersitepackages())              # openpyxl
    names = names_list()
    books = [b for b in (fig2(), fig3(), fig4(), fig5(), ed1(), ed2()) if b]
    texts = sum(check(b, names) for b in books)                            # every book checked before any is written
    print(f'checked {texts:,} distinct text cells in {len(books)} workbooks: no name, e-mail address, file or folder path, '
          'date, clock time, commit id, field name, other model or judging model named, account, usage or cost')
    built = [(b, *build(b)) for b in books]                                # every workbook built and checked ...
    print(f'checked the {len(built)} workbooks as built: every member at one fixed time, no date in any workbook\'s '
          'properties (no created or modified time) and no time stamp in any member')
    OUT.mkdir(parents=True, exist_ok=True)
    for b, data, counts in built:                                          # ... before any is written
        write(b, data, counts)


if __name__ == '__main__':
    main()
