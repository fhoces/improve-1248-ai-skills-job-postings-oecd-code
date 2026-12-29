# Improvement of "Demand for AI skills in jobs: Evidence from online job postings" (Squicciarini and Nachtigall)

OECD Science, Technology and Industry Working Paper 2021/03, https://doi.org/10.1787/3ed32d94-en.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that flags job postings as asking for AI skills by the paper's rule (two keywords of two different groups, at most one of
them software) and counts them by year, with tests on made-up files. It has never run on the authors' data. Everything is in `improved/`. It holds
none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://doi.org/10.1787/3ed32d94-en. The authors published no code and no data for it. Section 2 of the report lists the places
  searched.
- **The keywords and their groups**: Annex Table C.1 of Baruffaldi et al. (2020), "Identifying and measuring developments in artificial
  intelligence: Making the impossible possible", OECD Science, Technology and Industry Working Paper 2020/05, https://doi.org/10.1787/5f65ff7e-en
  (free). Save the PDF as `baruffaldi2020.pdf`; the code reads the table from it. The OECD site refuses scripts: save it through a browser. The
  hash of the copy used is in `improved/inputs/SOURCES.tsv`.
- **The job postings**: Burning Glass Technologies (now Lightcast), sold under licence; the paper used the delivery of February 2019.
- **The AI software list** of the UK Department for Business, Energy and Industrial Strategy (BEIS): supplied to the authors, not printed.

## Running

Python 3 with pandas and PyMuPDF. From `improved/`:

    python3 test/run_tests.py <path to baruffaldi2020.pdf>   # all checks on made-up files, about one minute
    python3 code/run_all.py <inputs folder>                   # the counts, once the vendor's files are in the inputs folder

The layout of the inputs folder is in section 7 of the report and in `improved/code/settings.json`.
