# Rayleigh fading and two-antenna diversity

Rebuilt in Python from two graduate assignments in digital and MIMO wireless communications, University at Buffalo, 2021-22. The originals were in MATLAB.

```bash
python fading.py     # numpy, scipy, matplotlib; ~10 s
```

## 1. A fading channel you can check

A car at 96 km/h receives a 900 MHz carrier. Maximum Doppler shift: 80 Hz.

The channel is a sum of 64 sinusoids (Clarke's model). Two checks against theory:

- Deep fades: the envelope is below 0.1 of its rms value 1.1 % of the time. A Rayleigh channel gives 1.0 %.
- Time correlation follows J0(2π fd τ).

![fading](fading.png)

## 2. What a second antenna buys

BPSK over flat Rayleigh fading, 2 million bits per point, against closed-form results.

![BER](ber.png)

| At 21 dB mean SNR | Simulated | Theory |
|---|---|---|
| 1 x 1, no diversity | 1.95e-3 | 1.97e-3 |
| 1 x 2, maximal-ratio combining | 1.00e-5 | 1.17e-5 |
| 2 x 1, Alamouti code | 4.55e-5 | 4.61e-5 |

- Both two-antenna schemes drop 20 dB per decade instead of 10. That is diversity order 2.
- Alamouti sits 3 dB behind MRC, because it splits the transmit power across two antennas. It gets the same diversity without a second receive antenna.
