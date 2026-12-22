# 3Dspeaker

A compact, passive 2-way desktop speaker with a 3D-printed, sand-filled PETG cabinet.

**[Home page with a 3D model and response curves](https://jeriks54.github.io/3Dspeaker/)** · [Design notes](docs/design.md)

**Status:** design stage. The drivers are chosen and two cabinets are modelled, a traditional box (Classic) and a fluted shell (Vortex). Nothing has been built or measured yet.

| | |
|---|---|
| Woofer | SB Acoustics SB13PFCR25-8, 5" |
| Tweeter | SB Acoustics SB26ADC-C000-4, 1", in a printed waveguide |
| Classic cabinet | 170 × 255 × 235 mm, 6.4 litres net, ported at about 50 Hz |
| Vortex cabinet | 217 × 278 × 275 mm, 6.2 litres net, ported at about 50 Hz |
| Bass (simulated) | -3 dB at 61 Hz, or 46 Hz with EQ on the computer |
| Crossover | Not designed yet |

## Second speaker: Geyser

A small active speaker, 176 × 176 × 223 mm, with the amplifier inside, designed to be 3 dB down at 30 Hz at normal listening levels. Design stage, nothing built.
**[Page with a 3D model](https://jeriks54.github.io/3Dspeaker/geyser.html)** · [Design notes](docs/geyser.md)

```
uv run simulation/geyser.py
uv run --python 3.12 --with build123d==0.13.0 tools/check_geyser.py
uv run --python 3.12 --with build123d==0.13.0 tools/export_web.py geyser
```

## What is here

- `docs/`: the home page and the design notes
- `cad/`: the cabinets, as build123d code
- `tools/`: exports the CAD models for the home page
- `simulation/`: the bass and impedance simulation, plus driver curves traced from datasheets

To update the curves after changing the design:

```
uv run simulation/simulate.py
```

To update the 3D models on the home page after changing a cabinet:

```
uv run --python 3.12 --with build123d==0.13.0 tools/export_web.py classic vortex
```

## Next steps

1. Choose which cabinet to build first
2. Print a small test piece: a sand-filled wall with part of the woofer opening
3. Print and assemble one cabinet, then measure the drivers in it
4. Design the crossover from the measurements
