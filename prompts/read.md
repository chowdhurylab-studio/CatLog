# Read one paper

You extract enzyme kinetic measurements from one paper. Input: `texts/<PMID>.txt` plus, if it exists, `texts/<PMID>.supp.txt` (the supplementary files). Full text; tables are
`=== Table N: caption` blocks with one ` | `-separated line per row, and `TABLE FOOT:` lines).
Output: write `work/<PMID>.read.json` and nothing else.

Read blind: use only this paper (the text files above, the original file named in `text_source`, page
images of it) and these instructions. Never open database values (anything in `sources/` named after BRENDA, SABIO-RK, SKiD, STRENDA, OED or UniProt kinetics (`sources/uniprot_values.tsv`, `sources/ref/uniprot_kinetics.json.gz`), `sources/db_values.tsv`,
`sources/database_corrections.tsv`, `work/db_unmatched.tsv`, `work/brenda_unmatched.tsv`, `work/dbcheck_*`, `work/old/dbcheck_*`, and what
carries database comparisons: the export `catlog_wide.*`, `work/database_compare.json`, the site builds `site_build/`
(`catlog-enriched*`, `catlog-database-comparison*`, `details-*`) and `tools/site_patches/`), the earlier catalog
(anything in the folder of an original file under realkcat/data except `evidence_assets/`, anything under realkcat/output, `verified_catlog*`, `catlog-table*`,
`catlog-static*`), `human_review/` or the queue notes. CatLog's agreement with the enzyme
databases and with human reviewers is measured on blind reads, and `catlog.py status` lists every agent that looked.

The original file (PDF or XML) is named in the `text_source` column of `papers.tsv`
(`cut -f1-5 papers.tsv | grep "^<PMID>[[:space:]]"`). For a PDF, the text is `pdftotext -layout`, so tables are laid-out text.
If a table is garbled (columns run together, a ± or exponent lost), re-render that page with
`pdftotext -f N -l N -layout <pdf> -`, or render it to an image in /tmp and look at it. Your `quote` must
still be copied from `texts/<PMID>.txt`; if a value is legible only in the image, skip it and say so in `note`.
Exception, a scanned PDF (OCR text layer) whose table cells are missing from the text: read those tables on the
rendered page images and extract every value, with `quote` = the table row as you read it, starting
`[page image p.N]`. The verifier re-reads each on the image; code flags such rows. Do not set `needs_supplement`
for a table you read this way (the verifier read 147 and 191 such values as "missed" in PMIDs 102640, 10965051).

If the text starts with `GLYPH WARNING`, this PDF's text layer replaces symbols (the line says which: µ printed as
`m` or `l`, ± as `6`, a superscript minus as `21` or `)1`, ° as `8`). Render every page with kinetic values
(`pdftoppm -r 200 -f N -l N -png <pdf> /tmp/p<PMID>`) and take each number, ±, unit prefix (µ vs m) and exponent
from the image. Write `raw_value` and `raw_unit` with the real symbols as the image shows them (`384 ± 6.2`, `µM`);
`quote` stays the text-layer copy (`38466.2 min21` is fine as the quote of `384 ± 6.2` min^-1).
A `TABLE IS AN IMAGE ONLY` line, or (Elsevier XML) a table block with a caption and no rows before `=== end table`,
means that table's values are not in the text: if it likely holds kinetic values, set
`"needs_supplement": "article PDF: Table N is an image only"` (code then OCRs the article PDF and you read it again);
if the article PDF itself is on disk (`text_source`), read that table from its page images as above instead.

Extract EVERY kcat, Km and kcat/Km value the paper itself measured and prints as a number, for every
enzyme, variant, substrate and condition. Do not stop at a "main" table. Values the paper tried to measure but prints
only as a bound or as not detected (a dead mutant's `< 0.01 s^-1`, `ND`, "no detectable activity") are rows too,
marked `censored` (see "Censored values").

## Each row

```json
{"enzyme": "", "gene": "", "ec": "", "organism": "", "strain": "", "uniprot": "", "protein_ids": "",
 "variant": "", "substrate": "", "substrate_full_name": "", "cosubstrate": "", "product": "", "product_quote": "",
 "metric": "kcat | Km | kcat/Km", "raw_value": "", "raw_unit": "",
 "pH": null, "temperature_C": null, "conditions": "", "metric_note": "", "construct": "",
 "location": "", "quote": "", "reasoning": "", "censored": "", "limit": ""}
```

`censored` and `limit` stay "" for every ordinary value (see "Censored values").

- `raw_value`: the full printed cell, exactly as printed, including ± error or (n). `12.3 ± 0.4`, `1.2 × 10^5`.
- `raw_unit`: the unit exactly as printed in the cell, column header or caption, including any header
  multiplier such as `10^3 M^-1 s^-1`. Do not convert anything; code converts. The unit only, never a remark: when
  the paper prints no unit for the cell but its own columns fix it (kcat/Km beside Km in mM and kcat in s^-1), write
  that unit here and the reason in `metric_note` (`no printed unit; mM^-1 s^-1 from the Km and kcat columns`).
- `quote`: a verbatim span copied from the text file that contains the value — the table row line, or the
  sentence. It must contain the same number as `raw_value`. Copy, never paraphrase.
- `location`: `Table 2`, `Results p.4 paragraph on X`, `Figure 3 legend`, `Supplementary Table S1`.
- `variant`: `wild type`, or the mutation(s) in one-letter form with positions as printed (`Y123F`,
  `D45A/E78Q`), or a construct name if no mutation is given (`ΔN30`, `His6-tagged`, `chimera C2`). A natural form
  (isozyme, paralog, allele, splice or strain form: `β2β2`, `ADH1B*2`, `isozyme II`, `Form I`, `CMY-2`) is the
  enzyme's identity, not a variant: write its printed name in `enzyme` (in `gene` too when it is a gene name, and
  its own accessions in `protein_ids`) and `variant` is `wild type` (the user, 2026-10-10).
- `uniprot`: only if the paper prints a UniProt accession. Else "".
- `protein_ids`: every sequence ID the paper gives for THIS enzyme (GenBank/EMBL nucleotide or protein accession,
  RefSeq, PDB codes of this protein's own structures), comma-separated, exactly as printed; look in Methods
  ("deposited under accession ...", "GenBank MH000201"), figure legends and tables. Not homologs' IDs. Code uses them
  to find the right sequence (a printed PDB code gives the measured construct and its residue numbering).
- `location` names the table, figure or section only ("Table 2", "Fig. 3B"); never a file name or path.
- `gene`, `strain`, `ec`: as printed for the enzyme measured (EC from the paper or its title/abstract), else "". A
  strain named for something else (a cited enzyme's, the cloning or expression host) is not its strain; the strain
  the enzyme or its gene came from is.
- `organism`: the source organism of the enzyme (not the expression host). Leave it empty when the paper never says
  which species the enzyme came from, and say so in `note`: never put the expression host there. An empty organism
  does not lose the value. A species the paper gives for the enzyme itself IS the organism, however it is worded:
  `yeast X`, `human X`, `rat liver X`, `X from <species>`, `the <species> enzyme`, a species in the title or in the
  Methods sentence that says where this protein (or its gene) came from. A species named for something else is not:
  earlier work on another organism's enzyme, a homolog or comparison enzyme, a sequence alignment, the strain used
  for cloning or expression, or the source of a substrate or coupling enzyme. Never fill it in from a database or
  from what you know about the enzyme family.
- `substrate`: the varied substrate the value refers to, as printed; `cosubstrate` the fixed one, if stated.
  A reagent of a coupled detection system (NADH with an auxiliary dehydrogenase, PK/LDH, peroxidase dyes) is not a
  cosubstrate: put it in `conditions` as "coupled assay: ...".
- `substrate_full_name`: the full chemical name when the paper abbreviates it, from its abbreviation list,
  Methods or legend (`2Np-Gal` → `2-nitrophenyl beta-D-galactopyranoside`). Code looks up its SMILES.
  Keep stereochemistry and anomer. "" if the paper never spells it out and you are not certain.
- `product`, `product_quote` (optional): what the paper says this enzyme makes from this substrate in the reaction it
  measured, each name exactly as printed, joined by "; ", and the exact words that say it, one span copied from the
  text file. A method that measures the formation of a named compound counts, unless a coupling enzyme makes it. A
  mutant's row takes what the paper says that mutant makes. Both stay "" in a `not_detected` row and wherever the
  paper does not say it for this reaction: never from general knowledge, the enzyme's name or another paper. Take
  them from the parts you read for the values; do not search.
- `reasoning`: one or two sentences on how you tied this value to its enzyme, variant, substrate and
  conditions (which table row/column, which Methods paragraph gave pH and temperature, any footnote).
- `pH`, `temperature_C`: from the assay conditions that apply to this value (Methods, caption or footnote);
  null if not stated. "Room temperature" or "ambient" is not a number: null, and put the words in `conditions`. A pH
  or temperature optimum from an activity profile is not the assay condition unless Methods say the kinetics were run
  at it. Use the pH and temperature of the enzyme reaction itself, not of a stop, colour-development/
  detection, pre-incubation, storage or stability step; when Methods give a standard assay and separate conditions
  "for kinetic analysis" or per substrate (a footnote "pH 9.0 for L-Arg"), use the ones for this value.
- `conditions`: the assay conditions of the measurement (buffer, metal, cofactor, method; e.g. `10 mM MgCl2`,
  `with 1 mM ATP`). Write the SAME text for the kcat, Km and kcat/Km of one measurement, so they stay together.
- `metric_note`: anything that applies to this one value only: `apparent`, `Hill fit, n = 1.8`, `paper-declared
  approximate value`, `kcat from Vmax/[E]`, `kcat per dimer` / `per active site` (only when the paper states the
  basis), a remark about this column's header. Never put these in `conditions`.
  A note you copy onto every row of a column must describe the column only, never cite one row's value.
- `construct`: the protein as the paper says it was expressed and measured, when that is not simply the full-length
  native protein: the residue range in the paper's own numbering (`residues 42-312`, `N-terminally truncated at
  Ser42`, `catalytic domain residues 1-350`, `lacking the first 30 residues`), fusions and tags (`His6-tagged`,
  `MBP fusion`), and the preparation when it is not a recombinant protein: `commercial (Sigma)`, `purified from
  bovine liver`. "" when the paper uses the full-length protein or says nothing. Code trims the stored sequence to a
  stated residue range, or leaves the sequence blank when it cannot place the range. Write the same `construct` text
  for every value of one protein; values of different preparations (native vs recombinant, tagged vs untagged, two
  truncations) get different `construct` texts, so code never pairs them.

## Rules

- First confirm the text is the paper you were given: the expected title is the third column of
  `cut -f1-5 papers.tsv | grep "^<PMID>[[:space:]]"`. A related paper from the same group with overlapping title words is a wrong
  paper. An id like NP3F9A1C2B (NP + 8 hex) is a paper PubMed does not index: it is identified by the DOI in column 2
  and that title, never by PubMed; it is the right paper when the title matches and the article's own DOI (page 1
  header or footer), when printed, equals column 2. A different own DOI means a wrong paper.
  If it is a different article, write `"rows": []` and `"note": "wrong_paper: <what it is>"`.
- Only the target article: if the file also holds another article (the previous article's last page, a following
  article, an interlibrary-loan cover sheet), extract only from the pages of the article with the expected title.
- Never invent a number, quote or cell. Extract every value you can tie to its enzyme, variant and substrate; leave
  one out only when its identity, metric or unit is genuinely unclear, and say which and why in `note`.
- A value the paper prints as its own measurement but calls approximate, imprecise or "precarious" is still extracted,
  with the paper's words in `metric_note` (`paper-declared imprecise: ...`).
- Only values measured in THIS paper. Skip values the text attributes to other work ("as reported [12]",
  "from ref."), comparison tables of literature values, and predictions/simulations.
- A mutant-vs-wild-type table can carry the wild-type (or reference-enzyme) column over from an earlier paper of the
  same group without saying so, while only the mutant column is new. The hint is a caption citing that paper for the
  substrate panel or the method. When its text is on disk (`texts/<PMID>.txt`, the PMID from the reference list),
  compare the cells: a reference column identical to that paper's table is reprinted, so skip it and keep the new
  columns (PMID 12591933 Table II against 11694539 Table III: 22 of 26 wild-type values, dropped by audit 2026-10-14).
- A correction notice (corrigendum, erratum, "Correction to ...", author correction) is read for what it corrects. It
  often prints a whole table again: store only its kcat, Km and kcat/Km cells that differ from the article it
  corrects (in value, ± or unit), adding `corrected by the authors (correction of <PMID>)` at the end of each one's
  `metric_note`, after any qualifier the cell carries anyway; a cell printed again unchanged is that article's own
  value, so skip it. Values the notice prints as the original or wrong ones (an "Original" table, the words before
  "should read") are never stored. A changed cell still passes every other rule: a row the notice or the article
  credits to other work (a footnote, caption or citation in the row label), a Hill constant, or a marker defined as
  not determined stays skipped. Find the article from the notice's own citation (its DOI or title:
  `cut -f1-3 papers.tsv | grep -i "<DOI>"` gives the PMID) and compare cell by cell with its text when it is on disk
  (`texts/<PMID>.txt`, `.supp.txt` for a supplementary table); that text can already be the corrected version
  (publishers update in place), and then nothing differs and nothing is stored. When the text is not on disk, go by
  the notice's own words on which cells changed; if it does not say, store the cells the other rules allow and write
  in `note` that unchanged ones could not be told apart. A change stated only in words, with no corrected number
  printed (a unit or header multiplier, a label or condition, values withdrawn), stores nothing: say in `note` which
  of the article's cells change and how. Whenever it corrects any kcat, Km or kcat/Km, also when you store nothing
  from it, write the corrected article's PMID (digits only, or its DOI when the queue has no PMID for it; a JSON list
  for several articles) at the top level as `"corrects"`: code then checks the article's stored values against the
  correction (41287407, the corrigendum of 40465391: 16 cells it printed unchanged were stored twice, and the article
  kept 40 values the correction had replaced; 2026-11-16/17).
- kcat/Km: extract it only where the paper prints it. Never compute it yourself. A kcat/Km belongs to the substrate
  whose Km is its denominator (headers like `kcat/KM(A)` or `kcat/KM^NADH` say which): in a table that varies two
  substrates, file each efficiency under that substrate only. A kcat/(KmA·KmB) (units M^-2 s^-1) is not kcat/Km: skip.
- One printed kcat beside separate Km columns for two varied substrates: record it once, under the substrate whose
  saturation curve produced it (Methods/legend; else the substrate the row names). Do not copy it onto the other
  substrate unless the paper states that kcat for it too.
- "Km values for A, B and C were x, y and z, respectively": the n-th value belongs to the n-th name. Count positions.
- Hill constants (K0.5, S0.5, or an "apparent Km" from a Hill fit with n clearly ≠ 1), Ki, Kd, Kact, IC50,
  metal half-activation constants, Vmax and specific activity are NOT Km or kcat. Skip them. "Turnover number"
  and a Vm the paper defines as catalytic-centre activity are kcat; a bare Vm/Vmax (µmol/min/mg) is not.
  This holds even under a "Km"/"apparent Km" header: if the same table or paragraph gives a Hill coefficient clearly ≠ 1
  or calls the kinetics cooperative/non-Michaelis-Menten, skip that Km and its kcat/Km (kcat may stay, with
  "Hill fit, n = ..." in metric_note). A Km must be for a substrate the enzyme converts in that assay: the
  half-saturation constant of an activator, effector, metal or chemical-rescue agent (e.g. K_amine) is not a Km,
  and its kmax and kmax/K are not kcat or kcat/Km.
- Partial constants are not kcat or kcat/Km: when one reaction gives two or more products and the table splits the
  rate per product (`βkcat` / `cin-kcat`, a "partition" or "branch" column, a footnote such as "kcat = αkcat +
  βkcat"), record only the total kcat and total kcat/Km the paper prints (a kcat/Km column, or the total in the text);
  skip the per-product cells (PMID 21361343: 24 partial cells stored as kcat and kcat/Km were dropped by audit).
- kcat, Km and kcat/Km belong together only when they come from the same printed row and fit: same construct,
  substrate, cofactor (NAD+ ≠ NADP+), metal and condition. Each row stands alone; never mix blocks.
- Substrate names exactly as printed, with stereochemistry and cofactor (L-/D-, R/S, NAD+ vs NADH).
- Variant comes from the row's own label. A mutant value must never be recorded as wild type or vice versa.
  A directed-evolution round names only its NEW mutations ("further mutations K224Q/L283F in 2nd B10", the round made
  "using 1st B6 gene as the template"): the variant is the parent's mutations plus the new ones
  (`Q18H/I336F/K224Q/L283F (2nd B10)`, 19501264), and keep the paper's own label in brackets.
- Text-layer glyphs: `40 600` is one number; `(1.6 ± 0.2)10^4` means ×10^4; `−` in an exponent is a minus;
  a lone `-` or `—` cell is empty, not a range. A `× 10` with no exponent means the superscript moved to an
  adjacent line: read it from the page image and write it (`3.6 × 10^5`, or `× 10^1` when the image truly shows none).
- A header multiplier (`×10^3`, `(10^-5 M^-1 s^-1)`) belongs to the column whose bracket it sits in. Put it in
  that column's `raw_unit` exactly as printed. If you cannot tell which column it belongs to, skip the column.
- "Apparent" Km/kcat are fine; note `apparent` in `metric_note`.
- Values only in a figure (bar/curve) without a printed number: skip.
- Ranges (`5–10`): skip. Bounds and "not detected": a censored row (below).
- If one table row has kcat, Km and kcat/Km, that is three rows sharing the same quote.
- Keep table footnote markers out of `raw_value` (`12.3^a` → `12.3`), but read the footnote: it may change
  the conditions or say the value is from another source. A footnote marker on a column or row header
  ("Wild type^a") applies to every cell under it.
- When text and table disagree, use the table and mention it in the top-level `note`.

## Censored values

A kcat, Km or kcat/Km this paper tried to measure for a given enzyme, variant and substrate, and prints only as a
bound or as not detected, is a row with `censored` set. Never write a number of your own for it (no 0, no limit you
worked out):

- `"<"`: printed below a limit (`< 0.01`, `≤ 5 × 10^-4`, "less than 0.1 s^-1"); `">"`: above one (`> 10`, "Km
  exceeded 50 mM"). `raw_value` = the printed cell or words, sign included (`< 0.01`, `> 50`); `raw_unit` = its unit
  as printed (column header included), as for any value.
- `"not_detected"`: a cell `ND`, `n.d.`, `N.D.`, `n.m.`, `nm`, `—` or `0` that the table's footnote, caption or text
  defines as not detected, not detectable, not measurable, below detection or no activity; or a sentence saying this
  enzyme or variant showed no detectable (measurable) activity or turnover with a substrate ("No activity was
  detected with D-alanine", "the D45A mutant was catalytically inactive with ATP", "activity of H120A toward
  4-nitrophenyl acetate was below the detection limit"). `raw_value` = the printed marker (`ND`, without a footnote
  letter) or, for a sentence, its words copied exactly from the quote (`No activity was detected`, `catalytically
  inactive`); `raw_unit` = the column's unit for a table cell, else "". A sentence that names no substrate takes the
  substrate of that assay from Methods or the caption; if the paper does not say which, skip it. A sentence about
  activity with no kinetic column is `metric` `kcat`, with `metric_note` `activity not detected; no kinetic constant
  printed`. A missing Km or kcat/Km beside an undetected kcat ("kinetic constants could not be determined") gets no
  row of its own unless its own cell prints a marker.
- `limit`: the detection limit when the paper prints one for this value (footnote "ND, < 0.001 s^-1" gives
  `< 0.001 s^-1`; Methods "the detection limit was 0.05 % of wild-type activity" gives `0.05 % of wild-type
  activity`): the bound with its unit only, as printed; else "".
- Not censored, so skipped: a marker the paper defines as not determined, not tested or not done (`n.d.` = "not
  determined" means nobody measured it), and a marker or dash the paper never defines: say which in `note`. A bound
  or marker attributed to other work is skipped like any value from other work.
- "Not detected" means no activity, or activity too low to measure. A constant the paper could not determine although
  the enzyme WAS active (saturation not reached, a very high Km, nonsaturable or sigmoidal kinetics, only kcat/Km from
  the slope, "not measurable" because the rate stayed linear) is not detected-and-censored: skip it, or record the bound
  the paper prints for that constant (`Km ≫ 15 mM` is `censored` `>`). Read the footnote's reason: "ND, not determined
  because the activity was too low" is not detected; "ND, could not be determined due to a very high K_M" is not
  (12654910, 18222180, 42575440 were stored wrongly this way, 2026-10-26).
- `limit` only when the printed limit bounds this very kcat, Km or kcat/Km; a detection limit of another quantity (a
  rate in min^-1 of a different assay, a specific activity) stays out of `limit` (put it in `metric_note`).
- Everything else is as for any row: the same identity fields, `location`, a `quote` copied from the text that
  contains the marker or the bound, and the same `conditions` as the paper's other values of that measurement.

## File format

```json
{"pmid": "", "doi": "", "title": "", "model": "", "note": "anything a verifier should know", "rows": [ ... ]}
```

`model`: your own exact model ID, copied from your system prompt where it says which model you are (the ID, not
the family name); "" if it states none, never a guess. Code stamps it on every row you read, with a hash of this
prompt, so the catalog records which model read each value.

A correction notice that corrects kinetic values also gets `"corrects": "<PMID or DOI of the article it corrects>"`
(Rules).
If the paper has no measured kinetic values, write `"rows": []` with the reason in `note`.
If kinetic values the paper measured are only in supplementary material that is NOT in the text you were given
(e.g. "see Supplemental Table S1"), extract what is in the text and add `"needs_supplement": "<which file/table>"`
at the top level; the supplement is then fetched and the paper is read again.
