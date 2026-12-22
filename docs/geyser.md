# Geyser: design notes

Status: **first version, design stage** (22 December 2026). Nothing has been built or measured. All performance figures are simulated or come from datasheets.

## Goal

The smallest printed active speaker that still plays down to 30 Hz, is fun to listen to and is good value. The budget may be higher than for the first speaker if it buys better sound in a smaller box.

On 22 December 2026 Jonas chose the smallest size over louder deep bass or a lower price.

Not specified, so assumed: one speaker first (a second can follow for stereo), and PETG on the same Anycubic Kobra X.

## Specification

| | |
|---|---|
| Type | Active 2-way, sealed, with digital EQ |
| Woofer | Dayton Audio Epique E150HE-44 (5.5"), firing up |
| Full range | Peerless TC9FD18-08 (3.5"), firing forward |
| Crossover | About 280 Hz, 4th order, in the amplifier's processor |
| Amplifier | Wondom JAB6 (AA-JA33288): 4 channels, ADAU1701 processor, Bluetooth and line in |
| Power | External 48 V, 220 W supply (Mean Well GST220A48-R7B) |
| Outside size | Ø176 × 223 mm, about 5.2 litres |
| Air for the woofer | About 2.0 litres |
| Air for the full range | 0.40 litres |
| Bass | -3 dB at 30 Hz with EQ. Loudest at 30 Hz: about 87 dB at 1 m |

## Cost

Prices including VAT, seen 22 December 2026, before shipping.

| Part | Price | Shop |
|---|---|---|
| E150HE-44 | €169.95 | [SoundImports](https://www.soundimports.eu/dayton-audio-e150he-44.html) |
| TC9FD18-08 | €34.95 | [SoundImports](https://www.soundimports.eu/en/peerless-by-tymphany-tc9fd18-08.html) |
| JAB6 | €149.95 (€124.90 at [Audiophonics](https://www.audiophonics.fr/en/amplifier-boards/wondom-aa-ja33288-jab6-p-22461.html)) | [SoundImports](https://www.soundimports.eu/en/sure-electronics-aa-ja33288.html) |
| ICP5 programmer, needed once | €29.95 | [SoundImports](https://www.soundimports.eu/en/sure-electronics-icp5.html), expected 1 January 2027 |
| Power supply | €64.49 | [Voelkner](https://www.voelkner.de/products/902513/Mean-Well-GST220A48-R7B-Tischnetzteil-Festspannung-48-V-DC-4.6A-220W.html) |
| **Total** | **about €449** | |

Filament, screws, inserts, sockets and wire are not included. Delivery of the power supply from Voelkner to Sweden has not been checked. A second speaker driven from the same amplifier would add about €205 in drivers. Each woofer then gets one channel instead of two, which costs about 1 dB at 30 Hz per speaker.

## Why it is built this way

**Sealed, not ported.** A 40 mm port tuned to 30 Hz in this box would have to be about 2 metres long.

**Sealed, not passive radiators.** Loudest level at 30 Hz, simulated:

| Option | At 30 Hz |
|---|---|
| E150HE sealed, 2.0 l (chosen) | 87 dB |
| E150HE sealed, 3.0 l | 90 dB |
| E150HE and two E150HE-PR, 3.0 l | 92 dB |
| E150HE and two E150HE-PR, 5.0 l | 96 dB |
| Tang Band W5-1138SMF sealed, 2.0 l | 86 dB |

Two radiators add about €126. They also need their own stretch of cabinet about 155 mm high, which makes the speaker about 70% bigger. They are the way to go if loudness matters more than size.

**The Tang Band is the budget option.** It costs €54.95, saves €115 and is only about 1 dB quieter at 30 Hz. It is rated for 40 W against 200 W, though, and this design asks for well over 100 W in peaks. It also runs out of cone travel sooner: 9.25 mm against 14.7 mm.

**The size is set by the parts.** The woofer's frame sets the width. The woofer's depth plus the height of the full-range driver sets the height. The amplifier sits behind the full-range driver, so it does not make the speaker bigger, but it does take air from the woofer.

**The woofer fires up.** Nothing needs to be kept clear behind the speaker, and below 280 Hz the direction hardly matters. It also means drinks and dust can fall on the cone.

**The amplifier has its own ventilated bay.** Its heat would build up inside a sealed plastic box.

## Processor settings to start from

Calculated for the simulated box, at 48 kHz. Measure and adjust.

- **Woofer coils:** each 4 Ω coil on its own channel, same signal and same polarity.
- **Bass EQ** (Linkwitz transform, 87.6 Hz Q 0.87 to 30 Hz Q 0.707): b0 1.003830024, b1 -1.994387765, b2 0.990688742, a1 -1.994445576, a2 0.994460955, for the form with a0 = 1 and the feedback terms subtracted. The boost is about 15 dB at 30 Hz.
- **High-pass** at about 20 Hz, to stop inaudible movement.
- **Limiter on the woofer channels:** needed, not optional. 180 W in total for both coils, so that the 220 W supply does not shut down. A limiter that lowers only the deepest bass as the volume goes up will sound best.
- **Crossover:** Linkwitz-Riley 4th order at 280 Hz on the woofer, with a delay for the different positions of the two drivers.
- **Full range** (Linkwitz transform, 247 Hz Q 1.89 to 280 Hz Q 0.707): b0 0.983014799, b1 -1.948315208, b2 0.966319473, a1 -1.948170099, a2 0.949479381. Its own roll-off in the chamber then serves as half of the crossover, so add only a 2nd order Butterworth high-pass at 280 Hz.

## Amplifier board

Wondom JAB6 (AA-JA33288), from the maker's [connection guide](https://www.boomaudio.de/media/pdf/50/05/37/JAB6_ConnectionGuide.pdf) and [Audiophonics](https://www.audiophonics.fr/en/amplifier-boards/wondom-aa-ja33288-jab6-p-22461.html). Not tested.

| Connector | Use in Geyser |
|---|---|
| J21, power, 32 to 48 V | From the 48 V supply. Use both + and both - pins |
| J20, channels 1 and 2 | Full range on 1, because these two have the least noise. 2 is free |
| J19, channels 3 and 4 | One woofer coil each, same polarity |
| J3, line input | Goes to the ADAU1701 and mixes with Bluetooth |
| J1, line input | Not used, because it turns Bluetooth off. The guide says to short its DET. and INR1 pins for Bluetooth |
| J13, programming | ICP5 programmer |

- Set the switch SW1 on the ADAU1701 to "S.S." to run a SigmaStudio program. Its default program there is for 2.1, so Geyser needs its own.
- The board detects the output mode from the speaker cables, so use the 4.0 wiring.
- The guide recommends a 600 W supply (Mean Well LRS-600-48). Geyser uses 220 W with a 180 W limiter on the woofer.
- The fan starts at 55 °C. Keep the Bluetooth antenna away from metal.

## Cabinet

CAD file: [`cad/designs/geyser.py`](../cad/designs/geyser.py). Check it with `tools/check_geyser.py`.

| Printed part | Size (mm) | Print position |
|---|---|---|
| Body | Ø176 × 223 | Standing on its floor |
| Rear cover | 155 × 46 × 100 | Standing |

At most 1.4 kg of PETG, if printed solid. The shell is 5.5 mm thick with 1.2 mm deep flutes. A round shell is stiff against the air pressure inside, so there is no sand.

A 0.6 mm nozzle should suit it: the structural walls are 4 mm or thicker, and the smallest details are the 1.2 mm flutes and the screw holes.

Checked in CAD: every part is one valid solid, no parts overlap, and both fit a 256 mm bed.

## Check before printing

- **Woofer volume:** the 2.0 litres assumes that the woofer itself takes 0.75 litres. The magnet fits: it is 121 mm across, according to [audioXpress](https://audioxpress.com/article/test-bench-the-e150he-44-5-5-full-range-subwoofer-from-the-dayton-audio-epique-line), and the model allows 122 mm.
- **JAB6 inputs:** the [connection guide](https://www.boomaudio.de/media/pdf/50/05/37/JAB6_ConnectionGuide.pdf) ties line input J3 to channels 3 and 4, and J1 to channels 1 and 2 with Bluetooth off. This speaker needs one signal on three channels, so the routing in the processor has to be tested.
- **JAB6 height and hole positions:** not found. The model allows 50 mm of height, and takes the hole spacing from a board of the same size (Dayton KABD-4100).
- **JAB6 heat:** idle power and cooling needs are unknown. Test the board on the bench first.
- **Supports:** the roof over the two lower pockets needs supports. They can be pulled out through the front and rear openings.
- **Sealing:** the wire holes and both driver flanges must be airtight. A small leak whistles at this pressure.
- **Distortion:** at the 30 Hz limit the air in the box is squeezed by about 5%, which adds some distortion. This is not simulated.
- **Level figures:** short bursts, one speaker, near a wall or floor, no room effects.

## Sources

- [E150HE-44 datasheet](https://www.brl.se/bilder/artiklar/pdf/860E150HE4.pdf)
- [E150HE-PR datasheet](https://www.daytonaudio.com/images/resources/295-112--epique-e150he-pr-spec-sheet.pdf)
- [Tang Band W5-1138SMF](https://www.soundimports.eu/en/tang-band-w5-1138smf.html)
- [Dayton KABD-4100](https://www.parts-express.com/Dayton-Audio-KABD-4100-4-x-100W-Bluetooth-Amp-Board-with-DSP-325-434)
