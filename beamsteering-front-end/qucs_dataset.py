#!/usr/bin/env python3
"""Small reader for Qucs 0.0.19 datasets.

Usage: python qucs_dataset.py qucs/results/wilkinson_4to1_combiner.dat
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np

_OPEN = re.compile(r"^<(indep|dep)\s+([^\s>]+)(?:\s+[^>]*)?>$")


def _number(value: str) -> complex | float:
    """Convert Qucs' ``a+jb`` notation (including ``-jb``) to a Python number."""
    value = value.strip()
    if "j" not in value:
        return float(value)
    # Qucs writes e.g. +1e-2+j3e-2, +j3e-2, or -j3e-2 (rather than
    # Python's +1e-2+3e-2j notation).
    before, imag = value.split("j", 1)
    sign = 1.0
    if before.endswith(("+", "-")):
        sign = -1.0 if before[-1] == "-" else 1.0
        before = before[:-1]
    real = float(before) if before else 0.0
    return complex(real, sign * float(imag))


def load_dataset(filename: str | Path) -> dict[str, np.ndarray]:
    """Return every independent and dependent Qucs variable as a NumPy array.

    The native files are a sequence of ``<indep ...>`` and ``<dep ...>`` blocks.
    Qucs may add dimensional metadata after a dependent name; values remain one per
    line, so this reader deliberately preserves the flat native ordering.
    """
    lines = Path(filename).read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "<Qucs Dataset 0.0.19>":
        raise ValueError(f"not a Qucs Dataset 0.0.19 file: {filename}")
    result: dict[str, np.ndarray] = {}
    i = 1
    while i < len(lines):
        match = _OPEN.match(lines[i].strip())
        if not match:
            i += 1
            continue
        kind, name = match.groups()
        end = f"</{kind}>"
        i += 1
        values = []
        while i < len(lines) and lines[i].strip() != end:
            if lines[i].strip():
                values.append(_number(lines[i]))
            i += 1
        if i == len(lines):
            raise ValueError(f"unterminated {kind} block for {name}")
        result[name] = np.asarray(values, dtype=complex if any(isinstance(v, complex) for v in values) else float)
        i += 1
    return result


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: python qucs_dataset.py FILE.dat")
    data = load_dataset(sys.argv[1])
    for name, values in data.items():
        print(f"{name:<24} {values.size:>5}  {values.dtype}")


if __name__ == "__main__":
    main()
