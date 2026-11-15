"""Regenerate the district breakdown of the hourly power consumption in S2 File of
Zhang, Kong & Simonovic (PLOS ONE 2018, 13(4): e0195727) from NumPy's seed-5489 stream.

Recipe (the same as replay.m, MATLAB's default stream):

    np.random.seed(5489); np.random.random_sample(927)    # 927 earlier draws, unused
    for each hour h = 0..23 (rows 00:00~00:59 ... 23:00~23:59):
        u = np.random.random_sample(11)                   # one draw per district
        g = u * Total[h] / u.sum()                        # shares of the published Total

A published cell counts as reproduced when it is g cut off (floor) at the number of decimals it is
printed with, or, for the cells stored with 15 significant digits, g within half a unit of the 15th digit
(plus 4 ulps, since the sum over 11 draws can differ in its last bit between implementations).
Writes compare.csv (all 264 cells, reproduced or not) and exits non-zero on any mismatch with the
expected result below. Needs only NumPy.
"""
import csv
import math
import sys
from decimal import ROUND_FLOOR, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = HERE.name
SEED, SKIP, NDIST = 5489, 927, 11
# The recorded result: hours -> how many of the 11 cells reproduce (see README, "Published vs generated").
EXPECTED_PER_HOUR = [4, 5, 4, 7, 5, 9, 8, 5, 4, 7, 6, 4, 4, 11, 9, 4, 5, 4, 4, 6, 9, 9, 5, 8]
EXPECTED_TOTAL = sum(EXPECTED_PER_HOUR)


def sig_digits(text):
    digits = text.replace(".", "").lstrip("0")
    return len(digits)


def reproduced(text, g):
    """Is the printed cell `text` the generated value g, cut at its own precision?"""
    if sig_digits(text) >= 13:          # stored with 15 significant digits
        x = float(text)
        unit = 10.0 ** (math.floor(math.log10(abs(x))) - 14)   # one unit of the 15th significant digit
        return abs(g - x) <= 0.5 * unit + 4 * np.spacing(abs(x))
    d = len(text.split(".")[1]) if "." in text else 0
    cut = Decimal(repr(float(g))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_FLOOR)
    return cut == Decimal(text)


def load():
    with open(HERE / f"{NAME}.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def generate(totals):
    np.random.seed(SEED)
    np.random.random_sample(SKIP)
    out = []
    for T in totals:
        u = np.random.random_sample(NDIST)
        out.append(u * T / u.sum())
    return out


def main():
    header, rows = load()
    totals = [float(r[-1]) for r in rows]
    gen = generate(totals)
    cols = header[1:-1]
    head = ["Time"]
    for c in cols:
        head += [f"{c}_published", f"{c}_generated", f"{c}_diff"]
    head.append("Total")
    out, per_hour = [], []
    for r, g in zip(rows, gen):
        line, n_ok = [r[0]], 0
        for text, y in zip(r[1:-1], g):
            x = float(text)
            n_ok += reproduced(text, y)
            d = x - y
            line += [text, repr(float(y)), "0" if d == 0 else f"{d:.2e}"]
        line.append(r[-1])
        out.append(line)
        per_hour.append(n_ok)
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(out)
    total = sum(per_hour)
    for r, n in zip(rows, per_hour):
        print(f"{r[0]}  {n:2d} of {NDIST} cells reproduced")
    ok = per_hour == EXPECTED_PER_HOUR
    print(f"\n{total} of {EXPECTED_TOTAL} expected cells reproduced "
          f"(of {NDIST * len(rows)} district cells in the sheet; the rest are listed in the README under 'Not explained').")
    if not ok:
        print("MISMATCH with the recorded per-hour counts:", per_hour)
        sys.exit(1)


if __name__ == "__main__":
    main()
