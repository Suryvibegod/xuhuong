"""Guard the shared recommendation, dataset snapshot, build paths and rendered notes."""
import argparse
import ast
import csv
import json
import re
import posixpath
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--built', action='store_true', help='also verify both generated PPTX decks and report DOCX')
args = parser.parse_args()
project = json.loads((ROOT/'project.json').read_text(encoding='utf-8'))
chosen = project['recommended']
config = (ROOT/'configs/run.yaml').read_text(encoding='utf-8')
for key in ['model','method','reasoning_effort']:
    assert re.search(r'^'+key+r':\s*'+re.escape(chosen[key])+r'\s*(?:#.*)?$',config,re.M), key
assert re.search(r'^\s+checklist:\s*'+str(chosen['checklist']).lower(),config,re.M)
tree=ast.parse((ROOT/'src/t2s/config.py').read_text(encoding='utf-8'))
defaults=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='RunConfig')
for n in defaults.body:
    if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name):
        if n.target.id in ('method','model','reasoning_effort'):
            assert ast.literal_eval(n.value)==chosen[n.target.id],('RunConfig',n.target.id)
        if n.target.id=='agent':
            value=next(x for x in ast.walk(n.value) if isinstance(x,ast.Dict))
            assert ast.literal_eval(value)['checklist']==chosen['checklist']
rows = list(csv.DictReader((ROOT/project['data']).open(encoding='utf-8')))
summary = json.loads((ROOT/project['summary']).read_text(encoding='utf-8'))
assert len(rows) == len(summary['configs']) == project['benchmark']['configurations']
assert sum(int(r['runs']) for r in rows) == project['benchmark']['valid_runs']
assert sum(int(r['runs']) for r in rows if r['model'].startswith('Muse ')) == project['benchmark']['meta_runs']
if 'sonnet_runs' in project['benchmark']:
    assert sum(int(r['runs']) for r in rows if 'Sonnet' in r['model']) == project['benchmark']['sonnet_runs']
if 'gemini_runs' in project['benchmark']:
    assert sum(int(r['runs']) for r in rows if 'Gemini' in r['model']) == project['benchmark']['gemini_runs']
assert any(r['model']=='Muse Ember 1.0' and r['variant']=='Agent + checklist' and r['effort']==chosen['reasoning_effort'] for r in rows)
for path in [ROOT/'deliverables/report/build_report.py', *ROOT.glob('deliverables/**/*.js'),ROOT/'deliverables/FACTS.md']:
    assert not re.search(r'C:[/\\]Users[/\\]Admin',path.read_text(encoding='utf-8')), str(path)

def narration(section):
    text=(ROOT/project['narration']).read_text(encoding='utf-8').split('## '+section)[1].split('\n## Video ')[0]
    result=re.split(r'\n### Slide \d+: [^\n]+\n',text)[1:]
    return [re.sub(r'\n---\s*$','',s).strip() for s in result]

def norm(text):
    return ' '.join(text.split())

if args.built:
    for kind,filename,section in [('seminar','CO5179-seminar-text-to-sql.pptx','Video 1: Seminar'),('miniproject-slides','CO5179-miniproject-slides.pptx','Video 2: Mini-project')]:
        expected=narration(section)
        assert len(expected)==18
        with ZipFile(ROOT/'deliverables'/kind/filename) as z:
            assert z.testzip() is None
            slides=[n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)]
            notes=[n for n in z.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',n)]
            assert len(slides)==len(notes)==18
            for n in z.namelist():
                if n.endswith(('.xml','.rels')):
                    ET.fromstring(z.read(n))
            for i,expected_note in enumerate(expected,1):
                xml=ET.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml'))
                text=' '.join(t.text or '' for t in xml.iter() if t.tag.endswith('}t'))
                assert norm(expected_note) in norm(text),(kind,i,'notes differ from narration')
            print(kind+': 18 slides and notes match the common narration')
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    with ZipFile(ROOT/'deliverables/report/CO5179-miniproject-report.docx') as z:
        doc=ET.fromstring(z.read('word/document.xml'))
        table=doc.findall('.//w:tbl',ns)[0]
        actual=table.findall('w:tr',ns)[1:]
        assert len(actual)==len(rows)
        for row,source in zip(actual,rows):
            cells=[''.join(t.text or '' for t in c.findall('.//w:t',ns)) for c in row.findall('w:tc',ns)]
            for col,key,digits in [(3,'runs',0),(4,'ex_mean',1),(6,'cost_usd_per_q',4),(7,'sec_per_q',1),(8,'calls_per_q',1)]:
                if source[key] not in ('','None','n/a'):
                    assert cells[col]==f'{float(source[key]):.{digits}f}'.replace('.',','),(key,cells[col])
        print('report: numeric columns match the same CSV snapshot')
print('CONSISTENCY_OK')
