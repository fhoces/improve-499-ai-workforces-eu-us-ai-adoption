# Improvement report: AI adoption by sector in the US (Figure 3), rebuilt from the Census Bureau's ABS table

| | |
|---|---|
| Study | The Impact of Artificial Intelligence on the Future of Workforces in the European Union and the United States of America |
| Authors | Council of Economic Advisers and European Commission, 2022 |
| Version used | Report of 5 December 2022, https://bidenwhitehouse.archives.gov/wp-content/uploads/2022/12/TTC-EC-CEA-AI-Report-12052022-1.pdf |
| Census score before | 1 of 6: method described in broad terms; no code or data published |
| Census score after | 6 of 6: all 38 bars match from the agency's own "Total use" row, which is the measure fixed before the run as the agency publishes it; the row was found after the first run, and the project lead ruled on 29 December 2026 that it counts (see section 4); mark "our code, from the agency's public table; row found after the first run" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 4.54 dollars at API list prices: 2.37 for the searches, the code and its checks and 2.17 for the second check and this repository |

## 1. Summary
The report's own number on AI is Figure 3, the percent of US firms and of workers with "some AI adoption" in 19 sectors, from the Annual Business Survey (ABS) 2019 and "CEA calculations"; the report defines neither the measure nor the steps, and prints no value. This repository rebuilds all 38 bars from the Census Bureau's public ABS technology table and compares them with the bars read by pixel from the drawing. Under the reading fixed in advance (low, moderate or high use, summed from the published percents), 27 bars match, 1 misses and 10 cannot be computed because the agency withholds one of their cells; the agency's own "Total use" row of the same table, which is the same measure with the withheld cells included, matches all 38 bars. That row was found after the first run. A second check confirmed that it is the frozen measure itself, and the project lead ruled that it decides the level: 6 of 6.

## 2. What the authors published
The report only. It names the source (ABS 2019) and links the Census Bureau's ABS tables page. No code, no extract, no values of the figure. Searched on 29 December 2026: GitHub repositories by title and by subject (no result), DataCite by the census project's search (no candidate). Earlier searches by the census project (18 and 20 November 2026): the hosting page, the European Commission edition of the report, GitHub, Zenodo, OSF, Harvard Dataverse and Hugging Face, all without materials.

## 3. What was improved
- `code/build_fig3.py` computes each bar from the agency's table AB1800TCB01A: the AI rows of the question on extent of technology use, United States, data year 2018, 19 two-digit NAICS sectors. Firms: percent of employer firms with low, moderate or high use. Workers: percent of employees at those firms. It also writes the diagnostic readings named before the run (with "tested", moderate and high only, other denominators) and the agency's "Total use" row.
- `test/read_figure.py` reads the 38 bars from the image embedded in the report (PDF page 12) by pixel scale; its readings, frozen before any value of the table was seen, are in `test/figure3_read.tsv`.
- `test/check_fig3.py` compares each bar with its reading by the frozen rule and writes `out/checks.txt`.
- `code/run_all.py` runs everything, including three planted errors that must fail.

## 4. How it was checked
- Match rule, fixed before any value: each bar within 4 percent of its reading or within the reading error of 0.10 point, whichever is larger; the figure matches only if all 38 bars match.
- Primary reading (low + moderate + high, sum of the published percents; a bar with a withheld cell is not computable): 27 of 38 bars match; 1 misses (accommodation and food services, firms: 1.9 against 2.02 read, because the three parts are each rounded to one decimal); 10 are not computable (both bars of agriculture, arts and entertainment, other services, utilities and educational services, where the agency withholds the "high use" or "moderate use" cell).
- The agency's "Total use" row (seen after the first run; it decides the level, see the last point): 38 of 38 bars match, the largest gap 0.03 point. That row is the same measure: where no cell is withheld it equals the sum of the three use rows within 2 firms and 1 employee in all 14 sectors, and where a cell is withheld the difference falls inside the size range the agency prints for the withheld employee count in all 5 sectors. Every published percent equals the count over "Total Reporting" within 0.05 point.
- Other readings named in advance do not match: adding "tested" (2 of 38), moderate and high only (0 of 38), counts over answers less "don't know" (3 of 38). Counts over all six answers give the same base as the published percents (28 match, 10 not computable).
- Side checks from the report's text (page 11), under both readings: the firm bars rise in the figure's order, up to ties within the reading error of 0.10 point (under "Total use" the order holds with no tolerance, finance and management tied at 4.5 as in the drawing; under the summed parts mining, 2.0, stands above accommodation and food services, 1.9, which the drawing places after it); information, professional services, management and finance have the four highest firm shares; retail trade, transportation and utilities have worker shares above the all-sector share (12.4 percent from the summed parts, 12.5 from "Total use"). All passed.
- Planted errors: "tested" in place of "high use" (9 bars match), payroll in place of employees (13), finance and real estate codes swapped (23): all caught. The figure reader gives the same readings again from the PDF. A run from a clean copy gives identical outputs.
- Level: by the rule fixed in advance the summed parts decide, and they leave 10 bars uncomputable, which would give 4 of 6. The agency's "Total use" row, found after the first run, is the frozen measure itself (same categories, same base), and all 38 bars match from it. On 29 December 2026 the project lead ruled that this row decides the level: 6 of 6.

## 5. What it does not do
It does not rebuild the report's other numbers: the shares quoted from Acemoglu et al. (2022) and McElheran et al. (2022), the European figures from Eurostat, the reasons for adoption (page 12), or the warehousing series of Figures 4 and 5. It does not use the ABS microdata. The bar values used as targets are read from a drawing, not printed.

## 6. Choices the paper does not state
Which table and data year; which rows count as AI; what "some AI adoption" means; the denominator; how workers are counted; how withheld cells are treated; the sector list. Each is in `out/choices.tsv`, with the alternatives tried. The measure chosen in advance follows the report's own sentences on the same survey (page 11: firms that "used AI as part of their processes and methods", workers "employed at firms that utilized AI").

## 7. How to get the data
The U.S. Census Bureau, Annual Business Survey, Technology Characteristics of Businesses, table AB1800TCB01A (data year 2018, the 2019 survey), public and free: https://www2.census.gov/programs-surveys/abs/data/2018/AB1800TCB01A.zip (936 KB). The same table is in the Census API (dataset 2018/abstcb), which on 29 December 2026 asked for a key on every data query, so the file was used. Note: the methodology note in the same folder describes the 2018 survey (reference year 2017), while the table's YEAR column, and the API, give reference year 2018. The report's PDF is at the address in the table above.

## 8. How to run it
From the folder `improved/`, with Python 3, pandas, numpy and PyMuPDF (the last only to read the figure again): `python3 code/run_all.py <folder holding AB1800TCB01A.zip> [--pdf <the report's PDF>] [--out <folder>]`. Results go to `out/` unless `--out` is given.

## 9. Files
- `code/`: `build_fig3.py`, `run_all.py`.
- `test/`: `read_figure.py`, `figure3_read.tsv` (bars read from the drawing), `check_fig3.py`.
- `inputs/`: `SOURCES.tsv` with addresses, dates and checksums; the agency's table and its metadata are not held here and come from the addresses listed.
- `out/`: `fig3_primary.tsv`, `fig3_diagnostics.tsv`, `total.tsv`, `checks.txt`, `choices.tsv`, `flags_used.tsv` (withheld cells met), `figure_read.tsv` (a copy of the readings).
- `log/frozen.txt`: the choices and the match rule, fixed before any value was computed, with a dated addition after the first run. `log/datacite.tsv`: the DataCite search.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 6 of 6, does not change.
