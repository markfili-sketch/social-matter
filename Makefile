.PHONY: states outside pdf v3 v3-check browser scenarios scenarios-check install test demo pilot main analysis verify reproduce dashboard paper v2 v2-check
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
	python -m replication.compare_v2 results/v2-main build/v2 2000
v2-check:
	mkdir -p build
	sed 's/^sets = .*/sets = 200/' configs/v2-main.toml > build/v2-200.toml
	python -m social_matter.design build/v2-200.toml build/v2-200
	python analysis/analyze_v2.py build/v2-200 build/v2-200-figures
	python -m replication.recompute_v2 build/v2-200
	python -m replication.compare_v2 results/v2-main build/v2-200 200
scenarios:
	python analysis/scenarios.py run results/scenarios
	python analysis/scenarios.py figure results/scenarios figures/scenarios.png
scenarios-check:
	python analysis/scenarios.py run build/scenarios
	python analysis/scenarios.py compare results/scenarios build/scenarios
v3:
	python -m social_matter.study3 configs/v3-main.toml build/v3
	python analysis/analyze_v3.py build/v3 build/v3-figures
	python -m replication.recompute_v3 build/v3
	python -m replication.compare_v3 results/v3-main build/v3 3000
v3-check:
	mkdir -p build
	sed 's/^sets = .*/sets = 100/' configs/v3-main.toml > build/v3-100.toml
	python -m social_matter.study3 build/v3-100.toml build/v3-100
	python analysis/analyze_v3.py build/v3-100 build/v3-100-figures
	python -m replication.recompute_v3 build/v3-100
	python -m replication.compare_v3 results/v3-main build/v3-100 100
browser:
	node simulator/test/browser.cjs build/browser
	for file in build/browser/run-*.json; do social-matter replay $$file || exit 1; done
	social-matter check build/browser/*.toml
pdf:
	node paper/make_pdf.cjs
outside:
	python -m pip install -r external/requirements.txt
	python -m external.software build/v4
	python -m external.simulated build/v4
	python -m external.adoption build/v4
	python -m external.analyze build/v4 build/v4-figures
states:
	python -m pip install -r external/requirements.txt
	python -m external.states build/v6
	python -m replication.recompute_v6 build/v6
