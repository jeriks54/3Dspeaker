"""Simulate the bass of the Geyser: a sealed box with heavy EQ, and what limits it.

Standard library only. Run from anywhere:

    uv run simulation/geyser.py      (or: python simulation/geyser.py)

Writes docs/geyser-data.json and docs/geyser-bass.svg and prints a summary.
All levels are at 1 m into half space (speaker near a wall or on a floor), without room gain.
"""
import json
import math
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
RHO, C = 1.2, 343.0

# Drivers: fs (Hz), Qms, Re (ohm), Bl (Tm), Mms (kg), Sd (m2), Xmax (mm)
E150 = dict(fs=40.0, qms=2.94, re=6.6, bl=9.8, mms=26.6e-3, sd=95e-4, xmax=14.7)      # coils in series
W5 = dict(fs=45.0, qms=3.56, re=3.4, bl=7.17, mms=28.8e-3, sd=94e-4, xmax=9.25)       # Tang Band W5-1138SMF
# Passive radiator Epique E150HE-PR: Sd (m2), Cms (m/N), Rms (kg/s), Xmech (mm)
PR_SD, PR_CMS, PR_RMS, PR_X = 95e-4, 0.38e-3, 4.29, 19.0

VB_L = 2.0          # air behind the woofer: CAD model, with 0.75 l estimated for the woofer itself
QL = 15.0           # leakage and absorption, assumed
RAIL = 48.0         # amplifier supply, V
P_MAX = 180.0       # limiter for the woofer, W, set by the 220 W power supply
F_TARGET = 30.0     # -3 dB point with EQ
FS_DSP = 48000.0
XO = 280.0          # crossover, Linkwitz-Riley 4th order


def box(d, vb, f, pr_mass=None):
    """Per volt RMS: complex pressure (Pa), excursion and PR excursion (mm peak), current (A)."""
    s = 2j * math.pi * f
    ws = 2 * math.pi * d["fs"]
    cab = vb * 1e-3 / (RHO * C * C)
    y = s * cab + 2 * math.pi * 40 * cab / QL
    y_pr = 2 * PR_SD ** 2 / (s * pr_mass + PR_RMS + 1 / (s * PR_CMS)) if pr_mass else 0
    z_box = 1 / (y + y_pr)
    z_mech = s * d["mms"] + ws * d["mms"] / d["qms"] + ws * ws * d["mms"] / s + d["sd"] ** 2 * z_box
    v = d["bl"] / d["re"] / (z_mech + d["bl"] ** 2 / d["re"])
    u_pr = d["sd"] * v * z_box * y_pr
    p = RHO * s * (d["sd"] * v - u_pr) / (2 * math.pi)
    mm = math.sqrt(2) * 1e3 / abs(s)
    return p, abs(v) * mm, abs(u_pr) / (2 * PR_SD) * mm, abs((1 - d["bl"] * v) / d["re"])


def db(p):
    return 20 * math.log10(abs(p) / 2e-5)


def loudest(d, vb, f, volts, watts, pr_mass=None):
    """Loudest clean level (dB) and what stops it."""
    p, x, xp, i = box(d, vb, f, pr_mass)
    limits = {"cone travel": d["xmax"] / x, "voltage": volts / math.sqrt(2),
              "power": math.sqrt(watts / d["re"]) / i}
    if pr_mass:
        limits["radiator travel"] = PR_X / xp
    why = min(limits, key=limits.get)
    a = limits[why]
    return db(p * a), why, x * a, (i * a) ** 2 * d["re"]


def pr_mass_for(vb, fb):
    k = RHO * C * C * 2 * PR_SD ** 2 / (vb * 1e-3) + 1 / PR_CMS
    return k / (2 * math.pi * fb) ** 2


def linkwitz(f0, q0, fp, qp):
    """Linkwitz transform as one biquad: b0 b1 b2 a1 a2 (a0 = 1), bilinear with prewarping at fp."""
    w0, wp = 2 * math.pi * f0, 2 * math.pi * fp
    k = wp / math.tan(wp / (2 * FS_DSP))
    b = (k * k + w0 / q0 * k + w0 * w0, 2 * (w0 * w0 - k * k), k * k - w0 / q0 * k + w0 * w0)
    a = (k * k + wp / qp * k + wp * wp, 2 * (wp * wp - k * k), k * k - wp / qp * k + wp * wp)
    return [round(v / a[0], 9) for v in (*b, a[1], a[2])]


def biquad_db(c, f):
    z = complex(math.cos(2 * math.pi * f / FS_DSP), -math.sin(2 * math.pi * f / FS_DSP))
    return 20 * math.log10(abs((c[0] + c[1] * z + c[2] * z * z) / (1 + c[3] * z + c[4] * z * z)))


def svg(f, series):
    """A static line chart that follows light and dark mode."""
    w, h, l, r, t, b = 760, 410, 46, 176, 30, 40
    lo, hi, f0, f1 = 50, 110, f[0], f[-1]
    X = lambda v: l + (w - l - r) * math.log(v / f0) / math.log(f1 / f0)
    Y = lambda v: t + (h - t - b) * (hi - v) / (hi - lo)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="Bass level against frequency">',
         "<style>text{font:13px system-ui,sans-serif;fill:#666}.g{stroke:#e4e4e4}.m{stroke:#999;stroke-dasharray:4 4}"
         ".l{fill:none;stroke-width:2.2;stroke-linejoin:round}.b{fill:#fff}"
         "@media(prefers-color-scheme:dark){text{fill:#aaa}.g{stroke:#333}.b{fill:#191919}}</style>",
         f'<rect class="b" width="{w}" height="{h}"/>']
    for v in range(lo, hi + 1, 10):
        o.append(f'<path class="g" d="M{l} {Y(v):.1f}H{w-r}"/><text x="{l-8}" y="{Y(v)+4:.1f}" text-anchor="end">{v}</text>')
    for v in (20, 30, 40, 60, 100, 200):
        o.append(f'<text x="{X(v):.1f}" y="{h-20}" text-anchor="middle">{v}</text>')
    o.append(f'<path class="m" d="M{X(30):.1f} {t}V{h-b}"/><text x="{w-r}" y="{h-4}" text-anchor="end">Hz</text><text x="4" y="14">dB at 1 m</text>')
    for name, color, ys in series:
        pts = [(X(a), Y(v)) for a, v in zip(f, ys) if lo <= v <= hi]
        o.append(f'<path class="l" stroke="{color}" d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + '"/>')
        nudge = 14 if "without" in name else -6 if "With EQ" in name else 4      # two curves end together
        o.append(f'<path class="l" stroke="{color}" d="M{w-r+8} {pts[-1][1]+nudge-4:.1f}h12"/>')
        for k, line in enumerate(name.split("|")):
            o.append(f'<text x="{w-r+26}" y="{pts[-1][1]+nudge+16*k:.1f}">{line}</text>')
    return "\n".join(o + ["</svg>", ""])


def main():
    vas = RHO * C * C * E150["sd"] ** 2 / ((2 * math.pi * E150["fs"]) ** 2 * E150["mms"]) * 1e3
    qes = 2 * math.pi * E150["fs"] * E150["mms"] * E150["re"] / E150["bl"] ** 2
    k = math.sqrt(1 + vas / VB_L)
    fc, qtc = E150["fs"] * k, k / (1 / qes + 1 / E150["qms"])
    lt = linkwitz(fc, qtc, F_TARGET, 0.707)
    volts = 2 * RAIL                       # each 4 ohm coil has its own channel, the same as 96 V in series
    f = [20 * 2 ** (i / 24) for i in range(81)]
    raw = [db(box(E150, VB_L, a)[0] * 2.83) for a in f]
    ref = db(box(E150, VB_L, 200)[0] * 2.83)
    shift = 80 - ref                       # drawn at a normal listening level of 80 dB
    eq = [v + biquad_db(lt, a) for v, a in zip(raw, f)]
    top = [loudest(E150, VB_L, a, volts, P_MAX)[0] for a in f]
    summary = {"vb_l": VB_L, "fc_hz": round(fc, 1), "qtc": round(qtc, 2), "ref_2v83_db": round(ref, 1),
               "boost_30hz_db": round(biquad_db(lt, 30), 1), "boost_20hz_db": round(biquad_db(lt, 20), 1),
               "linkwitz_b0_b1_b2_a1_a2": lt, "max": {}, "alternatives_30hz": {}}
    for a in (25, 30, 35, 40, 50, 63, 80, 100):
        level, why, x, watts = loudest(E150, VB_L, a, volts, P_MAX)
        summary["max"][a] = {"db": round(level, 1), "limit": why, "mm": round(x, 1), "w": round(watts)}
    alt = {"E150 sealed 2.0 l, as designed": loudest(E150, VB_L, 30, volts, P_MAX),
           "E150 sealed 2.0 l, one channel": loudest(E150, VB_L, 30, RAIL, P_MAX),
           "E150 sealed 3.0 l": loudest(E150, 3.0, 30, volts, P_MAX),
           "E150 + 2 passive radiators, 3.0 l": loudest(E150, 3.0, 30, volts, P_MAX, pr_mass_for(3.0, 30)),
           "E150 + 2 passive radiators, 5.0 l": loudest(E150, 5.0, 30, volts, P_MAX, pr_mass_for(5.0, 30)),
           "Tang Band W5-1138SMF sealed 2.0 l": loudest(W5, VB_L, 30, RAIL, P_MAX)}
    summary["alternatives_30hz"] = {n: {"db": round(v[0], 1), "limit": v[1], "w": round(v[3])} for n, v in alt.items()}
    summary["pr_mass_each_g"] = {str(v): round(pr_mass_for(v, 30) * 1e3) for v in (3.0, 5.0)}
    summary["port_40mm_length_m"] = round((23562.5 * 16 / (900 * VB_L) - 0.732 * 4) / 100, 2)
    volume = 1.2 * E150["sd"] * summary["max"][30]["mm"] / VB_L / 1e-3 * 1e-3      # rough 2nd harmonic of the air spring
    summary["air_spring_volume_change_pct"] = round(volume / 1.2 * 100, 1)
    DOCS.joinpath("geyser-data.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
    DOCS.joinpath("geyser-bass.svg").write_text(svg(f, [
        ("Loudest clean|bass it can play", "#f47230", top),
        ("With EQ, at 80 dB", "#257de0", [v + shift for v in eq]),
        ("Same, without EQ", "#9a9a9a", [v + shift for v in raw])]), encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=1))
    if abs(max(eq) - ref) > 1.5:
        print("warning: the EQ curve is not flat")


if __name__ == "__main__":
    main()
