# Prefer python3, fall back to python
ifndef PYTHON
ifeq ($(shell echo $$0),$$0)
NULL_DEV := nul
else
NULL_DEV := /dev/null
endif
PYTHON := $(shell python3 -c "import sys" 2>$(NULL_DEV) && echo python3 || echo python)
endif

.PHONY: ecad-check ecad-docs-check ecad-kicad-check ecad-erc ecad-drc ci-test

# Use a local kicad-cli if it is the required major version,
# else the matching KiCad Docker image.
KICAD_MAJOR ?= 10
KICAD_IMAGE ?= kicad/kicad:$(KICAD_MAJOR).0
ifndef KICAD_CLI
ifeq ($(firstword $(subst ., ,$(shell kicad-cli version 2>$(NULL_DEV)))),$(KICAD_MAJOR))
KICAD_CLI := kicad-cli
else
KICAD_CLI := docker run --rm --user $(shell id -u):$(shell id -g) -e HOME=/tmp -v "$(CURDIR):$(CURDIR)" -w "$(CURDIR)" $(KICAD_IMAGE) kicad-cli
endif
endif
KICAD_DIR := ecad/cantrip_fc
KICAD_BUILD := $(KICAD_DIR)/build

# All ecad checks
ecad-check: ecad-docs-check ecad-kicad-check

# KiCad ERC + DRC (local kicad-cli, or Docker as a fallback).
ecad-kicad-check: ecad-erc ecad-drc

# Unit tests for the CI scripts.
ci-test:
	$(PYTHON) -m unittest discover -s scripts/ci/tests

# Docs/structure checks CI runs.
ecad-docs-check:
	$(PYTHON) ecad/cantrip_fc/scripts/ci/check_readme.py
	$(PYTHON) ecad/docs/scripts/ci/check_file_types.py

# Electrical rules check on the root (hierarchical) schematic.
ecad-erc:
	mkdir -p $(KICAD_BUILD)
	$(KICAD_CLI) sch erc --severity-error --exit-code-violations \
	  -o $(KICAD_BUILD)/erc.rpt $(KICAD_DIR)/cantrip.kicad_sch

# Design rules check on the PCB, including schematic parity.
ecad-drc:
	mkdir -p $(KICAD_BUILD)
	$(KICAD_CLI) pcb drc --severity-error --exit-code-violations --schematic-parity \
	  -o $(KICAD_BUILD)/drc.rpt $(KICAD_DIR)/cantrip.kicad_pcb
