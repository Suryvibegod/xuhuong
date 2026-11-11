# Text-to-SQL: one shot, self-repair, or an agent that explores the database?

Mini-project for CO5179 (New Trends in ICT, HCMUT). It measures how much execution accuracy a language model
gains on Text-to-SQL when it is allowed to act on the database, and what that costs in tokens, money and time.

## What is compared

| Method | What the model may do |
|---|---|
| `fixed` | Reads the official BIRD Mini-Dev fixed prompt and answers once. No database access. |
| `refine` | Same prompt. Its answer is executed; if it fails or returns nothing, the model sees that and repairs it (up to 3 times). |
| `agent` | Same prompt plus two tools: `run_sql` (read-only exploration) and `submit_sql` (final answer), up to 12 turns. |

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
