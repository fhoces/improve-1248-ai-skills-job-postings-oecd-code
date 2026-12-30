# Improvement report: code for counting AI-related job postings, from the rule of the paper

| | |
|---|---|
| Study | Demand for AI skills in jobs: Evidence from online job postings |
| Authors | Mariagrazia Squicciarini and Heike Nachtigall, 2021 |
| Version used | OECD Science, Technology and Industry Working Paper 2021/03, https://doi.org/10.1787/3ed32d94-en |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: the code now exists; it cannot run on the authors' data, which a data vendor sells; mark "our code, never run on the authors' data" |
| Date | 28 December 2026 |
| Done by | Opus 5.5 (search, code and tests; a second check by a new agent), under the census project's improvement protocol |
| Cost | 5.87 dollars at API list prices: 3.20 for the searches, the code and its checks and 2.67 for the second check and this repository |

## 1. Summary
The paper counts job postings that ask for AI skills in four countries from 2012 to 2018, and its first finding is almost 150 thousand such postings in the United States in 2018 (149,809 in Table A.1). The postings belong to a data vendor, and the authors published no code. This improvement adds Python code, written from the paper, that applies the paper's rule to the vendor's files and counts postings by year. It also finds that the keywords and their groups, which the census entry lists as unprinted, are printed in the source the paper cites (Baruffaldi et al. 2020, Annex Table C.1), so the code reads them from that paper. Only the list of AI software, from the UK Department for Business, Energy and Industrial Strategy (BEIS), is not printed. **The code has no result: it has never been run on the vendor's data, and the made-up files it was tested on give no number of the paper.** The score moves from 2 to 3 because the code now exists, and for no other reason.

## 2. What the authors published
The paper and nothing else. No code, no data, no keyword file. Places searched for materials published since the census score, on 28 December 2026: GitHub (two searches, by title and by author with "AI job postings"), nothing; the DataCite index (which covers openICPSR, Harvard Dataverse, ICPSR, Zenodo, Dryad, Mendeley Data and figshare), nothing. The census intake of 22 December 2026 had searched Zenodo, OSF, Hugging Face datasets, the RePEc page of the paper, the OECD.AI project page and two web searches, with nothing found. The OECD page of the paper refuses automated requests and was not tried again.

## 3. What was improved
Four modules and a runner, in `improved/code/`.
- `keywords.py` reads Annex Table C.1 of Baruffaldi et al. (2020) from the OECD PDF: 214 keywords in 168 cells, one group per cell, with the italics kept as a flag. Footnote 17 of the paper sends the reader to that paper for the keywords. The note under Table C.1 says that "only keywords belonging to different groups are considered", and the paper's own example of a group ("fuzzy c" and "fuzzy logic", page 27) is one cell of that table. A file of the user adds the AI software list and the six keywords that footnote 18 names, with their groups.
- `clean.py` cleans skill names and keywords alike, as pages 21, 22 and 26 and the Annex (page 61) describe: abbreviations found in the data as "Full Expression (ABBR)" replace the stand-alone "ABBR"; text in parentheses is dropped, which also drops the vendor's added "(Machine Learning)"; punctuation goes; plural endings and British and American spellings are made one form.
- `count.py` reads the vendor's posting and skill files of one country in chunks, matches keywords as whole-word phrases inside the cleaned skill names, and flags a posting as AI-related when two different skills hold keywords of two different groups and at most one of the two is software (pages 16, 17 and 27). It counts, by year, all postings, postings with at least one AI keyword (the second column of Table A.2) and AI-related postings (Tables A.1 and A.2).
- `run_all.py` runs the whole chain and writes `counts.tsv` and a list of what each step dropped.
- `settings.json` holds every choice of section 6, each with its page in the paper.
The reading of the vendor's files (one row per posting, one row per posting and skill, in yearly files) follows the public improvement of another study of the census, "The demand for AI skills in the labor market" (Alekseeva and others, 2021), repository improve-349-demand-ai-skills-code. The cleaning and the rule are new.

## 4. How it was checked
All checks are in `improved/test/` and ran by one command (`run_tests.py`), 38 of 38 passed, written to `improved/out/checks.txt`. They were run again from a clean copy, with the same result.
- The reader of Table C.1 against the text of the same two pages read another way: the same 214 keywords; "fuzzy c" and "fuzzy logic" in one group; "fuzzy c" and "adaboost" in two.
- Made-up files in the vendor's layout, for 2012 to 2019, two random seeds, about 36 thousand postings each. Each posting is planted from a known type: no AI skill; one; two of one group; two of two groups; one plus a software keyword; two software keywords only; one with the vendor's "(Machine Learning)"; a single skill naming two keywords; a stand-alone abbreviation; an American spelling. The files also hold postings delivered twice, blank dates, postings of January 2019, and skill rows of postings that are not in the posting files. Every count by year equals the count that follows from the planted types, under the default rule and under two switches (two software groups allowed; one skill naming two groups allowed).
- Nine planted errors, each in a copy of the code, and each caught: the rule weakened to one keyword; the software limit removed; text in parentheses kept; repeated postings counted twice; the spelling rule off; abbreviations not expanded; a substring match in place of whole words; an exact match in place of a phrase; accents kept.
- Four made-up skill names test how a keyword meets a skill name (`match_test.py`): a keyword inside a longer name, "Robotics" against the keyword "robot", "Naive Bayes Classifier" against the keyword printed with an accent, and a plural. The made-up postings alone could not tell these apart.
- Clear stops when a column named in the settings is missing and when the PDF is missing.
The tests found one error of the code itself before it was finished: the spelling rule ran before the plural rule, so "Cognitive Modellings" did not match "cognitive modelling". The order was changed.
A second check by a new agent wrote its own count from the paper and the note written before the code, and got the same counts on the made-up files in every year and under both switches. It found one error: Table C.1 prints two keywords with "naïve", and the cleaning kept the accent, so a skill written "Naive Bayes Classifier" matched nothing. Accents are now dropped on both sides. The counts on the made-up files did not move, because they hold no keyword with an accent. The second check also found that the made-up postings could not tell a whole-word match from an exact or a substring match, and added the four cases and three planted errors above.
No check compares a result with the paper: made-up data cannot.

## 5. What it does not do
It gives no count of AI-related postings. It has never run on the vendor's data, and it does not reproduce the 149,809 postings of Table A.1. It does not hold the AI software list of UK BEIS, which the paper does not print: without it the code counts with the keywords of Table C.1 only, and says so. It assumes that the groups of the paper are the cells of Baruffaldi Table C.1; the paper says the groups come from "expert opinion". Two examples of the paper fit this reading: "fuzzy c" and "fuzzy logic" (page 27), and "neural networks" and "convolutional neural networks", which count as one keyword (endnote 2); each pair is one cell of the table. Page 26 also names "robotics" and "Bayes" as examples of keywords. Neither is a keyword of Table C.1, and a whole-word match does not reach them from "robot" or "naïve bayes classifier". So either the authors' list held keywords that the table does not print, or their matching was looser than whole words. The code cannot tell which. It does not rebuild the counts by occupation or sector, the imputation of sectors, the burst analysis, or the harmonisation of software names across countries (pages 21 and 22), which matter for Singapore and for the skill rankings rather than for the US count.

## 6. Choices the paper does not state
Each choice is a named switch in `improved/code/settings.json`, and `improved/out/choices.tsv` lists each with its page.
- The groups: one per cell of Baruffaldi Table C.1 (alternative: every keyword its own group).
- At most one of the two keywords may be software (pages 16 and 17); page 27 can be read more loosely, and a switch allows two software keywords.
- The two keywords must come from two different skills of the posting (pages 16 and 17, "two AI-related skills"); page 27 speaks of "two keywords", and a switch allows one skill name that holds both.
- A keyword matches when it appears as a whole-word phrase in the cleaned skill name (alternative: exact match). The paper does not say; see section 5 on "robotics".
- Plural endings dropped, and British and American spellings made one, on both sides (page 26, "lemmatised").
- Keywords in italics in Table C.1 are kept: the note under that table limits italics to the patent search.
- A posting id that appears twice counts once. The paper states no rule on repeated postings.
- Postings without a valid date, and skill rows of postings that are not in the posting files, are dropped and counted.
- No weights (page 20). One country per run. Years 2012 to 2018, by the posting date.

## 7. How to get the data
- **Baruffaldi et al. (2020)**, "Identifying and measuring developments in artificial intelligence: Making the impossible possible", OECD Science, Technology and Industry Working Paper 2020/05, https://doi.org/10.1787/5f65ff7e-en, free. Save the PDF as `baruffaldi2020.pdf` in the inputs folder. The copy used here has sha256 1d4d995d379eaeb62a2fbe97027c096474451cd7bbb2895c241e6c904d35ab26. The OECD site refuses scripts, so it was saved through a browser.
- **The job postings**: Burning Glass Technologies, now Lightcast, sold under licence. The paper used the delivery of February 2019. The code needs the posting files (posting id and date) and the skill files (posting id and skill name) of one country. The paper names no columns: set those of your delivery in `settings.json`. Not obtained here.
- **The AI software list**: supplied by UK BEIS to the authors, not printed. A user who has it writes `extra_keywords.tsv` (columns keyword, group, software), with the six keywords of footnote 18 of the paper. Not obtained here.
- **Table A.3 of the paper** (page 59), optional: the abbreviations the authors replaced by hand, typed into `abbreviations.tsv` (columns abbreviation, full).
The repository holds no data.

## 8. How to run it
Python 3.11 with pandas 2 and PyMuPDF 1.27. From the folder `improved/`:

    python3 test/run_tests.py <path to baruffaldi2020.pdf>     # all checks, about one minute
    python3 code/run_all.py <inputs folder>                     # the counts, once the inputs exist

## 9. Files
- `improved/code/`: `run_all.py`, `keywords.py`, `clean.py`, `count.py`, `settings.json`.
- `improved/test/`: `make_fake.py` (the made-up files and their truth), `match_test.py` (how a keyword meets a skill name), `run_tests.py` (all checks).
- `improved/inputs/SOURCES.tsv`: each input, where to get it, and the hash of the PDF used.
- `improved/out/`: `checks.txt` (each check with its pair of values), `choices.tsv` (every choice with its page).
- `improved/log/frozen.txt`: the note written before any code, with what was decided and why.
- There is no `original/` folder: the authors published nothing.
