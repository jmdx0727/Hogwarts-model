from pathlib import Path
from urllib.parse import unquote
import re,json
base0=Path(__file__).resolve().parents[1]
stats={}
for path in [base0/'README.md',*sorted((base0/'review').glob('*.md'))]:
    missing=[];web=[];local=[]
    for loc in re.findall(r'\]\(([^)]*)\)',path.read_text(encoding='utf-8-sig')):
        if loc.startswith('http'):web.append(loc);continue
        local.append(loc)
        if not (path.parent/unquote(loc)).exists():missing.append(loc)
    stats[path.name]=dict(local=len(local),externalLinks=len(web),missing=missing)
print(stats)
(base0/'logs/links.json').write_text(json.dumps(stats,ensure_ascii=False,indent=1),encoding='utf8')
assert not any(r['missing'] for r in stats.values())

