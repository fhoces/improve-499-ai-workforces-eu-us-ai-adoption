# Improvement of "The Impact of Artificial Intelligence on the Future of Workforces in the European Union and the United States of America" (Council of Economic Advisers and European Commission, 2022)

Report of 5 December 2022, https://bidenwhitehouse.archives.gov/wp-content/uploads/2022/12/TTC-EC-CEA-AI-Report-12052022-1.pdf

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written by the
census project, that rebuilds the 38 bars of Figure 3 of the report (percent of US firms and of workers with some AI adoption, by sector)
from the Census Bureau's public Annual Business Survey table, with checks and planted errors. Everything is in `improved/`. It holds none of
the authors' materials and no input data.

## Where to get the original materials

- **The report**: the address above. The authors published no code and no values of the figure. Section 2 of the report in this repository
  lists the places searched.
- **The agency's table**: U.S. Census Bureau, Annual Business Survey, Technology Characteristics of Businesses, table AB1800TCB01A (data
  year 2018, the 2019 survey), https://www2.census.gov/programs-surveys/abs/data/2018/AB1800TCB01A.zip

Checksums are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3 with pandas and numpy; PyMuPDF only to read the bars of the figure again from the report's PDF. From `improved/`, with the
agency's zip in a folder `<data>`:

    python3 code/run_all.py <data> --pdf <the report's PDF> --out out

It writes the bars, the diagnostics and `out/checks.txt` (match of each bar, side checks, planted errors).
