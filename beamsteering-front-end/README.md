# 5.8 GHz beam-steering receive front end

A course project, 2023, built from the open course *Modern Antennas and Microwave Circuits* (Eindhoven University of Technology).

The goal: the building blocks of a 4-element receive array for 5.725 to 5.875 GHz. A patch antenna per element, switched-line phase shifters to steer the beam, a Wilkinson network to combine the four paths, and a low-noise amplifier.

## What is here

| Part | Files | Result |
|---|---|---|
| Probe-fed patch antenna | `patch_calc.py`, `hfss/` | Textbook start: 16.9 x 12.9 mm. After tuning in HFSS: 16.57 x 12.47 mm on 1.52 mm RO4350B. Return loss under -10 dB across the band, peak gain above 6 dBi, radiation efficiency above 80 %. The HFSS project (Electronics Desktop Student, 2023) is in `hfss/patch_probe_fed.aedt`; its results were not exported, so these numbers come from the course report. |
| 4-to-1 Wilkinson combiner | `qucs/wilkinson_4to1_combiner.sch` | Each path -6.12 dB at 5.8 GHz: the ideal 6.02 dB four-way split plus 0.1 dB. Ideal lines, so the input match is unrealistically deep. |
| Switched-line phase shifter | `qucs/switched_line_phase_shifter.sch` | -5.3 dB through one state across the band. Uses HMC7992 SP4T switches; needs the maker's S-parameter file, saved next to it as `HMC7992_RF2.s5p` (from Analog Devices' product page). |
| Full network | `qucs/beamsteering_network.sch` | Combiner plus four phase shifters: -11.45 dB per path at 5.8 GHz, input match better than -25 dB across the band. |

The `.dat` files in `qucs/results/` are the original Qucs simulation outputs. `plot_sims.py` reads them with a small parser (`qucs_dataset.py`) and draws the figures below.

![Wilkinson combiner](wilkinson_4to1.png)

![Phase shifter](phase_shifter.png)

![Full network](beamsteering_network.png)

## What I learned

- The phase shifter is the weak part. 5.3 dB is high for one state: the two SP4T switches dominate it. In a receive array that loss sits before the combiner and adds straight to the noise figure, so the LNA belongs in front of the phase shifter, at each element.
- The data file holds one switch state only, so the phase steps between states are not shown.

- The textbook formulas land within about 0.4 mm. The rest is the feed. The first probe position (2.3 mm from centre) gave a poor match; 3.5 mm brought return loss under -10 dB across the band.
- The single-element simulation leaves out mutual coupling. In a real 4-element array it shifts the match, so the next step would be simulating the array, not the element.

```bash
python plot_sims.py               # figures from the Qucs results
python patch_calc.py               # 5.8 GHz, eps_r 3.66, h 1.524 mm
python patch_calc.py 2.45 4.4 1.6  # any other case, e.g. FR-4 at 2.45 GHz
```
