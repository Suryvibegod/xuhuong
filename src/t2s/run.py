"""Run one configuration over BIRD Mini-Dev and print everything needed to read the result from the log.

    uv run --locked python -m t2s.run --config configs/run.yaml
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
import traceback
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path

from .config import RunConfig, api_settings, data_dir, load_env, out_dir
from .data import Example, load_examples, load_heldout
from .evaluate import gold_rows, judge
from .llm import LLM, Usage
from .methods import METHODS
from .prepare import ensure_data


def solve(example: Example, gold: set, llm: LLM, cfg: RunConfig) -> dict:
    start = time.monotonic()
    record = {
        "question_id": example.question_id, "db_id": example.db_id, "difficulty": example.difficulty,
        "question": example.question, "evidence": example.evidence, "gold_sql": example.gold_sql,
        "method": cfg.method, "model": cfg.model, "reasoning_effort": cfg.reasoning_effort,
    }
    try:
        result = METHODS[cfg.method](example, llm, cfg)
        verdict = judge(example.db_path, result.sql, gold, cfg.sql_timeout_s)
        record.update(
            pred_sql=result.sql, ex=verdict.ex, outcome=verdict.outcome, detail=verdict.detail,
            pred_rows=verdict.pred_rows, gold_rows=verdict.gold_rows, rounds=result.rounds,
            sql_executions=result.sql_executions, stop_reason=result.stop_reason, usage=asdict(result.usage),
            cost_usd=result.usage.cost_usd(cfg.model), trace=result.trace, api_error=None,
        )
    except Exception as e:  # API failure after retries: reported separately, never scored as a wrong answer silently
        record.update(pred_sql=None, ex=0, outcome="api_error", detail=f"{type(e).__name__}: {e}"[:500],
                      pred_rows=None, gold_rows=len(gold), rounds=0, sql_executions=0, stop_reason="api_error",
                      usage=asdict(Usage()), cost_usd=0.0, trace=[], api_error=traceback.format_exc()[-1500:])
    record["seconds"] = round(time.monotonic() - start, 2)
    return record


def compact(record: dict) -> dict:
    """Per-question record for the run log: everything except the long question text, with a trimmed trace.

    The log is the only thing that survives a remote run, so error analysis and the demo read these lines.
    """
    keep = ("question_id", "db_id", "difficulty", "ex", "outcome", "detail", "pred_sql", "pred_rows", "gold_rows",
            "rounds", "sql_executions", "stop_reason", "usage", "cost_usd", "seconds")
    out = {k: record[k] for k in keep}
    out["trace"] = [{k: (v[:700] if isinstance(v, str) else v) for k, v in step.items()} for step in record["trace"]]
    return out


def pct(numer: int, denom: int) -> float:
    return round(100.0 * numer / denom, 2) if denom else 0.0


def summarize(records: list[dict], cfg: RunConfig) -> dict:
    n = len(records)
    total = Usage()
    for r in records:
        total.add(Usage(**r["usage"]))
    by_diff, by_db = defaultdict(list), defaultdict(list)
    for r in records:
        by_diff[r["difficulty"]].append(r["ex"])
        by_db[r["db_id"]].append(r["ex"])
    seconds = [r["seconds"] for r in records]
    cost = total.cost_usd(cfg.model)
    return {
        "method": cfg.method, "model": cfg.model, "reasoning_effort": cfg.reasoning_effort, "n": n,
        "ex": pct(sum(r["ex"] for r in records), n),
        "ex_by_difficulty": {k: {"n": len(v), "ex": pct(sum(v), len(v))} for k, v in sorted(by_diff.items())},
        "ex_by_db": {k: {"n": len(v), "ex": pct(sum(v), len(v))} for k, v in sorted(by_db.items())},
        "outcomes": dict(Counter(r["outcome"] for r in records).most_common()),
        "stop_reasons": dict(Counter(r["stop_reason"] for r in records).most_common()),
        "api_errors": sum(1 for r in records if r["outcome"] == "api_error"),
        "llm_calls_per_question": round(total.calls / n, 2) if n else 0,
        "sql_executions_per_question": round(sum(r["sql_executions"] for r in records) / n, 2) if n else 0,
        "tokens": {"prompt": total.prompt_tokens, "cached": total.cached_tokens,
                   "completion": total.completion_tokens, "reasoning": total.reasoning_tokens},
        "estimated_cost_usd": round(cost, 4) if cost is not None else None,
        "estimated_cost_usd_per_question": round(cost / n, 6) if cost is not None and n else None,
        "seconds_per_question": {"mean": round(statistics.mean(seconds), 2), "median": round(statistics.median(seconds), 2),
                                 "p95": round(sorted(seconds)[max(0, int(0.95 * n) - 1)], 2)} if n else {},
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/run.yaml")
    args = parser.parse_args()
    # ASCII only on the console: the log is the record of a remote run, and some log collectors
    # (the Modal log stream on Windows) stop when they meet a non-ASCII byte.
    sys.stdout.reconfigure(encoding="ascii", errors="backslashreplace", line_buffering=True)
    sys.stderr.reconfigure(encoding="ascii", errors="backslashreplace")

    load_env()
    cfg = RunConfig.from_yaml(args.config)
    if cfg.method not in METHODS:
        raise SystemExit(f"Unknown method {cfg.method!r}; choose from {sorted(METHODS)}")
    key, base_url = api_settings(cfg)
    run_id = os.environ.get("ORX_RUN_ID") or time.strftime("local-%Y%m%d-%H%M%S")
    if cfg.split not in ("minidev", "heldout"):
        raise SystemExit(f"Unknown split {cfg.split!r}; choose minidev or heldout")
    dataset = ("BIRD Mini-Dev 2026-10 (SQLite)" if cfg.split == "minidev"
               else "BIRD dev questions not in Mini-Dev, moderate+challenging (heldout/bird_dev_heldout.jsonl)")
    print("CONFIG:", json.dumps({**asdict(cfg), "base_url": base_url, "run_id": run_id,
                                 "commit": os.environ.get("ORX_COMMIT"), "dataset": dataset}))

    ensure_data(data_dir())
    if cfg.split == "minidev":
        examples = load_examples(data_dir(), cfg.limit, cfg.question_ids)
    else:
        examples = load_heldout(data_dir(), limit=cfg.limit, question_ids=cfg.question_ids)
    print(f"Loaded {len(examples)} questions from {data_dir()}")

    def safe_gold(e: Example):
        try:
            return gold_rows(e.db_path, e.gold_sql)
        except RuntimeError as err:
            if cfg.split == "minidev":
                raise
            return err

    started = time.monotonic()
    with ThreadPoolExecutor(max_workers=cfg.workers) as pool:
        gold = dict(zip((e.question_id for e in examples), pool.map(safe_gold, examples)))
    print(f"Gold results computed in {time.monotonic() - started:.0f}s")
    if cfg.split == "heldout":  # the dev gold SQL is not re-checked by the benchmark authors on these databases
        dropped = [qid for qid, g in gold.items() if not isinstance(g, set) or not g]
        for qid in dropped:
            print(f"held-out question {qid} dropped: gold "
                  f"{'failed: ' + str(gold[qid])[:200] if not isinstance(gold[qid], set) else 'returned no rows'}")
        examples = [e for e in examples if e.question_id not in set(dropped)]
        print(f"HELDOUT_KEPT: {len(examples)} questions with a non-empty gold result, {len(dropped)} dropped")

    llm = LLM(key, base_url, cfg.model, cfg.reasoning_effort, cfg.max_completion_tokens, cfg.seed,
              cfg.max_requests_per_minute)
    try:  # fail fast: an unreachable model would otherwise produce a finished run that scores zero
        llm.chat([{"role": "user", "content": "Reply with OK"}])
    except Exception as e:
        print(f"API check failed for model {cfg.model}: {type(e).__name__}: {e}")
        return 2
    target = out_dir() / run_id
    target.mkdir(parents=True, exist_ok=True)
    records: list[dict] = []
    started = time.monotonic()
    with ThreadPoolExecutor(max_workers=cfg.workers) as pool, (target / "predictions.jsonl").open("w", encoding="utf-8") as log:
        futures = [pool.submit(solve, e, gold[e.question_id], llm, cfg) for e in examples]
        for done, future in enumerate(as_completed(futures), 1):
            r = future.result()
            records.append(r)
            log.write(json.dumps(r, ensure_ascii=False) + "\n")
            log.flush()
            running = pct(sum(x["ex"] for x in records), len(records))
            print(f"[{done}/{len(examples)}] qid={r['question_id']} db={r['db_id']} diff={r['difficulty']} ex={r['ex']} "
                  f"outcome={r['outcome']} calls={r['usage']['calls']} sql_exec={r['sql_executions']} "
                  f"tok={r['usage']['prompt_tokens']}/{r['usage']['completion_tokens']} t={r['seconds']}s running_ex={running}")
            print("RECORD_JSON:", json.dumps(compact(r)))

    records.sort(key=lambda r: r["question_id"])
    summary = summarize(records, cfg)
    summary["wall_clock_s"] = round(time.monotonic() - started, 1)
    summary["run_id"] = run_id
    (target / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n================ SUMMARY ================")
    print(f"method={summary['method']} model={summary['model']} effort={summary['reasoning_effort']} n={summary['n']}")
    print(f"EX (strict, official definition) = {summary['ex']}%")
    for name, v in summary["ex_by_difficulty"].items():
        print(f"  EX {name:<12} n={v['n']:<4} {v['ex']}%")
    for name, v in summary["ex_by_db"].items():
        print(f"  EX {name:<24} n={v['n']:<4} {v['ex']}%")
    print(f"outcomes: {summary['outcomes']}")
    print(f"stop reasons: {summary['stop_reasons']}   api_errors: {summary['api_errors']}")
    print(f"per question: {summary['llm_calls_per_question']} model calls, {summary['sql_executions_per_question']} SQL runs, "
          f"{summary['seconds_per_question']}")
    print(f"tokens: {summary['tokens']}   estimated cost: ${summary['estimated_cost_usd']} "
          f"(${summary['estimated_cost_usd_per_question']} per question)")
    print(f"wrong question ids: {[r['question_id'] for r in records if not r['ex']]}")
    print(f"per-question log: {target / 'predictions.jsonl'}")
    print("RESULT_JSON:", json.dumps(summary))
    if os.environ.get("ORX_NOTIFY_FILE"):
        with open(os.environ["ORX_NOTIFY_FILE"], "a", encoding="utf-8") as f:
            f.write(f"{cfg.method}/{cfg.model}: EX={summary['ex']}% on {summary['n']} questions\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
