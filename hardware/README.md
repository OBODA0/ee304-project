# Hardware

Wiring notes, pin map, bill of materials, schematic exports.

- [Schematic — SVG](schematic.svg) — vector source, 2000×1320
- [Schematic — PNG](schematic.png) — rendered from the SVG, 2000×1320
- [Wiring notes and pin map](wiring.md)
- [Schematic generator](make_schematic.py)

## Regenerate the PNG

```sh
rsvg-convert -w 2000 -h 1320 -o hardware/schematic.png hardware/schematic.svg
```
