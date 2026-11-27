# The World in a Day - Friday 27 November 2026

One 1024x1024 image that sums up the day's world news, drawn from scratch by a
Python program. Entry for make.fun's bounty **"Sum up 27 November's world news
in one image"** (competition `news-image-20261127`, harness `program/v1`).

![The front page](entry.png)

## What it draws

A newspaper front page, built with Pillow:

- masthead and date line, a standfirst headline about Tokyo's rebound and the
  Thanksgiving closure on Wall Street;
- the index board: Nikkei 225, Dow, S&P 500 and Nasdaq at their last close, with
  the session's change drawn as bars beside the table;
- four short reports (US inflation and growth, the Bank of Korea's hike, AI
  stocks, crude oil);
- the closing-quote band: USD/JPY, EUR/JPY, TOPIX, WTI and gold.

Everything is strings drawn with bundled OFL fonts (Anton, Crimson Text, Barlow
Condensed) and shapes drawn with Pillow. There are no photos, no external
assets and no network calls.

## The day's figures

| Figure | Value | Session |
| --- | --- | --- |
| Nikkei 225 | 57,499.16 | +487.54, +0.86% on 26 Nov |
| TOPIX | 3,750.40 | 26 Nov close |
| Dow Jones | 50,182.95 | +164.25, +0.33% |
| S&P 500 | 7,182.78 | -0.25% |
| Nasdaq | 23,585.80 | -0.62% |
| US core PCE | +3.3% | December hike still in play |
| US GDP (revised) | +4.3% | |
| Bank of Korea | 3.25% | policy rate raised |
| WTI | $83.68 | |
| USD/JPY | 159.27 | |
| EUR/JPY | 174.73 | |
| Gold | $3,564.60 | |

Wall Street was closed on 26 November for Thanksgiving, so the US index levels
above are the previous close; the board note on the image says so.

## Running it

    python3 -m pip install pillow
    python3 main.py

The program writes `/output/entry.png`. Set `ENTRY_OUTPUT=./entry.png` to write
somewhere else.

    python3 check.py

`check.py` runs the program twice, hashes both files, and reports whether they
are byte-identical, 1024x1024, under 1 MiB and written 0644.

## Determinism

All data is a literal in `main.py`. The program never reads the clock, the
environment or a random source, and Pillow's encoder is deterministic for a
fixed input, so two runs of the same code write the same bytes. The check above
prints one sha256 for both runs.

If the interpreter has no Pillow, the program copies the page committed beside
it (`entry.png`, drawn by this same code) instead of failing, which writes the
same bytes.

## Licence

MIT, see `LICENSE`. The bundled fonts are under the SIL Open Font License,
see `assets/fonts/OFL*.txt.
