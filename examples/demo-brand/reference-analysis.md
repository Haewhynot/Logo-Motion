# Reference analysis (numbers only)

Output of `skills/logo-reveal/scripts/analyze_reference.py` on the reference clip that inspired the first act of the template. The clip and its frames are third-party material and are **not** included in this repo.

- duration **8.50 s**, 720x900, 30 fps, H.264, with audio
- sampled at 30 samples/s (33 ms resolution)
- dominant colours: `#F5F3EF` background, `#191919` dots, `#949290` grey

## Phases

| phase | from ms | to ms | length ms |
|---|---|---|---|
| STILL | 0 | 467 | 467 |
| ACTIVE | 467 | 833 | 367 |
| STILL | 833 | 967 | 133 |
| ACTIVE | 967 | 1700 | 733 |
| STILL | 1700 | 3167 | 1467 |
| ACTIVE | 3167 | 3433 | 267 |
| STILL | 3433 | 5733 | 2300 |
| ACTIVE | 5733 | 6833 | 1100 |
| STILL | 6833 | 7467 | 633 |
| ACTIVE | 7467 | 8067 | 600 |
| STILL | 8067 | 8500 | 433 |

## Motion bursts

| # | time ms | strength (% change) |
|---|---|---|
| 1 | 1333 | 3.24 |
| 2 | 3300 | 1.70 |
| 3 | 6367 | 2.51 |
| 4 | 7767 | 2.57 |

## What the contact sheet showed

One dot becomes three, then a cluster that melts together like ink; hairline guide circles and a crosshair appear around 12 outlined dots; the dots fill in, fuse and separate again; at the end everything collapses back to a single dot.

## How the template relates to it

| Reference | Template |
|---|---|
| 12 dots on circular guides | `ring`: 9 outer dots + 3 inner dots, guide circles r = 255 and 150 plus a crosshair |
| dots fuse like ink | SVG goo filter (blur 13, alpha threshold 24 / -10.5) |
| swirl, then pull together | `leader()`: birth 600 ms, swirl 1700-2600 ms, gather 2700-3500 ms |
| burst near 1.3 s, accent near 3.3 s | the template's burst (0.6 s) and gather (2.7-3.7 s) play the same roles; the times are not copied 1:1 |
| collapse to one dot | replaced: dots flood into the two blocks of the mark |
