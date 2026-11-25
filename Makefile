PYTHON ?= python3
FILE ?= examples/game_server.conf

.PHONY: install test run

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTHON) -m pytest

run:
	PYTHONPATH=src $(PYTHON) -m cfgconv --input $(FILE)
