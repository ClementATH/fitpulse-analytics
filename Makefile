.PHONY: setup seed pipeline dashboard test clean

setup:
	pip install -r requirements.txt
	@echo "Setup complete."

seed:
	python -m src.pipeline.seed
	@echo "Seed data generated."

pipeline:
	python -m src.pipeline.runner --stage all

dashboard:
	streamlit run src/visualization/app.py

test:
	pytest tests/ -v

clean:
	rm -f data/fitpulse.duckdb data/fitpulse.duckdb.wal
	rm -rf data/raw/youtube/*.json data/raw/exercises/*.json data/raw/nutrition/*.json
	rm -rf data/processed/*
	@echo "Cleaned all generated data."
