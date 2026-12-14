#!/usr/bin/env python3
"""Rectangular microstrip patch, transmission-line model (Balanis, Antenna Theory, ch. 14).

The textbook starting point for the 5.8 GHz probe-fed patch in this project, compared with the
dimensions that were finally used after tuning in HFSS.

usage: python patch_calc.py [f_GHz eps_r h_mm]     (default: 5.8 3.66 1.524, Rogers RO4350B)
"""
import math, sys

C = 299_792_458.0

def patch(f, er, h):
    w = C / (2 * f) * math.sqrt(2 / (er + 1))
    ee = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 * h / w)
    dl = 0.412 * h * (ee + 0.3) * (w / h + 0.264) / ((ee - 0.258) * (w / h + 0.8))
    l = C / (2 * f * math.sqrt(ee)) - 2 * dl
    return w, l, ee, dl

if __name__ == "__main__":
    f, er, h = (float(x) for x in sys.argv[1:4]) if len(sys.argv) == 4 else (5.8, 3.66, 1.524)
    w, l, ee, dl = patch(f * 1e9, er, h * 1e-3)
    print(f"f = {f} GHz, eps_r = {er}, h = {h} mm")
    print(f"effective permittivity {ee:.3f}, fringing extension dL = {dl * 1e3:.3f} mm per edge")
    print(f"width  W = {w * 1e3:6.2f} mm   (HFSS design after tuning: 16.57 mm)")
    print(f"length L = {l * 1e3:6.2f} mm   (HFSS design after tuning: 12.47 mm)")
