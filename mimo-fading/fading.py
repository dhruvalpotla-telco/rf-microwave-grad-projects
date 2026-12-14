#!/usr/bin/env python3
"""Rayleigh fading and diversity, rebuilt from two graduate MIMO assignments.

1. Fading channel: a car at 96 km/h receives a 900 MHz carrier, so the maximum Doppler shift is
   fd = v / lambda = 26.67 m/s / 0.333 m = 80 Hz. The channel is generated with Clarke's model as a
   sum of sinusoids (Jakes-style), and its envelope and autocorrelation are checked against theory
   (Rayleigh envelope; autocorrelation J0(2 pi fd tau)).
2. Diversity: BPSK over flat Rayleigh fading, Monte Carlo vs closed form, for
   - 1x1 (no diversity),
   - 1x2 maximal-ratio combining,
   - 2x1 Alamouti space-time code (same total transmit power).
   Both two-branch schemes fall at 20 dB per decade (diversity order 2). Alamouti is 3 dB behind MRC,
   because it splits the transmit power across two antennas.

usage: python fading.py   -> prints checks, writes fading.png and ber.png
"""
import numpy as np
from math import comb

rng = np.random.default_rng(1)

def clarke(fd, fs, n, paths=64):
    t = np.arange(n) / fs
    a = 2 * np.pi * (np.arange(paths) + rng.random(paths)) / paths  # arrival angles
    ph = rng.uniform(0, 2 * np.pi, (2, paths))
    hi = np.cos(2 * np.pi * fd * np.cos(a)[:, None] * t + ph[0][:, None]).sum(0)
    hq = np.cos(2 * np.pi * fd * np.sin(a)[:, None] * t + ph[1][:, None]).sum(0)
    return (hi + 1j * hq) / np.sqrt(paths)

def ber_theory(snr, L):
    """BPSK with L-branch MRC in Rayleigh fading (Proakis 14.4-15); snr = per-branch mean SNR."""
    mu = np.sqrt(snr / (1 + snr))
    return ((1 - mu) / 2) ** L * sum(comb(L - 1 + k, k) * ((1 + mu) / 2) ** k for k in range(L))

def ber_sim(snr_db, scheme, n=2_000_000):
    snr = 10 ** (snr_db / 10)
    b = rng.integers(0, 2, n); s = 1 - 2 * b
    h = lambda *shape: (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / np.sqrt(2)
    w = lambda *shape: (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / np.sqrt(2 * snr)
    if scheme == "1x1":
        g = h(n); y = g * s + w(n); z = np.conj(g) * y
    elif scheme == "1x2 MRC":
        g = h(2, n); y = g * s + w(2, n); z = (np.conj(g) * y).sum(0)
    else:  # 2x1 Alamouti: symbols in pairs, channel constant over two slots, power split in half
        s1, s2 = s[0::2], s[1::2]; m = len(s1)
        h1, h2 = h(m), h(m)
        r1 = (h1 * s1 + h2 * s2) / np.sqrt(2) + w(m)
        r2 = (-h1 * np.conj(s2) + h2 * np.conj(s1)) / np.sqrt(2) + w(m)
        z1 = np.conj(h1) * r1 + h2 * np.conj(r2)
        z2 = np.conj(h2) * r1 - h1 * np.conj(r2)
        z = np.empty(n, complex); z[0::2], z[1::2] = z1, z2
    return np.mean((z.real < 0) != (b == 1))

if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from scipy.special import j0
    v, fc = 96 / 3.6, 900e6
    fd = v / (3e8 / fc)
    print(f"max Doppler fd = {fd:.1f} Hz; normalised to a 30 kHz symbol rate: {fd / 30e3:.5f}")
    fs = 30e3
    hh = clarke(fd, fs, 300_000)
    env = np.abs(hh)
    print(f"mean power {np.mean(env**2):.3f} (expect 1.000); P(envelope < 0.1 rms) = {np.mean(env < 0.1):.4f} (Rayleigh: {1 - np.exp(-0.01):.4f})")
    lags = np.arange(0, int(0.03 * fs))
    acf = np.array([np.mean(hh[:len(hh) - k] * np.conj(hh[k:])).real for k in lags])
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    t = np.arange(3000) / fs * 1e3
    ax[0].plot(t, 20 * np.log10(env[:3000]), "k", lw=.8)
    ax[0].set(xlabel="Time (ms)", ylabel="Envelope (dB)", title=f"Rayleigh fading, fd = {fd:.0f} Hz")
    ax[1].plot(lags / fs * 1e3, acf, "k", label="simulated")
    ax[1].plot(lags / fs * 1e3, j0(2 * np.pi * fd * lags / fs), "k--", label="theory J0(2π fd τ)")
    ax[1].set(xlabel="Lag (ms)", ylabel="Autocorrelation", title="Time correlation")
    for a in ax: a.grid(alpha=.3)
    ax[1].legend(fontsize=8); fig.tight_layout(); fig.savefig("fading.png", dpi=150)

    snr_db = np.arange(0, 31, 3)
    fig, a = plt.subplots(figsize=(5.4, 4))
    for scheme, L, gain, style in [("1x1", 1, 1, "o"), ("1x2 MRC", 2, 1, "s"), ("2x1 Alamouti", 2, .5, "^")]:
        sim = [ber_sim(x, scheme) for x in snr_db]
        th = ber_theory(10 ** (snr_db / 10) * gain, L)
        a.semilogy(snr_db, th, "k-", lw=.8); a.semilogy(snr_db, sim, "k" + style, ms=5, mfc="none", label=scheme)
        i = list(snr_db).index(21)
        print(f"{scheme:<13} BER at 21 dB: sim {sim[i]:.2e}, theory {th[i]:.2e}")
    a.set(xlabel="Mean SNR per receive antenna (dB)", ylabel="Bit error rate", ylim=(1e-6, .5),
          title="BPSK in Rayleigh fading (lines: theory)")
    a.grid(alpha=.3, which="both"); a.legend(fontsize=8); fig.tight_layout(); fig.savefig("ber.png", dpi=150)
