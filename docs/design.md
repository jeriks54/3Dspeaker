# Design notes

Status: **design stage** (22 December 2026). Two cabinets, the Classic and the Vortex, are modelled in CAD. Nothing has been built or measured. All performance figures are simulated or come from datasheets.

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

## Mounting the tweeter

This is the same in both cabinets. The tweeter's round front plate comes off and the printed waveguide takes its place. The plate is 100 mm across and does not fit through the opening in the front. A printed clamp then holds the tweeter against the back of the waveguide.

Parts for one speaker, besides the tweeter:

| Part | Number |
|---|---|
| Waveguide, printed from the file "4" SB26 w/PS" (with phase shield) | 1 |
| Tweeter clamp, printed (about 20 cm³, 25 g if solid) | 1 |
| M4 × 50 mm machine screw | 2 |
| M4 washer, 9 mm wide | 2 |
| Soft foam, 2 mm thick, for a ring of 56 mm outside and 32 mm inside | 1 |
| M3 heat-set insert and M3 screw, for the waveguide itself | 6 |

An M4 tap makes the threads cleaner, but is not strictly needed.

### Taking the front plate off

Test the tweeter first. A shop may refuse a return once it has been opened. Builders describe the job as easy and fully reversible.

1. Undo the four hex screws round the dome. The plate often lifts off together with the dome, which is normal.
2. The dome sits on a thin inner plate, which is pressed into the front plate but not glued. Work a butter knife gently round the edge until they part. Keep the dome, the coil behind it and the thin wires untouched.
3. Slide the coil straight back into the magnet.
4. Keep the front plate and its screws.

This works for the SB26ADC. The similar SB26STCN has its front plate glued on and cannot be used.

### Fitting it to the waveguide

1. Cut M4 threads in the two holes in the back of the waveguide, 88.9 mm apart. Without a tap, drive a screw in slowly and back it out again.
2. Set the tweeter on the waveguide. Four small pegs go into the holes where the front plate's screws were. Any of the four positions works.
3. Connect the wires now, while the terminals are easy to reach.
4. Lay the foam ring and the clamp on the back of the tweeter. Tighten the two screws evenly until the foam is squeezed to about half and the tweeter cannot move. Do not go further, because the tweeter's rear cup is thin plastic.
5. Put the whole unit in from the front, with the terminals in two of the four slots in the opening. Fix it with the six M3 screws.

The screws reach about 8 mm into the waveguide and stop about 2 mm short of the bottom of the holes. The clamp and screws end 62 mm behind the front.

Checked in CAD for both cabinets: the clamp touches nothing else, and the assembled unit passes through the opening. The tweeter's inner sizes were scaled from the datasheet drawing, and the width of its terminals is assumed to be 3 mm. Measure both on the real tweeter before printing the front.

## Cabinet: Classic

CAD file: [`cad/designs/classic.py`](../cad/designs/classic.py), with shared sizes in [`cad/params.py`](../cad/params.py). It is made for [CAAD](https://caad.vercel.app) and build123d 0.13.

| Printed part | Size (mm) | Print position |
|---|---|---|
| Body | 170 × 225 × 255 | Front on the bed |
| Back panel | 170 × 255 × 18 | Outside on the bed |
| Port, two halves | 126 × 132 × 23 each | On the flat outer side |
| Port flare | Ø58 × 14 | Wide mouth up |
| Tweeter clamp | 100 × 60 × 8 | Flat |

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

## Cabinet: Vortex

CAD file: [`cad/designs/vortex.py`](../cad/designs/vortex.py). A seashell: an oval front grows into a shell with 14 leaning ridges, which twist 75° back to a raised tail and end in a trumpet, the port.

| Printed part | Size (mm) | Print position |
|---|---|---|
| Body | 217 × 247 × 255 | Front rim on the bed |
| Front | 202 × 15 × 252 | Back on the bed |
| Port with trumpet | Ø99 × 195 | Trumpet on the bed |
| Foot | 134 × 168 × 44 | Bottom on the bed |
| Foot cover | 46 × 126 × 2 | Flat |
| Tweeter clamp | 100 × 60 × 8 | Flat |

- **Size:** 217 × 278 × 275 mm (W × H × D), clearly larger than the Classic. The round shape holds less air for its outside size.
- **Volume:** 6.2 litres of air, measured in the model. The space taken by the woofer and the crossover parts is estimated.
- **Port:** 36 mm bore, 196 mm long, flared at both ends, tuned to about 50 Hz. The air moves about 23% faster than in the Classic's 40 mm port, so port noise comes a little earlier.
- **Crossover:** the same 130 × 90 × 45 mm space, on four brackets behind the woofer. The front comes off first. The board goes in upright, is turned, and is then lowered into place. This path is checked in CAD.
- **Front screws:** ten M3 screws under the flanges of the drivers, so none show.
- **Cable:** runs through the foot to binding posts at the back.
- **Sand:** 0.86 litres, about 1.4 kg, poured in at the open tail. The port then closes the gap.

Checked in CAD: every part is one valid solid, no parts overlap, and all fit a 256 mm bed.

Known weak points:

- The port is glued with silicone, so changing the tuning later means cutting it loose.
- The sand layer is about 5 mm on average, against 6.8 mm in the Classic.
- Parts of the shell lean out up to about 55° from vertical when printed, so a test print of a section is wise.
- The shell is built by code rather than simple sketches. In CAAD it takes most of a minute to rebuild, and it is best changed through the numbers at the top of the file.
- Changing the shape changes the volume, so the tuning has to be checked again.

## 3D models on the home page

The models are made with `tools/export_web.py`:

```
uv run --python 3.12 --with build123d==0.13.0 tools/export_web.py classic vortex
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
| Tweeter held by a clamp | The waveguide has two holes meant for it, and the tweeter can be taken out again |
| EQ on the computer | Extends the bass at no cost. The speaker also works without it |

## Open questions

- Skin thickness, ribs, sealing and sand filling, to be tested on a small sample
- Which of the two cabinets to build
- Whether the tweeter clamp and the slots for its terminals fit the real tweeter
- Whether the SB26ADC is available. In December 2026 it was expected on 20 January 2027
- Final crossover, after measurements

## Sources

- [SB13PFCR25-8 datasheet](https://docs.soundimports.eu/5in-SB13PFCR25-8-data-sheet.pdf)
- [SB26ADC-C000-4 datasheet](https://docs.soundimports.eu/pdf_SB%20Acoustics_SB26ADC-C000-4_1.pdf)
- [Augerpro waveguides for the SB26](https://www.somasonus.net/sb-acoustics-sb26). No licence is stated there, so the files are linked and not included in this repository
- Removing the tweeter's front plate: [a builder's account](https://www.diyaudio.com/community/threads/open-source-waveguides-for-cnc-3d-printing.318190/page-130), [advice from the waveguide's designer](https://www.diyaudio.com/community/goto/post?id=6397648)
- [The clamp bar and M4 holes, and the glued SB26STCN](https://www.diyaudio.com/community/goto/post?id=6832066)
- [Anycubic Kobra X](https://store.anycubic.com/products/kobra-x)
