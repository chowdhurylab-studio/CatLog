# The paper's analysis code

The scripts behind the paper's results: its test (CatLog against Opus 5.5 with CatLog's rules, Opus 5.5 given a
two-line request and EnzyExtract's released database, on the papers people reviewed), its statistics, and the builders
of every figure, Extended Data item, Supplementary Table and Supplementary Data file and of the source data. They read
the catalogue frozen for the paper (the authors keep it as a git tag of their working folder, with copies of its
export; the main README's "Versions" names the tag) and the test's records: every reading, every judge's verdict and the
people's check. Neither is in this repository as these scripts read it. Supplementary Data 2 holds the frozen
catalogue's records (here as `../data/Data_S1_catalogue.zip`: the paper now numbers it Data S1, and this README keeps
an earlier draft's numbers), and Supplementary Data 3 the test's values, verdicts, the numbers people looked up and how
its plan changed, as tables rather than the files these scripts read; the records of the test's sessions stay with the
authors. So the scripts show how each result was made; to run one again, it needs those inputs.

Also here: the code of two tests run while CatLog was built, not reported in the paper (their plans and records are in
`../tests/`), and the builders of items the paper no longer holds. "What makes what" lists them apart, under "Not in
the paper".

The scripts ran in two folders: the authors' working copy of CatLog, with its data (`<the CatLog folder>` here), and
the folder where the two tests were run while CatLog was built (`<the kit folder>`; its `code/` is CatLog's code on
those tests' branch, with their kit in `code/tools/w1/`). `../sync_analysis.py` copies them:

- the kit (`tests/*.py` and `tests/prompts/`) as committed at f3e2a20, the commit the report of the test on 83 unread
  papers ran at (its results record it). The plain reading, judging and scoring of the test on 147 random papers ran
  on the same branch before it (its report on 9 November, at commit 70e5f04); its scorer `score_randfull.py` is the same
  in both commits. The kit's later commits and uncommitted edits, made after both tests for a third test that was not
  run, are not here;
- the launch scripts (`tests/launch/`) from the kit folder's `records/`, as they ran there (not in git);
- the format check that the paper's test gave its first reading (`three_way_test/check_rows.py`), from the kit folder's
  `papers/`, as it ran there (not in git; `three_way_test/build.py` pins its sha256);
- every other script from the CatLog folder, as it stands there; the sync prints that folder's commit and any copied
  file that differs from it.

Fixed rules make these changes, and no other:
- the authors' folders read `<the CatLog folder>`, `<the kit folder>`, `<the first layout of the kit folder>` (where
  the kit ran before it moved), `<the earlier CatLog folder>` (CatLog's earlier system), `<the home folder>`,
  `<the scratch folder of the session that ran the sweep>`, `<the session temp folder>` (the temp folder of the
  authors' Claude Code sessions, named after their user id), `<the folder of the paper files>` (where the
  Supplementary Data and the source data are written; its name is a person's) and `<the hand check folder>` (a
  person's folder, whose helpers the people's check draw imports);
- a Claude Code session folder, named after its working folder, reads `-Users-<user>-Documents-...`;
- the made-up home folders of `tests/test_w1.py` read `/home/x` and `/home/s`, and session folders named after made-up
  homes `-home-x-` and `-home-y`;
- the ids of the authors' claude.ai connectors in the sessions' deny list (`tests/w1_setup.py`) read
  `mcp__<connector id>`;
- one reviewer's pronoun in `figures/fig1/build_fig1_v8.py` reads "their", and so does that of the person the scripts
  call the owner (`figures/fig3/build_fig3_v2.py`, `figures/site_derived/fig2f_databases/build_fig2_preview.py`);
- where two scripts quote the owner's words from the authors' chat, a short neutral account of what was asked stands
  in their place: in the docstring of `three_way_test/run/fig3_numbers_20261130.py`, that the rule Fig. 3 shows was
  chosen after the results, as the paper says; in four comments of `figures/comparisons/reviewed/build_judging.py`,
  the instructions on its labels, its groups, its panel c and the judging models (named once, in the Methods);
- people's names read as neutral labels (the two people of the test's people's check, in
  `three_way_test/run/people_check_20261127.py` and `people_check_score_20261127.py`), and in that draw a count named
  after one person's initials reads `given`;
- a test for a local path that spells a home folder is written with `/[U]sers/`, the same test
  (`figures/site_derived/fig5_values/pairs.py`; in `supplementary/build_supp_data_2_catalogue.py` a substring test
  becomes the same `re.search`);
- the folders that `figures/site_derived/data/run_freeze.sh` sets are quoted (its two folders and its temp folder), so
  each placeholder stays one shell word.

No person is named. Scripts that find their folder from their own place expect to stand where they came from (the
table "Where each file came from"), and the commands below are the ones that ran there: from the CatLog folder, or from
`<the kit folder>/code` for `tools/w1/`.

Besides `../requirements.txt` they use numpy, scipy, pandas, statsmodels, matplotlib, Pillow, cairosvg, fontTools and
Biopython (where they ran: Python 3.12.12 with numpy 1.26.4, scipy 1.17.1, pandas 2.2.1, statsmodels 0.14.5,
matplotlib 3.8.4, Pillow 12.0.0, cairosvg 2.9.0, fontTools 4.51.0 and Biopython 1.83), the Arial font, open-source
PyMOL 3.1.0 for Fig. 1's protein picture, and pyarrow: `supplementary/build_supp_data_3.py` counts the rows of
EnzyExtract's released file with it in a separate interpreter, which the script names (`PARQUET_PYTHON`; where it ran,
Python 3.10.19 with pyarrow 21.0.0), because the interpreter that runs the script has no pyarrow. The runners of the
two tests start Claude Code sessions (`claude -p`), which need a paid Claude plan or Anthropic API access.

## What makes what

Every input named under "Reads" stays with the authors unless the row says it comes with the paper. The source data
of Figs 2 to 5 and Extended Data Figs 1 and 2 come with the paper (the last row).

| Item | Script (in this folder) | Reads | Command, as it ran |
| --- | --- | --- | --- |
| Fig. 1 | `figures/fig1/build_fig1_v8.py`; `check_style_v8.py` checks the drawing; `structure/` renders the protein picture | the frozen catalogue's files and export, its counts (`catalogue_counts.py`), people's review as frozen (`freeze.py`), the rules (`count_rules.py`), the papers of the paper's test (its `arms.json`), the CatLog folder's code and notes, the AlphaFold model of the enzyme drawn | `python3 -I -B writing/fig1_v8/build_fig1_v8.py` |
| Fig. 2 | `figures/site_derived/fig2f_databases/build_fig2_preview.py` (the page; a to e are the pixels of the picture `figures/fig3/build_fig3_v2.py` draws, with `fig3_panels.py` and `factor_panel.py`; g is drawn here) and `build_fig2f.py` (f); `recount.py` counts f again, and `build_fig2f.py` stops unless both counts agree | the frozen export, through `figures/fig3/extract.py` and `extract_classes.py`; each value's database check through `figures/database_errors/factor_counts.py`; the counts of the site-derived figures at the freeze (`figures/site_derived/data/`, below); publication years from PubMed. Supplementary Data 2 holds the frozen records | `python3 -I -B writing/figures/fig3/extract.py --out writing/figures/fig3/v2/data`, then `writing/figures/fig3/v2/extract_classes.py`, `paper/figures/database_errors/factor_counts.py` and `writing/figures/fig3/v2/build_fig3_v2.py`; then `writing/figures/site_derived/fig2f_databases/recount.py`, `build_fig2f.py` and `build_fig2_preview.py` |
| Fig. 3 | `figures/comparisons/reviewed/fig3_designs/v3_final/build.py`: a, the values each source gives, by class; b, the papers holding a wrong number; c, the wrong numbers by kind | the test's results: `run/fig3_numbers_20261130.json` (each value's class, which a and c count), `run/results_set.json` and `run_basic/results_basic.json`, each made by a script of `three_way_test/` (below). The values and verdicts behind them come with the paper as Supplementary Data 3 | `python3 -I -B writing/figures/comparisons/reviewed/fig3_designs/v3_final/build.py` |
| Fig. 4 | `figures/site_derived/fig4_designs/final/build.py`, which imports `fig4_errors/build_fig4_preview.py` (a copy of `figures/fig4/build_fig4_v2.py` with `fig4_errors/build_fig4_errors.py`'s panel added). b to d come from Fig. 4's evidence: `figures/fig4/evidence/count_rules.py`, `build_learning.py` and `extract_cases.py`, on the list of kinds of error that `build_taxonomy.py` makes (`r03_error_ledger.py` holds the list it started from) | a: the values CatLog's own checks removed or corrected by the freeze (`figures/site_derived/data/catlog_errors_freeze.py`, then `fig4_errors/removals.py` and `fig4_checks/split_all.py`, and last `fig4_errors/kinds.py`, which also reads two blind sortings of the removed values' logged reasons, agents' output), and the database values CatLog's reading corrects (`data/overview_freeze.py`, `fig4_combined/count_relations.py`), all run on the frozen catalogue's files at its tag; b to d: CatLog's log, catalogue, refused values and agents' work files, its git history and notes (when each error was found and each rule entered) | `bash writing/figures/site_derived/data/run_freeze.sh`; in `writing/figures/site_derived/`, `python3 -I -B fig4_errors/removals.py`, then `fig4_checks/split_all.py`, `fig4_combined/count_relations.py` and `fig4_errors/kinds.py`, in that order (`count_relations.py` reads `split_all.py`'s `all_split.json`, and `kinds.py` reads `removals.py`'s tables and `count_relations.py`'s `relations.json`); `python3 paper/figures/method_overview/v5/build_taxonomy.py` and the scripts of `writing/figures/fig4/v2/evidence/rules/`, `learning/` and `cases/`; then `python3 -I -B writing/figures/site_derived/fig4_designs/final/build.py` |
| Fig. 5 | `figures/site_derived/fig5_values/build_fig5.py`; its pairs of papers from `pairs.py` | the frozen export and the counts of the site-derived figures at the freeze; `pairs.py` runs, at the freeze tag, the website's own analysis code, which is not in this repository (see "Not here") | `python3 -I -B writing/figures/site_derived/fig5_values/pairs.py`, then `build_fig5.py` there |
| Extended Data Fig. 1 | `figures/comparisons/reviewed/build_judging.py` | the test's results (`run/results_set.json`, `run_basic/results_basic.json`) and its reports (`RESULTS.md`, `RESULTS_BASIC.md`); the verdicts come with the paper as Supplementary Data 3 | `python3 -I -B writing/figures/comparisons/reviewed/build_judging.py` |
| Extended Data Fig. 2 | `figures/site_derived/ed_conditions/build_ed_conditions.py` | the counts of the site-derived figures at the freeze and the frozen export | `python3 -I -B writing/figures/site_derived/ed_conditions/build_ed_conditions.py` |
| Extended Data Table 1 | no script of its own: a text table written from the test's results | `run/results_set.json` (`three_way_test/build.py score`), `run_basic/results_basic.json` (`build_basic.py score`), `run/fig3_numbers_20261130.json`, `run/plain_vs_enzyextract_20261127.json`, `recount_a/recount.json` (footnote 1, on leaving out the 83 readings from sessions the safety filter stopped after a valid output, and footnote 6, on misprints counted as wrong numbers); for footnote 11, the people's look-up of the numbers `run/people_check_20261127.py` drew: `people_check/result.json` (`run/people_check_score_20261127.py`: the two people's answers under the registered rule, against the judges' verdicts) and `people_check/result_by_kind.json` (`run/people_check_by_kind_20261201.py`: the same answers by the kind of wrong number the agents had found); the values and verdicts they count, and each person's answers, come with the paper as Supplementary Data 3 | as in "The paper's test" |
| Supplementary Table 1 | `supplementary/build_supplementary.py`; its source table from `figures/extended_data/rules_reach/build.py`, which imports `figures/fig4/build_fig4_v2.py` | Fig. 4's evidence and the list of kinds of error (above), the column guides (`guides.tsv`), and the plain cells agents wrote for 29 of its cells (`plain_words.tsv`, not here; its text is in the table) | `python3 -I -B writing/figures/extended_data/rules_reach/build.py`, then `python3 -I -B writing/supplementary/build_supplementary.py` |
| Supplementary Table 2 | `supplementary/build_supplementary.py`; its source from `supplementary/agent_cases/build.py` | as Supplementary Data 1, people's reading of the cases included | as Supplementary Data 1, then as Supplementary Table 1 |
| Supplementary Data 1 | `supplementary/agent_cases/build.py`, after `extract.py` | the agent cases as CatLog's records hold them, each checked by agents, and the lines agents wrote and checked for each case (not here); people's reading of the 60 cases people read (`human_check/people_reading.tsv`, made from their answers by `human_check/scripts/people_reading.py`; both stay with the authors, see "Not here"); journal and year from PubMed | `python3 -I -B paper/evidence/agent_highlights_20261028/case_data/extract.py`, then `build.py` there |
| Supplementary Data 2 | `supplementary/build_supp_data_2_catalogue.py` | the frozen export, its limits and not-detected values, publication years, and `log.tsv` and `catalog.jsonl` at the freeze tag; the paper's counts, checked against what it writes. It leaves out the quoted lines, other text copied from the papers and every database number | `python3 -I -B writing/supplementary/build_supp_data_2_catalogue.py` |
| Supplementary Data 3 | `supplementary/build_supp_data_3.py`, which loads `three_way_test/build.py` for its value lists and people's verdicts | the test's records (its papers, keys, readings, judges' verdicts and results, the people's check and the two people's answers), CatLog's and EnzyExtract's values, EnzyExtract's released database (only to name each of its values by its row), people's review | `python3 -I -B writing/supplementary/build_supp_data_3.py` |
| Supplementary Data 4 | `supplementary/build_data4_review_audits.py` | people's review as frozen for the paper (as `statistics/human_review_freeze/freeze.py` counts it) and the review pages it was made on; `log.tsv` at the freeze tag, for the random audits; Fig. 4's audit counts | `python3 -I -B writing/supplementary/build_data4_review_audits.py` |
| Headline numbers | `figures/fig1/catalogue_counts.py` (the catalogue's counts), `statistics/human_review_freeze/freeze.py` (people's review), `figures/database_errors/factor_counts.py` (values that differ from a database), `statistics/europepmc_freeze/build.py` (the papers new to CatLog that the two Europe PMC searches found: papers read, their values, and those no database lists) with `reading_order.py` (which order each paper was read in), `statistics/reprint_sweep/build.py` (the reprint sweep, repeated on the frozen catalogue: the Methods' 318 values), `statistics/numbers/numbers_build.py` with `rederive/` (the numbers ledger of the paper's first draft). The counts of values no database lists come from `work/database_compare.json`, which CatLog's own `catlog.py export` writes (`tools/dbcompare.py`, in this repository) | the frozen catalogue and its records; for the Europe PMC part, CatLog's files at its tag `europepmc-freeze-20261116`, the papers CatLog's database table listed then and, for the reading order, the agents' transcripts | `python3 -I -B writing/fig1_v8/ref/catalogue_counts.py <the tag>` in a worktree of the tag; in `paper/evidence/europepmc_freeze_20261116/`, `python3 build.py --ref europepmc-freeze-20261116 --db-pmids db_pmids_at_freeze.txt.gz`, then `python3 reading_order.py`; the others as `python3 <script>` at their place (`numbers_build.py` reads CatLog's working tree, so a recount of the frozen catalogue runs it in a worktree of the tag) |
| Results: the values the verifier confirmed on page images where code could not match them to the paper's text (9,347, 3.0%); Methods: the share of the catalogue's values that Claude Opus 5.5 alone read (72.1%) | `statistics/catalog_coverage/coverage.py` | the tag's `catalog.jsonl` and `log.tsv` (by `git show`, each checked against the freeze's sha256), the frozen export (checked the same way), and committed files: the results of the test on 147 random papers (for its papers) and Fig. 4's evidence on the random audits | `python3 -I -B paper/evidence/catalog_coverage_20261118/coverage.py` |
| Methods: the share of CatLog's stored values on the test's 1,155 analysed papers that Claude Opus 5.5 alone read (83.6%) | `statistics/reader_model/reader_model_test_papers.py`, with `coverage.py`'s way of naming each value's reader model | the test's scored results (`run/results_set.json`, for its papers) and the frozen export (its sha256 checked) | `python3 writing/research/test_case_switch_20261122/check_scripts/methods_b/reader_model_test_papers.py` |
| Methods: the census of the test's papers (1,663 reviewed papers with a PMID, 1,591 finished at the freeze, 1,353 after the papers used to develop CatLog, in its other comparisons and in the two benchmarks, then 92 in which an agent had opened database values, reviewers' verdicts or CatLog's comparisons with the databases, leaving 1,261) | `statistics/test_census/exposed_92b.py`, a check that rebuilds these counts from the plan's lists. The last step, to 1,257 papers (4 more whose stored values had changed in response to a review; 977 reviewed on the review page and 280 on the simpler one; 642 in EnzyExtract's database), is the test's paper list, `arms.json`, written with the plan's amendment: the code that made that list was not kept | the tag's `papers.tsv` and `sources/holdout_locked.txt` (by `git show`), people's review (`human_review/decisions.jsonl`), the list of papers whose agents had opened such files (`human_review/exposed.tsv`) and the plan's other lists of papers left out | `python3 -I -B writing/research/test_case_switch_20261122/check_scripts/phase4_numbers/exposed_92b.py` |
| Methods: where a database lists the same value, the UniProt entry, EC number and species it names against CatLog's (the same for 95.0% of 31,528 records, 89.3% of 67,414 and 95.7% of 69,937), and the sequences authors deposited in STRENDA DB (60 of 73 match CatLog's) | `statistics/linked_fields/linked_fields.py` | the frozen export and database table, the tag's own code and files (run from a `git archive` copy), the Swiss-Prot and UniProt reference files, the STRENDA DB snapshot | `python3 -I -B paper/evidence/linked_fields_20261117/linked_fields.py --scratch <a new folder>` |
| The counts of the site-derived figures at the freeze (Figs 2f, 4a, 5 and Extended Data Fig. 2) | `figures/site_derived/data/run_freeze.sh`: `catlog_errors_freeze.py` (the errors CatLog's own checks caught), `site_rows_freeze.py` (the website's rows and its counts against the databases), then `overview_freeze.py` (the website's Stats overview); its last step, `compare_live.py`, sets the frozen counts beside the live website's, figure by figure, and feeds no figure | a worktree of the freeze tag with the frozen export unpacked in it, and the tag's `tools/site_release.py` and `tools/export_site.py` (in this repository); the earlier system's exporter and the website's Stats code, which are not; for `compare_live.py`, two data files of the website's build of 17 November in the CatLog folder (what the site serves, and the same build counted over CatLog's own records) | `bash writing/figures/site_derived/data/run_freeze.sh` (about 6 minutes) |
| Source data | `source_data/make_source_data.py`, which imports Fig. 2's and Fig. 4's builders for the numbers their `numbers.tsv` files do not list | each figure's `numbers.tsv`, written by its build; it writes the source data workbooks that come with the paper | `python3 -I -B writing/handoff_build/make_source_data.py` |

### Not in the paper

These made items of the paper's drafts that the paper no longer holds: the tables and figures of the two tests run
while CatLog was built, and the Methods' checks of those tests (the Methods' check of the fields linked to each record
is in the paper, above). They stay as the record of how those items were made. Items are numbered, and numbers given,
as the drafts had them.

| Item, as numbered then | Script (in this folder) | Reads | Command, as it ran |
| --- | --- | --- | --- |
| Fig. 2 | `figures/fig2/build_fig2_options.py` (version B was the figure), with `fig2_data.py` and `people_data.py` | both tests' results (`score_randfull.py`, `score_locked.py`), the count over both tests (`stats.py`), the known-trap summary (`summary.py`), the numbers of the test on 147 random papers (`r2_numbers.py`), people's review as frozen | `python3 -I -B writing/figures/fig2/build_fig2_options.py` |
| Extended Data 3 | `figures/extended_data/known_traps/build.py` (it names its figure Extended Data Fig. 1, the number a later draft gave it; the paper's Extended Data Fig. 1 is another figure) | the known-trap scores (`build_traps.py`) and each paper's checked key | `python3 -I -B writing/figures/extended_data/known_traps/build.py` |
| Extended Data 7 | `figures/extended_data/rules_reach/build.py` (its table is still Supplementary Table 1's source) | Fig. 4's counts (it imports `build_fig4_v2.py`) | `python3 -I -B writing/figures/extended_data/rules_reach/build.py` |
| Extended Data 9 | `figures/extended_data/enzyextract_runs/build.py` (it names its table Extended Data Table 1, the number a later draft gave it; the paper's Extended Data Table 1 is another table) | the second stage's scoring corrected after the result, with every cell read as written (`../tests/locked_test_stage2/score_corrected.py`: its `corrected/table.json` and `counts.json`), checked against the registered results (`score_stage2.py`) | `python3 -I -B writing/figures/extended_data/enzyextract_runs/build.py` |
| Table 1a | test on 147 random papers: `tests/score_randfull.py` (its first judging: `score_rand.py`); test on 83 unread papers: `tests/score_locked.py` | both sides' readings, the judges' verdicts, the audits | `python3 -B tools/w1/score_randfull.py report`; `python3 -B tools/w1/score_locked.py report` |
| Table 1b | `statistics/accuracy_check/stats.py` | both tests' results | `python3 paper/evidence/accuracy_check_20261114/stats.py` |
| Table 1, footnote 5: what CatLog did with the plain reading's 57 wrong values | `statistics/accuracy_check/trace_code/match.py` | both tests' results, every CatLog reader file of those papers (kept and older copies), CatLog's catalogue, refused values and log | `python3 paper/evidence/accuracy_check_20261114/trace_code/match.py` |
| Table 1c | `tests/second_stage/score_stage2.py`; the page check of disputed values: `check_tasks.py`, then `score_checked.py` | the values both sides stored in the test on 83 unread papers, EnzyExtract's runs and its group's manual curation (the EnzyExtract paper's supplementary files), BRENDA 2026.1 | `python3 -B paper/evidence/locked_test_20261109/stage2/score_stage2.py check`, then `run` |
| Table 1d | `tests/known_traps/` (`summary.py` last) and `figures/fig4/evidence/build_traps.py`. The STRENDA DB row had no script of its own: it was counted from the database check of each value in the frozen export, which `catlog.py export` writes | the known-trap keys, every reading of those papers, the frozen export | `python3 paper/evidence/hard_cases_20261102/summary.py`; `python3 -I -B writing/figures/fig4/v2/evidence/traps/build_traps.py` |
| Supplementary Table 1 | its source from `statistics/accuracy_check/build_task_c.py`; the build that made the table is `supplementary/build_supplementary.py` in this repository's history (the current one makes the paper's Supplementary Tables 1 and 2). `s1_heads.tsv` and `s1_codes.tsv` hold that table's column heads and verdict words; the current build does not read them | both tests' wrong values and the judges' verdicts, and the plain cells agents wrote | `python3 paper/evidence/accuracy_check_20261114/build_task_c.py`, then `python3 -I -B writing/supplementary/build_supplementary.py` |
| Supplementary Tables 2 and 3 | their sources from Extended Data 3's `build.py`; the build that made them as for Supplementary Table 1 | as Extended Data 3 | as Supplementary Table 1 |
| Table 1b, the 199-paper rows, and the Methods' rules for what counts as wrong, the judges' agreement and the bound on errors both readings share | `statistics/sensitivity/sensitivity.py` | both tests' results files, the sensitivity report of the test on 83 unread papers, the judges' verdict files and the kit's claim maps; `stats.py`'s functions | `python3 -I -B sensitivity.py` in `paper/evidence/sensitivity_20261117/` |
| Methods: the repeat launch of one batch of the test on 83 unread papers | `statistics/stability/stability.py` | the frozen copy's work files from both launches, its code (replayed on them in a scratch copy), the names and times of the files in its agents' scratch folders, the test's catalogue and log, EnzyExtract's curation | `python3 -I -B paper/evidence/stability_20261117/stability.py` |
| Results and Methods: the cost per paper and per value | `statistics/cost/cost.py` | both sides' session records and the kit's audits of them (tokens by kind, model, times), the results of the test on 83 unread papers | `python3 -I -B paper/evidence/cost_20261117/cost.py` |
| The count over both tests, and the power of a third test that was not run | `statistics/accuracy_check/stats.py`; `statistics/power_simulation/power.py` (how often the paired interval excludes zero when there is no difference) | both tests' results | `python3 <script>` at its place |

## The paper's test

`three_way_test/` is the code of the paper's test as committed in the CatLog folder
(`writing/research/three_way_test_20261118/`; the folder keeps the name the test had while it ran), all but its
session runner and the scripts listed under "Not here". How its plan changed from version to version, the instructions given to the readings
and the judges, every value of each source with how it was decided and its verdict, and the numbers people looked up
go with the paper as Supplementary Data 3. The people's sheets and the check's input files, the two people's answers
(`*.answers.tsv`, read back from their returned sheets) and the key of which source holds each number they looked up
(`people_check/key_owner_only.json`), stay with the authors, but what those files hold is in Supplementary Data 3's
People's check sheet: what each person answered (as person 1 or person 2), each number's source and the agents'
verdict. The sessions' records and transcripts stay with the authors.
Each file's docstring gives its commands. The four instructions and the format check are copied byte for byte, and
`build.py` and `build_basic.py` pin their sha256.

| File | What it does |
| --- | --- |
| `build.py` | CatLog's and EnzyExtract's values of every paper (`values`), the folders and jobs of the reading by Opus 5.5 with CatLog's rules (`plain`), the judges' tasks, which name no source (`tasks`), people's verdicts, and the score (`score`): papers holding a wrong number with the exact sign test, and precision and recall with the paired paper bootstrap, under each registered rule (`run/results_set.json`), with two checks of the judges that the Methods give: the second judge's agreement, and the judges' agreement with the verdicts of the test on 300 random papers on the 41 papers both tests judged, 531 of 532 values. It loads the scoring code of `../tests/enzyextract_broad/` (`build.py`, `score_corrected.py`) and `../tests/people_anchored/build_v2.py`, which are in this repository as copied there. |
| `build_basic.py` | The same for the reading by Opus 5.5 given a two-line request: its jobs, its rows read into values, how each value was decided, the judges' tasks and the score (`run_basic/results_basic.json`). |
| `power.py` | The power simulation, run before any paper was read. |
| `plain_prompt.txt` | The instruction of Opus 5.5 with CatLog's rules (the files call this reading the plain reading). |
| `basic_prompt.txt` | The two-line request (the files call this reading the basic reading). |
| `judge_prompt.md`, `judge_prompt_two.md` | The judges' instructions, for papers with three readings and with two. |
| `check_rows.py` | The format check the first reading ran on its own file; it judges no value. |
| `run/plain_vs_enzyextract_20261127.py` | The reading by Opus 5.5 with CatLog's rules against EnzyExtract's database, on the 586 papers EnzyExtract holds (Extended Data Table 1, a footnote). |
| `run/fig3_numbers_20261130.py` | Fig. 3's numbers, from the registered scorers' own functions, files and bootstrap: what happened to each value of each source (the classes Fig. 3a and c count), and also F1, each constant apart, and the values CatLog does not hold that its own checks had removed before the freeze. |
| `run/people_check_20261127.py` | Draws the people's check: 240 numbers in 34 papers, numbers the judges had found wrong and numbers they had found right (the Methods; Extended Data Table 1, footnote 11). |
| `run/people_check_score_20261127.py` | Applies the registered rule to the two people's answers and compares the result with the judges' verdicts (`people_check/result.json`; Extended Data Table 1, footnote 11). |
| `run/people_check_by_kind_20261201.py` | Counts those answers by the kind of wrong number the judge had called (`people_check/result_by_kind.json`; Extended Data Table 1, footnote 11). |
| `recount_a/recount.py`, `recount_b/recount.py` | The two independent recounts, each written by an agent from the plan and the inputs before it saw the scoring code or its results (the Methods). Recount A also gives Extended Data Table 1's count with each misprint a source gave at its corrected scale counted as a wrong number. |

## Two tests run while CatLog was built, not reported in the paper

`tests/*.py` and `tests/prompts/` are the kit as committed at f3e2a20 (above). `run_plain.py` runs the plain reading,
one Claude Code session per paper with `prompts/A0.txt`; `run_a6.py` runs CatLog's reading steps in a frozen copy of
CatLog; `run_adjudicate.py` runs the judges (`prompts/adjudicate.txt`, and `adjudicate_full.txt` with each record's full
details); `w1_audit.py`, `scan_reads.py` and `scan_judges.py` audit every session (its model, its tools and anything it
must not see); `score_rand.py`, `score_randfull.py` and `score_locked.py` score the tests with the shared rules of
`score_w1.py`; `common_w1.py`, `claude_session.py`, `h2h.py`, `h2h_common.py`, `h2h_s06.py`, `validate_plain.py`,
`w1_setup.py` and `build_people_list.py` are the shared code and the setup; `test_w1.py` tests them on made-up data. It
runs only in the kit folder, beside the branch's tools; as copied here, with paths replaced, it does not run (with this
repository's tools it stops at its imports). `launch/` holds the shell loops that ran the readings of the test on 83
unread papers and the judging of the test on 147 random papers in batches, `random_test/select.py` draws the papers of
the test on 147 random papers, and `known_traps/` scores the papers with a known trap. `run_reconcile.py` with
`prompts/A2_reconcile.txt` (a two-reading arm the kit was first built for) gave no result; `test_w1.py` imports it.
The paper's test set up its readings' sessions as the kit sets up a plain reading's (the same pinned Claude Code, model
and effort), with a session runner of its own that stays with the authors (see "Not here").

The kit imports CatLog's own `units.py` and `human_review.py` as they are on its branch, not this repository's. That
`human_review.py` adds the files a reading agent in a copy of CatLog must not open, on which the audit of CatLog's
sessions in the copy builds (`w1_audit.py`, `FORBIDDEN_A6`). At f3e2a20 they read as follows; `FORBIDDEN` is the same
list as in this repository's `tools/human_review.py`:

```python
# A reading agent whose task names a CatLog folder other than the main one (a copy of it) also never opens the main
# folder's catalog, queue, log, work files or paper evidence (production reads and checked values of the same papers)
# or the other folders next to its own. Only for such agents: production agents use the main folder.
COPY_TASK = re.compile(r'/Documents/kinetics-reading/')
FORBIDDEN_COPY = re.compile(
    r'catlog-v2/(?:catalog\.jsonl|rejected\.jsonl|bounds\.jsonl|papers\.tsv|log\.tsv|work/|paper/)|'
    r'kinetics-reading/(?:records|out|checks|papers|code)\b')
FORBIDDEN_IN_COPY = re.compile(FORBIDDEN.pattern + '|' + FORBIDDEN_COPY.pattern)


def forbidden_for(task):
    """The forbidden-file pattern for a reading agent with this task text: FORBIDDEN, plus FORBIDDEN_COPY when the
    task names a CatLog copy."""
    return FORBIDDEN_IN_COPY if COPY_TASK.search(task or '') else FORBIDDEN
```

In the test on 83 unread papers, CatLog's side ran CatLog as frozen at tag `catlog-freeze-20261109` (commit
fb0cf1758951), in a copy of its folder. The kit sets every session it starts to claude-opus-5-5 at max effort
(`common_w1.py`: `MODEL`, `EFFORT`), and its audits check each session's model. The sessions ran on Claude Code 2.1.309
and, from 9 November, on a pinned copy of 2.1.317 (`CLI_VERSION`).

## Where each file came from

Paths under `<the CatLog folder>` unless the kit folder is named.

| Here | From |
| --- | --- |
| `three_way_test/` (with `run/`, `recount_a/`, `recount_b/`) | `writing/research/three_way_test_20261118/` (the same places) |
| `three_way_test/check_rows.py` | `<the kit folder>/papers/` |
| `figures/site_derived/` (all its folders) | `writing/figures/site_derived/` (the same folders) |
| `figures/comparisons/reviewed/` (with `fig3_designs/v3_final/`) | `writing/figures/comparisons/reviewed/` (the same folders) |
| `supplementary/build_supp_data_2_catalogue.py`, `build_supp_data_3.py`, `build_data4_review_audits.py` | `writing/supplementary/` |
| `source_data/make_source_data.py` | `writing/handoff_build/` |
| `tests/*.py` (same names) | `<the kit folder>/code/tools/w1/` at commit f3e2a20 |
| `tests/prompts/` | `<the kit folder>/code/tools/w1/prompts/` at commit f3e2a20 |
| `tests/launch/` | `<the kit folder>/records/` |
| `tests/second_stage/` | `paper/evidence/locked_test_20261109/stage2/` |
| `tests/random_test/` | `paper/evidence/random_papers_20261104/` |
| `tests/known_traps/` (with `today/`) | `paper/evidence/hard_cases_20261102/` |
| `statistics/accuracy_check/` (with `trace_code/`) | `paper/evidence/accuracy_check_20261114/` |
| `statistics/europepmc_freeze/` | `paper/evidence/europepmc_freeze_20261116/` |
| `statistics/sensitivity/`, `stability/`, `cost/`, `linked_fields/` | `paper/evidence/sensitivity_20261117/`, `stability_20261117/`, `cost_20261117/`, `linked_fields_20261117/` |
| `statistics/catalog_coverage/coverage.py` | `paper/evidence/catalog_coverage_20261118/` |
| `statistics/reader_model/reader_model_test_papers.py` | `writing/research/test_case_switch_20261122/check_scripts/methods_b/` |
| `statistics/test_census/exposed_92b.py` | `writing/research/test_case_switch_20261122/check_scripts/phase4_numbers/` |
| `statistics/power_simulation/power.py` | `paper/evidence/random_test2_20261112/work/` |
| `statistics/human_review_freeze/freeze.py` | `paper/evidence/human_review_freeze_20261116/` |
| `statistics/reprint_sweep/build.py` | `paper/evidence/reprint_sweep_20261116/` |
| `statistics/numbers/numbers_build.py` | `paper/manuscript/` |
| `statistics/numbers/rederive/` | `paper/evidence/rederive_20261101/` |
| `figures/lean.py` | `writing/figures/` |
| `figures/fig1/build_fig1_v8.py`, `check_style_v8.py` | `writing/fig1_v8/` |
| `figures/fig1/catalogue_counts.py` | `writing/fig1_v8/ref/` |
| `figures/fig1/structure/` | `writing/fig1_v8/structure/scripts/` |
| `figures/fig2/` | `writing/figures/fig2/` |
| `figures/fig3/build_fig3_v2.py`, `extract_classes.py` | `writing/figures/fig3/v2/` |
| `figures/fig3/extract.py`, `fig3_panels.py`, `factor_panel.py` | `writing/figures/fig3/` |
| `figures/database_errors/factor_counts.py` | `paper/figures/database_errors/` |
| `figures/fig4/build_fig4_v2.py` | `writing/figures/fig4/v2/final/` |
| `figures/fig4/evidence/count_rules.py`, `build_learning.py`, `extract_cases.py`, `build_traps.py` | `writing/figures/fig4/v2/evidence/rules/`, `learning/`, `cases/`, `traps/` |
| `figures/fig4/evidence/build_taxonomy.py` | `paper/figures/method_overview/v5/` |
| `figures/fig4/evidence/r03_error_ledger.py` | `paper/evidence/rethink_20261101/` |
| `figures/extended_data/known_traps/`, `rules_reach/`, `enzyextract_runs/` | `writing/figures/extended_data/` (the same folders) |
| `supplementary/` (`build_supplementary.py` and its three tables of column guides, column heads and verdict words) | `writing/supplementary/` |
| `supplementary/agent_cases/` | `paper/evidence/agent_highlights_20261028/case_data/` |

## Not here

Left out on purpose, besides the working data (the catalogue's files, the tests' records, every agent's and judge's
output):
- from the paper's test: its plan (how the plan changed, every value with how it was decided and its verdict, and the
  numbers people looked up go with the paper as Supplementary Data 3); its sessions' records and transcripts, which stay
  with the authors; the people's check sheets and the check's input files (the two people's answers, `*.answers.tsv`,
  and the key of which source holds each number, `people_check/key_owner_only.json`), whose content is in
  Supplementary Data 3's People's check sheet, each person as person 1 or person 2;
  `run/people_check_build_20261127.py`, which builds the two people's workbooks and reads their answers back, and the
  package helpers of the hand check of 14 November that the draw imports (`<the hand check folder>/build_package.py`),
  which belong with the people's sheets; the scripts that only managed the runs (corrections of findings the transcript
  audit got wrong, the recovery of judges that went unrecorded, the text-only try of refused papers); and two analyses
  added after the result that the paper did not take (`run/fair_rule_20261127.py`, a rule that set reprinted values
  aside, and `run/fig3_same_values_20261130.py`, a comparison on the values both sources report);
- the paper's test's session runner (`three_way_test/run_sessions.py`: one headless Claude Code session per paper for
  each reading and per judge task, in a clean environment with tools and folders denied, each session's transcript
  audited), which holds the authors' machine and account set-up and stays with the authors;
  `three_way_test/build_basic.py` and `run/plain_vs_enzyextract_20261127.py` import it (to load `build.py`, and
  `build_basic.py` also for the sessions' folders), so they, and the three scripts of `run/` that import
  `build_basic.py` (`fig3_numbers_20261130.py`, `people_check_20261127.py`, `people_check_score_20261127.py`), do not
  run from here;
- the independent rescoring of the people's answers that found the two reading slips the Methods give (3 of CatLog's 4
  values found wrong, all 8 values at another scale that the answers did not confirm and 8 of the 11 right values they
  did not bear out), in `writing/research/three_way_test_20261118/people_check/rescore_20261201/`: it reads the people's
  sheets, so it stays with the authors, beside those sheets;
- the Methods' blind re-read has no script: its 302 papers are those in which the list of exposures
  (`human_review/exposed.tsv`) shows a reader or verifier opening a file later forbidden to them (database values,
  earlier-catalogue files, CatLog's comparisons with the databases or reviewers' verdicts), and its agreement (fresh
  readings gave the same value for 95.6% of 9,765 values, new verifiers kept 98.1% of 7,615) was tallied in the
  authors' evidence summary (`paper/evidence/blind_reread_20261022/SUMMARY.md`) from the re-read's verdict files;
- the website's own code (`cloudflare/`), which `figures/site_derived/data/` and `fig5_values/pairs.py` run at the
  freeze tag for the Stats page's counts and Fig. 5's pairs, and the earlier system's exporter that `run_freeze.sh`
  runs: the counts of Fig. 2f, of Fig. 4a's database bar, of Fig. 5 and of Extended Data Fig. 2 come from code this
  repository does not hold;
- the read-back checks of Fig. 5 and Extended Data Fig. 2 (`read_back.py`, which read each mark back off the picture)
  and the independent checks' notes;
- people's reading of the agent cases, which Supplementary Data 1 and Supplementary Table 2 carry
  (`paper/evidence/agent_highlights_20261028/human_check/people_reading.tsv` and the script that makes it from people's
  answers, `human_check/scripts/people_reading.py`), the script that tallies those answers (`intake_results.py` there:
  the Results' 42 upheld, 11 unsure, 6 disputed and one unanswered) and the draw of the cases read at random (`draw.py`
  there drew 30 of the Methods' 36; the other 6 were drawn as a later pack was built): they stay with the authors, with
  people's sheets;
- `paper/evidence/rethink_20261101/r01_tokens.py`, which counted each CatLog agent's tokens from the agents' Claude
  Code transcripts on disk, once per message, and added up reading and verifying per paper (the Discussion's 15.9
  billion tokens over the 6,013 papers whose token use was counted, a median of 2.3 million per paper): it reads the
  agents' logs, so it stays with the authors;
- `plain_words.tsv`, the plain cells that agents wrote for the Supplementary Tables and `build_supplementary.py`
  reads: agent output, whose text is in the Supplementary Tables;
- the trace's `build.py`, which writes the trace table from quotes of the readers' and verifiers' notes: agents' notes;
- the scripts and judges' workflow of one person's blinded check of the 97 wrong values of the two tests run while
  CatLog was built: they belong with that person's sheet and answers;
- the task texts of the agents that checked disputed values on the page (between `check_tasks.py` and
  `score_checked.py`) and of those that read the known-trap papers' keys and scored their readings: like the one-off
  checks the main README names, they ran from task texts kept with the agents' logs, which the authors archive;
- the scripts of the third test, designed and not run (the kit's later commits, and the rest of
  `paper/evidence/random_test2_20261112/work/`), and `records/run_stage2_step.py`, written for a fuller second stage
  that was not run;
- other versions of the figures, the standalone dot form of an old Fig. 3g
  (`paper/figures/database_errors/build_years.py`), and the Illustrator steps that made the `.ai` and PDF files of the
  same drawings;
- the kit's copy of CatLog (`<the kit folder>/catlog-copy`, CatLog at tag `catlog-freeze-20261109`) and the rest of
  `<the kit folder>/code`: CatLog's own code, which this repository holds (the main README's "Versions").
