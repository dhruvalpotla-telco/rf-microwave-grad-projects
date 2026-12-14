# 5.8 GHz beam-steering receive front end

A course project, 2023, built from the open course *Modern Antennas and Microwave Circuits* (Eindhoven University of Technology).

The goal: the building blocks of a 4-element receive array for 5.725 to 5.875 GHz. A patch antenna per element, switched-line phase shifters to steer the beam, a Wilkinson network to combine the four paths, and a low-noise amplifier.

## What is here

| Part | File | Result |
|---|---|---|
| Probe-fed patch antenna | `patch_calc.py` | Textbook start: 16.9 x 12.9 mm. After tuning in HFSS: 16.57 x 12.47 mm on 1.52 mm RO4350B. Return loss under -10 dB across the band, peak gain above 6 dBi, radiation efficiency above 80 %. |
| 4-to-1 Wilkinson combiner | `qucs/wilkinson_4to1_combiner.sch` | Qucs schematic, two stages of 2-to-1 Wilkinsons. |
| Switched-line phase shifter | `qucs/switched_line_phase_shifter.sch` | Qucs schematic using HMC7992 SP4T switches. Needs the maker's S-parameter file, saved next to it as `HMC7992_RF2.s5p` (from Analog Devices' product page). |

## What I learned

- The textbook formulas land within about 0.4 mm. The rest is the feed. The first probe position (2.3 mm from centre) gave a poor match; 3.5 mm brought return loss under -10 dB across the band.
- The single-element simulation leaves out mutual coupling. In a real 4-element array it shifts the match, so the next step would be simulating the array, not the element.

```bash
python patch_calc.py               # 5.8 GHz, eps_r 3.66, h 1.524 mm
python patch_calc.py 2.45 4.4 1.6  # any other case, e.g. FR-4 at 2.45 GHz
```
