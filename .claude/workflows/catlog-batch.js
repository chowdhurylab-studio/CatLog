export const meta = {
  name: 'catlog-batch',
  description: 'CatLog v2: read and independently verify a batch of papers (args.lanes papers at a time, default 6)',
  whenToUse: 'After `python catlog.py next N` prints PMIDs; pass args.pmids (and args.lanes = the number the user gave, default 6; args.dbcheck = the PMIDs `python3 catlog.py dbdiff --pending N` prints and claims; args.censored = true for papers `python3 catlog.py censored N` claimed). Then run `python catlog.py add <PMIDs>` and `python3 catlog.py dbcheck-record`.',
  phases: [{ title: 'Papers', detail: 'read -> verify -> verify missed, one lane per paper in flight' },
           { title: 'Database differences', detail: 'args.dbcheck: one agent per task file (catlog-dbcheck), after the readers' }],
}

// args.root: the CatLog folder whose prompts/, texts/ and work/ the agents use (no default in this copy). The W1 harness
// runs this workflow from a worktree at a tag (FREEZE.md F2), never touching main's work/. Open the session in that
// folder too: the agents' relative paths and the task_prompt stamp (catlog.task_text) follow the session's folder.
const CATLOG_ROOT = ''  // the CatLog folder (absolute path) used when args.root is not given; this copy sets none
const DIR = String((args && !Array.isArray(args) && args.root) || CATLOG_ROOT).replace(/\/+$/, '')
if (!DIR.startsWith('/') || /[~$]/.test(DIR)) return { error: 'pass args.root: the CatLog folder as an absolute path (no ~ or $), or set CATLOG_ROOT in this file' }
// prompts name papers.tsv, texts/ and work/ without a folder: the task text below names it
const FOLDER = `The CatLog folder is ${DIR}: papers.tsv, texts/, work/ and catlog.py in the prompt are the ones in it. `
const pmids = (Array.isArray(args) ? args : (args && args.pmids) || []).map(String)
if (!pmids.length) return { error: 'pass args.pmids (from: python catlog.py next N)' }
// args.dbcheck: papers whose values differ from a database and wait for a check against the paper (`catlog.py dbdiff
// --pending N`: task files an earlier batch's dbdiff wrote, claimed for this batch); run by the saved workflow
// catlog-dbcheck after the readers
const dbcheck = ((args && args.dbcheck) || []).map(String)
if (dbcheck.some(p => !/^(\d{1,9}|NP[0-9A-F]{8})$/.test(p))) return { error: 'args.dbcheck must be paper ids (from: python3 catlog.py dbdiff --pending N)' }

// args.lean: readers and verifiers run as the lean `catlog-reader` agent type (.claude/agents: only the file and shell
// tools, so each agent starts from far less context and the usage limit lasts longer). Off by default until tested;
// a session that does not know the type falls back to the normal agent.
const LEAN = !!(args && args.lean)
// args.censored: a pass for censored values only (`catlog.py censored N` claims papers read before the reader prompt
// recorded bounds and "not detected", 2026-10-24): their numeric values are in the catalog already
const CENSORED = !!(args && args.censored)
const CENSORED_READ = CENSORED ? 'This paper was read before and its numeric values are in the catalog: this time extract ONLY ' +
  'censored rows (read.md, "Censored values": a value printed only as a bound, or one the paper reports as not detected). ' +
  'Write no row for an ordinary number. Zero rows is a valid result when the paper prints none. ' : ''
const CENSORED_VERIFY = CENSORED ? 'The reader extracted only censored rows (read.md, "Censored values"); the paper\'s numeric ' +
  'values are already in the catalog. Check each row as verify.md says (point 9), and put in the missed file only censored ' +
  'values the reader skipped, never an ordinary number. If there are no rows, confirm the paper prints no censored value; ' +
  'leave reason_if_empty "". ' : ''
const CENSORED_CHECK = CENSORED ? 'These rows are censored values (read.md, "Censored values"); check each as verify.md says (point 9). ' : ''
const MODEL = 'claude-opus-5-5'  // = catlog.AGENT_MODEL: every agent runs on it, whatever model the chat runs (CLAUDE.md Rules "One model")
const run = async (prompt, opts) => {
  if (!LEAN) return agent(prompt, { ...opts, model: MODEL })
  try {
    return await agent(prompt, { ...opts, model: MODEL, agentType: 'catlog-reader' })
  } catch (e) {
    if (/not found/.test(String(e))) return agent(prompt, { ...opts, model: MODEL })
    throw e
  }
}

const DONE = {
  type: 'object',
  properties: {
    pmid: { type: 'string' },
    rows: { type: 'integer', description: 'rows written (read) or verdicts written (verify)' },
    missed_count: { type: 'integer', description: 'verify only: rows written to the missed file, else 0' },
    problem: { type: 'string', description: 'empty if fine; else why the file could not be written' },
  },
  required: ['pmid', 'rows', 'missed_count', 'problem'],
}

// Leading with what the work is keeps the model's safety filter from stopping readers of toxin/pathogen enzyme papers.
const CONTEXT = 'Scientific data curation for a enzyme-kinetics research catalog: transcribe published kcat/Km values from one paper. '
const SLICES = 'If the paper is long, read it in slices of a few pages. '
// Parallel agents of one chat share its scratchpad: on 2026-10-09 the reader of 1857377 ran build.py after the reader of
// 17692452 had saved its own build.py under that name, and so rewrote 17692452's read file. Each agent keeps its
// scratch files in a folder named by its role and paper.
const SCRATCH = (role, pmid) => `Keep any scratch file you make (scripts, notes, rendered page images) in a folder of ` +
  `your own named ${role}-${pmid} inside your scratchpad directory (or /tmp), never under a shared name such as ` +
  `build.py: agents for other papers work in the same directory at the same time. `

const read = (pmid) => run(
  CONTEXT + FOLDER + SLICES + `Follow ${DIR}/prompts/read.md for ${/^\d+$/.test(pmid) ? 'PMID' : `paper (no PMID: identified by its DOI in ${DIR}/papers.tsv column 2)`} ${pmid}. The paper text is ${DIR}/texts/${pmid}.txt (read all of it, in chunks if long), ` +
  `plus ${DIR}/texts/${pmid}.supp.txt if that file exists (supplementary material). ` + CENSORED_READ +
  `Write ${DIR}/work/${pmid}.read.json. Validate it with: python3 -c "import json;json.load(open('${DIR}/work/${pmid}.read.json'))". ` +
  `If that file already exists, an interrupted batch kept this paper's finished read (catlog.py reread keeps a read ` +
  `nobody verified yet): do not read the paper again - validate the file as above, leave it exactly as it is, and ` +
  `report its row count, so only the verifier runs. ` + SCRATCH('read', pmid) +
  `Do not edit any other file. Report the row count.`,
  { label: `read:${pmid}`, phase: 'Papers', schema: DONE })

const verify = (pmid, which) => run(
  CONTEXT + FOLDER + SLICES + `Follow ${DIR}/prompts/verify.md for ${/^\d+$/.test(pmid) ? 'PMID' : `paper (no PMID: identified by its DOI in ${DIR}/papers.tsv column 2)`} ${pmid}. Paper: ${DIR}/texts/${pmid}.txt (and ${DIR}/texts/${pmid}.supp.txt if it exists). ` +
  `Rows to check: ${DIR}/work/${pmid}${which}.read.json. Write your verdicts to ${DIR}/work/${pmid}${which}.verify.json` +
  (which ? ' and do NOT write any missed file (set missed_count 0).' : '.') +
  ` You did not write these rows; check each against the paper yourself. ` + (which ? CENSORED_CHECK : CENSORED_VERIFY) + `Validate the JSON with python3 -c "import json;json.load(open(...))". ` +
  SCRATCH(which ? 'verify-missed' : 'verify', pmid) + `Do not edit any other file${which ? '' : ' (the missed file above is allowed)'}.`,
  { label: `verify${which || ''}:${pmid}`, phase: 'Papers', schema: DONE })

// An agent that stopped (a model refusal, the usage limit) returns null, or reports a `problem` when the stop hit one of
// its tool calls (19261311, 2026-10-09). It is not retried on another model: CatLog reads, checks and audits on one
// model (catlog.AGENT_MODEL; the owner, 2026-12-08, after 297 of 789 agents of 2026-12-07 had switched partway to Opus 5).
// A refusal by Opus 5.5's safeguards repeats on the same paper (3 of 3 on 2026-12-08) and Claude Code already retries
// API errors itself; `add` sets a refused paper aside (status refused), so no agent reads it again.
// Many such steps in a row across all lanes means the session's usage limit is gone, not bad papers (24 papers were
// re-read for nothing on 2026-10-10): the lanes then stop taking new papers. Refusals stop single papers, often several
// in a row (at 2 lanes, 4 or more in a row in 7 of 34 batches of 2026-12-06/07), so the count is two per lane and at
// least 8: a usage limit stops every lane's agent at once and the rest fail within seconds, so the lanes still stop
// within a few papers each, which add puts back uncounted. A valid result with zero rows is fine.
// An agent whose `problem` reports a safety stop (catlog.STOP_REPORT's words) was refused for its paper and got that
// answer from the API, so it is no sign of the usage limit: it neither counts nor resets the count (refusals that return
// nothing still count, so a run where every paper is refused still stops). On 2026-12-12 Opus 5.5 refused 24 of the 36
// readers a 41-paper n.d. pass started; its first 10 were all refused (6 of them reporting the stop), so one lane stopped
// for good and its last 5 papers were never started nor reported, while the other lanes read on. A lane that stops while
// later agents still answer leaves its papers in `not_started` without `stop` (batch.md: `stop` means the usage limit).
// lanes, each working through its share in order: never more than `lanes` agents live (the user's number, default 6)
const LANES = Math.max(1, parseInt(args && args.lanes, 10) || 6)
let dead = 0, halted = 0
const DEAD_STOP = Math.max(8, 2 * LANES)
const stopped = () => dead >= DEAD_STOP
const SAFETY_STOP = /safety[\s-]+(?:classifier|filter|stop|check)|safeguard|refus|withheld/i  // = catlog.STOP_REPORT
const again = async (step) => {
  const r = await step()
  if (r && r.problem && SAFETY_STOP.test(String(r.problem))) return r  // one paper refused: no sign of the usage limit
  dead = r && !r.problem ? 0 : dead + 1
  return r
}

async function one(pmid) {
  const r = await again(() => read(pmid))
  // A reader can report a problem and still have written its file: values only in a figure image, a text that is the
  // supplement alone, cells it could not read. The verifier then checks its rows, or confirms that the text lacks the
  // values (reason_if_empty: add marks the paper incomplete). Only no answer or a safety stop ends the paper here
  // (2026-12-24: 3 of 150 papers, 22798689's 14 rows among them, had been left `reading` with no verifier).
  if (!r || (r.problem && SAFETY_STOP.test(String(r.problem)))) return { pmid, read: r, note: r ? 'read problem' : 'reader stopped (a model refusal or the usage limit): add sets the paper aside or puts it back' }
  const v = await again(() => verify(pmid, ''))  // also for zero rows: confirms the paper prints no values
  let m = null
  if (v && v.missed_count > 0) m = await again(() => verify(pmid, '.missed'))
  return { pmid, read: r.rows, verify: v, missed: m }
}

const started = new Set()
const lanes = Array.from({ length: Math.min(LANES, pmids.length) }, (_, k) => async () => {
  const out = []
  for (let i = k; i < pmids.length; i += LANES) {
    if (stopped()) { halted++; break }
    started.add(pmids[i])
    out.push(await one(pmids[i]))
    log(`${pmids[i]} done`)
  }
  return out
})
const results = (await parallel(lanes)).filter(Boolean).flat()
const notStarted = pmids.filter(p => !started.has(p))
// database differences: one dbcheck agent per task file (same lanes and usage-limit stop, no other model), only
// after this batch's readers and verifiers and never once the usage limit stopped them
let checks = null
if (dbcheck.length && !stopped()) {
  phase('Database differences')
  try {
    checks = await workflow('catlog-dbcheck', { pmids: dbcheck, lanes: LANES, root: DIR })
  } catch (e) {
    checks = { error: `catlog-dbcheck did not run (${String(e).slice(0, 200)}): run it on its own with args.pmids = ${JSON.stringify(dbcheck)}` }
  }
}
return { results, add: `python3 ${DIR}/catlog.py add ${pmids.join(' ')}`,
  ...(dbcheck.length ? { dbcheck: checks || { not_started: dbcheck }, dbcheck_record: `python3 ${DIR}/catlog.py dbcheck-record` } : {}),
  ...(stopped() ? { stop: `${DEAD_STOP} agents in a row returned nothing (session usage limit): the lanes stopped taking new papers` } : {}),
  ...(stopped() || notStarted.length ? { not_started: notStarted } : {}),
  ...(halted && !stopped() ? { lanes_stopped: `${halted} lane(s) stopped after ${DEAD_STOP} agents in a row returned nothing ` +
    'or a problem, but later agents answered, so not the usage limit: add every PMID as usual, not_started included' } : {}) }
