# Review tools for plantnote photos/covers and the Claude artifact sprite map.
# Work dir: /home/claude/work (pub2/sprites/map.json + new sheets). Usage:
#  rev.py sheet ids a,b,c | sheet next N      -> work/cover.png, work/rows.json
#  rev.py promote '{"id":{"drop":[i..],"cover":i}}' nN
#  rev.py cover "row:tile,..."   rev.py remove "row:tile,..."   rev.py dup term...
import json,sys,re,os
from PIL import Image,ImageDraw,ImageFont
L='/home/claude/lee-data/plantnote/';W='/home/claude/work/'
K=('whole','flower','fruit','leaf')
IX=L+'photos/index.json';M=W+'pub2/sprites/map.json';C=L+'covers.json';CA=L+'tools/candidates.json'
J=lambda f:json.load(open(f,encoding='utf8'))
def save(f,o,**kw): open(f,'w',encoding='utf8').write(json.dumps(o,ensure_ascii=False,**kw))
def flat(e): return [(k[0],x) for k in K for x in e.get(k,[])]
def plants_html():
  h=open(L+'index.html',encoding='utf8').read();s=h.index('const PLANTS');e=h.index('];\nconst CAT_OF')
  return {m.group(1):m.group(2) for m in re.finditer(r'id:\s*"([^"]+)",\s*name:\s*"([^"]*)"',h[s:e])} , h[s:e]
def font(n):
  for f in ['/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc']:
    if os.path.exists(f): return ImageFont.truetype(f,n)
  return ImageFont.load_default()
def sheet(ids):
  d=J(IX)['plants'];names,_=plants_html()
  cands={c['id']:c['name'] for c in J(CA)}
  T=150;rows=[];F=font(12)
  im=Image.new('RGB',(T*6,len(ids)*(T+18)),'white');dr=ImageDraw.Draw(im)
  for r,p in enumerate(ids):
    e=d.get(p,{});ps=flat(e);y=r*(T+18)
    dr.text((2,y+2),f"{r}. {names.get(p) or cands.get(p,'')} {p}",fill='black',font=F)
    for i,(k,x) in enumerate(ps[:6]):
      try:
        t=Image.open(L+'photos/'+x).convert('RGB');w,h=t.size;s=min(w,h)
        t=t.crop(((w-s)//2,(h-s)//2,(w-s)//2+s,(h-s)//2+s)).resize((T,T))
        im.paste(t,(i*T,y+18))
      except Exception as ex: pass
      dr.rectangle((i*T,y+18,i*T+30,y+32),fill='white');dr.text((i*T+2,y+18),f'{i}{k}',fill='red',font=F)
    rows.append([p,[x for k,x in ps]])
  im.save(W+'cover.png');save(W+'rows.json',rows);print(len(rows),'rows')
def nxt(n):
  d=J(IX)['plants'];c=J(C);m=J(M)
  sk=set(open(L+'tools/rev/skip.txt').read().split()) if os.path.exists(L+'tools/rev/skip.txt') else set()
  return [p for p,e in d.items() if p not in c and p not in sk and p in m['p'] and flat(e)][:n]
def rowsel(arg):
  rows=J(W+'rows.json');out=[]
  for a in arg.split(','):
    r,t=map(int,a.split(':'));out.append((rows[r][0],rows[r][1][t]))
  return out
def setcover(arg):
  d=J(IX)['plants'];m=J(M);c=J(C)
  for p,x in rowsel(arg):
    fl=[y for k,y in flat(d[p])];cl=[z for r in m['t'][m['p'][p]] for z in r]
    c[p]=x;m['c'][p]=cl[fl.index(x)];print(p,x,m['c'][p])
  save(C,c,separators=(',',':'),sort_keys=True);json.dump(m,open(M,'w'),separators=(',',':'))
def remove(arg):
  D=J(IX);d=D['plants'];m=J(M);c=J(C);done=set();n=0
  for p,x in rowsel(arg):
    tax=d[p].get('taxon')
    for q,e in d.items():
      if e.get('taxon')!=tax or x not in [y for k,y in flat(e)]: continue
      if q in m['p'] and (m['p'][q],x) not in done:
        ri=m['p'][q]
        for si,k in enumerate(K):
          L2=e.get(k,[])
          if x in L2: m['t'][ri][si].pop(L2.index(x));break
        done.add((ri,x));n+=1
    for q,e in d.items():
      if e.get('taxon')==tax:
        for k in K:
          if x in e.get(k,[]): e[k].remove(x)
        if c.get(q)==x: c.pop(q);m['c'].pop(q,None);print('cover dropped',q)
    for te in D['taxa'].values():
      if isinstance(te,dict) and te.get('taxon')==tax:
        for k in K:
          if isinstance(te.get(k),list) and x in te[k]: te[k].remove(x)
  save(IX,D,separators=(',',':'));save(C,c,separators=(',',':'),sort_keys=True);json.dump(m,open(M,'w'),separators=(',',':'))
  print('removed',n)
def promote(spec,sheetname):
  spec=json.loads(spec);rows=dict((p,ps) for p,ps in J(W+'rows.json'))
  D=J(IX);d=D['plants'];cands=J(CA);cby={x['id']:x for x in cands};m=J(M);c=J(C);tiles=[]
  for pid,sp in spec.items():
    ps=rows[pid];bad={ps[i] for i in sp.get('drop',[])};e=d[pid]
    for k in K: e[k]=[x for x in e.get(k,[]) if x not in bad]
    for te in D['taxa'].values():
      if isinstance(te,dict) and te.get('taxon')==e['taxon']:
        for k in K:
          if isinstance(te.get(k),list): te[k]=[x for x in te[k] if x not in bad]
    codes=[]
    for k in K:
      cl=[]
      for x in e[k]: cl.append(f'{sheetname}.{len(tiles)}');tiles.append(x)
      codes.append(cl)
    m['t'].append(codes);m['p'][pid]=len(m['t'])-1
    cx=ps[sp['cover']];c[pid]=cx;m['c'][pid]=f'{sheetname}.{tiles.index(cx)}'
  S=180;cols=m.get('cols',10);rws=(len(tiles)+cols-1)//cols
  im=Image.new('RGB',(cols*S,rws*S),'white')
  for i,x in enumerate(tiles):
    t=Image.open(L+'photos/'+x).convert('RGB');w,h=t.size;s=min(w,h)
    t=t.crop(((w-s)//2,(h-s)//2,(w-s)//2+s,(h-s)//2+s)).resize((S,S),Image.LANCZOS);im.paste(t,((i%cols)*S,(i//cols)*S))
  im.save(W+f'pub2/sprites/{sheetname}.webp',quality=80)
  H=L+'index.html';h=open(H,encoding='utf8').read();end=h.index('];\nconst CAT_OF')
  add=''.join('  '+json.dumps(cby[p],ensure_ascii=False)+',\n' for p in spec)
  if not h[:end].endswith('\n'): add='\n'+add
  open(H,'w',encoding='utf8').write(h[:end]+add+h[end:])
  save(CA,[x for x in cands if x['id'] not in spec],indent=0)
  save(IX,D,separators=(',',':'));save(C,c,separators=(',',':'),sort_keys=True);json.dump(m,open(M,'w'),separators=(',',':'))
  print('tiles',len(tiles))
def dup(terms):
  _,body=plants_html()
  ents=re.findall(r'id:\s*"([^"]+)",\s*name:\s*"([^"]*)",\s*alias:\s*\[([^\]]*)\],\s*sci:\s*"([^"]*)"',body)
  ents+=[(m['id'],m['name'],' '.join(m.get('alias',[])),m['sci']) for m in [json.loads(l.rstrip(',')) for l in body.splitlines() if l.strip().startswith('{"id"')]]
  for t in terms:
    h=[f'{i}:{n}:{s}' for i,n,a,s in ents if t.lower() in s.lower() or t in n or t in a]
    print(t,'=>',' | '.join(h[:5]))
if __name__=='__main__':
  a=sys.argv[1:]
  if a[0]=='sheet': sheet(a[2].split(',') if a[1]=='ids' else nxt(int(a[2])))
  elif a[0]=='promote': promote(a[1],a[2])
  elif a[0]=='cover': setcover(a[1])
  elif a[0]=='remove': remove(a[1])
  elif a[0]=='dup': dup(a[1:])
