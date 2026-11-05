# EDU 1.0 evaluation and judge code

Code for collecting model responses to EDU 1.0 items, scoring selected-response answers, and scoring constructed responses with a judge model.

## Setup

```bash
pip install -r requirements.txt
cp config.example.yaml config.yaml
```

Edit `config.yaml` with your own endpoints, API keys and model IDs. This file is ignored by git, so do not add these values to any tracked file.

Download `china.jsonl`, `us.jsonl` and `india.jsonl` from the dataset deposit into `items/`, or set `items_dir` in `config.yaml`.

## Run

```bash
python run_selected_response.py --model claude-sonnet-5-5 --region us --limit 3
python run_constructed_response_get_response.py --model claude-sonnet-5-5 --region us --limit 3
python run_constructed_response_judge.py --model claude-sonnet-5-5 --judge gpt-6-sol --region us --limit 3
```

Remove `--limit` for a full run. Results are written to `results/`. Finished items are skipped when a command is repeated, and items that failed are tried again.

## Build and validate the release files

```bash
python build_release.py --items-dir items --out-dir release_build
python validate_release.py --items-dir items
```

`build_release.py` writes the JSONL and CSV item files and the data dictionary from the released records. `validate_release.py` checks record counts, identifiers, fields, response formats, source and licence metadata, and that the CSV and JSONL files match. It needs the CSV files from the deposit in `items/`.

## Files

- `build_release.py`, `validate_release.py`, `release_schema.py`: release files and structural checks.
- `run_selected_response.py`: collects selected-response answers and scores them against the keys.
- `run_constructed_response_get_response.py`: collects constructed responses.
- `run_constructed_response_judge.py`: scores constructed responses with the judge model.
- `edu_items.py`: loads items and builds prompts.
- `llm_client.py`: reads the configuration and calls the endpoints.
- `response_prompts.py`, `judge_prompts.py`: prompt templates.
- `answer_extraction.py`, `score_extraction.py`: extract option letters and judge scores.
- `constructed_response_subjects.json`: subject of each teaching-demonstration task, used in its prompt.

## Notes

Teaching demonstrations, structured interviews, Praxis Core essays and Praxis PLT tasks are scored by the judge on scales of 0–55, 0–40, 1–6 and 0–2. These judge templates, rather than the `scoring_rubric` field of the released items, are what the judge receives.

`judge_prompt_replacements` in `config.yaml` is available for gateways that reject particular words. It changes only the text sent to the judge.
