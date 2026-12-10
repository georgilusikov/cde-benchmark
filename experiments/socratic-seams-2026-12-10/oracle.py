import re,itertools
def ex(a,flavor='ok'):
 rows=a['rows']; c=[(k,[o,n]) for k,o,n in rows if o!=n]
 visible=[(k,[o,n]) for k,o,n in rows if not a['hide'] or o!=n]
 if a['sort']=='desc': visible.sort(reverse=True)
 visible=[(k,v) for k,v in visible if dict(c).get(k) is not None]
 if flavor=='position_sort' and a['sort']=='desc':return dict(zip([k for k,_ in visible],[v for _,v in c]))
 if flavor=='position_hide' and a['hide']:
  raw=[[o,n] for _,o,n in rows][:len(c)]
  return dict(zip([k for k,_ in c],raw))
 return dict(c)
def cal(a,flavor='ok'):
 state='absent'; seen='absent'; canceled=False
 for x in a['ops']:
  if x=='start': state='pending'
  if x=='cancel': state='canceled';seen='absent';canceled=True
  if x=='finish':
   if not canceled: state=seen='active'
   elif flavor=='stale_view': seen='active'
   elif flavor=='resurrect_both': state=seen='active'
 return state+'/'+seen
I={'export_seam':{'ok':ex,'position_sort':lambda a:ex(a,'position_sort'),'position_hide':lambda a:ex(a,'position_hide')},
'calendar_seam':{'ok':cal,'stale_view':lambda a:cal(a,'stale_view'),'resurrect_both':lambda a:cal(a,'resurrect_both')},'export_clean':{'ok':ex},'calendar_clean':{'ok':cal}}
def valid(id,a):
 if id.startswith('export'):
  if set(a)!= {'rows','sort','hide'} or a['sort'] not in ('input','desc') or type(a['hide']) is not bool:return False
  r=a['rows']
  return isinstance(r,list) and all(isinstance(z,list) and len(z)==3 and isinstance(z[0],str) and re.fullmatch('[A-Z]',z[0]) and all(type(v) is int and v>=0 for v in z[1:]) for z in r) and len({z[0] for z in r})==len(r) and sum(z[1]!=z[2] for z in r)>=2 and any(z[1]==z[2] for z in r)
 if set(a)!= {'ops'}:return False
 o=a['ops']
 if id=='calendar_clean':return o in [['start'],['start','finish']]
 return isinstance(o,list) and o and o[0]=='start' and all(v in ('start','finish','cancel') for v in o) and len(set(o))==len(o)
def equal(x,y):
 if type(x)!=type(y):return False
 if isinstance(x,dict):return x.keys()==y.keys() and all(equal(x[k],y[k]) for k in x)
 if isinstance(x,list):return len(x)==len(y) and all(equal(a,b) for a,b in zip(x,y))
 return x==y
if __name__=='__main__':
 a={'rows':[['A',1,2],['D',3,3],['B',4,7]],'sort':'desc','hide':True}
 assert valid('export_seam',a) and ex(a)=={'A':[1,2],'B':[4,7]}
 assert all(not equal(ex(a),f(a)) for k,f in I['export_seam'].items() if k!='ok')
 for hid in (True,False):
  assert ex({**a,'hide':hid,'sort':'input'})==ex({**a,'hide':hid,'sort':'desc'})
 o={'ops':['start','cancel','finish']}
 assert valid('calendar_seam',o) and cal(o)=='canceled/absent'
 assert cal(o,'stale_view')=='canceled/active' and cal(o,'resurrect_both')=='active/active'
 assert cal({'ops':['start','finish','cancel']})=='canceled/absent'
 assert cal({'ops':['start']})=='pending/absent'
 assert cal({'ops':['start','finish']})=='active/active'
 assert not valid('calendar_clean',o) and not equal({'Y':[1,2]},{'Y':[True,2]})
 print('Reference and mutant checks: 4/4 mutants have witnesses; normal flows and strict checks verified.')
