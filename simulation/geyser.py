"""Simulate the bass of the Geyser: a sealed box with heavy EQ, and what limits it.

Standard library only. Run from anywhere:

    uv run simulation/geyser.py      (or: python simulation/geyser.py)

Writes docs/geyser-data.js (used by docs/geyser.html) and prints a summary.
All levels are at 1 m into half space (speaker near a wall or on a floor), without room gain.
"""
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "geyser-data.js"
RHO, C = 1.2, 343.0

# Drivers: fs (Hz), Qms, Re (ohm), Bl (Tm), Mms (kg), Sd (m2), Xmax (mm)
E150 = dict(fs=40.0, qms=2.94, re=6.6, bl=9.8, mms=26.6e-3, sd=95e-4, xmax=14.7)      # coils in series
W5 = dict(fs=45.0, qms=3.56, re=3.4, bl=7.17, mms=28.8e-3, sd=94e-4, xmax=9.25)       # Tang Band W5-1138SMF
TC9 = dict(fs=130.0, qms=2.97, re=6.2, bl=3.01, mms=2.67e-3, sd=36.3e-4, xmax=2.55)     # Peerless TC9FD18-08
# Passive radiator Epique E150HE-PR: Sd (m2), Cms (m/N), Rms (kg/s), Xmech (mm)
PR_SD, PR_CMS, PR_RMS, PR_X = 95e-4, 0.38e-3, 4.29, 19.0

VB_L = 2.0          # air behind the woofer: CAD model, with 0.75 l estimated for the woofer itself
VC_L = 0.40         # air behind the full-range driver, from the CAD model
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


def sealed(d, vb):
    """Resonance and Q of a driver in a sealed box."""
    ws = 2 * math.pi * d["fs"]
    vas = RHO * C * C * d["sd"] ** 2 / (ws * ws * d["mms"]) * 1e3
    qes = ws * d["mms"] * d["re"] / d["bl"] ** 2
    k = math.sqrt(1 + vas / vb)
    return d["fs"] * k, k / (1 / qes + 1 / d["qms"])


def impedance(d, vb, f):
    """Size of the impedance (ohm), without the coil's own inductance."""
    s = 2j * math.pi * f
    ws = 2 * math.pi * d["fs"]
    cab = vb * 1e-3 / (RHO * C * C)
    z_mech = (s * d["mms"] + ws * d["mms"] / d["qms"] + ws * ws * d["mms"] / s
              + d["sd"] ** 2 / (s * cab + 2 * math.pi * 40 * cab / QL))
    return abs(d["re"] + d["bl"] ** 2 / z_mech)


def second_order(f, f0, high):
    """2nd order Butterworth low-pass or high-pass; two in a row make a Linkwitz-Riley."""
    h = 1j * f / f0
    return (h * h if high else 1) / (h * h + h * math.sqrt(2) + 1)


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


def main():
    fc, qtc = sealed(E150, VB_L)
    lt = linkwitz(fc, qtc, F_TARGET, 0.707)
    # The full range gets the same treatment: with one more 2nd order high-pass it becomes the crossover
    fr_fc, fr_q = sealed(TC9, VC_L)
    lt_fr = linkwitz(fr_fc, fr_q, XO, 0.707)
    volts = 2 * RAIL                       # each 4 ohm coil has its own channel, the same as 96 V in series
    f = [20 * 2 ** (i / 24) for i in range(136)]
    raw = [db(box(E150, VB_L, a)[0] * 2.83) for a in f]
    ref = db(box(E150, VB_L, 200)[0] * 2.83)
    shift = 80 - ref                       # drawn at a normal listening level of 80 dB
    eq = [v + biquad_db(lt, a) for v, a in zip(raw, f)]
    # Both drivers through the crossover, in phase at 280 Hz once the delay is set
    woofer = [second_order(a, F_TARGET, True) * second_order(a, XO, False) ** 2 for a in f]
    fullrange = [second_order(a, XO, True) ** 2 for a in f]
    on_chart = lambda v: 80 + 20 * math.log10(max(abs(v), 1e-6))
    top = [loudest(E150, VB_L, a, volts, P_MAX)[0] for a in f]
    summary = {"vb_l": VB_L, "fc_hz": round(fc, 1), "qtc": round(qtc, 2), "ref_2v83_db": round(ref, 1),
               "boost_30hz_db": round(biquad_db(lt, 30), 1), "boost_20hz_db": round(biquad_db(lt, 20), 1),
               "linkwitz_b0_b1_b2_a1_a2": lt,
               "fullrange_fc_hz": round(fr_fc, 1), "fullrange_qtc": round(fr_q, 2), "fullrange_linkwitz": lt_fr, "max": {}, "alternatives_30hz": {}}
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
    summary["air_spring_volume_change_pct"] = round(E150["sd"] * summary["max"][30]["mm"] / VB_L * 100, 1)
    pr = pr_mass_for(3.0, 30)
    r1 = lambda values: [round(v, 1) for v in values]
    data = {"f": r1(f), "eq": r1(v + shift for v in eq), "raw": r1(v + shift for v in raw), "max": r1(top),
            "max_pr": r1(loudest(E150, 3.0, a, volts, P_MAX, pr)[0] for a in f),
            "max_w5": r1(loudest(W5, VB_L, a, RAIL, P_MAX)[0] for a in f),
            "woofer": r1(map(on_chart, woofer)), "fullrange": r1(map(on_chart, fullrange)),
            "sum": r1(on_chart(a + b) for a, b in zip(woofer, fullrange)),
            "z_coil": r1(impedance(E150, VB_L, a) / 2 for a in f),
            "z_fullrange": r1(impedance(TC9, VC_L, a) for a in f)}
    OUT.write_text("// Generated by simulation/geyser.py - do not edit\n"
                   "window.SPEAKER_DATA = " + json.dumps({"summary": summary, "geyser": data}, separators=(",", ":")) + ";\n",
                   encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=1))
    if abs(max(eq) - ref) > 1.5:
        print("warning: the EQ curve is not flat")


if __name__ == "__main__":
    main()
