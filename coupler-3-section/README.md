# 20 dB three-section coupler at 3 GHz

Graduate RF and microwave circuits project, University at Buffalo.

**Goal:** a 20 ± 1 dB coupled-line coupler, centred at 3 GHz, usable from 1 to 5 GHz. Directivity 15 ± 2 dB and at most 1.5 dB insertion loss at 3 GHz. Microstrip on a 20 mil, εr 2.2 substrate.

**The problem.** In microstrip the two modes of a coupled line travel at different speeds. The even mode has more of its field in the dielectric. At weak coupling like 20 dB, that small mismatch is enough to wreck directivity.

**What I did.** Designed the coupler as a maximally flat three-section design, simulated it in ADS, then added two shunt inductors (2.5 nH and 3 nH) to compensate, following Chang et al. (IEEE Trans. MTT). In the EM simulation the inductors became short line sections, re-tuned to 8.4 mm and 9.9 mm to bring directivity back into range.

## Reproduce the design and the problem

```bash
python coupler.py
```

```
section  C (voltage)  Z0e (ohm)  Z0o (ohm)
      1       0.0125      50.63      49.38
      2       0.1250      56.69      44.10
      3       0.0125      50.63      49.38
even/odd eps ratio 1.00: coupling -19.97 dB, directivity ideal (no leak) at 3 GHz
even/odd eps ratio 1.05: coupling -19.99 dB, directivity   4.8 dB at 3 GHz
even/odd eps ratio 1.10: coupling -20.03 dB, directivity  -1.2 dB at 3 GHz
```

![coupling and directivity](coupler.png)

A 5 % difference in effective permittivity between the modes barely moves the coupling. It takes directivity from perfect to under 5 dB. That is why the compensation was needed.

The script is an ideal-line model (even/odd decomposition, three quarter-wave sections per mode). The ratios 1.05 and 1.10 are illustrative, not computed from the substrate.
