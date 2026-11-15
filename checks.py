"""Consistency checks for the S2 File of Zhang, Kong & Simonovic (PLOS ONE 2018, 13(4): e0195727).
Most need only NumPy; the last two are skipped when xlrd, Pillow, pdftoppm or sources/ are missing.
Run `python checks.py`; it prints numbered observations and exits 0."""
import csv
import math
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from replay import HERE, NAME, NDIST, SEED, SKIP, generate, load, reproduced, sig_digits

header, rows = load()
cols = header[1:-1]
hours = [r[0] for r in rows]
txt = [r[1:-1] for r in rows]
V = np.array([[float(t) for t in r] for r in txt])
T = np.array([float(r[-1]) for r in rows])
G = np.array(generate(T))
R = np.array([[reproduced(t, g) for t, g in zip(tr, gr)] for tr, gr in zip(txt, G)])
dec = np.array([[0 if sig_digits(t) >= 13 else (len(t.split('.')[1]) if '.' in t else 0) for t in tr] for tr in txt])
full = np.array([[sig_digits(t) >= 13 for t in tr] for tr in txt])

print("1. Reproduced cells (power sheet, seed 5489, 927 earlier draws, 11 draws per hour)")
print(f"   {R.sum()} of {R.size} district cells reproduce; per hour: {R.sum(1).tolist()}")
print(f"   hours with all 11 cells reproduced: {[hours[i] for i in range(24) if R[i].all()]}")
print(f"   by printed precision: 15 significant digits {int((R & full).sum())} of {int(full.sum())}; "
      f"4+ decimals {int((R & ~full & (dec >= 4)).sum())} of {int((~full & (dec >= 4)).sum())}; "
      f"2-3 decimals {int((R & ~full & (dec < 4)).sum())} of {int((~full & (dec < 4)).sum())}")
print("   cells printed with 2-3 decimals that reproduce (each could match by chance, about 1 in 10^d):")
for i, k in zip(*np.where(R & ~full & (dec < 4))):
    print(f"     {hours[i]} {cols[k]}: {txt[i][k]} (generated {G[i, k]:.6f})")
print("   by district column (reproduced of 24):")
print("    ", ", ".join(f"{c.split()[0]} {int(R[:, k].sum())}" for k, c in enumerate(cols)))
print("   printed at 15 significant digits, per column (of 24):",
      ", ".join(f"{c.split()[0]} {int(full[:, k].sum())}" for k, c in enumerate(cols)))

print("\n2. Controls: the same rule applied to other places in the stream")
shift_counts = []
for s in range(-SKIP, 2001):
    if s == 0:
        continue
    np.random.seed(SEED)
    np.random.random_sample(SKIP + s)
    n = 0
    for h in range(24):
        u = np.random.random_sample(NDIST)
        n += sum(reproduced(t, g) for t, g in zip(txt[h], u * T[h] / u.sum()))
    shift_counts.append(n)
print(f"   seed 5489, start moved by {-SKIP}..2000 draws (not 0): most cells reproduced {max(shift_counts)} "
      f"(at {len([c for c in shift_counts if c > 0])} of {len(shift_counts)} shifts any cell does)")
seed_counts = []
for sd in range(0, 300):
    if sd == SEED:
        continue
    np.random.seed(sd)
    np.random.random_sample(SKIP)
    n = 0
    for h in range(24):
        u = np.random.random_sample(NDIST)
        n += sum(reproduced(t, g) for t, g in zip(txt[h], u * T[h] / u.sum()))
    seed_counts.append(n)
print(f"   seeds 0..299 except 5489, same positions: most cells reproduced {max(seed_counts)}")

print("\n3. Row sums against the Total column (power sheet)")
S = V.sum(1)
close = np.abs(S - T) < 1e-3
print(f"   rows whose 11 cells add up to the Total within 0.001: {int(close.sum())} of 24 "
      f"(all of them below it, by {min(T[close] - S[close]):.5f} to {max(T[close] - S[close]):.5f})")
print("   the other rows, sum minus Total:",
      ", ".join(f"{hours[i][:2]}h {S[i] - T[i]:+.5f}" for i in range(24) if not close[i]))
print(f"   (by construction the generated cells of a row add up to its Total: largest difference {np.abs(G.sum(1) - T).max():.1e})")

print("\n4. Cells that do not reproduce: generated value plus a whole number of tenths")
step = np.where(full, 0.0, 10.0 ** (-dec.astype(float)))


def cell_matches(x, g, d, is_full, k):
    """Is the published x equal to g + k/10, cut at its printed precision (15-digit cells: within half a unit
    of the 15th digit of the larger of the two, which is the precision a spreadsheet keeps)?"""
    res = (x - g) - k / 10
    if is_full:
        top = max(abs(g), abs(x))
        return abs(res) <= 0.5 * 10.0 ** (math.floor(math.log10(top)) - 14) + 8 * np.spacing(top)
    return -(10.0 ** -d) + 1e-12 < res <= 1e-12


def tenth_shift(Vx, Gx):
    """k (1 <= |k| <= 30) with published = generated + k/10 for each cell, 0 where there is none."""
    out = np.zeros(V.shape, dtype=int)
    for i, j in np.ndindex(V.shape):
        for k in range(-30, 31):
            if k and cell_matches(Vx[i, j], Gx[i, j], dec[i, j], full[i, j], k):
                out[i, j] = k
                break
    return out


K = tenth_shift(V, G)
um = ~R
print(f"   {int(um.sum())} cells do not reproduce; {int((um & (K != 0)).sum())} of them equal the generated value plus k/10 "
      f"(k a whole number, 1 <= |k| <= 30), e.g. 06:00~06:59 Qixing: published 0.765443, generated {G[6, 3]:.7f}, k = {K[6, 3]}")
print("   by printed precision (shifted of unreproduced): "
      + "; ".join(f"{('15 digits' if p == 0 else str(p) + ' decimals')} {int((um & (K != 0) & (dec == p)).sum())} of {int((um & (dec == p)).sum())}"
                  for p in sorted(set(dec.ravel())) if (um & (dec == p)).any()))
print("   k per cell (. = reproduced, ? = neither), one row per hour, districts in column order; sum of k per row:")
for i in range(24):
    cells = " ".join("  ." if R[i, j] else (f"{K[i, j]:+3d}" if K[i, j] else "  ?") for j in range(NDIST))
    print(f"     {hours[i][:2]}h {cells}   sum {int(K[i].sum()):+d}")
bal = [i for i in range(24) if close[i] and (~R[i]).any()]
print(f"   of the {len(bal)} rows that add up to the Total and have unreproduced cells, the shifts add up to zero in "
      f"{sum(K[i].sum() == 0 for i in bal)}; in the other rows the shifts add up to a few tenths and the row sum differs from the Total by the same amount")
print("   cells with no such shift, tried as another cell's generated value of the same row (+ k/10):")
left = []
for i, j in zip(*np.where(um & (K == 0))):
    sw = [(jj, k) for jj in range(NDIST) if jj != j for k in range(-30, 31) if cell_matches(V[i, j], G[i, jj], dec[i, j], full[i, j], k)]
    print(f"     {hours[i][:2]}h {cols[j].split()[0]}: published {txt[i][j]}, generated {G[i, j]:.7f}"
          + (f"; equals the generated {cols[sw[0][0]].split()[0]} value + {sw[0][1]}/10 (printed with {dec[i, j]} decimals)" if sw else ""))
strong = (full | (dec >= 5))
ctl = []
for sd, off in [(SEED, o) for o in range(1, 200)] + [(s2, 0) for s2 in range(100) if s2 != SEED]:
    np.random.seed(sd)
    np.random.random_sample(SKIP + off)
    Gc = np.array([(lambda u: u * T[h] / u.sum())(np.random.random_sample(NDIST)) for h in range(24)])
    ctl.append(int(((tenth_shift(V, Gc) != 0) & strong).sum()))
print(f"   control, counting only 15-digit and 5+ decimal cells: {int(((K != 0) & strong).sum())} cells on the main stream; "
      f"at most {max(ctl)} on 199 shifted starts and 99 other seeds")

print("\n5. Near misses (not reproduced, but within 0.1% of the generated value)")
for i, k in zip(*np.where(~R & (np.abs(V / G - 1) < 1e-3))):
    print(f"   {hours[i]} {cols[k]}: published {txt[i][k]}, generated {G[i, k]:.7f}, relative difference {V[i, k] / G[i, k] - 1:+.1e}")
rel = np.abs(V / G - 1)
print(f"   other unreproduced cells: {int(((~R) & (rel >= 1e-3) & (rel < 0.1)).sum())} differ from the generated value by 0.1-10%, "
      f"{int(((~R) & (rel >= 0.1)).sum())} by more than 10%")

print("\n6. Water sheet")
wh, wr = [], []
with open(HERE / f"{NAME}-water.csv", newline="") as f:
    rd = list(csv.reader(f))
W = np.array([[float(x) for x in r[1:]] for r in rd[1:]])
print(f"   largest |sum of the 11 districts - Total|: {np.abs(W[:, :11].sum(1) - W[:, 11]).max():.1e}")
np.random.seed(SEED)
u = np.random.random_sample(300000)
ratio = u[:-1] / u[1:]
hits = 0
for row in W[:, :11]:
    for i in range(10):
        hits += int((np.abs(ratio / (row[i] / row[i + 1]) - 1) < 1e-9).sum())
print(f"   adjacent-cell ratios found among adjacent draws of the first 300,000 draws of seed 5489: {hits} "
      f"(a row of draws scaled to any constant would give at least one hit per pair)")
print(f"   water cells printed at 15 significant digits: {int(sum(sig_digits(c) >= 13 for r in rd[1:] for c in r[1:12]))} of {W[:, :11].size}")
import json
for fn in sorted((HERE / "screen").glob("*.json")):
    d = json.loads(fn.read_text())
    print(f"   rngdetect screen output {fn.name}: {len(d['hits'])} hits"
          + "".join(f"\n     {h['family']}: {h['generator']} seed {h['seed']} positions {h['offset']}-{h['offset'] + h['n'] - 1} ({h['n']} values)" for h in d["hits"]))

print("\n7. The paper's own figures")
print(f"   text: 'at time step t = 1 ... 7.82 power units and 7.12 water units'; sheet, 00:00~00:59: "
      f"power Total {T[0]}, water Total {W[0, 11]:.4f}")
print(f"   text: 'highest is about 160,000 kWh ... lowest ... about 50,000 kWh'; sheet power Total (unit 10^4 kWh): "
      f"max {T.max()} ({hours[int(T.argmax())]}), min {T.min()} ({hours[int(T.argmin())]})")

print("\n8. Transcription against the downloaded xls (needs sources/pone.0195727.s002.xls and xlrd)")
xls = HERE / "sources" / "pone.0195727.s002.xls"
try:
    import xlrd
    b = xlrd.open_workbook(str(xls))
    ok = True
    for sheet, csvrows in (("Power consumption", rows), ("Water consumption", rd[1:])):
        sh = b.sheet_by_name(sheet)
        for r in range(24):
            ok &= [repr(float(x)) for x in sh.row_values(3 + r)[1:13]] == list(csvrows[r][1:])
    print("   both CSVs equal the sheets:", ok)
except Exception as e:  # noqa: BLE001
    print("   skipped:", type(e).__name__)

print("\n9. Fig 4 read back from the PDF raster (needs sources/ PDF, Pillow and pdftoppm)")
pdf = HERE / "sources" / "10.1371--journal.pone.0195727.pdf"
try:
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", "300", "-f", "8", "-l", "8", "-png", str(pdf), f"{d}/p"], check=True)
        im = np.array(Image.open(next(Path(d).glob("p*.png"))).convert("RGB")).astype(int)
    blue = (im[:, :, 0] < 60) & (im[:, :, 1] < 60) & (im[:, :, 2] > 100)
    red = (im[:, :, 0] > 200) & (im[:, :, 1] < 60) & (im[:, :, 2] < 60)
    g = im.sum(2)

    def scale(x0):  # pixels per axis unit from the tick marks drawn inside the left axis (0, 4, 8, ...)
        col = (g[2040:2710, x0 + 3:x0 + 6] < 500).sum(1)
        ys = np.where(col >= 2)[0] + 2040
        ys = ys[np.r_[True, np.diff(ys) > 3]]
        return (ys[-1] - ys[-2]) / 4.0, ys[-1]

    def bars(m, x0, x1, px):
        xs = np.where(m[2040:2700, x0:x1].sum(0) > 5)[0] + x0
        out = []
        for grp in np.split(xs, np.where(np.diff(xs) > 1)[0] + 1):
            ys = np.where(m[2040:2700, int((grp[0] + grp[-1]) // 2)])[0] + 2040
            out.append((2698 - ys.min() + 0.5) / px)
        return np.array(out)
    pr = bars(red, 550, 1360, scale(545)[0])
    wb = bars(blue, 1565, 2380, scale(1562)[0])
    print(f"   {len(pr)} red bars (a), {len(wb)} blue bars (b); read-off precision about 0.1 axis unit")
    print(f"   (a) power: max |bar - power Total| = {np.abs(pr - T).max():.2f}; first bars {np.round(pr[:6], 1).tolist()} vs Total {T[:6].tolist()}")
    print(f"   (b) water: max |bar - water Total| = {np.abs(wb - W[:, 11]).max():.2f}; first bars {np.round(wb[:6], 1).tolist()} "
          f"vs Total {np.round(W[:6, 11], 2).tolist()}")
    print(f"   (b) hours where the water bar and the sheet's Total differ by more than 0.5: {int((np.abs(wb - W[:, 11]) > 0.5).sum())} of 24")
except Exception as e:  # noqa: BLE001
    print("   skipped:", type(e).__name__, e)
