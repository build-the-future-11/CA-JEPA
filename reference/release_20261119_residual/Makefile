.PHONY: test engineering public full-public paper audit package
PYTHON ?= .venv/bin/python
OUT ?= results/reproduced_engineering
test:
	$(PYTHON) -m pytest -q
engineering:
	$(PYTHON) -m ca_jepa.cli suite --config configs/engineering.yaml --output $(OUT)
	$(PYTHON) scripts/summarize_suite.py $(OUT)
public:
	$(PYTHON) -m ca_jepa.cli suite --config configs/public.yaml --dataset data/public/processed_index --output results/reproduced_public
full-public:
	$(PYTHON) -m ca_jepa.cli suite --config configs/public_full_capacity_v1.yaml --dataset data/public/processed_index --output results/reproduced_full_public
paper:
	$(PYTHON) scripts/update_continuation_summary.py
	$(PYTHON) scripts/generate_paper_results.py
	$(PYTHON) scripts/generate_continuation_results.py
	cd manuscript && tectonic --keep-logs --outdir ../output/pdf main.tex
	cp output/pdf/main.pdf output/pdf/CA_JEPA_Revised_v2.pdf
audit:
	$(PYTHON) scripts/audit_repository.py
package:
	$(PYTHON) scripts/package_release.py
