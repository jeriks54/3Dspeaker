"""Simulate the 3Dspeaker bass response and driver impedance.

Standard library only. Run from anywhere:

    uv run simulation/simulate.py      (or: python simulation/simulate.py)

Writes docs/data.js (used by the home page) and prints a summary.
All levels are for 2.83 V at 1 m into half space.
"""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "docs" / "data.js"

RHO, C = 1.2, 343.0
VIN = 2.83

# SB Acoustics SB13PFCR25-8, datasheet rev. 1 (2019-02-15)
FS, QES, QMS, VAS_L, RE, SD_CM2, XMAX_MM = 45.0, 0.39, 2.2, 13.4, 5.6, 87.0, 4.5

VB_L = 6.3          # net volume, litres
FB = 50.0           # port tuning, Hz
QL = 10.0           # leakage losses, assumed
R_COIL = 0.4        # allowance for the future woofer crossover coil, ohm
PORT_D_MM = 40.0

# Computer EQ: peaking filter plus 2nd order high-pass (same as Equalizer APO)
EQ_F, EQ_GAIN, EQ_Q = 47.0, 6.0, 1.6
HP_F, HP_Q = 35.0, 0.707

SD = SD_CM2 * 1e-4
WS = 2 * math.pi * FS
CMS = VAS_L * 1e-3 / (RHO * C * C * SD * SD)
MMS = 1 / (WS * WS * CMS)
RMS = WS * MMS / QMS
BL = math.sqrt(WS * MMS * RE / QES)


def load(name):
    with open(HERE / "data" / f"{name}.csv", newline="") as fh:
        rows = list(csv.reader(fh))[1:]
    return [(float(f), float(v)) for f, v in rows]


def interp(points, f):
    if f <= points[0][0]:
        return points[0][1]
    for (f0, v0), (f1, v1) in zip(points, points[1:]):
        if f <= f1:
            return v0 + (v1 - v0) * math.log(f / f0) / math.log(f1 / f0)
    return points[-1][1]


def box(f, ported, r_series=0.0, vin=VIN):
    """Return SPL (dB), cone excursion (mm peak), port velocity (m/s peak)
    and the motional impedance (ohm, complex)."""
    w = 2 * math.pi * f
    s = 1j * w
    cab = VB_L * 1e-3 / (RHO * C * C)
    wb = 2 * math.pi * FB
    y_port = wb * wb * cab / s if ported else 0
    y_leak = wb * cab / QL if ported else 0
    z_box = 1 / (s * cab + y_port + y_leak)
    z_mech = s * MMS + RMS + 1 / (s * CMS) + SD * SD * z_box
    rt = RE + r_series
    v = BL * vin / rt / (z_mech + BL * BL / rt)
    p_box = SD * v * z_box
    u_port = p_box * y_port
    u_total = SD * v - u_port - p_box * y_leak
    spl = 20 * math.log10(abs(RHO * w * u_total / (2 * math.pi)) / 2e-5)
    excursion = abs(v) / w * math.sqrt(2) * 1e3
    area = math.pi * (PORT_D_MM / 2000) ** 2
    return spl, excursion, abs(u_port) / area * math.sqrt(2), BL * BL / z_mech


def eq_db(f):
    s = 1j * f / EQ_F
    a = 10 ** (EQ_GAIN / 40)
    peak = (s * s + s * a / EQ_Q + 1) / (s * s + s / (a * EQ_Q) + 1)
    h = 1j * f / HP_F
    highpass = h * h / (h * h + h / HP_Q + 1)
    return 20 * math.log10(abs(peak * highpass))


def fit_coil(z_data):
    """Fit Z = RE + k (jw)^n to the datasheet curve above resonance."""
    pts = [(2 * math.pi * f, z) for f, z in z_data if 300 <= f <= 15000]
    best = None
    for i in range(40, 91):
        n = i / 100
        ph = complex(math.cos(n * math.pi / 2), math.sin(n * math.pi / 2))
        for j in range(400):
            k = 10 ** (-4 + j / 100)
            if not 1 < k * (2 * math.pi * 1e4) ** n < 60:
                continue
            e = sum(math.log(abs(RE + k * w ** n * ph) / z) ** 2 for w, z in pts)
            if best is None or e < best[0]:
                best = (e, k, n, ph)
    return best[1:]


def cutoff(freqs, spl, ref, drop):
    """Highest frequency below 150 Hz where the response is `drop` dB down."""
    for i in range(len(freqs) - 1, -1, -1):
        if freqs[i] < 150 and spl[i] < ref - drop:
            return freqs[i]
    return None


def main():
    w_spl, w_z = load("sb13pfcr25-8_spl"), load("sb13pfcr25-8_impedance")
    t_spl, t_z = load("sb26adc-c000-4_spl"), load("sb26adc-c000-4_impedance")
    k, n, ph = fit_coil(w_z)

    # Fine grid for the summary
    fine = [20 * 2 ** (i / 200) for i in range(800)]
    summary = {}
    for name, ported, use_eq in (("sealed", 0, 0), ("ported", 1, 0), ("ported_eq", 1, 1)):
        spl = [box(f, ported, R_COIL)[0] + (eq_db(f) if use_eq else 0) for f in fine]
        ref = box(200, ported, R_COIL)[0]
        summary[name] = {"f3": round(cutoff(fine, spl, ref, 3), 1),
                         "f6": round(cutoff(fine, spl, ref, 6), 1),
                         "ref": round(ref, 1)}
    # Loudest level (reference band) before Xmax with EQ on, from 40 Hz up
    limits = []
    for f in fine:
        if f >= 40:
            _, x, _, _ = box(f, 1, R_COIL)
            limits.append((20 * math.log10(XMAX_MM / x) - eq_db(f), f))
    head, at = min(limits)
    summary["eq_max_level_db"] = round(summary["ported_eq"]["ref"] + head, 1)
    summary["eq_max_level_limited_at_hz"] = round(at, 1)
    summary["eq_max_level_volts"] = round(VIN * 10 ** (head / 20), 1)
    summary["port_velocity_at_90db"] = round(max(
        box(f, 1, R_COIL)[2] * 10 ** ((90 - summary["ported_eq"]["ref"] + eq_db(f)) / 20)
        for f in fine if f < 120), 1)
    d = PORT_D_MM / 10
    summary["port_length_mm"] = round((23562.5 * d * d / (FB * FB * VB_L) - 0.732 * d) * 10)

    bass_f = [20 * 2 ** (i / 24) for i in range(96)]
    bass = {"f": [round(f, 1) for f in bass_f],
            "sealed": [round(box(f, 0, R_COIL)[0], 2) for f in bass_f],
            "ported": [round(box(f, 1, R_COIL)[0], 2) for f in bass_f],
            "ported_eq": [round(box(f, 1, R_COIL)[0] + eq_db(f), 2) for f in bass_f]}

    full_f = [20 * 2 ** (i / 24) for i in range(240)]
    woofer, w_imp = [], []
    for f in full_f:
        spl, _, _, z_mot = box(f, 1)
        # Box model below 300 Hz, datasheet curve above 500 Hz, blended between
        m = min(1, max(0, math.log(f / 300) / math.log(500 / 300)))
        woofer.append(round((1 - m) * spl + m * interp(w_spl, f), 2))
        w_imp.append(round(abs(RE + k * (2 * math.pi * f) ** n * ph + z_mot), 2))
    in_range = [f >= 103 for f in full_f]
    raw = {"f": [round(f, 1) for f in full_f], "woofer": woofer,
           "tweeter": [round(interp(t_spl, f), 2) if ok else None for f, ok in zip(full_f, in_range)]}
    imp = {"f": raw["f"], "woofer": w_imp,
           "tweeter": [round(interp(t_z, f), 2) if ok else None for f, ok in zip(full_f, in_range)]}
    summary["woofer_min_ohm"] = min(w_imp)
    summary["tweeter_min_ohm"] = min(v for v in imp["tweeter"] if v)

    data = {"summary": summary, "bass": bass, "raw": raw, "impedance": imp}
    OUT.write_text("// Generated by simulation/simulate.py - do not edit\n"
                   "window.SPEAKER_DATA = " + json.dumps(data, separators=(",", ":")) + ";\n",
                   encoding="utf-8", newline="\n")
    print(f"Mms {MMS*1e3:.1f} g, Bl {BL:.2f} Tm, coil k={k:.4g} n={n}")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
