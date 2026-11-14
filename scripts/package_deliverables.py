"""Package the same repo snapshot as the report, decks and demo; never include secrets."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--output-dir', type=Path, required=True)
args=parser.parse_args()
out=args.output_dir.resolve()
out.mkdir(parents=True,exist_ok=True)
subprocess.run([sys.executable,str(ROOT/'scripts/check_consistency.py'),'--built'],cwd=ROOT,check=True)

def copy(source,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    if source.resolve()!=dest.resolve(): shutil.copy2(source,dest)

for source in (ROOT/'deliverables/report').rglob('*'):
    if source.is_file() and '__pycache__' not in source.parts:
        copy(source,out/'report'/source.relative_to(ROOT/'deliverables/report'))
for kind in ('seminar','miniproject-slides'):
    for source in (ROOT/'deliverables'/kind).iterdir():
        if source.suffix in ('.pptx','.pdf'): copy(source,out/'slides'/source.name)
for source in (ROOT/'verification').iterdir():
    if source.is_file(): copy(source,out/'verification'/source.name)
for name in ('README.md','DEMO.md','TIEN-DO.md','project.json'):
    copy(ROOT/name,out/name)
for name in ('results_table.csv','summary.json','runs.csv'):
    copy(ROOT/'experiments'/name,out/'data'/name)
snapshot={
    'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    'project':json.loads((ROOT/'project.json').read_text(encoding='utf-8')),
    'sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
              for p in (ROOT/'deliverables').rglob('*') if p.suffix in ('.pptx','.pdf','.docx')},
}
(out/'verification/package-manifest.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8')
archive=out/'CO5179-report-demo-source.zip'
with ZipFile(archive,'w',ZIP_DEFLATED) as z:
    for name in ('src','app','demo','analysis','configs','heldout','scripts','tests','experiments','deliverables','verification','.github'):
        for source in (ROOT/name).rglob('*'):
            if source.is_file() and '__pycache__' not in source.parts and source.suffix!='.pyc':
                z.write(source,source.relative_to(ROOT))
    for name in ('README.md','DEMO.md','TIEN-DO.md','project.json','package.json','package-lock.json','pyproject.toml','uv.lock',
                 'run_demo.cmd','check_demo.cmd','requirements-demo.txt','.env.example','.gitignore','.gitattributes'):
        z.write(ROOT/name,name)
    info=ZipInfo.from_file(ROOT/'run_demo.sh','run_demo.sh')
    info.external_attr=(0o100755<<16)  # executable after unzip on macOS/Linux
    info.compress_type=ZIP_DEFLATED
    z.writestr(info,(ROOT/'run_demo.sh').read_bytes())
    z.write(out/'verification/package-manifest.json','verification/package-manifest.json')
with ZipFile(archive) as z:
    assert z.testzip() is None
    assert not any(n.endswith('/.env') or '/.venv/' in n or '.config/' in n for n in z.namelist())
print('PACKAGE_OK',archive)
