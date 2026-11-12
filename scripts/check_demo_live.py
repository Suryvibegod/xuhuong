import json
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path('src').resolve()))
sys.path.insert(0, str(Path('demo').resolve()))
import build_retail_db
from t2s.config import RunConfig, api_settings, load_env
from t2s.db import execute
from t2s.demo import load_questions, make_example, render_schema
from t2s.evaluate import gold_rows, judge
from t2s.llm import LLM
from t2s.methods import METHODS

parser = argparse.ArgumentParser(description='Check the three demo methods against the real Meta API')
parser.add_argument('--output', type=Path, default=Path('results/demo-live-check.json'))
args = parser.parse_args()
load_env()
cfg = RunConfig(model='muse-ember-1.0', reasoning_effort='medium')
key, url = api_settings(cfg)
db = build_retail_db.DB_PATH
if not db.exists():
    build_retail_db.build(db)
schema = render_schema(db, build_retail_db.DESCRIPTIONS)
questions = [q for q in load_questions(Path('demo/questions_vi.jsonl')) if q['question_id'] in (9, 11, 15)]

def check(item):
    q, method = item
    config = RunConfig(method=method, model=cfg.model, reasoning_effort='medium')
    client = LLM(key,url,config.model,config.reasoning_effort,config.max_completion_tokens,config.seed,max_retries=0)
    client.client = client.client.with_options(timeout=45)
    example = make_example(db,schema,q['question'],q['evidence'],q['SQL'] or '')
    record = {'question_id': q['question_id'], 'method':method,'model':config.model}
    try:
        answer = METHODS[method](example, client, config)
        record.update(api_ok=True, calls=answer.usage.calls, sql=answer.sql)
        if example.gold_sql:
            verdict = judge(db,answer.sql,gold_rows(db,example.gold_sql),30)
            record['outcome'] = verdict.outcome
        else:
            result = execute(db,answer.sql,5) if answer.sql else None
            record['outcome'] = (result.error_type or 'read_only_query') if result else 'no_sql'
    except Exception as exc:
        record.update(api_ok=False,error_type=type(exc).__name__,status_code=getattr(exc,'status_code',None))
    print(json.dumps(record,ensure_ascii=True),flush=True)
    return record

with ThreadPoolExecutor(max_workers=3) as pool:
    records=list(pool.map(check,[(q,m) for q in questions for m in ('fixed','refine','agent')]))
out=args.output
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps({'purpose':'Live integration smoke check on synthetic demo; not BIRD benchmark results','checks':records},indent=2),encoding='utf-8')
print('API_CHECKS_OK',sum(r['api_ok'] for r in records),'OF',len(records),flush=True)
if not all(r['api_ok'] for r in records):
    raise SystemExit(1)
