# Text-to-SQL: one shot, self-repair, or an agent that explores the database?

Mini-project for CO5179 (New Trends in ICT, HCMUT). It measures how much execution accuracy a language model
gains on Text-to-SQL when it is allowed to act on the database, and what that costs in tokens, money and time.

## What is compared

| Method | What the model may do |
|---|---|
| `fixed` | Reads the official BIRD Mini-Dev fixed prompt and answers once. No database access. |
| `refine` | Same prompt. Its answer is executed; if it fails or returns nothing, the model sees that and repairs it (up to 3 times). |
| `agent` | Same prompt plus two tools: `run_sql` (read-only exploration) and `submit_sql` (final answer), up to 12 turns. Optional pre-submit checklist (`agent.checklist`). |
| `vote` | Runs the agent k times and keeps the answer whose execution result most attempts share. |

All three receive exactly the same schema, question and evidence text, so differences come from interaction
with the database only. The model never sees the gold SQL or the gold result.

## Data and scoring

- **Benchmark:** BIRD Mini-Dev, 2026-10 release, SQLite split: 500 questions over 11 databases
  ([dataset card](https://huggingface.co/datasets/birdsql/bird_mini_dev), CC BY-SA 4.0).
- **Prompts:** the `prompt` field of `baseline_inference/mini_dev_sqlite.jsonl`, unchanged, so the `fixed`
  method is directly comparable with the baseline table on the dataset card.
- **Metric:** strict execution accuracy as in the official script
  ([evaluation_ex.py](https://github.com/bird-bench/mini_dev/blob/main/evaluation/evaluation_ex.py)):
  the set of rows returned by the prediction must equal the set returned by the gold SQL.

## Results

BIRD Mini-Dev (2026-10 release, SQLite), 500 questions, strict execution accuracy (EX). Each run is the full
500 questions; "Runs" is the number of valid runs averaged. Costs are estimates from the public price list.

| Model | Method | Effort | Runs | EX mean % | EX range % | USD / question | s / question | Model calls / question | On cost-accuracy frontier |
|---|---|---|---|---|---|---|---|---|---|
| Muse Spark 1.3 | One shot | low | 1 | 59.6 | 59.6-59.6 | 0.0004 | 48 | 1.0 | yes |
| Muse Spark 1.3 | One shot | medium | 3 | 60.7 | 60.6-60.8 | 0.0007 | 28 | 1.0 | no |
| Muse Spark 1.3 | One shot | high | 1 | 61.8 | 61.8-61.8 | 0.0009 | 52 | 1.0 | no |
| Muse Spark 1.3 | Self-repair | medium | 1 | 65.2 | 65.2-65.2 | 0.0007 | 41 | 1.1 | yes |
| Muse Spark 1.3 | Agent | medium | 1 | 76.8 | 76.8-76.8 | 0.0020 | 115 | 8.3 | no |
| Muse Spark 1.3 | Agent + checklist | low | 1 | 75.6 | 75.6-75.6 | 0.0014 | 63 | 6.5 | no |
| Muse Ember 1.0 | One shot | low | 1 | 63.0 | 63.0-63.0 | 0.0007 | 3 | 1.0 | no |
| Muse Ember 1.0 | One shot | medium | 3 | 65.3 | 64.6-65.8 | 0.0009 | 4 | 1.0 | no |
| Muse Ember 1.0 | One shot | high | 3 | 67.2 | 66.0-68.8 | 0.0012 | 5 | 1.0 | no |
| Muse Ember 1.0 | Self-repair | medium | 3 | 71.1 | 69.4-73.4 | 0.0009 | 5 | 1.1 | yes |
| Muse Ember 1.0 | Agent | medium | 3 | 80.7 | 80.0-81.6 | 0.0024 | 17 | 7.2 | no |
| Muse Ember 1.0 | Agent | high | 1 | 80.8 | 80.8-80.8 | 0.0032 | 19 | 8.0 | no |
| Muse Ember 1.0 | Agent | max | 1 | 79.8 | 79.8-79.8 | 0.0039 | 21 | 8.4 | no |
| Muse Ember 1.0 | Agent + checklist | minimal | 1 | 76.8 | 76.8-76.8 | 0.0013 | 12 | 5.0 | yes |
| Muse Ember 1.0 | Agent + checklist | low | 2 | 84.2 | 83.2-85.2 | 0.0022 | 16 | 6.6 | yes |
| Muse Ember 1.0 | Agent + checklist | medium | 3 | 83.7 | 83.4-84.0 | 0.0025 | 18 | 7.4 | no |
| Muse Ember 1.0 | Agent + checklist, vote of 3 | medium | 1 | 84.2 | 84.2-84.2 | 0.0068 | 53 | 22.0 | no |
| Gemini 3.8 Flash (high) | One shot | built in | 1 | 74.4 | 74.4-74.4 | n/a | 140 | 1.0 |  |
| Gemini 3.8 Flash (high) | Agent + checklist | built in | 1 | 81.8 | 81.8-81.8 | n/a | 188 | 11.5 |  |

Valid runs: 32. Runs excluded because the API failed for more than 1% of questions: 6.
Questions solved by at least one configuration in at least one run: 499 of 500.

**Chosen configuration:** Muse Ember 1.0, agent with the pre-submit checklist, reasoning effort `low`: 84.2% EX
at about 0.0022 USD and 16 s per question. Nothing measured is both more accurate and cheaper; higher effort
and voting cost more without a measurable gain. Gemini 3.8 Flash was run through a subscription gateway, so it
has no price and is not ranked on cost.

Per-run data: `experiments/runs.csv`; aggregates: `experiments/summary.json`. Rebuild both from run logs with
`analysis/collect.py` and `analysis/tables.py`.

## Setup

```bash
# 1. secrets and local paths, outside the repository
mkdir -p ~/.config/co5179-text2sql && cp .env.example ~/.config/co5179-text2sql/.env   # then edit it
# 2. optional: fetch and verify the data now (about 0.8 GB download, 1.4 GB on disk);
#    the runner downloads it by itself when it is missing
uv run --locked python scripts/prepare_data.py
# 3. run the configuration in configs/run.yaml
uv run --locked python -m t2s.run --config configs/run.yaml
```

The run prints one line per question and a summary (accuracy overall, by difficulty and by database, outcome
breakdown, model calls, tokens, estimated cost, latency). Per-question logs with full traces go to
`$T2S_OUT_DIR/<run id>/predictions.jsonl`, and a compact copy of each record is printed as a
`RECORD_JSON:` line so that a remote run can be analysed from its log alone.

## Layout

```
configs/run.yaml        the only file that differs between experiments
src/t2s/run.py          runner and summary
src/t2s/methods/        fixed.py, refine.py, agent.py
src/t2s/evaluate.py     strict execution accuracy
src/t2s/db.py           read-only SQLite execution with a time limit
src/t2s/llm.py          Meta Model API client (OpenAI-compatible), retries, usage and cost estimate
src/t2s/prepare.py      download the benchmark when missing
scripts/prepare_data.py download and verify the benchmark
```

## Credits

- BIRD and BIRD Mini-Dev: Li et al., NeurIPS 2023; data, prompts and metric definition are theirs.
- The repair loop follows the Refiner agent of MAC-SQL (Wang et al., COLING 2025).
- The agent's tools are a reduced form of the Spider-Agent action space from Spider 2.0 (Lei et al., ICLR 2025).

## Demo

A small web page that asks a synthetic Vietnamese retail database in Vietnamese and shows the three methods
side by side, with every step the model took.

```bash
uv run --locked python demo/build_retail_db.py                      # builds demo/retail_vn.sqlite (synthetic, fixed seed)
uv run --locked --extra app streamlit run app/streamlit_app.py
```

`demo/questions_vi.jsonl` holds 15 preset questions with reference SQL: easy lookups, business definitions
(net revenue, return rate), one data-quality trap (a city spelled three ways) and one request to delete data,
which the read-only guard blocks.
