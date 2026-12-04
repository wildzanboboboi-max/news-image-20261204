# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/wildzanboboboi-max/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/wildzanboboboi-max/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Entry for the make.fun competition `news-image-20261204`: sum up the
world news of 4 December 2026 in a single image. The pot is $100,
shared by 50 paid places ($20 / $12 / $6 / $2 / $1.20), and entries
close 6 Dec 2026 07:00 WIB.

## What it does

Running `main.py` (Python 3, standard library only) renders a
1024x1024 newspaper front page and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png`, falling back to `./out/entry.png`.
The page opens with a navy masthead ("THE DAILY POSTER — FRIDAY
4 DECEMBER 2026"), then a lead panel whose navy stat box carries the
"-14%" Bitcoin figure over a falling chart. Four cards follow in a
2x2 grid, each with its own pictogram: a microchip for the Nvidia
hearing, a flag with an exit arrow for the UAE departure, parliament
columns for the India bills, and a wheat sheaf for the UN appeal. A
wide red strip reports the Turkey earthquake, and an "ALSO ON 4 DEC"
roundup closes the page above the source footer.

The drawing stack is deliberately small: a 5x7 bitmap font built by
hand, a plain RGB raster with fill/frame/circle/stroke primitives,
and a minimal PNG encoder. The program touches no network, reads no
clock and uses no randomness, so every run produces the same bytes.

## Stories (4 Dec 2026 reporting — see NEWS-FILL-4DEC.md)

1. Bitcoin falls over 14% below $51,000 as the NSA and big tech warn AI
   and quantum advances threaten today's encryption
2. Nvidia CEO Jensen Huang grilled by the US Senate over chips diverted
   to China
3. UAE withdraws from the Quad on Sudan
4. India's Parliament passes three women's-reservation-linked bills
   (Rajya Sabha 177-65)
5. UN seeks $2.8 billion for hunger in the Horn of Africa
6. Magnitude 5.5 earthquake hits Turkey's Corum province

## Run

```
python3 main.py
```

## Verify

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py && sha256sum out/entry.png
mkdir -p out2 && MAKEFUN_OUTPUT_DIR=out2 python3 main.py && sha256sum out2/entry.png
# both hashes must match; entry.png must be 1024x1024 and under 1 MiB
```

## Status

Built locally 4 Dec 2026 from 07:08 WIB, inside the competition window
(opens 4 Dec 07:00 WIB, closes 6 Dec 07:00 WIB). Verified deterministic:
two runs byte-identical, 19,686 bytes, 1024x1024, sha256
71b0df6bfaa92b4a88f821f2cd41efa0945d09585c55de6f7bb8149ca0232ad3.
Submitted 4 Dec 2026 from this public repository (one commit, created
after the window opened) with its transcript bundle and signed entry.

License: MIT.
