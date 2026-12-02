import os,json
from urllib.request import Request,urlopen
U=os.environ.get('MAKEFUN_ENV_URL','http://127.0.0.1:8080')
def post(p,d):
 q=Request(U+p,data=json.dumps(d).encode(),headers={'Content-Type':'application/json'})
 return json.loads(urlopen(q).read())
SQ=[]
for r in range(8):
 for k in range(4):SQ.append(chr(97+2*k+(r&1))+str(r+1))
NB=[]
for i in range(32):
 r,k=i//4,i%4;f=2*k+(r&1);t=[]
 for a,b in((1,1),(1,-1),(-1,1),(-1,-1)):
  if 0<=f+a<8 and 0<=r+b<8:
   t.append(((r+b)*4+(f+a)//2,(r+2*b)*4+(f+2*a)//2 if 0<=f+2*a<8 and 0<=r+2*b<8 else -1,b))
 NB.append(t)
def ev(b):
 t=0;u=0;n=0
 for i,p in enumerate(b):
  if p:
   n+=1;r=i//4;f=2*(i%4)+(r&1);a=abs(p)==1
   v=100 if a else 130
   w=(r if p>0 else 7-r)+(4 if f in(3,4) else 2 if f in(2,5) else 0) if a else 6-abs(f-3)-abs(r-3)
   if p>0:t+=v+w;u+=v
   else:t-=v+w;u-=v
 if n<12:t+=u*(12-n)//8
 return t
def gen(b,s):
 P=[];Q=[]
 for i,p in enumerate(b):
  if p*s<=0:continue
  m=abs(p)==1
  def J(x,pa,ca):
   e=0
   for a,l,d in NB[x]:
    if m and d!=s:continue
    if l>=0 and b[a]*s<0 and not b[l]:
     v=b[a];b[a]=0;b[x]=0;b[l]=p
     if m and (l//4==7 if s>0 else l//4==0):
      P.append((pa+[l],ca+[a]));e=1
     else:
      e=1;J(l,pa+[l],ca+[a])
     b[l]=0;b[a]=v;b[x]=p
   if not e and len(pa)>1:P.append((pa,ca))
  J(i,[i],[])
  if not P:
   for a,l,d in NB[i]:
    if m and d!=s:continue
    if not b[a]:Q.append(([i,a],[]))
 return P or Q
def do(b,m,s):
 pa,ca=m;p=b[pa[0]];vs=[b[c] for c in ca]
 for c in ca:b[c]=0
 b[pa[0]]=0
 b[pa[-1]]=2*s if abs(p)==1 and (pa[-1]//4==7 if s>0 else pa[-1]//4==0) else p
 return p,vs
def un(b,m,s,p,vs):
 pa,ca=m;b[pa[-1]]=0;b[pa[0]]=p
 for c,v in zip(ca,vs):b[c]=v
T={};ND=[0];LM=30000;K=[0]*128;H=[0]*1024
class X(Exception):pass
def sc(b,m,pl):
 pa,ca=m;v=20*len(ca)
 for c in ca:v+=130 if abs(b[c])==2 else 100
 if abs(b[pa[0]])==1 and (pa[-1]//4==7 if b[pa[0]]>0 else pa[-1]//4==0):v+=80
 e=pa[0]*32+pa[-1]
 if e in K[2*pl:2*pl+2]:v+=60
 return v+min(H[e],200)
def q(b,s,al,be,pl):
 ND[0]+=1
 if ND[0]>LM:raise X
 ms=gen(b,s)
 if not ms:return -10000+pl
 if not ms[0][1]:return s*ev(b)
 ms.sort(key=lambda m:-sc(b,m,pl))
 for m in ms:
  p,vs=do(b,m,s);v=-q(b,-s,-be,-al,pl+1);un(b,m,s,p,vs)
  if v>=be:return be
  if v>al:al=v
 return al
def srch(b,s,d,al,be,pl):
 ND[0]+=1
 if ND[0]>LM:raise X
 if d<=0:return q(b,s,al,be,pl)
 ms=gen(b,s)
 if not ms:return -10000+pl
 k=(tuple(b),s,d);e=T.get(k);bm=None
 if e:
  f,v,bm=e
  if f==0:return v
  if f==1 and v>=be:return v
  if f==2 and v<=al:return v
 if bm and bm in ms:ms=[bm]+[x for x in ms if x!=bm]
 else:ms.sort(key=lambda m:-sc(b,m,pl))
 for m in ms:
  p,vs=do(b,m,s);v=-srch(b,-s,d-1,-be,-al,pl+1);un(b,m,s,p,vs)
  if v>=be:
   if not m[1]:
    z=m[0][0]*32+m[0][-1];K[2*pl+1]=K[2*pl];K[2*pl]=z;H[z]+=d*d
   T[k]=(1,v,m);return be
  if v>al:al=v;bm=m
 T[k]=(0 if bm else 2,al,bm)
 return al
def best(b,s,ms):
 b=[x for x in b];ND[0]=0;T.clear();K[:]=[0]*128;H[:]=[0]*1024;bm=ms[0]
 for d in range(1,10):
  try:
   ms=[bm]+[x for x in ms if x!=bm];al=-10**9;cb=bm
   for m in ms:
    p,vs=do(b,m,s);v=-srch(b,-s,d-1,-10**9,-al,1);un(b,m,s,p,vs)
    if v>al:al=v;cb=m
   bm=cb
  except X:break
 return bm
def parse(pos):
 t=pos.split();b=[0]*32
 for i,ch in enumerate(t[0]):b[i]={'b':1,'B':2,'w':-1,'W':-2}.get(ch,0)
 return b,1 if t[1]=='b' else -1
def main():
 while True:
  g=post('/game',{})
  if g.get('status')=='done':print('DONE',g,flush=True);break
  while g.get('status')=='your_move':
   b,s=parse(g['position']);ms=gen(b,s)
   m=ms[0] if len(ms)==1 else best(b,s,ms)
   mv=''.join(SQ[i] for i in m[0])
   try:g=post('/move',{'game':g['game'],'move':mv})
   except Exception as e:
    print('REJECTED',mv,e,flush=True);g=post('/game',{})
    mv=g['legal_moves'][0];g=post('/move',{'game':g['game'],'move':mv})
  print('game',g.get('game'),g.get('opponent'),g.get('outcome'),g.get('result'),g.get('reason'),'clock_left',g.get('clock_left_ms'),flush=True)
main()
