# Reproducing data in "Modeling joint restoration strategies for interdependent infrastructure systems" with a random number generator

**Summary**

- In S2 File, sheet "Power consumption" (24 hours × 11 Guilin districts = 264 cells), **146 cells equal the output of one seeded generator**: NumPy `RandomState(5489)`, MATLAB's default `rand` stream. The row **13:00~13:59 reproduces in full (11 of 11)**.
- Recipe: skip 927 draws; for each hour draw 11 uniform numbers and scale them to add up to that hour's published **Total**. Cells are printed cut off (not rounded) at their own precision.
- Another 103 cells equal the same generated value shifted by a whole number of tenths (generated 1.765443, published 0.765443). In every row whose cells add up to its Total, the shifts add up to zero.
- The sheet is headed "Data from government survey" and the paper says the Fig 4 data are "derived from government survey". It does not say the district values were generated, but it calls the case study illustrative.
- The "Water consumption" sheet is not reproduced by any generator, and its totals differ from the Fig 4(b) bars.

## Paper

Zhang C., Kong J., Simonovic S.P. "Modeling joint restoration strategies for interdependent infrastructure systems." *PLOS ONE* 13(4): e0195727 (2018). [doi:10.1371/journal.pone.0195727](https://doi.org/10.1371/journal.pone.0195727) · [Europe PMC](https://europepmc.org/article/PMC/PMC5897001).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

S2 File (`pone.0195727.s002.xls`), "Data for Fig 4. Average power and water consumption of city Guilin in China.", has two sheets: one row per hour (`00:00~00:59` … `23:00~23:59`), one column per district (11) and a `Total` column. The power sheet is headed "Average power consumption of districts in City Guilin (Unit:104 kWh, Data from government survey)".

- "Fig 4 shows the average hourly power and water consumption of the Guilin City in China (data derived from government survey)." (Joint restoration strategy model, Metric for impact of infrastructure failures). Caption: "Average hourly service consumption of Guilin in China. (a) electric power; (b) water."
- "it is assumed that the hourly power and water consumption in each hour during a day is equal to the data shown in Fig 4, and calculated with assumed units, e.g. the power and water consumption at time step t = 1 is 7.82 power units and 7.12 water units." (Case study, Joint restoration strategy analysis)
- "The models developed in this paper are tested using an illustrative case study of electric-water system." (Case study); "Due to unavailability of detailed infrastructure data, the case study used in this research is illustrative." (Conclusions)
- Data Availability: "All relevant data are within the paper and its Supporting Information files."

Nothing in the Methods, captions or Data Availability says the consumption values were simulated. Fig 4(a) plots the `Total` column, not the district columns.

## Finding

The recipe, in MATLAB (the paper's S1 File is a MATLAB program, "Please run the program in Matlab"):

```matlab
rng('default')                        % Mersenne Twister, seed 5489
rand(927,1);                          % 927 earlier draws, unused
Total = [7.82 7.51 8.01 7.91 5.93 7.92 12.11 11.02 11.56 10.1 10.55 10.92 10.82 11.02 10.61 12.2 15.12 13.89 14.11 16.05 15.56 14.22 16.04 8.3];   % column "Total" (published, not generated)
% Decimals each district cell is printed with (99 = 15 significant digits, not cut);
% one row per hour 00:00~00:59 to 23:00~23:59, columns Lingui, Xiangshan, Yanshan, Qixing,
% Diecai, Xiufeng, Lingchuan, Linggui, Xingan, Pingle, Yangshuo
dec = [
         2  6  4  6 99  5  4  4  5 99 99;
         4  5  5  5 99  5  4  5  3 99 99;
         4  5  6  5 99  4  4  5 99 99 99;
         5  5  6  6 99  6  5  4 99 99 99;
         6  6 99  5 99  6  4  4 99 99 99;
         5  5 99  5 99  6  3  4 99 99 99;
         5  4 99  6 99  5  4  4  5 99 99;
         7  2 99  5 99  5  5  4  4 99 99;
         7  5 99  5 99  5  6  5 99 99  6;
         5  6  5  6 99  5  5  4 99 99  6;
         4  5  5  4 99  3  4  4 99 99  4;
         4  5  5  6 99  5  4  4 99 99  5;
         5  6  6  5 99  4  5  4  4 99 99;
         4  6  4  5 99  5  5  4  5 99 99;
         5  6  5  6 99  5  4  4 99  4 99;
         6  6  6  5 99  5  4  4 99  4 99;
         6  5  5  5 99  5  3  4 99  5 99;
         5  6  4  5 99  5  3  4  5  5 99;
         5  5  6  4 99  5  4  4 99 99 99;
         5  6  5  5 99  5  4  3 99 99 99;
         6  4  3  5 99  5  4  4 99 99 99;
         6  5  5  5 99  5  4  3 99 99 99;
         4  6  5  6 99  5  3  4 99 99 99;
         4  5  3  5 99  4  4  4 99 99 99 
      ];
Power = zeros(24, 11);
for h = 1:24                          % rows 00:00~00:59 to 23:00~23:59
    u = rand(1,11);                   % one draw per district
    g = u * Total(h) / sum(u);        % the 11 district values of that hour
    for k = 1:11
        if dec(h,k) < 99              % cells printed with fewer digits are cut off, not rounded
            g(k) = floor(g(k) * 10^dec(h,k)) / 10^dec(h,k);
        end
    end
    Power(h,:) = g;                   % sheet "Power consumption", hour h
    fprintf('%02d:00 %s\n', h-1, sprintf(' %.15g', g));
end
```

- **Distribution.** Each row is a uniform random split of its published `Total` into 11 shares. The `Total` column itself is not generated.
- **Precision.** 49 of the 146 cells carry 15 significant digits. The others are printed with 2–7 decimals and equal the generated value **cut off**, not rounded (1.5943563… is printed as 1.5943).
- **Stream positions.** Hour *h* uses draws 927+11*h* to 937+11*h* (0-based), so the sheet is one block, 927–1190. `rngdetect` found rows at 983, 1070, 1081 and 1147, all on this grid.
- **Not every cell.** 146 of 264 reproduce exactly (per hour, 00h to 23h: 4, 5, 4, 7, 5, 9, 8, 5, 4, 7, 6, 4, 4, **11**, 9, 4, 5, 4, 4, 6, 9, 9, 5, 8). The others are discussed below.

Run `python replay.py`. It prints one line per hour and ends with:

```
146 of 146 expected cells reproduced (of 264 district cells in the sheet; the rest are listed in the README under 'Not explained').
```

`octave --no-gui --quiet replay.m` ends with `146 of 146 expected cells reproduced in MATLAB/Octave.`

### Published vs generated values

Generated values are cut off at the printed precision; `compare.csv` has the exact generated numbers and differences for all 24 hours. ✗ marks a cell that does not reproduce. The table is built from `compare.csv`.

<table>
  <thead>
    <tr><th rowspan="2">District</th><th colspan="2">13:00~13:59</th><th colspan="2">06:00~06:59</th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td>Lingui</td><td>1.5943</td><td>1.5943</td><td>1.58232</td><td>1.58232</td></tr>
    <tr><td>Xiangshan</td><td>1.140901</td><td>1.140901</td><td>0.9387</td><td>0.9387</td></tr>
    <tr><td>Yanshan</td><td>1.6663</td><td>1.6663</td><td>1.18017789415429</td><td>1.18017789415429</td></tr>
    <tr><td>Qixing</td><td>1.29296</td><td>1.29296</td><td>0.765443</td><td>1.765443 ✗</td></tr>
    <tr><td>Diecai</td><td>0.567714081442451</td><td>0.567714081442451</td><td>0.824270107845662</td><td>0.824270107845662</td></tr>
    <tr><td>Xiufeng</td><td>1.11685</td><td>1.11685</td><td>0.71143</td><td>0.11143 ✗</td></tr>
    <tr><td>Lingchuan</td><td>0.41169</td><td>0.41169</td><td>1.6092</td><td>1.6092</td></tr>
    <tr><td>Linggui</td><td>0.4982</td><td>0.4982</td><td>1.1718</td><td>1.1718</td></tr>
    <tr><td>Xingan</td><td>1.14685</td><td>1.14685</td><td>0.65923</td><td>0.65923</td></tr>
    <tr><td>Pingle</td><td>0.890011087535668</td><td>0.890011087535668</td><td>1.85105032674287</td><td>1.85105032674287</td></tr>
    <tr><td>Yangshuo</td><td>0.693994487377755</td><td>0.693994487377755</td><td>0.816199964690656</td><td>0.416199964690656 ✗</td></tr>
  </tbody>
</table>

## Supporting observations (`python checks.py`)

1. **Reproduced cells.** 146 of 264: 49 of 86 cells stored with 15 digits, 91 of 166 with 4+ decimals, 6 of 12 with 2–3 decimals. Those 6 short cells could each match by chance (about 1 in 10^d); the other 140 could not.
2. **Controls.** Moving the start of the stream by −927 to +2,000 draws reproduces at most 2 cells (any at only 66 of 2,927 shifts); seeds 0–299 (not 5489) at the same positions, at most 1.
3. **Row sums.** 13 of 24 rows add up to the Total within 0.001 (always below it, by 0.00006–0.00082, the digits lost by cutting). The other 11 differ by 0.010 to 0.807 (00:00 +0.126, 01:00 +0.807, 02:00 +0.100, 03:00 +0.100, 05:00 +0.010, 08:00 +0.400, 11:00 +0.100, 12:00 +0.060, 17:00 +0.099, 22:00 −0.100, 23:00 +0.300).
4. **Tenth shifts.** Of the 118 cells that do not reproduce, **103 equal the generated value plus k/10** (whole k, |k| ≤ 30, cut at the printed precision), for example 06:00 Qixing: published 0.765443, generated 1.7654440, k = −10; 36 of 37 unreproduced 15-digit cells fit. In all 12 rows that add up to their Total and have unreproduced cells, the k values add up to zero (06:00: −10, +6, +4). In the other rows they add up to a few tenths, the amount by which the row sum differs from the Total. Counting only 15-digit and 5+ decimal cells, the rule matches 78 cells on the main stream and 0 on 298 other positions or seeds.
5. **Near misses.** Three cells are not counted: 04:00 Lingui 0.824291 (generated 0.8242988), 08:00 Lingui 1.4847891 (1.4847898) and 09:00 Xiangshan 0.546806 (0.5468059, the rounded value).
6. **Water sheet.** The 11 cells add up to the Total in every row (difference below 2e-15), all 264 carry 15 digits, and the `rngdetect` screen found no generator or seed for any row (`screen/`). No adjacent-cell ratio matches adjacent draws among the first 300,000 draws of seed 5489.
7. **Text.** The text gives 7.82 power and 7.12 water units at t = 1; the sheet has 7.82 and 7.3674. "The highest is about 160,000 kWh, while the lowest is only about 50,000 kWh" compares with the sheet's maximum Total 16.05 (19:00, ×10^4 kWh) and minimum 5.93 (04:00).
8. **Fig 4 read from the PDF.** Bars of Fig 4(a) lie within 0.36 of the power Totals. Bars of Fig 4(b) differ from the water Totals by up to 2.34 axis units, by over 0.5 in 11 of 24 hours (read-off precision about 0.1).

## Not explained

- **15 power cells that match no shift** (`checks.py`, item 4): the three near misses; 00:00 Lingui 1.21, Xiufeng 0.67356 and Lingchuan 0.7134 (the last two about 0.25 above generated); 01:00 Lingui 1.0222 and Xiangshan 0.32435; 05:00 Lingui 0.58934; 12:00 Yanshan 1.051037 and Linggui 1.2207; and two pairs in one row that hold each other's generated value (02:00 Lingui↔Qixing, 11:00 Lingui↔Diecai; one of each pair also shifted by 0.4 or 0.3). Possible explanations (none checked): later edits, a different draw order for these cells, or another procedure.
- **Why tenths.** The shifts keep most row sums at the Total, which suggests amounts were moved between districts of the same hour after generation. That is an observation, not an explanation.
- **The 927 earlier draws and the Total column.** What the earlier draws were for is unknown (perhaps other calculations in the same MATLAB session). No generator reproduces the Totals.
- **The water sheet**, entirely; it disagrees with Fig 4(b) and with the text's 7.12.

## Open checks

- Ask the authors for the survey source and the S2 File program.
- Which values are survey data (the district cells or only the Totals), and what Fig 4(b) was drawn from.
- Whether an earlier thesis or report by the authors contains this case study (none was searched for or found).
- Whether the S1 File network program draws random numbers before the consumption code (not available here).

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen and PMC Open Access supplementary-spreadsheet screen, 2026-11-14). The screen flagged only the row 13:00~13:59 (and part of three others); the rest was found by extending the recipe.
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

## Technical notes

- MATLAB's `rand` and NumPy's `random_sample` give the same Mersenne Twister doubles. `rng('default')` is seed 5489; Octave loads the state from `mt19937_seed5489_state.txt`. The stream is `numpy_legacy:uniform`.
- The screen's fit for the 13:00 row is `1.6861161917549565 * u`, which is 11.02 / sum(u). The "Generator details" table below lists this block and counts only 5 of 10 values, because its check assumes `round()`; the cells are cut off.
- 15-digit cells are compared within half a unit of the 15th digit plus 4 ulps (the sum of 11 draws can differ in its last bit between implementations). A cell shifted by −1 from a value above 1 keeps only 14 digits (1.36582857495228 − 1 = 0.36582857495228); `checks.py` allows for this.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0195727.s002.xls [Power consumption], row '13:00~13:59' | `np.random.seed(5489)`, then `0 + 1.6861161917549565 * np.random.random_sample(1081)` | `rng('default')`, then `0 + 1.6861161917549565 * rand(1081, 1)` | 1070–1080 | 5 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `PLOS-One-2018-PMC5897001-10.1371--journal.pone.0195727-guilin-hourly-consumption.csv` | S2 File sheet "Power consumption", transcribed |
| `…-guilin-hourly-consumption-water.csv` | sheet "Water consumption", transcribed |
| `replay.py`, `replay.m`, `mt19937_seed5489_state.txt` | the recipe in NumPy and in MATLAB/Octave (state file for Octave) |
| `compare.csv` | published, generated and difference for all 264 power cells |
| `checks.py` | the supporting observations (needs no generator) |
| `screen/` | the two sheets as screened and the saved `rngdetect screen` output |
| `requirements.txt` | `numpy` (`xlrd`, `Pillow`, `pdftoppm` optional, for checks 8–9) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding statement). "The work is supported by National Science Foundation of China, grant number 71301095 to CZ and 71704111 to JK; the URL of the funder is " www.nsfc.gov.cn ". The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."
