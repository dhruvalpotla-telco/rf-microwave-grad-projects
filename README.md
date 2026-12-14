# RF and microwave projects

Design work from graduate school and courses, cleaned up so each result can be rebuilt.

The original reports were homework submissions, so they are not reposted. Each folder has the design goal, what I did, the result, and a short script that reproduces the key numbers.

| Project | What it shows |
|---|---|
| [coupler-3-section](coupler-3-section) | A 20 dB coupler at 3 GHz, and why microstrip loses directivity at weak coupling |
| [mimo-fading](mimo-fading) | A Rayleigh fading simulator checked against theory, and what two antennas buy you |
| [beamsteering-front-end](beamsteering-front-end) | Patch antenna, Wilkinson combiner and phase shifter for a 5.8 GHz receive array, with the original simulation data |

Python 3.10+.

```bash
pip install -r requirements.txt
make test      # checks the key numbers in every folder
make figures   # rebuilds every figure
```

MIT License.
