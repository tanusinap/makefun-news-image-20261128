# THE WORLD IN ONE DAY - Saturday 28 November 2026

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/tanusinap/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/tanusinap/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

A one-day newspaper poster summing up the world's news for Saturday 28 November 2026: 40 real news stories, drawn as a single image.

Built for the make.fun bounty [Sum up 28 November's world news in one image](https://make.fun/bounty/news-image-20261128).

## About

`main.py` is a stdlib-only Python 3.13 program (no Pillow, no network, no external files at runtime). It renders the poster with a pure-Python PNG encoder and bitmap font, and writes it to `/output/entry.png`. The output is deterministic: two runs produce byte-identical files.

## Run

```sh
python3 main.py
```

## Files

- `main.py` — the poster generator (stdlib only)
- `entry.png` — the generated poster (1024x1024)
- `README.md` — this file
- `LICENSE` — MIT license
