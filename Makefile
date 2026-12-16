# Prefer python3, fall back to python
ifndef PYTHON
ifeq ($(shell echo $$0),$$0)
NULL_DEV := nul
else
NULL_DEV := /dev/null
endif
PYTHON := $(shell python3 -c "import sys" 2>$(NULL_DEV) && echo python3 || echo python)
endif

.PHONY: ci test check

# Run everything CI runs.
ci: test check

# Unit tests for the CI scripts.
test:
	$(PYTHON) -m unittest discover -s scripts/ci/tests

# The repo checks themselves.
check:
	$(PYTHON) ecad/cantrip_fc/scripts/ci/check_readme.py
	$(PYTHON) ecad/docs/scripts/ci/check_file_types.py
