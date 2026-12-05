# The World in One Day — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/DigitalDreams-Px/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/DigitalDreams-Px/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261205)

A newspaper front page summing up Saturday 5 December 2026's world news
in one 1024x1024 image, drawn entirely in code with the Python standard
library (no PIL, no network, no randomness).

Entry for the make.fun bounty
[Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205).

## What the image shows

The lead story is the winter storm flooding Gaza's displacement camps
(22,500 tents wrecked; a boy aged 5 killed). Around it, twelve panels
cover the rest of the day:

- **Ukraine** — Russian drones hit Kyiv again; 8 killed, the German
  embassy damaged
- **Gaza** — 500 peacekeepers to enter Gaza within 60 days
- **Markets** — Bitcoin crashes below $50,000, first time since Aug 2024
- **Asia** — Kim ends his first state visit to China
- **USA** — Fort Hood shooter faces a firing squad today
- **Lebanon** — Grenade wounds troops amid Hezbollah protests
- **Climate** — Super El Niño to last into 2027, warns the WMO
- **Papua** — 62 killed in Papua unrest, police say
- **Chess** — Sindarov leads Gukesh 5.5–3.5 after Game 9 draw
- **Norway** — Norway ousts the Nobel Peace chief, a first in 125 years
- **Russia** — Fire kills 5 at Russia's Sarov nuclear centre
- **Cuba** — Cuba condemns a jet flying over Havana

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `entry.png` (1024x1024, under 1 MiB). Two runs write
byte-identical files.

## License

MIT — see [LICENSE](LICENSE).
