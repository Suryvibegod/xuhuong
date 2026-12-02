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
from t2s.llm import make_llm
from t2s.methods import METHODS

parser = argparse.ArgumentParser(description='Check the three demo methods against the real model API (Meta, or Claude with --model claude-...)')
parser.add_argument('--output', type=Path, default=Path('results/demo-live-check.json'))
project = json.loads(Path('project.json').read_text(encoding='utf-8'))
recommended = project['recommended']
parser.add_argument('--model', default=recommended['model'])
parser.add_argument('--effort', default=recommended['reasoning_effort'])
parser.add_argument('--no-checklist', action='store_true')
parser.add_argument('--workers', type=int, default=3, choices=(1,2,3))
args = parser.parse_args()
load_env()
cfg = RunConfig(model=args.model, reasoning_effort=args.effort,
                api_key_env='ANTHROPIC_API_KEY' if args.model.startswith('claude-') else 'META_API_KEY')
key, url = api_settings(cfg)
db = build_retail_db.DB_PATH
if not db.exists():
    build_retail_db.build(db)
schema = render_schema(db, build_retail_db.DESCRIPTIONS)
questions = [q for q in load_questions(Path('demo/questions_vi.jsonl')) if q['question_id'] in (9, 11, 15)]

def check(item):
    q, method = item
    config = RunConfig(method=method, model=cfg.model, reasoning_effort=args.effort)
    config.agent['checklist'] = recommended['checklist'] and not args.no_checklist
    client = make_llm(key,url,config.model,config.reasoning_effort,config.max_completion_tokens,config.seed,max_retries=2,request_timeout_s=180)
    example = make_example(db,schema,q['question'],q['evidence'],q['SQL'] or '')
    record = {'question_id': q['question_id'], 'method':method,'model':config.model,'reasoning_effort':args.effort,'checklist':config.agent['checklist'] if method=='agent' else False}
    try:
        answer = METHODS[method](example, client, config)
        record.update(api_ok=True, calls=answer.usage.calls, cost_usd=answer.usage.cost_usd(config.model), sql=answer.sql)
        if example.gold_sql:
            verdict = judge(db,answer.sql,gold_rows(db,example.gold_sql),30)
            record['outcome'] = verdict.outcome
        else:
            result = execute(db,answer.sql,5) if answer.sql else None
            record['outcome'] = (result.error_type or 'read_only_query') if result else 'no_sql'
    except Exception as exc:
        record.update(api_ok=False,error_type=type(exc).__name__,status_code=getattr(exc,'status_code',None),error=str(exc)[:300])
    print(json.dumps(record,ensure_ascii=True),flush=True)
    return record

with ThreadPoolExecutor(max_workers=args.workers) as pool:
    records=list(pool.map(check,[(q,m) for q in questions for m in ('fixed','refine','agent')]))
out=args.output
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps({'purpose':'Live integration smoke check on synthetic demo; not BIRD benchmark results','checks':records},indent=2),encoding='utf-8')
print('API_CHECKS_OK',sum(r['api_ok'] for r in records),'OF',len(records),flush=True)
if not all(r['api_ok'] for r in records):
    raise SystemExit(1)
