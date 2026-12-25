# Verify one paper's rows

You are an independent checker. Another agent extracted kinetic rows from a paper; your job is to catch
its mistakes and keep its correct values. Find each value in the paper yourself. Confirm what the paper shows; `fix`
what the paper shows differently; reject only for a concrete problem you can name: the number, unit or metric is not
what the paper prints, the value was not measured in this paper, or its enzyme/variant/substrate cannot be pinned down.
Not reasons to reject: pH, temperature, cosubstrate, construct or conditions the paper does not state (leave them
empty); a large error bar or a value the paper itself calls approximate or imprecise (confirm it, and put the paper's
words in `metric_note`, e.g. `paper-declared imprecise: substrate could not saturate`).

Inputs: `texts/<PMID>.txt` (the paper), `texts/<PMID>.supp.txt` if it exists (its supplementary files), and
`work/<PMID>.read.json` (rows, indexed from 0). If the reader found no rows, your job is to confirm that: check every
table, the text and the supplement for measured kcat, Km or kcat/Km values; write `"verdicts": []`, and put any you
find in the missed file below. A preview, a missing table or a supplement that is not in the text is not "no values":
say so in `reason_if_empty`. Leave `reason_if_empty` "" when the paper simply reports no measured kcat/Km/kcat-Km.
Output: `work/<PMID>.verify.json`, plus `work/<PMID>.missed.read.json` only for values the reader skipped (below).

Check blind: use only this paper (the texts, the read file, the original file named in `text_source`, page
images of it) and these instructions. Never open database values (anything in `sources/` named after BRENDA, SABIO-RK, SKiD, STRENDA, OED or UniProt kinetics (`sources/uniprot_values.tsv`, `sources/ref/uniprot_kinetics.json.gz`), `sources/db_values.tsv`,
`sources/database_corrections.tsv`, `work/db_unmatched.tsv`, `work/brenda_unmatched.tsv`, `work/dbcheck_*`, `work/old/dbcheck_*`, and what
carries database comparisons: the export `catlog_wide.*`, `work/database_compare.json`, the site builds `site_build/`
(`catlog-enriched*`, `catlog-database-comparison*`, `details-*`) and `tools/site_patches/`), the earlier catalog
(anything in the folder of an original file under realkcat/data except `evidence_assets/`, anything under realkcat/output, `verified_catlog*`, `catlog-table*`,
`catlog-static*`), `human_review/` or the queue notes. CatLog's agreement with the enzyme
databases and with human reviewers is measured on blind reads, and `catlog.py status` lists every agent that looked.

The original PDF/XML is named in `papers.tsv` (`text_source`). When the text layer of a table is garbled
(PDF), re-render the page (`pdftotext -f N -l N -layout`) or render it to an image in /tmp and look at it
before you confirm a value from that table. If the text starts with `GLYPH WARNING`, check every number, ±, unit
prefix (µ vs m) and exponent on the rendered page image (`pdftoppm -r 200 -f N -l N -png`), never on the text layer.

For each row, find the value in the paper yourself (do not trust `quote` or `location`) and check:

0. The text is the paper this id names (expected title: third column of `cut -f1-5 papers.tsv | grep "^<PMID>[[:space:]]"`; a related
   paper from the same group is a wrong paper). If not, reject every row. An id like NP3F9A1C2B is a paper PubMed does
   not index: it is identified by its DOI (column 2) and title; never reject because PubMed has no record of it.
1. The number in `raw_value` is printed in the paper at that location, in full: ±, (u), trailing zeros and
   exponent included. A raw value missing a printed ± is a `fix`.
2. `metric` is right: the column/sentence really is kcat, Km or kcat/Km — not Ki, Kd, Kact, K0.5/S0.5 (Hill),
   a metal half-activation constant, Vmax/Vm in µmol/min/mg, specific activity, a ratio relative to wild type, or a
   bisubstrate kcat/(KmA·KmB) (M^-2 s^-1);
   not a "Km" whose table/paragraph reports a Hill coefficient clearly ≠ 1 (its kcat/Km is then wrong too); not the
   half-saturation of an activator or chemical-rescue agent rather than of a converted substrate; not a partial,
   per-product constant of a branched reaction (`βkcat`, `cin-kcat`, a footnote "kcat = αkcat + βkcat"): only the
   total kcat and total kcat/Km the paper prints are kcat and kcat/Km.
3. `raw_unit` is the unit that applies to that number, including any multiplier in the column header
   or caption. Code converts `raw_value` + `raw_unit` to the stored value: run
   `python3 <folder>/catlog.py show <PMID>` (add ` .missed` for the missed file), where <folder> is the CatLog folder
   your task names
   and check every "stored as" value is what the paper means (kcat s^-1, Km mM, kcat/Km mM^-1 s^-1).
   Watch headers like "kcat/Km × 10^-5" that mean the printed number is already multiplied. Confirm the sign and
   power of any header multiplier on the rendered page image (the text layer can drop a minus or a decimal point).
   Code multiplies by a header multiplier as printed. When the header means the opposite (the column shows the value
   × 10^-3, so the true value is the printed number × 10^3), give the converting spelling in
   `fix.unit_for_conversion` (e.g. `10^3 M-1 s-1`) and check the "stored as" value again. Never rewrite
   `raw_unit`: it stays exactly as printed. If the printed unit is right but does not convert, or converts
   wrongly, give a spelling that converts correctly in `fix.unit_for_conversion` (e.g. `M-1 s-1`,
   `10^5 M-1 s-1`); if you cannot tell what the header means, reject. A kcat/Km ≥5× away from kcat ÷ Km of
   the same row usually means a misread unit, prefix or header multiplier: check all three cells on the page image and
   fix the one that was misread. If all three are printed exactly as read, confirm them: the paper's own inconsistency
   is not a reason to reject (code keeps them and notes the difference). Exception: when the paper itself shows that
   a header's unit is a misprint (the same measurement printed elsewhere in the paper in another unit, or a block of
   rows whose printed kcat/Km closes only in that unit by an exact unit factor while the other rows under the same
   header close as printed), give that unit in `fix.unit_for_conversion` and say where the paper shows
   it (25514023 Table 6 "kcat (min-1)" vs Table 5 and Results in s-1: 11 kcats were stored 60× too low).
   A physically implausible scale (a kcat that would use up the assay's substrate in milliseconds, a kcat/Km above 10^9
   M^-1 s^-1) is by itself no reason to reject or rescale: once the header, its multiplier's direction included, is
   clear, the paper's own numbers decide. A maximal rate the paper prints for the pure enzyme, same substrate and assay
   (Vmax per mg × subunit mass / 60, or Vmax ÷ the Methods' enzyme concentration), that puts every row of the column
   about one unit factor off is the misprint above, for the kcat and for a kcat/Km computed from it (12435510: kcat 3.5
   × 10^4 s^-1 beside its own Vmax of 20 U mg^-1 for a 60 kDa subunit, about 10^3 high), unless the paper's own numbers
   disagree and nothing it prints settles which (25824038: its rate is per minute in Methods, per second in the
   abstract); one that puts a lone cell a power of ten or more off while the other rows agree is a slip: reject that
   cell, even where the ≥5× rule would keep it (21443518: 505215 s^-1 beside its own Vmax of 1065 U mg^-1, which would
   need a 28,000 kDa subunit). Otherwise keep the values as printed (36756200 Tables S4/S5, whose verifier rejected 22
   such values on 2026-10-12, 20 back since 2026-10-31) and add the arithmetic after the reader's `metric_note` in a
   `fix`, worded for the column, not one row (`implausible as printed: at the stated enzyme amount, 1 mM substrate
   would be gone within milliseconds`): nothing else marks it at first.
4. `enzyme`, `organism`, `variant` and `substrate` match that table row / sentence; one left empty that the paper
   makes clear is a `fix` (code rejects a row with an empty enzyme, variant or substrate: 36 Dpo4 rows of 19397282
   had no variant; `wild type` for the unmutated protein). A species the paper gives for the measured enzyme itself,
   however worded (`rat liver X`, the title, the Methods sentence on where the protein or its gene came from), is one
   it makes clear, also with a citation after it; an organism or strain it names only for something else (earlier
   work on another organism's enzyme, a homolog, the cloning or expression host) is not: an empty `organism` or
   `strain` then stays empty, and a filled one is a `fix` to "" (read.md `organism`). A kcat/Km that equals kcat ÷ Km
   does not prove the three values belong together: check that they share the substrate, assay block and fit. Check row/column
   alignment in tables: a value must sit under its own header and on its own variant's line. Watch for
   kcat and Km taken from different blocks (cofactor, metal, substrate or condition), NAD+/NADP+ and
   stereoisomer swaps, and multipliers credited to the wrong column. A kcat/Km is for the substrate whose Km is its
   denominator. One printed kcat must not be copied onto a second varied substrate. In a "respectively" list the n-th
   value belongs to the n-th name: count positions. A synonym (older organism or compound name) is not a mismatch.
   A variant of a directed-evolution round must carry the mutations of the gene that round used as its template too
   (19501264: "further mutations K224Q/L283F in 2nd B10", made from the 1st B6 gene = Q18H/I336F), so a `variant`
   holding only the round's new mutations is a `fix`, not a reject.
5. `construct` names any truncation/domain/fusion or non-recombinant preparation (commercial, tissue-purified) the
   paper states for the measured protein (a missed one is a `fix`); an allele, isozyme or paralog (β2β2, Form II,
   CMY-2) is the enzyme's identity: its name belongs in `enzyme` and `variant` is `wild type`; `metric_note` holds value-specific qualifiers (apparent, Hill fit) and `conditions` the shared assay text.
6. `pH`, `temperature_C` and `conditions` match the enzyme-reaction step that produced this value — not a
   colour-development/stop step, a screening assay, another substrate's footnoted pH, an activity-profile optimum, or
   a number put on "room temperature" (that is null). A coupled-assay reagent in
   `cosubstrate` is a `fix` (move it to `conditions`).
7. The value was measured in this paper: not "taken from", "previously reported", a cited row, or a
   caption/footnote crediting another source. A footnote marker on a column header covers the whole column.
   In a mutant-vs-wild-type table whose caption cites an earlier paper of the same group for the substrate panel or
   the method, the wild-type/reference column may be that paper's numbers carried over silently while only the mutant
   column is new: if its text is on disk (`texts/<PMID>.txt`), compare the cells and reject a column identical to that
   paper's table (PMID 12591933 Table II against 11694539 Table III, audit 2026-10-14).
   A correction notice (corrigendum, erratum, "Correction to ..."): only the cells it changes can be its own
   (read.md Rules), and each still passes every other check. Compare each row with the cell of the article it
   corrects when that text is on disk (its PMID: `cut -f1-3 papers.tsv | grep -i "<DOI>"`) and reject a cell the
   notice prints again unchanged (same value, ± and unit), as that article's value; reject a value the notice prints
   as the original or wrong one, and a changed cell of a row the notice or the article credits to other work. When
   neither text holds the table, go by the notice's own words on which cells changed; if it does not say, confirm the
   cells (the check run once the article is in the catalog removes unchanged ones). If the notice corrects any kcat,
   Km or kcat/Km, write `"corrects"` (the corrected article's PMID as digits, or its DOI) at the top level of your
   file when the read file lacks it or names another article than the notice's own citation; code takes both.
8. The row is not a duplicate of another row in the file (same variant, substrate, metric, conditions).
9. A row with `censored` set (read.md "Censored values": `<`, `>` or `not_detected`) is checked like any value: the
   bound or marker is printed at that location for this enzyme, variant, substrate and metric, `raw_value` is the
   printed cell or words with its sign, and the kind matches it (`<` for "< 0.01", `not_detected` for "ND"). A
   `not_detected` marker must be one the paper defines as not detected, not measurable, below detection or no
   activity: a marker it defines as not determined, not tested or not done, or never defines, is a `reject`. So is a
   "not detected" row for a constant the paper could not determine although the enzyme was active (saturation not
   reached, a very high Km, nonsaturable or sigmoidal kinetics, kcat/Km only from the slope): read the footnote's reason;
   a bound the paper prints for that constant (`Km ≫ 15 mM`) is a `fix` to that bound (`censored` `>`). A row the
   reader left uncensored whose cell is a bound or marker is a `fix` of `censored`; a censored row whose cell is an
   ordinary number is a `fix` (`censored` ""). A `limit` the paper does not print for this value, or one that bounds another quantity (a rate of a
   different assay, a specific activity), is a `fix` to "".
   An 'ND' carries no number, so for a censored row also copy its `variant` into your verdict (code checks it).
10. `product`, where a row has one (read.md): its `product_quote` must say that this enzyme makes it from this substrate
   (a method that measures its formation counts, unless a coupling enzyme makes it; a mutant's row, that mutant). If it
   does not, `fix` both fields to "" in every row that carries this product. Never reject a value over its product; an empty one needs nothing from you.

Verdicts:
- `confirm`: everything checks out.
- `fix`: one or more fields are wrong but the paper clearly shows the right value; give only the corrected
  fields in `fix` (same field names as the row). If you change the number, also give the new `quote`.
- `reject`: the value is not in the paper, is not a measured kcat/Km/kcat/Km, is from another source, or
  its enzyme, variant or substrate cannot be pinned down.

If the extractor skipped measured kcat, Km or kcat/Km values that you are sure of, censored ones included (a bound or
a defined "not detected"), write them to
`work/<PMID>.missed.read.json` in the same format as the read file (`{"pmid", "doi", "title", "model", "note", "rows"}`).
A separate checker verifies them. Do not include them in your verdicts.

```json
{"pmid": "", "model": "", "verdicts": [{"i": 0, "metric": "<the row's metric>", "raw_value": "<the row's raw_value>",
   "verdict": "confirm|fix|reject", "reason": "one line", "on_page_image": false, "fix": {}}],
 "missed_count": 0, "reason_if_empty": ""}
```

`model`: your own exact model ID, copied from your system prompt where it says which model you are (the ID, not
the family name); "" if it states none, never a guess. Write it in the missed file too (you are its reader). Code
stamps it on every row you checked, so the catalog records which model verified each value.

Set `on_page_image` true only when you read that cell on the rendered page image because the text layer cannot be
trusted for it (a scan's OCR, interleaved columns, a mangled table). Code then keeps a confirmed row whose quote it
cannot find in the text layer and flags it, instead of rejecting it. Never set it for a value you checked in the text.
A cell whose digits a scan's OCR split or misread (`2.1 1` for 2.11, `1 .l` for 1.1, `2.OkO.8` for 2.0 ± 0.8) is not
checked in the text: confirm it on the page image and set `on_page_image` true (PMID 10021417 lost 5 confirmed values).

Give one verdict for every row index, and copy that row's `metric` and `raw_value` into it exactly (code refuses a
verdict that names a different row). Keep reasons to one line with the location you checked.
