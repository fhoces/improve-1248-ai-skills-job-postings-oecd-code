"""How a keyword meets a skill name (added at the second check, 28 December 2026).

    python3 test/match_test.py <code folder> <baruffaldi2020.pdf>      exit 0 when every case holds

The made-up postings plant each keyword alone as a skill name, so they cannot tell a whole-word phrase match from an exact
match or a substring match, and they hold no keyword with an accent. These cases can. Skill names are made up.
"""
import json
import os
import sys

code, pdf = sys.argv[1], sys.argv[2]
sys.path.insert(0, code)
from count import match_table  # noqa: E402
from keywords import read_c1  # noqa: E402

st = json.load(open(os.path.join(code, "settings.json")))
kw = read_c1(pdf, [66, 67], "Annex Table C.1. List of AI-related keywords")
grp = dict(zip(kw["keyword"], kw["group"]))
nb = [k for k in grp if k.lower().startswith("na") and k.lower().endswith("bayes classifier") and not k.isascii()]
assert len(nb) == 1, "Table C.1 should print one naive Bayes classifier keyword with an accent"
cases = [
    ("Deep Learning Frameworks", {grp["deep learning"]}, "a keyword inside a longer skill name (phrase, not exact)"),
    ("Robotics", set(), "'robot' is not a whole word of 'robotics' (phrase, not substring)"),
    ("Naive Bayes Classifier", {grp[nb[0]]}, "accent of 'naïve' in Table C.1"),
    ("Fuzzy Logic Controllers", {grp["fuzzy logic"]}, "plural and a longer name"),
]
mt = match_table([c[0] for c in cases], kw, st, {})
bad = 0
for name, want, why in cases:
    got = set(mt[name][1])
    ok = got == want
    bad += not ok
    print(f"{'PASSED' if ok else 'FAILED'}\tmatch: {name} ({why})\t{len(got)} group(s)\t{len(want)} group(s)")
sys.exit(1 if bad else 0)
