"""Made-up files in the layout of the vendor's delivery, for testing. Never real data, and no count of the paper.

    python3 test/make_fake.py <baruffaldi2020.pdf> <out folder> [--seed 1248] [--scale 1.0]

Writes <out>/postings/Main_<year>.txt, <out>/skills/Skills_<year>.txt (tab-separated, one skill per row, blanks where the vendor
leaves them), <out>/extra_keywords.tsv (made-up software names standing in for the unprinted BEIS list), a link to the PDF,
and <out>/truth.json: counts by year that follow from what was planted in each posting, under three readings of the rule.
The truth does not use the code's matcher: each posting is planted from a known type.
"""
import argparse
import json
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "code"))
from keywords import read_c1  # noqa: E402

YEARS = list(range(2012, 2019))
SOFTWARE = [("Neurostack", "S1"), ("Neurostack Pro", "S1"), ("Deepforge", "S2"), ("Learnkit", "S3"), ("Tensorbox", "S4"),
            ("Graphmind", "S5"), ("Pyflux", "S6")]
OTHER = ["Customer Service", "Microsoft Excel", "Sales", "Scheduling", "Budgeting", "Teamwork / Collaboration",
         "Structured Query Language (SQL)", "SQL", "Python", "Java", "Project Management", "Network Engineering",
         "Machine Operation", "Learning Management Systems", "Statistics", "Data Analysis", "Communication Skills",
         "Problem Solving", "Quality Assurance and Control", "Amazon Web Services (AWS)", "AWS", "Linux", "Writing",
         "Supervisory Skills", "Recognition Programs", "Decision Making", "Text Editing", "Clustering Software Administration"]


def gnorm(x):
    x = re.sub(r"\([^)]*\)", " ", x.lower())
    return " ".join(w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")) else w
                    for w in re.sub(r"[^a-z0-9]+", " ", x).split())


def american(k):
    k = re.sub(r"isation", "ization", k)
    k = re.sub(r"ise\b", "ize", k)
    return re.sub(r"elling\b", "eling", k)


def title(k):
    return " ".join(w if w.isupper() else w[:1].upper() + w[1:] for w in k.split())


def plural(k):
    w = k.split()[-1]
    if len(w) > 3 and w[-1].isalpha() and w[-1] not in "syuix" and not w.endswith(("ch", "sh")):
        return k + "s"
    return k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=1248)
    ap.add_argument("--scale", type=float, default=1.0)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    kw = read_c1(a.pdf, [66, 67], "Annex Table C.1. List of AI-related keywords")
    kw["n"] = kw["keyword"].map(gnorm)
    # plantable: no keyword of another group sits inside it as a whole-word phrase; no parentheses; letters only
    ok = []
    for _, r in kw.iterrows():
        others = kw[kw["group"] != r["group"]]["n"]
        if "(" in r["keyword"] or not re.fullmatch(r"[A-Za-z \-]+", r["keyword"]):
            continue
        if any(f" {o} " in f" {r['n']} " for o in others):
            continue
        ok.append((r["keyword"], r["group"]))
    plant = pd.DataFrame(ok, columns=["keyword", "group"])
    ml_group = kw.loc[kw["keyword"] == "machine learning", "group"].iloc[0]
    plain = plant[plant["group"] != ml_group].reset_index(drop=True)
    spell = plain[plain["keyword"].str.contains("isation|ise$|elling")].reset_index(drop=True)
    multi = plain[plain["keyword"].str.count(" ") >= 1].reset_index(drop=True)
    same = plain.groupby("group").filter(lambda d: len(d) >= 2)
    same = same[same["group"] != ml_group]
    same_groups = sorted(same["group"].unique())
    bad = [o for o in OTHER if any(f" {k} " in f" {gnorm(o)} " for k in kw["n"])]
    if bad:
        sys.exit(f"STOP: made-up non-AI skills hold a keyword: {bad}")
    abbr_rows = multi.sample(5, random_state=a.seed).reset_index(drop=True)
    abbr = {}
    for k in abbr_rows["keyword"]:
        ab = "".join(w[0] for w in re.split(r"[ \-]", k)).upper() + "Q"
        abbr[k] = ab
    if len(spell) < 2 or len(same_groups) < 3:
        sys.exit("STOP: the keyword list lacks what the tests need")

    def pick(df, n=1, exclude=()):
        d = df[~df["group"].isin(exclude)]
        idx = rng.choice(len(d), n, replace=False)
        return [tuple(d.iloc[i][["keyword", "group"]]) for i in idx]

    def render(k):
        r = rng.random()
        s = title(k)
        if r < 0.3:
            s = plural(s)
        elif r < 0.45:
            s = american(s)
        elif r < 0.5:
            s = s.upper()
        return s

    os.makedirs(os.path.join(a.out, "postings"), exist_ok=True)
    os.makedirs(os.path.join(a.out, "skills"), exist_ok=True)
    pd.DataFrame([(n, g, 1) for n, g in SOFTWARE], columns=["keyword", "group", "software"]).to_csv(
        os.path.join(a.out, "extra_keywords.tsv"), sep="\t", index=False)
    link = os.path.join(a.out, "baruffaldi2020.pdf")
    if not os.path.exists(link):
        os.symlink(os.path.abspath(a.pdf), link)
    soft_by_group = {}
    for n, g in SOFTWARE:
        soft_by_group.setdefault(g, []).append(n)
    types = list("ABCDEFGHIJK")
    probs = np.array([80, 4, 1.5, 4, 3, 1.5, 1, 1, 1.5, 1, 1.5])
    probs = probs / probs.sum()
    truth = {v: {} for v in ("default", "software_cap_none", "two_distinct_false")}
    truth["total"], truth["one_keyword"] = {}, {}
    jid = 300000000
    P, S, per_post = [], [], []
    for y in YEARS + [2019]:
        n = int((3000 + 700 * (y - 2012)) * a.scale) if y < 2019 else int(300 * a.scale)
        for _ in range(n):
            jid += int(rng.integers(1, 9))
            t = rng.choice(types, p=probs)
            m = int(rng.integers(1, 13)) if y < 2019 else 1
            date = f"{y}-{m:02d}-{int(rng.integers(1, 29)):02d}"
            if rng.random() < 0.005:
                date = ""
            skills = []
            res = {"default": 0, "software_cap_none": 0, "two_distinct_false": 0}
            if t == "B":
                skills = [render(pick(plain)[0][0])]
            elif t == "C":
                g = same_groups[int(rng.integers(len(same_groups)))]
                ks = same[same["group"] == g]["keyword"].sample(2, random_state=int(rng.integers(1e9))).tolist()
                skills = [render(k) for k in ks]
            elif t == "D":
                (k1, g1), (k2, g2) = pick(plain, 2)
                while g2 == g1:
                    (k2, g2), = pick(plain, 1)
                skills = [render(k1), render(k2)]
                res = {"default": 1, "software_cap_none": 1, "two_distinct_false": 1}
            elif t == "E":
                (k1, _), = pick(plain)
                g = rng.choice(sorted(soft_by_group))
                sw = rng.choice(soft_by_group[g])
                skills = [render(k1), sw if rng.random() < 0.7 else sw + " (Machine Learning)"]
                res = {"default": 1, "software_cap_none": 1, "two_distinct_false": 1}
            elif t == "F":
                g1, g2 = rng.choice(sorted(soft_by_group), 2, replace=False)
                skills = [rng.choice(soft_by_group[g1]), rng.choice(soft_by_group[g2])]
                res = {"default": 0, "software_cap_none": 1, "two_distinct_false": 0}
            elif t == "G":  # two keywords of one group, one with the vendor's "(Machine Learning)": not AI
                g = same_groups[int(rng.integers(len(same_groups)))]
                ks = same[same["group"] == g]["keyword"].sample(2, random_state=int(rng.integers(1e9))).tolist()
                skills = [title(ks[0]) + " (Machine Learning)", render(ks[1])]
            elif t == "H":
                (k1, g1), (k2, g2) = pick(plain, 2)
                while g2 == g1:
                    (k2, g2), = pick(plain, 1)
                skills = [title(k1) + " and " + title(k2)]
                res = {"default": 0, "software_cap_none": 0, "two_distinct_false": 1}
            elif t == "I":
                i = int(rng.integers(len(abbr_rows)))
                k1, g1 = abbr_rows.iloc[i][["keyword", "group"]]
                (k2, g2), = pick(plain, 1, exclude=(g1,))
                skills = [abbr[k1], render(k2)]
                res = {"default": 1, "software_cap_none": 1, "two_distinct_false": 1}
            elif t == "J":
                i = int(rng.integers(len(abbr_rows)))
                k1 = abbr_rows.iloc[i]["keyword"]
                skills = [f"{title(k1)} ({abbr[k1]})", abbr[k1]]
            elif t == "K":
                (k1, g1), = pick(spell)
                (k2, g2), = pick(plain, 1, exclude=(g1,))
                skills = [title(american(k1)), render(k2)]
                res = {"default": 1, "software_cap_none": 1, "two_distinct_false": 1}
            skills += list(rng.choice(OTHER, int(rng.integers(0, 6)), replace=False))
            rng.shuffle(skills)
            row = {"BGTJobId": jid, "JobID": jid + 11, "CleanTitle": f"Title {int(rng.integers(500))}", "CanonTitle": "",
                   "SOC": f"15-{int(rng.integers(1000, 9999))}" if rng.random() > 0.04 else "", "JobDate": date,
                   "Employer": "" if rng.random() < 0.2 else f"Employer {int(rng.integers(3000)):04d}", "Sector": "",
                   "NAICS3": "", "City": "", "State": "", "MSA": "", "MinSalary": "", "MaxSalary": "", "Internship": 0}
            P.append((y, row))
            if rng.random() < 0.01:
                P.append((y, dict(row)))  # the same posting delivered twice
            for s_ in skills:
                S.append((y, {"BGTJobId": jid, "JobDate": date, "Skill": s_, "SkillCluster": "", "IsSoftware": ""}))
            if date and y in YEARS:
                per_post.append((jid, t, res["default"], "|".join(skills)))
                truth["total"][y] = truth["total"].get(y, 0) + 1
                truth["one_keyword"][y] = truth["one_keyword"].get(y, 0) + (t != "A")
                for v in res:
                    truth[v][y] = truth[v].get(y, 0) + res[v]
        # skill rows of postings that are not in the posting files
        for _ in range(int(20 * a.scale)):
            S.append((y, {"BGTJobId": 900000000 + int(rng.integers(1e8)), "JobDate": f"{y}-06-01",
                          "Skill": render(pick(plain)[0][0]), "SkillCluster": "", "IsSoftware": ""}))
    Pd = pd.DataFrame([r for _, r in P]).assign(_y=[y for y, _ in P])
    Sd = pd.DataFrame([r for _, r in S]).assign(_y=[y for y, _ in S])
    for y in YEARS + [2019]:
        Pd[Pd["_y"] == y].drop(columns="_y").to_csv(os.path.join(a.out, "postings", f"Main_{y}.txt"), sep="\t", index=False)
        Sd[Sd["_y"] == y].drop(columns="_y").to_csv(os.path.join(a.out, "skills", f"Skills_{y}.txt"), sep="\t", index=False)
    truth = {k: {str(y): int(v.get(y, 0)) for y in YEARS} for k, v in truth.items()}
    pd.DataFrame(per_post, columns=["job_id", "type", "ai_default", "skills"]).to_csv(
        os.path.join(a.out, "truth_postings.tsv"), sep="\t", index=False)
    json.dump(truth, open(os.path.join(a.out, "truth.json"), "w"), indent=1)
    print(f"made-up files: {len(Pd)} posting rows, {len(Sd)} skill rows; {len(plant)} plantable keywords; in {a.out}")


if __name__ == "__main__":
    main()
