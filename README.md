# Friday 27 November 2026 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/akbare12/news-27-b20-numbers/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/akbare12/news-27-b20-numbers/reward.svg)](https://make.fun/bounty/news-image-20261127)

One front page that sums up Friday 27 November 2026 in 36 stories
across 6 regions: a giant serif date, six big numbers, three heroes,
twelve illustrated cards, a dotted world map with numbered pins, an
ALSO list, a red-bordered DATE CHECK, and a HOW SURE legend.

## The day in three heroes

1. **New Zealand hung at 65–65** — the official count leaves no bloc
   at 66; Opportunity (7 seats) decides who governs.
2. **EU summit: no deal** — after 12+ hours, no 2028–2034 budget and
   no €45bn Ukraine loan; 24 of 27 backed it, three said no.
3. **155 drones in one night** — 83 jet-powered Shaheds, 110 downed,
   27 sites hit, power and rail struck in 9 regions.

The numbers strip: 155 drones · 110 downed · 27 locations hit ·
€45bn loan blocked · 66 to govern · Brent $97.71. Every figure is
verified in the 27 November 2026 canon; no unsourced times appear.

## Date check

Stories from other days are left out on purpose (Trump–Putin–Xi
19 Nov, NATO AWACS 23 Nov, Brazil WTO 24 Nov, Hormuz IRGC 25–26 Nov,
COP31 22 Nov, Macy's parade 25 Nov). Not yet decided: the EU summit
of 17–18 Dec, and a possible New Zealand re-election.

## How it works

- `gen.py` (Pillow, build time only) draws `entry.png` — 1024×1024,
  all scenes drawn, all text English, sources on every story.
- `main.py` (standard library only) copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` with mode 0644.

Run the render with `python3 gen.py`, then run the entry with
`MAKEFUN_OUTPUT_DIR=out python3 main.py`. The stdlib-only simulation
(a venv without Pillow, a different working directory, an empty output
directory, a read-only copy of the repo) must exit 0 with a matching
sha256 before this entry is submitted.
