# Code for counting AI-related job postings (Squicciarini and Nachtigall, 2021)

What this code does, how it was checked and what it does not do: see [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/`: `run_all.py` runs the chain; `keywords.py` reads Table C.1 of Baruffaldi et al. (2020); `clean.py` cleans skill names and keywords;
  `count.py` applies the rule and counts by year; `settings.json` holds every open choice with its page in the paper.
- `test/`: `make_fake.py` writes made-up files and their truth; `match_test.py` tests how a keyword meets a skill name; `run_tests.py` runs all checks.
- `out/`: `checks.txt` (each check with its pair of values), `choices.tsv` (every choice with its page).
- `log/frozen.txt`: the note written before any code.
- `inputs/SOURCES.tsv`: each input and where to get it.
