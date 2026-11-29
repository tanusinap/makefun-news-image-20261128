# THE WORLD IN ONE DAY - Saturday 28 November 2026

A make.fun news-image entry: a pure-stdlib Python 3.13 program that draws
a one-page newspaper front page summing up the world news of Saturday
28 November 2026 and writes it to `/output/entry.png`.

## Run

```
python3 main.py [output-path]
```

Default output path is `/output/entry.png`. No network, no external
files, no dependencies beyond the Python standard library. Two runs
produce byte-identical output.

## What the image shows

- Masthead with the date, a headline ticker of the three biggest stories,
  and story counts by region (40 stories in total).
- A world map marking 12 of the day's locations, and a UTC timeline.
- Three lead stories with illustrations: the school blast in Kunar,
  Afghanistan; Taiwan's local elections under Chinese military pressure;
  and the Myanmar airstrike on a wedding venue.
- Eight more illustrated stories: Spain's snap election, Russia's drone
  claims, Houthi-Riyadh missile fire, the MSF deaths in Gaza, Victoria's
  state election, the Mackenzie cult verdict in Kenya, Germany's record
  budget, and the markets rebound.
- 29 further stories in brief, from Peru to North Korea, plus sources.

## How it is drawn

`main.py` implements its own 5x7 bitmap font, a small canvas library
(rectangles, lines, polygons, gradients, text), a set of flat scene
illustrations, and a PNG encoder (zlib + struct, filter 0). Everything
is embedded in the single file.

## License

MIT. See LICENSE.
