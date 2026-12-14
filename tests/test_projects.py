from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def module(path: str):
    spec = importlib.util.spec_from_file_location(Path(path).stem, ROOT / path)
    result = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(result)
    return result


def test_coupler_design_and_midband_coupling():
    coupler = module("coupler-3-section/coupler.py")
    table = coupler.design()
    assert len(table) == 3
    assert [round(row[1], 2) for row in table] == [50.63, 56.69, 50.63]
    coupling, _, _ = coupler.response(np.array([3e9]), 1.0)
    assert np.isclose(coupling[0], -20.0, atol=0.15)


def test_fading_deep_fade_and_diversity_ber():
    fading = module("mimo-fading/fading.py")
    fading.rng = np.random.default_rng(10)
    envelope = np.abs(fading.clarke(80, 30e3, 120_000))
    fraction = np.mean(envelope < 0.1 * np.sqrt(np.mean(envelope ** 2)))
    assert 0.006 <= fraction <= 0.016
    for scheme, branches, gain in [("1x1", 1, 1), ("1x2 MRC", 2, 1), ("2x1 Alamouti", 2, .5)]:
        fading.rng = np.random.default_rng(20)
        simulated = fading.ber_sim(9, scheme, n=200_000)
        theoretical = fading.ber_theory(10 ** (9 / 10) * gain, branches)
        assert abs(simulated - theoretical) / theoretical < 0.20


def test_patch_default_dimensions():
    patch = module("beamsteering-front-end/patch_calc.py")
    width, length, _, _ = patch.patch(5.8e9, 3.66, 1.524e-3)
    assert np.isclose(width * 1e3, 16.9, atol=.2)
    assert np.isclose(length * 1e3, 12.9, atol=.2)


def test_qucs_datasets_are_complete_and_parse_complex_values():
    qucs = module("beamsteering-front-end/qucs_dataset.py")
    files = list((ROOT / "beamsteering-front-end/qucs/results").glob("*.dat"))
    assert len(files) == 4
    for filename in files:
        data = qucs.load_dataset(filename)
        assert np.all(np.diff(data["frequency"]) > 0)
        assert "S[1,1]" in data
        assert np.iscomplexobj(data["S[1,1]"])
    assert qucs._number("+1.2e-01+j3.4e-02") == complex(.12, .034)
    assert qucs._number("-j2.5e-01") == complex(0, -.25)
