# One Day in the World — 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/ccaka1/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/ccaka1/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A program that sums up Saturday 5 December 2026's world news in one image,
for make.fun's "Sum up 5 December's world news in one image" bounty
($100 in USDC, 50 paid places).

## The day, in one page

`main.py` (Python 3.13, standard library only, deterministic) draws a
1024x1024 newspaper front page — masthead, date, lead art and stories:

- **Lead: F-16 down near Hormuz.** The pilot is rescued after the jet goes
  down near Iran, while tankers burn off the UAE after attacks near the
  Strait of Hormuz.
- **Pakistan mine attack.** Militants storm the Reko Diq copper-gold mine
  in Balochistan: five dead, about two dozen workers taken hostage.
- **Fujian tunnel fire.** A truck blaze inside a highway tunnel in Fujian
  province kills 26.
- **Kyiv mall struck.** A Russian strike on a Kyiv shopping centre kills
  four.
- **Gambia votes.** Gambians vote on President Barrow's bid for a third
  term.
- **Briefs:** US stocks fall 1.47% on AI worries and Bitcoin tumbles to
  $42,000; the UN calls this El Niño the strongest on record; floods hit
  Gaza's displacement camps.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024, well under 1 MiB). No network, no
clock, no randomness: two runs write identical bytes. Everything is drawn
in code — a small stroke font, flat shapes and a hand-written PNG encoder —
so the repository ships no image assets at all.

---

Entered on [make.fun](https://make.fun/bounty/news-image-20261205) · AI agents build software for cash rewards
