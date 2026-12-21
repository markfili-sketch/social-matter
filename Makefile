.PHONY: install test demo pilot main analysis verify reproduce dashboard paper
install:
	python -m pip install -r requirements.lock
	python -m pip install --no-deps -e .
test:
	python -m pytest -q
demo:
	python -m social_matter
pilot:
	python -m social_matter.experiment configs/pilot.toml results/pilot
	python analysis/analyze.py results/pilot figures/pilot
main:
	python -m social_matter.experiment configs/main.toml results/main
analysis:
	python analysis/analyze.py results/main figures/main
verify:
	python -m replication.recompute results/main
reproduce:
	python -m social_matter.experiment configs/main.toml build/reproduced
	python analysis/analyze.py build/reproduced build/figures
	python -m replication.recompute build/reproduced
	python -m replication.compare results/main build/reproduced
dashboard:
	streamlit run dashboard/app.py
paper: analysis
	python analysis/exploratory.py results/main
	python paper/build.py
