#!/usr/bin/env python3
"""Plot and tabulate the archived Qucs beam-steering simulations."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from qucs_dataset import load_dataset

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "qucs" / "results"
BAND = (5.725e9, 5.875e9)
F0 = 5.8e9


def _db_from_s(data: dict[str, np.ndarray], name: str) -> np.ndarray:
    return 20 * np.log10(np.maximum(np.abs(data[name]), 1e-15))


def _curve(data: dict[str, np.ndarray], preferred: str, fallback: str | None = None) -> np.ndarray:
    if preferred in data:
        return np.real(data[preferred])
    if fallback is not None and fallback in data:
        return _db_from_s(data, fallback)
    raise KeyError(f"neither {preferred} nor {fallback} is present")


def _table(title: str, frequency: np.ndarray, curves: list[tuple[str, np.ndarray]]) -> None:
    band = (frequency >= BAND[0]) & (frequency <= BAND[1])
    print(f"\n{title}")
    print("curve                 5.8 GHz (dB)  min / max in 5.725-5.875 GHz (dB)")
    for name, values in curves:
        at_58 = np.interp(F0, frequency, values)
        print(f"{name:<20} {at_58:>10.2f}     {values[band].min():>7.2f} / {values[band].max():>7.2f}")


def _setup(ax: plt.Axes, title: str, ylabel: str = "Magnitude (dB)") -> None:
    ax.axvspan(BAND[0] / 1e9, BAND[1] / 1e9, color="0.85", zorder=0, label="5.725–5.875 GHz")
    ax.set(xlabel="Frequency (GHz)", ylabel=ylabel, title=title)
    ax.grid(alpha=0.3)


def wilkinson() -> None:
    data = load_dataset(RESULTS / "wilkinson_4to1_combiner.dat")
    f = data["frequency"]
    curves = [("S11", _curve(data, "S11_dB", "S[1,1]"))]
    for port in range(2, 6):
        curves.append((f"S{port}1", _curve(data, f"S{port}1_dB_IL_{port}", f"S[{port},1]")))
    _table("4-to-1 Wilkinson combiner", f, curves)
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    _setup(ax, "4-to-1 Wilkinson combiner")
    for name, values in curves:
        ax.plot(f / 1e9, values, label=name)
    ax.legend(ncol=2, fontsize=8)
    fig.tight_layout(); fig.savefig(HERE / "wilkinson_4to1.png", dpi=150); plt.close(fig)


def phase_shifter() -> None:
    data = load_dataset(RESULTS / "switched_line_phase_shifter.dat")
    f = data["frequency"]
    il = _curve(data, "S21_dB_IL_2", "S[2,1]")
    phase = np.real(data["S21_phase"]) if "S21_phase" in data else np.unwrap(np.angle(data["S[2,1]"])) * 180 / np.pi
    _table("Switched-line phase shifter", f, [("S21 insertion loss", il)])
    mask = (f >= BAND[0]) & (f <= BAND[1])
    print(f"S21 phase (degrees)    {np.interp(F0, f, phase):>10.2f}     {phase[mask].min():>7.2f} / {phase[mask].max():>7.2f}")
    fig, axes = plt.subplots(2, 1, figsize=(7.2, 5.4), sharex=True)
    _setup(axes[0], "Switched-line phase shifter (one simulated state)")
    axes[0].plot(f / 1e9, il, label="S21 insertion loss"); axes[0].legend(fontsize=8)
    _setup(axes[1], "", "Phase (degrees)")
    axes[1].plot(f / 1e9, phase, label="S21 phase"); axes[1].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(HERE / "phase_shifter.png", dpi=150); plt.close(fig)


def network() -> None:
    data = load_dataset(RESULTS / "beamsteering_network.dat")
    f = data["frequency"]
    curves = [("S11", _curve(data, "S11_dB", "S[1,1]"))]
    for port in range(2, 6):
        curves.append((f"S{port}1", _curve(data, f"S{port}1_dB_IL_{port}", f"S[{port},1]")))
    _table("Full beam-steering network", f, curves)
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    _setup(ax, "Beam-steering network: match and four through paths")
    for name, values in curves:
        ax.plot(f / 1e9, values, label=name)
    ax.legend(ncol=2, fontsize=8)
    fig.tight_layout(); fig.savefig(HERE / "beamsteering_network.png", dpi=150); plt.close(fig)


if __name__ == "__main__":
    wilkinson()
    phase_shifter()
    network()
