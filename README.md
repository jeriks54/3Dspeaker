# 3Dspeaker

A compact, passive 2-way desktop speaker with a 3D-printed, sand-filled PETG cabinet.

**[Home page with a 3D model and response curves](https://jeriks54.github.io/3Dspeaker/)** · [Design notes](docs/design.md)

**Status:** design stage. The drivers are chosen and two cabinets are modelled, a traditional box (Classic) and a fluted shell (Vortex). Nothing has been built or measured yet.

| | |
|---|---|
| Woofer | SB Acoustics SB13PFCR25-8, 5" |
| Tweeter | SB Acoustics SB26ADC-C000-4, 1", in a printed waveguide |
| Cabinet | 170 × 255 × 235 mm, about 6.4 litres net, ported at about 50 Hz |
| Bass (simulated) | -3 dB at 61 Hz, or 46 Hz with EQ on the computer |
| Crossover | Not designed yet |

## What is here

- `docs/`: the home page and the design notes
- `cad/`: the cabinets, as build123d code
- `tools/`: exports the CAD models for the home page
- `simulation/`: the bass and impedance simulation, plus driver curves traced from datasheets

To update the curves after changing the design:

```
uv run simulation/simulate.py
```
