.PHONY: scenarios scenarios-check install test demo pilot main analysis verify reproduce dashboard paper v2 v2-check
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
v2:
	python -m social_matter.design configs/v2-main.toml build/v2
	python analysis/analyze_v2.py build/v2 build/v2-figures
	python -m replication.recompute_v2 build/v2
	python -m replication.compare_v2 results/v2-main build/v2
v2-check:
	mkdir -p build
	sed 's/^sets = .*/sets = 200/' configs/v2-main.toml > build/v2-200.toml
	python -m social_matter.design build/v2-200.toml build/v2-200
	python analysis/analyze_v2.py build/v2-200 build/v2-200-figures
	python -m replication.recompute_v2 build/v2-200
	python -m replication.compare_v2 results/v2-main build/v2-200
scenarios:
	python analysis/scenarios.py run results/scenarios
	python analysis/scenarios.py figure results/scenarios figures/scenarios.png
scenarios-check:
	python analysis/scenarios.py run build/scenarios
	python analysis/scenarios.py compare results/scenarios build/scenarios
