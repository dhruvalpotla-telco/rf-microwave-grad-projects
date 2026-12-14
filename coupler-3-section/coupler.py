#!/usr/bin/env python3
"""Three-section 20 dB coupled-line coupler, centre 3 GHz: design and why microstrip loses directivity.

Design: maximally flat (binomial) symmetric 3-section coupler (Pozar, Microwave Engineering, sec. 7.6).
For N = 3 the voltage coupling is C(theta) = 2 sin(theta) [C1 cos(2 theta) + C2/2].
Maximally flat at theta = 90 deg gives C2 = 10 C1, and midband C = C2 - 2 C1 = 8 C1.

Analysis: even/odd-mode decomposition. Each mode sees a cascade of three quarter-wave lines
(impedances Z0e_i or Z0o_i). With reflection G and transmission T of each mode:
  coupled = (Ge - Go)/2, through = (Te + To)/2, isolated = (Te - To)/2, return = (Ge + Go)/2.
In stripline both modes travel at the same speed. In microstrip the even mode sees more dielectric
(higher effective permittivity), so the two modes slip in phase and the isolated port leaks.

usage: python coupler.py   -> prints the design table, writes coupler.png
"""
import numpy as np

Z0, F0 = 50.0, 3e9
C_DB = 20.0

def design(c_db=C_DB):
    c = 10 ** (-c_db / 20)
    c1 = c / 8
    cs = [c1, 10 * c1, c1]
    return [(ci, Z0 * np.sqrt((1 + ci) / (1 - ci)), Z0 * np.sqrt((1 - ci) / (1 + ci))) for ci in cs]

def mode(zs, theta):
    """Cascade of lines (impedance zs, electrical length theta each) between Z0 ports -> (G, T)."""
    A, B, C, D = 1, 0, 0, 1
    for z in zs:
        a, b, c, d = np.cos(theta), 1j * z * np.sin(theta), 1j * np.sin(theta) / z, np.cos(theta)
        A, B, C, D = A * a + B * c, A * b + B * d, C * a + D * c, C * b + D * d
    den = A + B / Z0 + C * Z0 + D
    return (A + B / Z0 - C * Z0 - D) / den, 2 / den

def response(f, eps_even=1.0, eps_odd=1.0):
    secs = design()
    th = np.pi / 2 * f / F0
    ge, te = mode([s[1] for s in secs], th * np.sqrt(eps_even / eps_odd))  # even mode runs electrically longer
    go, to = mode([s[2] for s in secs], th)
    db = lambda x: 20 * np.log10(np.abs(x) + 1e-15)
    return db((ge - go) / 2), db((te - to) / 2), db((ge + go) / 2)

if __name__ == "__main__":
    print("section  C (voltage)  Z0e (ohm)  Z0o (ohm)")
    for i, (c, ze, zo) in enumerate(design(), 1):
        print(f"{i:>7}  {c:11.4f}  {ze:9.2f}  {zo:9.2f}")
    f = np.linspace(0.5e9, 5.5e9, 1001)
    k = np.argmin(abs(f - F0))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    for ratio, style in [(1.0, "-"), (1.05, "--"), (1.10, ":")]:
        cpl, iso, ret = response(f, ratio, 1.0)
        d = cpl[k] - iso[k]
        print(f"even/odd eps ratio {ratio:.2f}: coupling {cpl[k]:6.2f} dB, directivity " + ("ideal (no leak)" if d > 100 else f"{d:5.1f} dB") + " at 3 GHz")
        lab = "equal mode speeds (stripline)" if ratio == 1 else f"eps_even/eps_odd = {ratio:.2f}"
        ax[0].plot(f / 1e9, cpl, "k" + style, label=lab)
        ax[1].plot(f / 1e9, cpl - iso, "k" + style, label=lab)
    ax[0].set(xlabel="Frequency (GHz)", ylabel="Coupling (dB)", ylim=(-40, -10), title="Coupling")
    ax[1].set(xlabel="Frequency (GHz)", ylabel="Directivity (dB)", ylim=(0, 60), title="Directivity")
    ax[1].text(3, 55, "stripline: no leak at all (off the scale)", ha="center", fontsize=8)
    for a in ax: a.grid(alpha=.3); a.legend(fontsize=8, loc="lower left")
    fig.tight_layout(); fig.savefig("coupler.png", dpi=150)
