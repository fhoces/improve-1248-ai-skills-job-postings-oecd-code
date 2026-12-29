"""All tests:  python3 test/run_tests.py <baruffaldi2020.pdf> [--out <checks file>]

1. The reader of Table C.1 against the text of the same pages read another way.
2. Made-up files (two seeds): every count by year equals the planted truth, under the default rule and two switches.
3. Nine planted errors, each in a copy of the code: each must make a check fail (P7 to P9 and test/match_test.py added at the second check).
4. Clear stops: a missing column, a missing PDF.
Made-up data never give a number of the paper. No printed number of the paper is used here.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINES = []


def check(name, a, b):
    ok = a == b
    LINES.append(f"{'PASSED' if ok else 'FAILED'}\t{name}\t{a}\t{b}")
    return ok


def run(code_dir, inputs, settings, out):
    r = subprocess.run([sys.executable, "-I", os.path.join(code_dir, "run_all.py"), inputs, "--out", out, "--settings", settings],
                       capture_output=True, text=True)
    return r


def compare(out, truth, which):
    c = pd.read_csv(os.path.join(out, "counts.tsv"), sep="\t")
    got = {
        "total": dict(zip(c["year"].astype(str), c["total_postings"])),
        "one_keyword": dict(zip(c["year"].astype(str), c["one_keyword_or_more"])),
        which: dict(zip(c["year"].astype(str), c["ai_related"])),
    }
    return all(got[k] == truth[k] for k in ("total", "one_keyword", which)), got


def reader_test(pdf):
    sys.path.insert(0, os.path.join(HERE, "code"))
    import fitz
    from keywords import read_c1
    kw = read_c1(pdf, [66, 67], "Annex Table C.1. List of AI-related keywords")
    doc = fitz.open(pdf)
    text = doc[65].get_text() + doc[66].get_text()
    body = text.split("Annex Table C.1. List of AI-related keywords", 1)[1].split("Note: When accounting", 1)[0]
    lines = [ln.strip() for ln in body.splitlines() if ln.strip() and "IDENTIFYING AND MEASURING" not in ln
             and not re.fullmatch(r"\d+ \|.*|\d+", ln.strip())]
    check("Table C.1: keywords read from cells = text lines of the table", len(kw), len(lines))
    check("Table C.1: same set of keywords both ways (no list printed here)",
          sorted(" ".join(k.split()) for k in kw["keyword"]) == sorted(" ".join(k.split()) for k in lines), True)
    g = dict(zip(kw["keyword"], kw["group"]))
    check("Table C.1: 'fuzzy c' and 'fuzzy logic' in one group (example of page 27 of the paper)", g["fuzzy c"] == g["fuzzy logic"], True)
    check("Table C.1: 'fuzzy c' and 'adaboost' in two groups", g["fuzzy c"] != g["adaboost"], True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--out", default=os.path.join(HERE, "out", "checks.txt"))
    a = ap.parse_args()
    pdf = os.path.abspath(a.pdf)
    reader_test(pdf)
    code = os.path.join(HERE, "code")
    mtest = os.path.join(HERE, "test", "match_test.py")
    r = subprocess.run([sys.executable, "-I", mtest, code, pdf], capture_output=True, text=True)
    for ln in r.stdout.splitlines():
        LINES.append(ln)
    base = json.load(open(os.path.join(code, "settings.json")))
    tmp = tempfile.mkdtemp(prefix="t1248-")
    try:
        variants = {"default": {}, "software_cap_none": {"software_cap": None}, "two_distinct_false": {"two_distinct_skills": False}}
        fakes = {}
        for seed in (1248, 7):
            fk = os.path.join(tmp, f"fake{seed}")
            subprocess.run([sys.executable, "-I", os.path.join(HERE, "test", "make_fake.py"), pdf, fk, "--seed", str(seed)],
                           check=True, capture_output=True)
            fakes[seed] = fk
            truth = json.load(open(os.path.join(fk, "truth.json")))
            for v, change in variants.items():
                stf = os.path.join(tmp, f"settings-{v}.json")
                json.dump({**base, **change}, open(stf, "w"))
                out = os.path.join(tmp, f"out-{seed}-{v}")
                r = run(code, fk, stf, out)
                if r.returncode:
                    check(f"seed {seed}, {v}: run", r.stderr[-300:], "")
                    continue
                ok, got = compare(out, truth, v)
                for k in ("total", "one_keyword", v):
                    check(f"seed {seed}, {v}: {k} by year", list(got[k].values()), list(truth[k].values()))

        planted = {
            "P1 rule weakened to one keyword": ("count.py", "flags[jid] = is_ai(list(g), soft, st)", "flags[jid] = True"),
            "P2 software cap removed": ("count.py", "(soft[g1] + soft[g2]) <= cap", "(soft[g1] + soft[g2]) <= cap + 1"),
            "P3 parentheses kept": ("clean.py", 'if st["drop_parentheses"]:', "if False:"),
            "P4 repeated postings counted twice": ("count.py", "p = p[~dup]", "p = p"),
            "P5 spelling rule off": ("clean.py", "words = [_spell(w) for w in words]", "words = words"),
            "P6 stand-alone abbreviations not expanded": ("clean.py", "    if amap:\n", "    if False:\n"),
            "P7 substring match in place of whole words": ("count.py", 'if f" {k} " in padded}', "if k in padded}"),
            "P8 exact match in place of a phrase": ("count.py", 'if f" {k} " in padded}', "if k == c}"),
            "P9 accents kept": ("clean.py", "if not unicodedata.combining(ch)", "if True"),
        }
        fk = fakes[1248]
        truth = json.load(open(os.path.join(fk, "truth.json")))
        stf = os.path.join(tmp, "settings-default.json")
        for name, (f, old, new) in planted.items():
            cd = os.path.join(tmp, "code-" + name[:2])
            shutil.copytree(code, cd)
            s = open(os.path.join(cd, f)).read()
            if s.count(old) != 1:
                check(f"{name}: the line to change exists once", s.count(old), 1)
                continue
            open(os.path.join(cd, f), "w").write(s.replace(old, new))
            out = os.path.join(tmp, "out-" + name[:2])
            r = run(cd, fk, stf, out)
            m = subprocess.run([sys.executable, "-I", mtest, cd, pdf], capture_output=True, text=True)
            caught = bool(r.returncode) or not compare(out, truth, "default")[0] or m.returncode != 0
            check(f"{name}: caught by the checks", caught, True)

        bad = os.path.join(tmp, "badcols")
        shutil.copytree(fk, bad, symlinks=True)
        f0 = sorted(os.listdir(os.path.join(bad, "skills")))[0]
        t = pd.read_csv(os.path.join(bad, "skills", f0), sep="\t", dtype=str).rename(columns={"Skill": "SkillName"})
        t.to_csv(os.path.join(bad, "skills", f0), sep="\t", index=False)
        r = run(code, bad, stf, os.path.join(tmp, "out-bad"))
        check("stop on a missing column", r.returncode != 0 and "STOP" in r.stderr + r.stdout, True)
        os.remove(os.path.join(bad, "baruffaldi2020.pdf"))
        r = run(code, bad, stf, os.path.join(tmp, "out-bad2"))
        check("stop on a missing PDF", r.returncode != 0 and "STOP" in r.stderr + r.stdout, True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w") as f:
        f.write("result\tcheck\tours\texpected\n" + "\n".join(LINES) + "\n")
    n_bad = sum(1 for ln in LINES if ln.startswith("FAILED"))
    print("\n".join(ln[:200] for ln in LINES))
    print(f"{len(LINES) - n_bad} passed, {n_bad} failed")
    sys.exit(1 if n_bad else 0)


if __name__ == "__main__":
    main()
