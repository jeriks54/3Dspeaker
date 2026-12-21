# Design notes

Status: **design stage** (22 December 2026). The first cabinet, the Classic, is modelled in CAD. Nothing has been built or measured. All performance figures are simulated or come from datasheets.

## Goals

- Passive desktop speakers for calls, music and movies
- Good value, with bass as low as is reasonable for the size
- Good sound away from the ideal listening position as well
- A simple crossover
- Printed in PETG on an Anycubic Kobra X (260 × 260 × 260 mm)
- Not tied to one particular spot or room

## Specification

| | |
|---|---|
| Type | Passive 2-way, ported |
| Woofer | SB Acoustics SB13PFCR25-8 (5", 8 Ω) |
| Tweeter | SB Acoustics SB26ADC-C000-4 (1" aluminium dome, 4 Ω) |
| Waveguide | Augerpro 4" for the SB26, 121 × 88 × 18 mm |
| Outside size | 170 × 255 × 235 mm (W × H × D), about 10.2 litres |
| Net volume | 6.4 litres in the CAD model (simulated at 6.3) |
| Walls | 10 mm: two PETG skins (about 3.2 mm of plastic in total) with dry sand between |
| Port | 40 mm inner diameter, 214 mm long, tuned to 49–50 Hz, exits at the back |
| Crossover | Not designed. Expected around 2 kHz |
| Weight | About 5–5.5 kg per speaker (estimate) |
| Filament | About 3–3.8 kg per pair (estimate) |

The front only just holds both parts: 150.5 mm of woofer and 88 mm of waveguide leave about 16 mm to share over a height of 255 mm. That is why the port is at the back. It needs about 5 cm of free space behind the speaker.

### Drivers and cost

SoundImports prices including VAT, December 2026.

| Part | Each | Pair of speakers |
|---|---|---|
| SB13PFCR25-8 | €31.45 | €62.90 |
| SB26ADC-C000-4 | €52.45 | €104.90 |
| **Total** | | **€167.80** |

Crossover parts, terminals, wire, damping material, screws, filament and sand are not included.

## Cabinet: Classic

CAD file: [`cad/designs/classic.py`](../cad/designs/classic.py), with shared sizes in [`cad/params.py`](../cad/params.py). It is made for [CAAD](https://caad.vercel.app) and build123d 0.13.

| Printed part | Size (mm) | Print position |
|---|---|---|
| Body | 170 × 225 × 255 | Front on the bed |
| Back panel | 170 × 255 × 18 | Outside on the bed |
| Port, two halves | 126 × 132 × 23 each | On the flat outer side |
| Port flare | Ø58 × 14 | Wide mouth up |

- **Volume:** 6.4 litres of air behind the drivers, measured in the model after subtracting the drivers, port, brace and crossover parts.
- **Crossover:** a 130 × 90 mm board with parts up to 45 mm high, on four standoffs on the inside of the back panel. The panel, port and board come out together.
- **Sand:** 1.10 litres, about 1.8 kg. Ribs divide the space but stop short of the rear rim, so the sand can level out. It is filled through ten 6 mm holes in the rear rim, which the back panel covers.
- **Assembly:** M3 inserts for the back panel, waveguide and board, M4 inserts for the woofer, and a gasket groove in the rear rim.

Checked in CAD: every part is one valid solid, no parts overlap, and all fit a 256 mm bed.

Known weak points:

- The driver recesses need small supports, since the front is on the bed.
- The front has only about 1.5 mm between the driver recesses and the edge chamfer, and 4 mm between the drivers.
- There is 40 mm of free space straight ahead of the inner port mouth, but only about 28 mm sideways to the woofer.
- Stiffness, sealing and insert strength are untested.

The 3D model on the home page is made with `tools/export_web.py`:

```
uv run --python 3.12 --with build123d==0.13.0 tools/export_web.py classic
```

## Simulation

Run it with [uv](https://docs.astral.sh/uv/) or any Python 3. It has no dependencies.

```
uv run simulation/simulate.py
```

It writes `docs/data.js`, which the home page plots.

| 6.3 litres | -3 dB | -6 dB |
|---|---|---|
| Sealed | 86 Hz | 63 Hz |
| Ported, 50 Hz | 61 Hz | 50 Hz |
| Ported with EQ | 46 Hz | 42 Hz |

The -3 and -6 dB points are relative to the level at 200 Hz.

**With EQ**, the woofer reaches its linear excursion limit (4.5 mm) at about 97 dB at 1 m, calculated for a 40 Hz tone, the worst case from 40 Hz up. At 90 dB the peak air speed in the port is about 11 m/s.

### EQ settings

For software such as Equalizer APO. These come from the simulation, so expect to change them after measuring in the room.

| Filter | Frequency | Gain | Q |
|---|---|---|---|
| Peaking | 47 Hz | +6 dB | 1.6 |
| High-pass, 2nd order | 35 Hz | | 0.707 |

Lower the overall (preamp) level by at least 6 dB to avoid digital clipping.

### Assumptions and limits

- Levels are for 2.83 V at 1 m into half space, without room effects.
- The bass chart allows 0.4 Ω for the future woofer coil. The chart of the raw drivers does not.
- Box leakage is assumed (QL = 10), and there is no loss for damping material.
- Above 500 Hz the woofer response is the datasheet curve, measured on a large baffle. Our small cabinet will differ, and will lose bass and lower midrange when it is away from walls.
- The tweeter curves are without the waveguide.
- The curves in `simulation/data/` were traced from the graphs in the SB Acoustics datasheets, so expect small reading errors.

## Decisions

| Decision | Reason |
|---|---|
| 2-way, not full range | Wider treble and more bass output |
| Separate drivers, not a coaxial | A full-size 1" tweeter. The coaxial we looked at has a much smaller one |
| 5" woofer, not 6" | A 6" version needed about 19 litres outside, too big for a desk |
| Port, not passive radiator | The passive radiators we simulated did not go lower in the same volume, and cost more |
| Sand, not plaster | Damps better, needs no drying, and can be removed |
| EQ on the computer | Extends the bass at no cost. The speaker also works without it |

## Open questions

- Skin thickness, ribs, sealing and sand filling, to be tested on a small sample
- A second, more unusual cabinet design
- How the tweeter mounts to the waveguide
- Whether the SB26ADC is available. In December 2026 it was expected on 20 January 2027
- Final crossover, after measurements

## Sources

- [SB13PFCR25-8 datasheet](https://docs.soundimports.eu/5in-SB13PFCR25-8-data-sheet.pdf)
- [SB26ADC-C000-4 datasheet](https://docs.soundimports.eu/pdf_SB%20Acoustics_SB26ADC-C000-4_1.pdf)
- [Augerpro waveguides for the SB26](https://www.somasonus.net/sb-acoustics-sb26). No licence is stated there, so the files are linked and not included in this repository
- [Anycubic Kobra X](https://store.anycubic.com/products/kobra-x)
