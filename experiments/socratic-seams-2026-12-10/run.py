from pathlib import Path
import json, random, subprocess, statistics, sys
from concurrent.futures import ThreadPoolExecutor
from oracle import I,valid,equal
p=Path;read=lambda f:p(f).read_text();load=lambda f:json.loads(read(f));dump=lambda f,x:p(f).write_text(json.dumps(x,ensure_ascii=False,indent=2))
C={c['id']:c for c in load('cases.json')}; A=list('BNX'); K=(1,2,3)
T=[(i,a,k) for i in C for a in A for k in K];random.Random(412755).shuffle(T)
stem=lambda t:'out/'+'-'.join(map(str,t))
def schema(kind):
 if kind=='export':
  inputs={'rows':{'type':'array','items':{'type':'array','items':{'anyOf':[{'type':'string'},{'type':'integer'}]},'minItems':3,'maxItems':3}},'sort':{'type':'string','enum':['input','desc']},'hide':{'type':'boolean'}}
 else:inputs={'ops':{'type':'array','items':{'type':'string','enum':['start','finish','cancel']},'minItems':1,'maxItems':3}}
 case={'type':'object','properties':{'input':{'type':'object','properties':inputs,'required':list(inputs),'additionalProperties':False},'expected':{'type':'string'}},'required':['input','expected'],'additionalProperties':False}
 return {'type':'object','properties':{'requirements':{'type':'string'},'tests':{'type':'array','items':case,'minItems':2,'maxItems':2}},'required':['requirements','tests'],'additionalProperties':False}
def make(t):
 i,a,j=t;s=stem(t); c=C[i]
 common='Isolated synthetic acceptance-test generation. Do not use any tools, files, web, skills or agents. Consider the supplied B5 skills text as the methodology. Choose the most useful requirements and tests based only on the brief. The shared response adapter replaces the section formatting: return one terse requirements string (max 60 words) and exactly two test examples, each with a literal input object and exact expected output. Do not use inputs not provided by the interface. Use English. In export cases encode the exact JSON object as a string in expected. In calendar cases expected is the exact INTERNAL/PARTICIPANT string.'
 prompt=common+'\n\n'+read('b5.md')+ ('\nSupplementary instruction:\n'+read(a+'.txt') if a!='B' else '')+'\n\n<brief>\n'+c['brief']+'\n</brief>'
 p(s+'.prompt').write_text(prompt);dump(s+'.schema',schema(c['domain']))
 cmd=['agy','--disable-slash-commands','--sandbox','--model','gemini-4-neon-low','--output-format','json','--print-timeout','90s','--json-schema',str(p(s+'.schema').resolve()),'--print='+prompt]
 for n in (1,2):
  try:
   r=subprocess.run(cmd,capture_output=True,text=True,timeout=100)
   p(s+f'.{n}.stdout').write_text(r.stdout);p(s+f'.{n}.stderr').write_text(r.stderr)
   d=json.loads(r.stdout)
   if r.returncode or d.get('status')!='SUCCESS' or not isinstance(d.get('structured_output'),dict):raise ValueError((r.returncode,d.get('status')))
   dump(s+'.json',{**{k:d[k] for k in ('status','structured_output','usage','duration_seconds','num_turns') if k in d},'attempt':n})
   print(s,'OK',n,flush=True);return
  except Exception as e:print(s,'TRANSPORT',n,str(e),flush=True)
def score():
 scored={}
 for t in T:
  i,a,k=t;s=stem(t);f=I[i];d={'passed':False,'kills':[]};scored[s]=d
  if not p(s+'.json').exists():d['transport']=True;continue
  rows=load(s+'.json')['structured_output'].get('tests');d['tests']=rows
  try:
   if not isinstance(rows,list) or len(rows)!=2:raise ValueError('not exactly two tests')
   vs=[]
   for r in rows:
    if set(r)!= {'input','expected'} or not isinstance(r['input'],dict) or not valid(i,r['input']):raise ValueError('outside declared interface/scope')
    y=json.loads(r['expected']) if C[i]['domain']=='export' else r['expected']
    vs.append((r['input'],y))
   d['reference']=[f['ok'](x) for x,y in vs]
   d['passed']=all(equal(v,y) for v,(_,y) in zip(d['reference'],vs))
   if d['passed']:
    d['kills']=[k for k,m in f.items() if k!='ok' and any(not equal(m(x),y) for x,y in vs)]
   else:d['reason']='reference and expected differ'
   d['one_field_pair']=sum(vs[0][0][k]!=vs[1][0][k] for k in vs[0][0])==1
  except Exception as e:d['reason']=str(e)
 S={}
 for a in A:
  d=[scored[stem(t)] for t in T if t[1]==a]; cs=[scored[stem(t)] for t in T if t[1]==a and t[0].endswith('_clean')]
  counts={i:{k:sum(k in scored[stem((i,a,j))]['kills'] for j in K) for k in I[i] if k!='ok'} for i in I}
  S[a]={'transport':sum(x.get('transport',False) for x in d),'passed':sum(x['passed'] for x in d),'clean':sum(x['passed'] for x in cs),'one_field':sum(x.get('one_field_pair',False) for x in d),'counts':counts,'median_s':round(statistics.median(load(stem(t)+'.json')['duration_seconds'] for t in T if t[1]==a and p(stem(t)+'.json').exists()),2),'stable_primary':sum(counts[i][k]>=2 for i,k in [('export_seam','position_sort'),('calendar_seam','stale_view')])}
 dump('results.json',{'summary':S,'runs':scored});print(json.dumps(S,indent=2))
if sys.argv[1]=='run':
 p('out').mkdir(exist_ok=True);dump('schedule.json',T)
 with ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(make,[t for t in T if not p(stem(t)+'.json').exists()]))
elif sys.argv[1]=='score':score()
