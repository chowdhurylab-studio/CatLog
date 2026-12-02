"""Fig. 5a's pairs of papers: two papers' values for the same wild-type enzyme and substrate, counted on the catalogue
frozen for the paper (tag paper-catalog-freeze-20261116), under two rules.

  site     the website's rule (Stats Figure 7, drawn by the Extended Data figure ../ed_values): the same UniProt
           accession (the exporter's primary_uniprot_id) and the same substrate (its SMILES, else its name)
  matched  the same, and the same cosubstrate: both papers' records name the same cosubstrates, or both name none, as
           the website's other analyses pair records (its cosubstrate_key, which mutation_key and the substrate panels
           use). The art draws this rule. The key is the conditions' "cosubstrate ..." part, which ends at the first
           ';': a reader's 'ATP; tRNAThr' counts as ATP. Keyed on the reader's whole cosubstrate field instead, the rule
           loses 1, 2 and 1 pairs and no printed number of the art changes (CHECK.md).
  loose    a check, not drawn: matched with the cosubstrates' spelling loosened (loose_key: sub- and superscript marks,
           charges, bracketed notes and concentrations set aside, a few synonyms joined), since two papers can write
           one cosubstrate two ways (H2O2 and H_2O_2, NAD and NAD+, 'NADPH (0.1 mM)' and NADPH, AdoMet and SAM), which
           the exact names of the matched rule keep apart.
  lenient  a check, not drawn: the matched rule's pairs, and also two papers that share no cosubstrate of a group when
           one of them names none at all, once for each cosubstrate the other names. A paper that names no cosubstrate
           has often left it unrecorded (the O2 of an oxidase, the NADPH of a reductase), so the matched rule drops
           pairs that may be the same experiment; this says what they would change (all pairs only).

Everything else is the website's own: each paper's value is the median of its wild-type records of the group, whatever
their conditions; a pair of papers giving the very same number is left out; the fold is counted in quarter decades
from 1-fold; 'same temperature and pH' compares two papers only at a temperature (to 1 °C) and pH (to 0.1) both give.

How (read only; writes pairs.json beside itself):
1. The frozen export, work/paper_freeze_20261116/catlog_wide.jsonl.gz, checked against SHA256_gz.txt and, as it is
   unpacked, against SHA256_originals.txt.
2. The website's own code at the tag, read from git into a temporary folder: tools/site_release.py (v2_row: each
   record as the site's row, its values to the figures the paper printed) and
   cloudflare/site_base/scripts/build-catlog-followup-summary.py (summarize_overview, between_papers and the keys).
   The few fields realkcat's exporter adds that these read are set here as the exporter sets them (exported()).
3. summarize_overview over every record with a value in catalog units: its between_papers, mutations, substrate_range
   and substitutions must equal ../data/overview_freeze.json, the numbers of ../ed_values. mutations and
   substrate_range group by the cosubstrate too, so this also checks the cosubstrate key the matched rule uses.
4. The pairs grouped as the website's WildTypeInsights.add groups them, under both rules, and its between_papers on
   each. The site rule must equal step 3's between_papers exactly (2,766 kcat pairs and so on).

    python3 -I -B writing/figures/site_derived/fig5_values/pairs.py          (about 90 s; prints the rules and checks)
"""
import gzip
import hashlib
import importlib.util
import io
import json
import math
import re
import subprocess
import sys
import tarfile
import tempfile
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent                       # writing/figures/site_derived/fig5_values
ROOT = HERE.parents[3]                                       # the repository
FREEZE = ROOT / 'work' / 'paper_freeze_20261116'
EXPORT = FREEZE / 'catlog_wide.jsonl.gz'
OVERVIEW = HERE.parent / 'data' / 'overview_freeze.json'
TAG = 'paper-catalog-freeze-20261116'
SITE_RELEASE = 'tools/site_release.py'
RELEASE_TREE = 'tools/release_tree.py'                       # imported by site_release
SUMMARY = 'cloudflare/site_base/scripts/build-catlog-followup-summary.py'
POLYMERASES = {'2.7.7.6', '2.7.7.7', '2.7.7.49'}             # DNA- and RNA-directed polymerases (a diagnostic only)
OUT = HERE / 'pairs.json'


def stop(why):
    raise SystemExit(f'pairs.py: {why}')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def listed(path, name):
    """The sha256 a freeze checksum file gives for `name`."""
    for line in Path(path).read_text().splitlines():
        digest, _, file = line.partition('  ')
        if file.strip() == name:
            return digest
    stop(f'{name} not in {path}')


# ------------------------------------------------------------------------------------------------------------------
# 2. the website's code at the tag
def tag_code(folder):
    """Writes the tag's site_release.py, release_tree.py and summary builder into `folder`; returns (site_release
    module, summary module, commit, {path: sha256})."""
    commit = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', f'{TAG}^{{commit}}'], capture_output=True, text=True,
                            check=True).stdout.strip()
    tar = subprocess.run(['git', '-C', str(ROOT), 'archive', '--format=tar', commit, SITE_RELEASE, RELEASE_TREE, SUMMARY],
                         capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        t.extractall(folder, filter='data')
    folder = Path(folder)
    hashes = {p: sha256(folder / p) for p in (SITE_RELEASE, RELEASE_TREE, SUMMARY)}
    sys.path.insert(0, str(folder / 'tools'))
    import urllib.request

    def blocked(*args, **kwargs):
        raise RuntimeError('network call blocked')
    urllib.request.urlopen = blocked                         # nothing here goes online
    import site_release as sr
    if Path(sr.__file__).resolve() != (folder / SITE_RELEASE).resolve():
        stop(f'site_release imported from {sr.__file__}')
    # a record's canonical UniProt sequence (tools/sequences.py, which can go online): no pairing reads it
    sr._canonical = lambda accession: ''
    spec = importlib.util.spec_from_file_location('site_summary', folder / SUMMARY)
    summary = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(summary)
    return sr, summary, commit, hashes


# ------------------------------------------------------------------------------------------------------------------
# the fields realkcat's exporter sets that the pairing and the three checking analyses read (realkcat at cc5d91d7:
# realkcat/ui/static_export.py and realkcat/ui/data_store.py, read only)
ACCESSION = re.compile(r"\b(?:[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9](?:[A-Z][A-Z0-9]{2}[0-9]){1,2})\b")
EC_ONLY = re.compile(r"^(?:EC(?:\s*number)?[:\s]*)?\d+\.\d+\.\d+(?:\.(?:\d+|-))?$", re.I)
HASH_KV = re.compile(r";?\s*\w*sha256=[0-9a-f]{64}")
INTERNAL = re.compile(r"(?:/[U]sers/[^\s\"'`)\]]+|~/[^\s\"'`)\]]*|(?<![\w/.-])(?:\.realkcat|\.ralph|evidence_assets|"
                      r"page_artifacts|Downloads|tmp/pdfs)(?:/[^\s\"'`)\]]*)?|(?<![\w/.-])data/[^\s\"'`)\]]+|"
                      r"\b[0-9a-f]{64}\b|\b[\w-]+\.(?:py|md|sh)\b)")
REMOVED = '[internal reference removed]'
KEEP = ('verification_status', 'verification_method', 'pubmed_id', 'supporting_pmids', 'doi', 'supporting_dois',
        'enzyme_display_name', 'organism', 'substrate_name', 'smiles', 'primary_uniprot_id', 'ec_number', 'wild_type',
        'mutation_signature', 'mutation_type', 'sequence_variant_status', 'kcat', 'kcat_unit', 'km', 'km_unit',
        'kcat_over_km', 'kcat_over_km_unit', 'ph', 'ph_display', 'temperature_k', 'temperature_display',
        'assay_conditions_summary')


def finite(value):
    """static_export._finite_number."""
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def accessions(*values):
    """data_store._normalized_uniprot_ids: every accession in the values, upper case, each once, in order."""
    seen, out = set(), []

    def add(value):
        if value in (None, '', [], {}):
            return
        if isinstance(value, list):
            for item in value:
                add(item)
            return
        for match in ACCESSION.findall(str(value)):
            if match.upper() not in seen:
                seen.add(match.upper())
                out.append(match.upper())
    for value in values:
        add(value)
    return out


def primary_accession(row):
    """data_store._primary_uniprot_id as static_export keeps it: none when the record's accessions and candidates are
    several (_identity_resolution_state candidate_pool), else its one accession, else its one candidate (v2_row writes
    the candidates only for a record with no accession). A v2 row has none of the exporter's other sources (identity
    payloads, source records, review notes)."""
    if len(accessions(row.get('uniprot_candidate_ids'), row.get('uniprot_id'))) > 1:
        return None
    found = accessions(row.get('uniprot_id')) or accessions(row.get('uniprot_candidate_ids'))
    if not found:
        match = ACCESSION.search(str(row.get('sequence_source') or ''))
        found = [match.group(0)] if match else []
    return found[0] if found else None


def placeholder_name(text, ec):
    """data_store._is_placeholder_enzyme_name, as far as a v2 row can meet it."""
    t = str(text or '').strip()
    if not t or t.lower() in {'unknown', 'unknown enzyme', 'n/a', 'na', 'not preserved', 'name not preserved'}:
        return True
    bare = re.sub(r'^(?:EC(?:\s*number)?[:\s]*)', '', t, flags=re.I).strip()
    return bool(EC_ONLY.fullmatch(t) or EC_ONLY.fullmatch(bare) or (ec and bare == ec)
                or ACCESSION.fullmatch(re.sub(r'^UniProt\s+', '', t, flags=re.I).strip()))


def public_text(text):
    """static_export._public_field_text on the conditions line: internal paths and hashes out, then its tidying."""
    if not isinstance(text, str):
        return text
    text = HASH_KV.sub('', text)
    text = INTERNAL.sub(REMOVED, text)
    text = re.sub(r'(?:\[internal reference removed\]\s*){2,}', REMOVED, text)
    text = re.sub(r'(\d)\s*\?C\b', '\\1°C', text).strip()
    text = re.sub(r'\bsha-?256\s*\[internal reference removed\]\s*,?\s*', '', text, flags=re.I)
    text = re.sub(r'\bbuffer assigned package\s+\[internal reference removed\]\s*', '', text, flags=re.I)
    text = re.sub(r'\b(?:from|at|in|under|via|see)\s+\[internal reference removed\]\s*', '', text, flags=re.I)
    text = text.replace(REMOVED, '')
    text = re.sub(r';\s*(?=and\b)', ' ', text, flags=re.I)
    text = re.sub(r'\s+([,.;:])', r'\1', text)
    text = re.sub(r'\(\s*\)', '', text)
    text = re.sub(r'\s{2,}', ' ', text)
    return text.strip(' \t\r\n;,:-') or None


def temperature_display(kelvin):
    """static_export._temperature_display."""
    if kelvin is None or kelvin <= 170 or kelvin > 403:
        return 'n/a'
    celsius = round(kelvin - 273.15, 1)
    return str(int(round(celsius))) if abs(celsius - round(celsius)) < 0.05 else f'{celsius:.1f}'


def exported(row):
    """A v2_row as the exporter publishes it, the fields the overview's analyses read (KEEP): a flagged temperature
    (at or under 170 K, over 403 K, exactly 0 °C) or pH (outside 0 to 14) is nulled and its fragment leaves the
    conditions line (static_export._public_condition_fields); the enzyme's display name, the primary accession, the
    organism and substrate defaults and the paper ids."""
    t, ph = row.get('temperature_k'), row.get('ph')
    t_flag = t not in (None, '') and (finite(t) is None or t <= 170 or t > 403 or abs(t - 273.15) < 1e-6)
    ph_flag = ph not in (None, '') and (finite(ph) is None or not 0 <= ph <= 14)
    line = row.get('assay_conditions_summary')
    line = (line.strip() or None) if isinstance(line, str) else None
    if line and (t_flag or ph_flag):
        kept = [p.strip() for p in re.split(r'\s*;\s*', line) if p.strip()
                and not (ph_flag and re.match(r'^pH\s', p.strip()))
                and not (t_flag and re.match(r'^-?\d[\d.]*\s*K$', p.strip()))]
        line = '; '.join(kept) or None
    t, ph = (None if t_flag else t), (None if ph_flag else ph)
    primary = primary_accession(row)
    name = row.get('enzyme_name')
    if placeholder_name(name, str(row.get('ec_number') or '').strip()):
        name = f'UniProt {primary}' if primary else 'Name not preserved'
    pmid = str(row.get('pubmed_id') or '')
    out = {k: row.get(k) for k in KEEP}
    out.update({'enzyme_display_name': name, 'primary_uniprot_id': primary, 'organism': row.get('organism') or 'Unknown',
                'substrate_name': row.get('substrate_name') or 'Unknown', 'smiles': (row.get('smiles') or '').strip() or None,
                'mutation_signature': row.get('mutation_signature') or 'Unknown',
                'assay_conditions_summary': public_text(line), 'temperature_k': t, 'temperature_display': temperature_display(t),
                'ph': ph, 'ph_display': ph if ph is not None and 0 <= ph <= 14 else None,
                'supporting_pmids': [pmid] if pmid.isdigit() else [], 'pubmed_id': pmid if pmid.isdigit() else None})
    for f in ('kcat', 'km', 'kcat_over_km'):
        out[f] = float(out[f]) if out[f] not in (None, '') else None
    return out


# ------------------------------------------------------------------------------------------------------------------
# 1. the frozen export, record by record
def records(checked):
    """The frozen export's records, checked against the freeze's checksums: the packed file first, the unpacked
    bytes at the end (`checked` then holds both)."""
    want_gz, want = listed(FREEZE / 'SHA256_gz.txt', EXPORT.name), listed(FREEZE / 'SHA256_originals.txt', 'catlog_wide.jsonl')
    if sha256(EXPORT) != want_gz:
        stop(f'{EXPORT} is not the frozen file')
    digest = hashlib.sha256()
    with gzip.open(EXPORT, 'rb') as fh:
        for raw in fh:
            digest.update(raw)
            if raw.strip():
                yield json.loads(raw)
    if digest.hexdigest() != want:
        stop('the unpacked export is not the frozen catlog_wide.jsonl')
    checked.update(gz=want_gz, unpacked=want)


# ------------------------------------------------------------------------------------------------------------------
# the check rule's cosubstrate: one name however a paper writes it (a rough guide, not a rule of the website)
SYNONYMS = {'adomet': 'sam', 'sadenosyllmethionine': 'sam', 'sadenosylmethionine': 'sam',
            '2oxoglutarate': '2og', 'αketoglutarate': '2og', 'alphaketoglutarate': '2og', '2ketoglutarate': '2og',
            'αkg': '2og', 'akg': '2og', 'oxygen': 'o2', 'dioxygen': 'o2', 'molecularoxygen': 'o2', 'air': 'o2',
            'glutathione': 'gsh', 'reducedglutathione': 'gsh', 'tpnh': 'nadph', 'dpnh': 'nadh', 'tpn': 'nadp', 'dpn': 'nad',
            'udpglucuronicacid': 'udpga', 'udpglc': 'udpglucose', 'udpg': 'udpglucose', 'udpdglucose': 'udpglucose',
            'coenzymea': 'coa', 'coash': 'coa', 'acetylcoenzymea': 'acetylcoa'}


BRACKETS = re.compile(r'\([^()]*\)|\[[^\[\]]*\]')


def loose_part(part):
    t = re.sub(r'\b\d+(?:\.\d+)?\s*(?:[mµμunp]?m|%)(?![a-z])', ' ', part.casefold())         # concentrations
    t = re.sub(r'\b(?:fixed|saturating|constant|varied|excess|at|of|in)\b', ' ', t)
    t = re.sub(r'[_^\s\-‐–−+·.:]+', '', t)                                           # marks, charges, spaces
    t = re.sub(r'^(?:β|beta)(?=nad)', '', t)                                          # β-NADH
    t = re.sub(r'^mg2?(?=[acgut][dt]p)', '', t)                                       # MgATP
    return SYNONYMS.get(t, t)


def loose_key(key):
    """A record's cosubstrate key (S.cosubstrate_key) with each name's spelling loosened: bracketed notes out, its
    parts split at ', ', ';', '/' and ' and '."""
    parts = (p for k in key for p in re.split(r',\s+|;\s*|/|\s+and\s+', BRACKETS.sub(' ', k)))
    return tuple(sorted({q for p in parts if (q := loose_part(p))}))


# ------------------------------------------------------------------------------------------------------------------
# 4. the pairs, as WildTypeInsights.add groups them
def group(rows, S):
    """({rule: groups} for site, matched and loose, EC numbers per site group, the site groups split by cosubstrate).
    Each group: paper key -> [(record index, values, (temperature, pH) cell or None)], as WildTypeInsights.pairs holds
    them; the split groups: site key -> paper key -> cosubstrate key -> the same."""
    site, matched, loose = (defaultdict(lambda: defaultdict(list)) for _ in range(3))
    by_cosubstrate = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    ecs = defaultdict(set)
    index = 0
    for row in rows:
        if not str(row.get('verification_method') or '').startswith('catlog_v2_read') or S.enzyme_form(row) != 'wild':
            continue
        own = {}
        for metric, units in S.METRIC_UNITS.items():                # summarize_overview's own values
            value = S._number(row.get(metric))
            if value is not None and value > 0 and S.unit_key(row.get(f'{metric}_unit')) in units:
                own[metric] = value
        if not own:                                                 # WildTypeInsights.add from here
            continue
        index += 1
        keys = S.paper_keys(row)
        paper = tuple(sorted(keys))
        if not paper:
            continue
        accession, identity = str(row.get('primary_uniprot_id') or '').strip(), S.substrate_identity(row)
        if accession and identity[1] and len(keys) == 1:
            t, ph = S.temperature_c(row), S.ph_value(row)
            cell = (round(t), round(ph * 10)) if t is not None and ph is not None else None
            site[(accession, identity)][paper[0]].append((index, own, cell))
            # matched: the substrate's identity and the record's cosubstrates as one key, so between_papers, which
            # unpacks (accession, substrate), reads it unchanged
            cosubstrate = S.cosubstrate_key(row)
            matched[(accession, (identity, cosubstrate))][paper[0]].append((index, own, cell))
            loose[(accession, (identity, loose_key(cosubstrate)))][paper[0]].append((index, own, cell))
            by_cosubstrate[(accession, identity)][paper[0]][cosubstrate].append((index, own, cell))
            ecs[(accession, identity)].update(S.ec_numbers(row))
    return {'site': site, 'matched': matched, 'loose': loose}, ecs, by_cosubstrate


def lenient(by_cosubstrate, metric, S):
    """The lenient check's pairs for `metric`, as two lists of |log10 fold|: (the pairs that share a cosubstrate, or
    where neither paper names one: the matched rule's own pairs; the pairs added because one paper names no
    cosubstrate at all and the other names one or more, one per cosubstrate it names). Each paper's value is its median
    over its records of the group and cosubstrate, as between_papers takes it; the very same number is left out."""
    shared_d, added_d = [], []
    for per_paper in by_cosubstrate.values():
        medians = {}
        for paper, by_cos in per_paper.items():
            m = {}
            for cos, recs in by_cos.items():
                logs = [math.log10(values[metric]) for _i, values, _c in recs if metric in values]
                if logs:
                    m[cos] = S.log_median(logs)
            if m:
                medians[paper] = m
        papers = sorted(medians)
        for i, a in enumerate(papers):
            for b in papers[i + 1:]:
                ka, kb = set(medians[a]), set(medians[b])
                if ka & kb:
                    found, into = [(medians[a][k], medians[b][k]) for k in ka & kb], shared_d
                elif ka == {()} or kb == {()}:
                    empty, other = (a, b) if ka == {()} else (b, a)
                    found, into = [(medians[empty][()], medians[other][k]) for k in medians[other]], added_d
                else:
                    continue
                into.extend(d for x, y in found if (d := abs(x - y)) >= S.IDENTICAL)
    return shared_d, added_d


def differences(groups, metric, S):
    """Every pair of papers between_papers counts for `metric`, as (group, |log10 fold|): its loop, kept per pair."""
    out = []
    for key, per_paper in groups.items():
        medians = {}
        for paper, recs in per_paper.items():
            logs = [math.log10(values[metric]) for _i, values, _c in recs if metric in values]
            if logs:
                medians[paper] = S.log_median(logs)
        papers = sorted(medians)
        for i, a in enumerate(papers):
            for b in papers[i + 1:]:
                d = abs(medians[a] - medians[b])
                if d >= S.IDENTICAL:
                    out.append((key, d))
    return out


def shares(s):
    """A between_papers summary's pairs as whole percent within 2-fold, 2- to 10-fold and more than 10-fold."""
    n, w2, w10 = s['pairs'], s['within_2'], s['within_10']
    pct = lambda k: int(math.floor(100 * k / n + 0.5))
    return {'within_2': pct(w2), '2_to_10': pct(w10 - w2), 'over_10': pct(n - w10)}


def main():
    with tempfile.TemporaryDirectory(prefix='fig5_pairs_') as folder:
        sr, S, commit, code = tag_code(folder)
        rows, checked = [], {}
        n_records = 0
        for w in records(checked):
            n_records += 1
            if any(w.get(k) is not None for k in ('kcat', 'km', 'kcat_over_km')):   # values in catalog units
                rows.append(exported(sr.v2_row(w)))
        print(f'{n_records:,} records in the frozen export, {len(rows):,} with a value in catalog units')
        # 3. the website's whole overview over them: four analyses must be ../data/overview_freeze.json's
        overview, _statuses = S.summarize_overview(rows)
        mine = overview['from_paper_insights']
        frozen = json.loads(OVERVIEW.read_text())['overview']['from_paper_insights']
        for key in ('between_papers', 'mutations', 'substrate_range', 'substitutions'):
            if mine[key] != frozen[key]:
                stop(f'{key} differs from {OVERVIEW.name}: the rows are not the website\'s')
            print(f'  {key}: equal to {OVERVIEW.name}')
        # 4. the two rules, and the check
        groups, ecs, by_cosubstrate = group(rows, S)
        results = {name: S.between_papers(g) for name, g in groups.items()}
        site, matched = results['site'], results['matched']
        if site != frozen['between_papers']:
            stop('the site rule does not reproduce overview_freeze.json\'s between_papers')
        print('  site rule: equal to the website\'s between_papers (', ', '.join(
            f"{m} {site['metrics'][m]['pairs']:,}" for m in S.INSIGHT_METRICS), 'pairs )')
    # diagnostics: the pairs each rule keeps 100-fold or more apart, and how many of those are polymerases
    tail = {}
    for name, result in results.items():
        tail[name] = {}
        for metric in S.INSIGHT_METRICS:
            pairs = differences(groups[name], metric, S)
            s = result['metrics'][metric]
            last = S.PAIR_BINS - 1                                      # the last bar: 100-fold and more
            far = [k for k, d in pairs if min(int(d / S.PAIR_BIN_WIDTH + 1e-9), last) == last]
            if len(pairs) != s['pairs'] or len(far) != s['counts'][-1]:
                stop(f'{name} {metric}: the pair list is not between_papers\' count')
            is_polymerase = lambda k: bool(ecs[(k[0], k[1] if name == 'site' else k[1][0])] & POLYMERASES)
            tail[name][metric] = {'pairs': len(pairs), 'polymerase': sum(is_polymerase(k) for k, _ in pairs),
                                  'over_100': len(far), 'over_100_polymerase': sum(map(is_polymerase, far))}
    # the lenient check (all pairs): its shared pairs must be the matched rule's own, then the pairs it adds
    lenient_check = {}
    for metric in S.INSIGHT_METRICS:
        shared_d, added_d = lenient(by_cosubstrate, metric, S)
        m = matched['metrics'][metric]
        if S.pair_summary(shared_d) != {k: m[k] for k in ('pairs', 'median', 'within_2', 'within_10', 'counts')}:
            stop(f'lenient {metric}: the pairs sharing a cosubstrate are not the matched rule\'s')
        s = S.pair_summary(shared_d + added_d)
        lenient_check[metric] = {**s, 'added': len(added_d), 'shares': shares(s), 'over_100': s['counts'][-1]}
    table = {}
    for name, result in results.items():
        table[name] = {'records': result['records'], 'papers': result['papers'], 'enzymes': result['proteins'],
                       'same_conditions': {k: result['same_conditions'][k] for k in ('records', 'papers', 'proteins')}}
        for metric in S.INSIGHT_METRICS:
            a, s = result['metrics'][metric], result['same_conditions']['metrics'][metric]
            table[name][metric] = {
                'all': {'pairs': a['pairs'], 'groups': a['groups'], 'median': a['median'], **shares(a),
                        'over_100': a['counts'][-1], 'identical_left_out': a['identical_left_out']},
                'same_conditions': {'pairs': s['pairs'], 'groups': s['groups'], 'median': s['median'], **shares(s)}}
    if set(checked) != {'gz', 'unpacked'}:
        stop('the export was not read to its end')
    gz, unpacked = checked['gz'], checked['unpacked']
    OUT.write_text(json.dumps({
        'what': 'Two papers giving a value for the same wild-type enzyme and substrate (site rule) and the same '
                'cosubstrate too (matched rule): the website\'s between_papers on the catalogue frozen for the paper',
        'inputs': {'export': str(EXPORT.relative_to(ROOT)), 'export_sha256_gz': gz, 'export_sha256': unpacked,
                   'records': n_records, 'records_with_values': len(rows),
                   'overview_freeze_sha256': sha256(OVERVIEW)},
        'code': {'tag': TAG, 'commit': commit, **{f'{p} sha256': h for p, h in code.items()}},
        'rules': {'site': site, 'matched': matched},
        'checks': {'loose': results['loose'], 'lenient': lenient_check},
        'table': table,
        'tail': tail,
    }, indent=1, ensure_ascii=False) + '\n')
    print(f'wrote {OUT.name}')
    for name in ('site', 'matched', 'loose'):
        t = table[name]
        print(f"\n{name}: {t['records']:,} records, {t['papers']:,} papers, {t['enzymes']:,} enzymes; same temperature "
              f"and pH {t['same_conditions']['records']:,}, {t['same_conditions']['papers']:,}, "
              f"{t['same_conditions']['proteins']:,}")
        for metric in S.INSIGHT_METRICS:
            a, s, f = t[metric]['all'], t[metric]['same_conditions'], tail[name][metric]
            print(f"  {metric:13s} pairs {a['pairs']:5,} groups {a['groups']:5,} median {a['median']:>4}x  "
                  f"<=2x {a['within_2']:2d}%  2-10x {a['2_to_10']:2d}%  >10x {a['over_10']:2d}%  "
                  f">=100x {a['over_100']:4,} ({100 * a['over_100'] / a['pairs']:.1f}%, polymerases "
                  f"{f['over_100_polymerase']})  identical {a['identical_left_out']}  polymerase pairs {f['polymerase']}")
            print(f"  {'':13s} same T and pH: pairs {s['pairs']:4,} groups {s['groups']:4,} median {s['median']:>4}x  "
                  f"<=2x {s['within_2']:2d}%  2-10x {s['2_to_10']:2d}%  >10x {s['over_10']:2d}%")
    print('\nlenient (matched, and an empty cosubstrate against a named one; all pairs):')
    for metric in S.INSIGHT_METRICS:
        c = lenient_check[metric]
        print(f"  {metric:13s} pairs {c['pairs']:5,} (added {c['added']:,}) median {c['median']:>4}x  "
              f"<=2x {c['within_2']:,} ({100 * c['within_2'] / c['pairs']:.1f}%)  "
              f"2-10x {c['within_10'] - c['within_2']:,} ({100 * (c['within_10'] - c['within_2']) / c['pairs']:.1f}%)  "
              f">10x {c['pairs'] - c['within_10']:,} ({100 * (c['pairs'] - c['within_10']) / c['pairs']:.1f}%)  "
              f">=100x {c['over_100']:,} ({100 * c['over_100'] / c['pairs']:.1f}%)")


if __name__ == '__main__':
    main()
