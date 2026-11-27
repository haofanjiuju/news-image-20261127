[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/haofanjiuju/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/haofanjiuju/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# The World in One Page — Friday 27 November 2026

An entry for the make.fun `news-image-20261127` bounty: sum up the world's
news of Friday 27 November 2026 in one image.

## What it is

`main.py` draws a 1024×1024 newspaper front page entirely in code and
writes it to `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`,
or `./out/entry.png`). Pure Python 3 standard library — no network, no
input files, no third-party packages — so the program runs twice and
writes the same bytes both times.

## The day's news on the page

- **Lead:** drones kill two Italian technicians at a Kuwaiti air-defence
  site; Rome and Kuwait blame Iran, Tehran denies it.
- **Trump to Putin:** "pull back" — Trump says he asked Putin to halt
  attacks across Europe and calls the Ukraine war a total bloodbath.
- **Kim orders more tactical nukes** as North Korea's military aid to
  Russia is reported halted.
- **De Cos to lead the ECB:** Europe picks Spain's Pablo Hernandez de Cos
  to succeed Lagarde in February.
- **Indonesia:** 13 dead, 13 feared trapped in a flooded illegal gold mine.
- **Egypt:** at least 31 killed in a fuel tanker fire near Cairo.
- **Also today:** Congo Ebola cases pass 12,000; the UK contacts 100,000
  reservists; the EU backs a 45bn euro Ukraine loan; a Thanksgiving storm
  hits the US East Coast.

## How the picture is made

Everything is drawn by a small rasteriser in `main.py`: rectangles, lines,
circles, filled polygons, a dusk skyline over the Gulf, and a 5×7 bitmap
font defined by hand in the file. A minimal PNG encoder built on `zlib`
writes the final image. No photographs are copied in. All text is set in
capitals through the hand-drawn 5×7 font, which is why the decks read in
upper case — a newspaper look, and it keeps every line legible.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see `LICENSE`.
