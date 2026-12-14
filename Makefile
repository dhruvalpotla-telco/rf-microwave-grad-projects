PYTHON ?= python3

.PHONY: test figures
test:
	$(PYTHON) -m pytest -q

figures:
	cd coupler-3-section && $(PYTHON) coupler.py
	cd mimo-fading && $(PYTHON) fading.py
	cd beamsteering-front-end && $(PYTHON) patch_calc.py && $(PYTHON) plot_sims.py
