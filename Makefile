PY ?= python

.PHONY: all data ch1 ch2 ch3 ch4 ch5 appendix

all:            ## everything, in order
	$(PY) run_all.py

data:           ## download the raw files if absent and check their SHA-256
	$(PY) scripts/get_raw_data.py

ch1: data       ## grid baseline, prices, carbon intensity, existing data center use (report chapter 2)
	$(PY) scripts/run_chapter1.py && $(PY) scripts/make_ch1_tables.py

ch2: data       ## construction series, break tests, California proxies, request tiers (report chapter 3)
	$(PY) scripts/assemble_cbre_series.py && $(PY) scripts/run_chapter2.py && $(PY) scripts/make_ch2_tables.py

ch3: data       ## generation, capacity, retirements, completion model, 2030 supply cases (report chapter 4)
	$(PY) scripts/run_chapter3.py && $(PY) scripts/make_ch3_tables.py && $(PY) scripts/make_ch3_completion_tables.py

ch4: data       ## demand cases, Monte Carlo gap, sensitivity, headroom, counting regimes (report chapter 5)
	$(PY) scripts/run_chapter4.py && $(PY) scripts/make_ch4_tables.py

ch5: data       ## carbon emissions of data center electricity: emission factors, existing load, 2030 cases, supply cases (report chapter 6)
	$(PY) scripts/run_chapter5.py && $(PY) scripts/make_ch5_tables.py

appendix:       ## provenance tables and the assumption register (report appendix)
	$(PY) scripts/make_provenance_appendix.py && $(PY) scripts/make_assumption_register.py
