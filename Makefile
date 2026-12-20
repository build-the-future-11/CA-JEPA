.PHONY: test check qualify-numerics engineering public full-public fourier paper paper-current audit package preprint replay-preprint
PYTHON ?= .venv/bin/python
OUT ?= results/reproduced_engineering
FOURIER_OUT ?= results/reproduced_fourier
NUMERICS_OUT ?= results/reproduced_training_numerics/report.json
test:
	$(PYTHON) -m pytest -q
check:
	$(PYTHON) -m ruff check src tests experiments scripts/qualify_training_numerics.py
	$(PYTHON) -m mypy src/ca_jepa
	OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 $(PYTHON) -m coverage run -m pytest -q
	$(PYTHON) -m coverage report --fail-under=80
qualify-numerics:
	$(PYTHON) scripts/qualify_training_numerics.py --output $(NUMERICS_OUT)
engineering:
	$(PYTHON) -m ca_jepa.cli suite --config configs/engineering.yaml --output $(OUT)
	$(PYTHON) scripts/summarize_suite.py $(OUT)
public:
	$(PYTHON) -m ca_jepa.cli suite --config configs/public.yaml --dataset data/public/processed_index --output results/reproduced_public
full-public:
	$(PYTHON) -m ca_jepa.cli suite --config configs/public_full_capacity_v1.yaml --dataset data/public/processed_index --output results/reproduced_full_public
fourier:
	PYTHONPATH=results/fourier_20261119/source_snapshot OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=2 $(PYTHON) -m ca_jepa.cli suite --config configs/public_256_fourier_v1.yaml --dataset data/public/processed_index_256 --split-manifest results/fourier_20261119/splits.json --output $(FOURIER_OUT)
paper:
	$(PYTHON) scripts/generate_fourier_results.py
	$(PYTHON) scripts/update_fourier_summary.py
	cd manuscript && tectonic --keep-logs --outdir ../output/pdf main.tex
	cp output/pdf/main.pdf output/pdf/CA_JEPA_Revised_v4.pdf
paper-current:
	$(PYTHON) scripts/build_evidence_paper.py
	cd manuscript/evidence_20261220 && tectonic --keep-logs --outdir ../../output/pdf main.tex
	cp output/pdf/main.pdf output/pdf/CA_JEPA_Consolidated_Development_20261220.pdf
audit:
	$(PYTHON) scripts/audit_repository.py
package:
	$(PYTHON) scripts/package_release.py
preprint:
	$(PYTHON) scripts/audit_preprint_evidence.py --output results/preprint_completion_20261126
	$(PYTHON) scripts/generate_preprint_tables.py
	mkdir -p tmp/pdfs/preprint_20261126
	cd manuscript/preprint_20261126 && tectonic --keep-logs --outdir ../../tmp/pdfs/preprint_20261126 main.tex
	cp tmp/pdfs/preprint_20261126/main.pdf output/pdf/CA_JEPA_Incremental_Image_Audit_20261126.pdf
replay-preprint:
	PYTHONPATH=src $(PYTHON) scripts/replay_preprint.py --output $(OUT)
