.PHONY: install test demo
install:
	python -m pip install -r requirements.lock
	python -m pip install --no-deps -e .
test:
	python -m pytest -q
demo:
	python -m social_matter
