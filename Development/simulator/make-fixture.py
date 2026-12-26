"""Builds fixture.json from an .xlsx download of the template: python3 make-fixture.py template.xlsx (needs openpyxl)."""
import json,pathlib,re,sys
import openpyxl
from openpyxl.utils import range_boundaries
p=sys.argv[1]
wv=openpyxl.load_workbook(p,data_only=True); wf=openpyxl.load_workbook(p)
out={'sheets':{},'names':{}}
for ws in wv:
  out['sheets'][ws.title]=[[('' if c.value is None else c.value if isinstance(c.value,(int,float,bool,str)) else str(c.value)) for c in r] for r in ws.iter_rows()]
for n,d in wf.defined_names.items():
  sh,rg=list(d.destinations)[0]; out['names'][n]=[sh,*range_boundaries(rg.replace('$',''))]
# Keep only cells the script reads or writes, and drop the condition rules text.
here=pathlib.Path(__file__).parent
newest=max(here.parent.glob('Code-v*.gs'),key=lambda p:float(p.stem[6:]))
script=newest.read_text()
used={n for n in out['names'] if re.search(r'\b'+n+r'\b',script) or re.match(r'(POW|ITEM|ONEUSE)_(NAME|USAGE|USES|TYPE)$|TRACK_\d$|SCRIPT_\w+$|POW_ATK$',n)}
keep={}
for n in used:
  s,a,b,c,e=out['names'][n]
  for r in range(b,e+1):
    for k in range(a,c+1): keep[s,r,k]='(effect text)' if n=='COND_EFFECT' else None
for r in range(20,120): keep['Battle',r,57]=None # boxes per Battle list row
for s,rows in out['sheets'].items():
  for r,row in enumerate(rows,1):
    for k in range(1,len(row)+1):
      if (s,r,k) not in keep: row[k-1]=''
      elif keep[s,r,k] and row[k-1]!='': row[k-1]=keep[s,r,k]
out['names']={n:v for n,v in out['names'].items() if n in used|{'POW_TEXT'}} # its position only, not the text
json.dump(out,open(here/'fixture.json','w'),ensure_ascii=False)
