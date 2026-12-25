export const meta = {
  name: 'catlog-reaction-sweep',
  description: 'CatLog v2: before a website update, read the reactions the build shows for the first time against their records\' own fields, and judge each one flagged from its paper (claude-opus-5-5)',
  whenToUse: 'After `python3 catlog.py site update` and `python3 tools/reaction_sweep.py prepare`, which prints the args ({dir, parts}). Then `python3 tools/reaction_sweep.py verdicts DIR` (WEBSITE.md, "The reaction sweep").',
  phases: [
    { title: 'Read', detail: 'one reader per part of the records, from the records\' own fields only, args.lanes at a time (default 6)' },
    { title: 'Judge', detail: 'one checker per flagged group, from the paper', model: 'claude-opus-5-5' },
  ],
}

// The owner, 2026-12-24: "Yes, every update". On that day's first build four readers (two one by one, two screening
// with scripts) and these checkers found, among the reactions new or changed, 34 of 41 flagged groups wrong, and among
// every reaction shown 204 of 212 (CLAUDE.md, The loop, Reaction products, "The sweep of the first build").
const CATLOG_ROOT = ''  // the CatLog folder (absolute path) used when args.root is not given; this copy sets none
const ROOT = String((args && !Array.isArray(args) && args.root) || CATLOG_ROOT).replace(/\/+$/, '')
if (!ROOT.startsWith('/') || /[~$]/.test(ROOT)) return { error: 'pass args.root: the CatLog folder as an absolute path (no ~ or $), or set CATLOG_ROOT in this file' }
const DIR = String((args && args.dir) || '').replace(/\/+$/, '')
const PARTS = (args && args.parts) || []
if (!DIR.startsWith(ROOT + '/work/reaction_sweep/')) return { error: 'pass args.dir, the folder `python3 tools/reaction_sweep.py prepare` wrote (under work/reaction_sweep/)' }
if (!Array.isArray(PARTS) || !PARTS.length || PARTS.some(p => !Array.isArray(p) || p.length !== 2 || !(p[0] >= 1) || !(p[1] >= p[0]))) {
  return { error: 'pass args.parts, the [first, last] line pairs `python3 tools/reaction_sweep.py prepare` printed' }
}
// a part's number is its place in the list, so the list must be whole: one run a folder, never a second on some parts
// (a second reader would write over the first one's flag files beside their verdicts)
if (PARTS.some((p, i) => p[0] !== (i ? PARTS[i - 1][1] + 1 : 1))) {
  return { error: 'args.parts must be the whole list `prepare` printed, in its order. What a stopped reader or checker left comes up again at the next `prepare`, in a new folder' }
}
const LANES = Math.max(1, Math.min(9, Number((args && args.lanes) || 6)))  // 3 while another chat is reading (CLAUDE.md Speed)
// The readers read no paper and run on the chat's model; every checker reads a paper and runs on catlog.AGENT_MODEL,
// whatever model the chat runs, and is not run again on another model when the model's safeguards stop it (CLAUDE.md
// Rules "One model"): its group then has no verdict, and `reaction_sweep.py verdicts` says so.
const MODEL = 'claude-opus-5-5'

const CONTEXT = [
  'CatLog (' + ROOT + ') is a public catalog of enzyme kinetic constants read from papers. Beside a record (one enzyme or variant, one substrate, one assay, one paper) the website shows the reaction its values belong to, found by code in tools/products.py from Rhea, BRENDA, SABIO-RK or by cutting a hydrolase\'s test substrate; never a model\'s guess. A new build of the website is staged. Before it is published, the reactions it shows for the first time are read once against their records\' own fields. That is your job, for one part of them.',
  '',
  'The kinds of wrong reaction found so far (look for these and for anything like them):',
  '- side_activity: the record\'s conditions or location name a side activity, a partial reaction or a half-reaction, or say a partner of the reaction shown was absent, and the reaction shown is the enzyme\'s main one. A carboxykinase\'s "pyruvate kinase-like activity" or "oxaloacetate decarboxylase activity" shown as the carboxylation; "ATPase activity (no biotin)" shown as biotin carboxylation; "glutaminase activity" without the acceptor shown as the full amidotransferase reaction; "sucrose hydrolysis" shown as a sucrase\'s chain elongation; a mutant isocitrate dehydrogenase\'s 2-hydroxyglutarate reaction shown as reductive carboxylation.',
  '- partner: an artificial acceptor or donor, or a stand-in, in the natural partner\'s place (DCPIP, PMS, ferricyanide, a viologen, cytochrome c; arsenate for phosphate; hydroxylamine for ammonia), while the reaction shown has the natural partner and its product (O2 and H2O2, a quinone and a quinol, 1,3-bisphosphoglycerate).',
  '- another_enzyme: the reaction of an EC number or UniProt entry the record carries, where the record\'s own enzyme name says another enzyme: octaprenyl diphosphate synthase\'s reaction for a "decaprenyl diphosphate synthase"; kojibiose phosphorylase\'s (alpha-1,2) for an "alpha-1,3-oligoglucan phosphorylase"; a neighbouring enzyme\'s line taken from the paper\'s one SABIO-RK entry.',
  '- site_or_isomer: a substrate or conditions that name the position, site or isomer that reacts, with a line that makes another one\'s product: "Hesperetin (3′-OH)" with a 7-O-glucuronide; "glucuronidation at position 2" with a 3-O-glucuronide; a peptide cut at another bond than the record\'s table cell marks; an L line for a meso or D substrate.',
  '- source_slip: the source\'s own line names a product the substrate cannot give, or cuts another bond: a galactosaminide giving N-acetylglucosamine; 2-nitrophenol from a 4-nitrophenyl glycoside; an aldehyde from a decarboxylation that reduces a dye (it is oxidative: the acid); two alternative cuts written as one reaction; products with more carbon or more sugar units than the substrate.',
  '- direction: a hydrolase read backwards (the record\'s substrate is the product of another hydrolysis of the same reaction set), a synthesis shown for a degradation or the reverse.',
  '',
  'What is NOT an error (do not report): H+ or H2O left out or added; another name, charge or drawn form of the same compound; "NAD(P)H" or "NAD(P)+" written for the cofactor the record names; a class name for a member; a reaction that lacks a minor product; the overall reaction where a coupled assay follows a later compound; a paper\'s product named loosely ("phenolate" for 4-nitrophenol, "triphosphate" for the nucleoside triphosphate, "glucuronide"); a hydrolase\'s test substrate cut at the bond to the group it releases; the reaction read from the side that holds the record\'s substrate (a reduction and an oxidation of the same pair are both right, each for its own substrate); a coupled-assay or detection part of the conditions ("coupled assay: ...", "detection: ..."), which says how the rate was followed, not what the reaction was.',
  '',
  'Rules for you: read only the file named below and files you make in your own scratch folder. Run only small scripts (python3, under a minute each, well under 1 GB of memory): another job on this Mac may be heavy, so never run catlog.py export, catlog.py site, tools/recheck.py, cloudflare/publish.py or anything that loads the tables of tools/products.py. Do not read any paper (no file of texts/ or papers/): a checker reads the paper after you. Write nothing in ' + ROOT + ' outside the sweep folder named below, and in it only your scratch folder, your flag files and the file that says you have finished.',
  '',
  'Each record is one JSON line: measurement_id, pubmed_id, enzyme_name, organism, variant, ec_number and ec_source (paper, UniProt or a database), uniprot_id, substrate_name, substrate_full_name, cosubstrate, conditions (the assay, in the reader\'s words taken from the paper), locations (where the values are printed), metric_notes, reaction (as shown), reaction_as_written (the source\'s own line where CatLog completed it), reaction_balance, products_source (rhea, brenda, sabio or structure) with rhea_id / brenda_ec / sabio_entry and how it was found (paper = an entry citing this record\'s paper; ec = any entry of the EC number; uniprot = the UniProt entry\'s reactions; sabio = Rhea\'s reaction named by the paper\'s SABIO-RK entry), paper_product with its quote (what the paper itself says the enzyme makes, where a reading pass recorded it) and paper_product_check, smiles and smiles_how (the substrate\'s stored structure and where it came from), kind (new: no reaction of this record was swept before; changed: another one was), how (the end of the code\'s trace) and, on a few, flagged_before (an earlier reader flagged this record for that reason and no checker judged it: flag it again unless the record itself now answers the doubt).',
].join('\n')

const FOUND = { type: 'object', properties: {
  read: { type: 'number', description: 'how many records you read' },
  flags: { type: 'array', items: { type: 'object', properties: {
    file: { type: 'string', description: 'the name of the flag file you wrote, without its folder: p<part>-<n>.json' },
    pmid: { type: 'string' }, records: { type: 'number' },
    kind: { type: 'string', enum: ['side_activity', 'another_enzyme', 'site_or_isomer', 'source_slip', 'partner', 'direction', 'other'] },
    verdict: { type: 'string', enum: ['wrong', 'doubtful'] } },
    required: ['file', 'pmid', 'records', 'kind', 'verdict'] } },
  seen_on_the_way: { type: 'string', description: 'anything else worth knowing, short' } },
  required: ['read', 'flags', 'seen_on_the_way'] }

const readPrompt = (k, [a, b]) => [
  CONTEXT,
  '',
  'Your file: ' + DIR + '/records.jsonl, lines ' + a + ' to ' + b + ' (1-based, both included): ' + (b - a + 1) + ' records.',
  'Your scratch folder: ' + DIR + '/scratch-p' + k + ' (make it).',
  'First: if ' + DIR + '/p' + k + '.read.json or any ' + DIR + '/flags/p' + k + '-*.json exists already, this part was read before: write nothing, and return read 0, no flags and a note saying so.',
  '',
  'Read every record of your part, one by one, and ask of each: is the reaction shown the one this record\'s values were measured in, as far as the record itself tells (its enzyme name, EC number and where that came from, substrate and cosubstrate as printed, conditions, locations, the paper\'s own product where given)? Flag every reaction the record contradicts (verdict "wrong": the record\'s own fields show it) or makes doubtful ("doubtful": they suggest it). Group into one flag the records of one paper that share the problem and show the same reaction (records that show different reactions get a flag each, so that the checker\'s verdict is about one line). Do not pad: a part with nothing wrong is a good result, and say so.',
  '',
  'Write one file per flag, ' + DIR + '/flags/p' + k + '-<n>.json (n = 1, 2, ...), with a script, so that the measurement_ids are copied by code and never typed: {"pmid": "...", "ids": [the measurement_ids of the records concerned], "enzyme": "...", "ec": "...", "substrate": "...", "cosubstrate": "...", "shown": "the reaction shown, with its source (for example: brenda 1.2.4.1 by paper)", "kind": one of side_activity, another_enzyme, site_or_isomer, source_slip, partner, direction, other, "verdict": "wrong" or "doubtful", "evidence": "the words of the record that say so, copied", "why": "one or two sentences: what the record measured and what the reaction shown is instead", "records": [for up to twelve of the group\'s records: {"record": measurement_id, "substrate": ..., "cosubstrate": ..., "conditions": the first 600 characters, "reaction_shown": ...}]}. Check that each file is valid JSON.',
  'When you have read every record of your part, and only then, write ' + DIR + '/p' + k + '.read.json: {"read": the number of records you read, "flags": the number of flag files you wrote}. Without that file your part counts as not read.',
  'Return how many records you read, the flags (file name, paper, number of records, kind, verdict) and anything else worth knowing.',
].join('\n')

const VERDICT = { type: 'object', properties: {
  flag: { type: 'string' }, pmid: { type: 'string' }, model: { type: 'string', description: 'your exact model id' },
  verdict: { type: 'string', enum: ['right', 'incomplete', 'wrong', 'cannot_tell'] },
  paper_reaction: { type: 'string', description: 'the reaction the paper measured for these records, A + B -> C + D, only compounds the paper names' },
  quote: { type: 'string', description: 'copied from the paper, unchanged' }, where: { type: 'string' },
  why: { type: 'string' },
  records: { type: 'string', description: 'whether the verdict holds for every record of the group, or for which of them' },
  problem: { type: 'string', description: 'empty, or what stopped you' } },
  required: ['flag', 'pmid', 'model', 'verdict', 'paper_reaction', 'quote', 'where', 'why', 'records', 'problem'] }

const judgePrompt = f => {
  const name = f.file.replace(/\.json$/, '')
  return [
    'Research data curation. CatLog is a public catalog of enzyme kinetic constants (kcat, Km, kcat/Km) read from published papers. Beside a record its website shows the reaction the values belong to, taken from a public reaction database (Rhea, BRENDA or SABIO-RK). You judge, from the paper, whether the reaction shown for one group of records is the one their values were measured in. This is a check of the catalog against the paper.',
    'The folder is ' + ROOT + '. Use only this paper\'s own files: texts/' + f.pmid + '.txt (and texts/' + f.pmid + '.supp.txt where it exists), the original PDF or XML named in column 5 of papers.tsv (`cut -f1-5 ' + ROOT + '/papers.tsv | grep "^' + f.pmid + '[[:space:]]"`), and page images you render with pdftoppm into your own scratch folder ' + DIR + '/scratch-' + name + ' (make it if you need it). A text file that holds only an abstract means the paper is in that PDF or XML. One more file is yours: ' + DIR + '/flags/' + f.file + '. Open no database file, no catlog_wide file, no file of sources/ and no other file of work/.',
    '',
    'Your group is that file (paper ' + f.pmid + '): the enzyme, EC number, substrate and cosubstrate as the records have them, the reaction shown for them with its source (`shown`; `records` lists up to twelve of the group\'s records, each with its own conditions and the reaction shown for it, and `ids` names them all), and why a reading of the catalog doubted it (`why`, with the record\'s own words it points to in `evidence`).',
    '',
    'Find where the paper reports the kinetics (Km, kcat or Vmax) of this enzyme for this substrate, and work out which reaction they were measured in: read the assay in the Methods, the table the values stand in with its title and footnotes, and what the Results say the enzyme makes from this substrate. Judge the reaction shown on your own reading; the doubt may be wrong, so agree with it only where the paper makes you.',
    'Verdicts:',
    '- right: the reaction shown is the one the kinetics were measured in. Another name for a compound, another charge or drawn form, H+ or H2O left out or added, and NAD(P)+ written for the cofactor the assay used do not make it wrong.',
    '- incomplete: the right reaction, but it leaves out a main compound the paper says is used or made, or it is the overall reaction where the paper measured one step of it (say which in `why`).',
    '- wrong: the kinetics were measured in another reaction: another partner, another product, another position or isomer, the opposite direction, another activity of the enzyme; or a product shown cannot be what the paper says is formed. Say in `why` exactly what differs.',
    '- cannot_tell: the paper does not say enough. Say what is missing.',
    'Every quote is copied from the paper, unchanged.',
    '',
    'Write ' + DIR + '/flags/' + name + '.judge.json: {"flag": "' + name + '", "pmid": "' + f.pmid + '", "model": your exact model id, "verdict": "...", "paper_reaction": "...", "quote": "...", "where": "...", "why": "...", "records": "...", "problem": ""}. Check that it is valid JSON, then return the same object.',
  ].join('\n')
}

const stopped = []
const sweepPart = async part => {
  const size = part.range[1] - part.range[0] + 1
  const found = await agent(readPrompt(part.k, part.range), { label: 'read:p' + part.k, phase: 'Read', schema: FOUND }).catch(e => null)
  if (!found || found.read !== size) {
    stopped.push('p' + part.k)
    log('part ' + part.k + ' (lines ' + part.range.join('-') + '): ' + (found ? 'its reader read ' + found.read + ' of ' + size + ' records' : 'the reader did not finish') + '; the part counts as not read and comes up again at the next `prepare`')
  } else log('part ' + part.k + ': ' + found.read + ' records read, ' + found.flags.length + ' flagged')
  // a flag's name is its file's, whatever folder or ending the reader gave it
  const named = (found ? found.flags : []).map(f => ({ ...f, file: String(f.file || '').split('/').pop().replace(/(\.json)?$/, '.json') }))
  const flags = named.filter(f => new RegExp('^p' + part.k + '-\\d+\\.json$').test(f.file))
  const odd = named.filter(f => !flags.includes(f))
  if (odd.length) log('part ' + part.k + ': ' + odd.length + ' flags with a name the tool does not read, not judged: ' + odd.map(f => f.file).join(', '))
  const judged = []
  for (const f of flags) {  // one at a time: a lane is one agent
    const v = await agent(judgePrompt(f), { label: 'judge:' + f.file.replace(/\.json$/, '') + ':' + f.pmid, phase: 'Judge', schema: VERDICT, model: MODEL, agentType: 'catlog-reader' }).catch(e => ({ problem: String(e && e.message || e).slice(0, 300) }))
    // a checker the model's safeguards stop often returns a result that says so in `problem`: that is no verdict
    const verdict = !v || v.problem || !v.verdict ? 'not judged' : v.verdict
    judged.push({ file: f.file, pmid: f.pmid, kind: f.kind, records: f.records, verdict, why: (v && (v.problem || v.why)) || 'the checker did not finish' })
  }
  return { part: part.k, read: found ? found.read : 0, seen: found ? found.seen_on_the_way : '', flags: judged }
}
// LANES chains, each taking the next part when its last one is read and judged: never more than LANES agents live
const queue = PARTS.map((p, i) => ({ k: i + 1, range: p }))
const parts = []
await parallel(Array.from({ length: Math.min(LANES, queue.length) }, () => async () => {
  while (queue.length) parts.push(await sweepPart(queue.shift()))
}))
parts.sort((a, b) => a.part - b.part)
const count = {}
for (const p of parts) for (const f of p.flags) count[f.verdict] = (count[f.verdict] || 0) + 1
const unjudged = parts.flatMap(p => p.flags.filter(f => f.verdict === 'not judged').map(f => f.file))
if (unjudged.length) log('not judged (a stopped checker is not run again on another model): ' + unjudged.join(', '))
return { dir: DIR, read: parts.reduce((n, p) => n + p.read, 0), flagged: parts.reduce((n, p) => n + p.flags.length, 0), count,
         readers_stopped: stopped, not_judged: unjudged, parts,
         next: 'python3 ' + ROOT + '/tools/reaction_sweep.py verdicts ' + DIR }
