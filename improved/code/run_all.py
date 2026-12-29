"""One command for the whole chain:  python3 code/run_all.py <inputs folder> [--out <folder>] [--settings <file>]

The inputs folder holds: baruffaldi2020.pdf (public), extra_keywords.tsv (optional, user), abbreviations.tsv (optional, user),
postings/ and skills/ (the vendor's files of one country). Writes <out>/counts.tsv and <out>/run_stats.txt.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count import count  # noqa: E402
from keywords import load_keywords  # noqa: E402


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(here), "out"))
    ap.add_argument("--settings", default=os.path.join(here, "settings.json"))
    a = ap.parse_args()
    if not os.path.isdir(a.inputs):
        sys.exit(f"STOP: no inputs folder {a.inputs}")
    st = json.load(open(a.settings))
    kw, note = load_keywords(a.inputs, st)
    res, stats = count(a.inputs, st, kw)
    os.makedirs(a.out, exist_ok=True)
    res.to_csv(os.path.join(a.out, "counts.tsv"), sep="\t", index=False)
    with open(os.path.join(a.out, "run_stats.txt"), "w") as f:
        f.write(f"keywords: {len(kw)} in {kw['group'].nunique()} groups, of which {int(kw.groupby('group')['software'].max().sum())} software groups\n")
        f.write(note + "\n")
        for k, v in stats.items():
            f.write(f"{k}: {v}\n")
    print(res.to_string(index=False))
    print(open(os.path.join(a.out, "run_stats.txt")).read())


if __name__ == "__main__":
    main()
