PYTHON ?= python3

.PHONY: test analyze

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

analyze:
	PYTHONPATH=src $(PYTHON) -m fmea_workbench.cli analyze --data-dir data --export-dir reports

