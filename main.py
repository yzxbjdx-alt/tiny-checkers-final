import os,json,urllib.request as u
U=os.environ['MAKEFUN_ENV_URL']
def P(p,d):
 q=u.Request(U+p,data=json.dumps(d).encode(),headers={'Content-Type':'application/json'})
 return json.load(u.urlopen(q))
def F(i):
 r=i>>2
 return (i&3)*2+(r&1),r
def S(f,r):
 return r*4+(f-(r&1))//2
def NM(i):
 f,r=F(i)
 return chr(97+f)+str(r+1)
D=((1,1),(1,-1),(-1,1),(-1,-1))
def G(b,s):
 C=[]
 for i,p in enumerate(b):
  if p=='.' or (p in 'bB')!=(s==0):continue
  K=p in 'BW'
  def R(c,pa):
   f,r=F(c);a=0
   for x,y in D:
    if not K and y!=(1 if s==0 else -1):continue
    f1,r1=f+x,r+y;f2,r2=f+2*x,r+2*y
    if not(0<=f1<8 and 0<=r1<8 and 0<=f2<8 and 0<=r2<8):continue
    m=S(f1,r1);t=S(f2,r2)
    if b[m] in ('wW' if s==0 else 'bB') and b[t]=='.':
     a=1
     if not K and((s==0 and r2==7)or(s==1 and r2==0)):C.append(pa+(t,))
     else:
      o=b[m];b[m]='.';b[c]='.';b[t]=p;R(t,pa+(t,));b[t]='.';b[c]=p;b[m]=o
   if not a and len(pa)>1:C.append(pa)
  R(i,(i,))
 if C:return C
 O=[]
 for i,p in enumerate(b):
  if p=='.' or (p in 'bB')!=(s==0):continue
  K=p in 'BW';f,r=F(i)
  for x,y in D:
   if not K and y!=(1 if s==0 else -1):continue
   f1,r1=f+x,r+y
   if 0<=f1<8 and 0<=r1<8 and b[S(f1,r1)]=='.':O.append((i,S(f1,r1)))
 return O
def E(b,s):
 t=0;m=0;n=0
 for i,p in enumerate(b):
  if p=='.':continue
  n+=1;f,r=F(i);v=100 if p in 'bw' else 130
  a=v+(r if p=='b' else 7-r if p=='w' else 0)
  if p=='b' and r==0:a+=4
  if p=='w' and r==7:a+=4
  if 2<=f<=5 and 2<=r<=5:a+=3
  if p in 'bB':m+=v;t+=a
  else:m-=v;t-=a
 if n<=12:t+=m*(12-n)//8
 return t if s==0 else -t
def DO(b,v):
 p=b[v[0]];T=[]
 for a,c in zip(v,v[1:]):
  f1,r1=F(a);f2,r2=F(c)
  if abs(f2-f1)==2:
   m=S((f1+f2)//2,(r1+r2)//2);T.append((m,b[m]));b[m]='.'
 b[v[0]]='.'
 q=p
 if p=='b' and F(v[-1])[1]==7:q='B'
 if p=='w' and F(v[-1])[1]==0:q='W'
 b[v[-1]]=q
 return p,T
def UN(b,v,R):
 p,T=R;b[v[-1]]='.';b[v[0]]=p
 for m,o in T:b[m]=o
def CP(v):
 for a,c in zip(v,v[1:]):
  if abs(F(a)[0]-F(c)[0])==2:return 1
 return 0
N=[0]
TT={}
KL={}
HI={}
class A(Exception):pass
def MS(b,v,t,y):
 s=0
 if v==t:s+=1000000
 for a,c in zip(v,v[1:]):
  f1,r1=F(a);f2,r2=F(c)
  if abs(f2-f1)==2:
   m=S((f1+f2)//2,(r1+r2)//2);s+=(130 if b[m] in 'BW' else 100)*10
 p=b[v[0]]
 if p=='b' and F(v[-1])[1]==7:s+=500
 if p=='w' and F(v[-1])[1]==0:s+=500
 if v in KL.get(y,()):s+=2000
 return s+HI.get((v[0],v[-1]),0)
def Q(b,s,al,be,y):
 N[0]+=1
 if N[0]>18000:raise A
 ms=G(b,s)
 if not ms:return -10000+y
 st=E(b,s)
 if st>=be:return be
 if st>al:al=st
 cs=[v for v in ms if CP(v)]
 cs.sort(key=lambda v:-MS(b,v,None,y))
 for v in cs:
  R=DO(b,v)
  try:z=-Q(b,1-s,-be,-al,y+1)
  finally:UN(b,v,R)
  if z>=be:return be
  if z>al:al=z
 return al
def SR(b,s,d,al,be,y):
 N[0]+=1
 if N[0]>18000:raise A
 if d==0:return Q(b,s,al,be,y)
 k=(tuple(b),s,d);e=TT.get(k);tm=None
 if e:
  f,v,tm=e
  if f==0:return v
  if f==1:al=max(al,v)
  else:be=min(be,v)
  if al>=be:return v
 ms=G(b,s)
 if not ms:return -10000+y
 ms.sort(key=lambda v:-MS(b,v,tm,y))
 bs=-10**9;bm=None;ao=al
 for v in ms:
  R=DO(b,v)
  try:z=-SR(b,1-s,d-1,-be,-al,y+1)
  finally:UN(b,v,R)
  if z>bs:bs=z;bm=v
  if z>al:al=z
  if al>=be:
   if not CP(v):
    KL.setdefault(y,[]).insert(0,v);KL[y]=KL[y][:2]
    HI[(v[0],v[-1])]=HI.get((v[0],v[-1]),0)+d*d
   break
 TT[k]=(0 if bs>ao and bs<be else 1 if bs>=be else 2,bs,bm)
 return bs
def BE(b,s):
 N[0]=0;TT.clear();KL.clear();HI.clear()
 ms=G(b,s)
 if len(ms)==1:return ms[0]
 bm=ms[0]
 for d in range(1,10):
  try:
   al=-10**9;be=10**9;bv=-10**9;cu=None
   ms.sort(key=lambda v:-MS(b,v,bm,0))
   for v in ms:
    R=DO(b,v)
    try:z=-SR(b,1-s,d-1,-be,-al,1)
    finally:UN(b,v,R)
    if z>bv:bv=z;cu=v
    if z>al:al=z
   bm=cu
  except A:break
 return bm
while 1:
 g=P('/game',{})
 if g.get('status')=='done':break
 while g.get('status')=='your_move':
  q=g['position'].split();b=list(q[0]);s=0 if q[1]=='b' else 1
  mv=BE(b,s)
  m=''.join(NM(i) for i in mv)
  try:g=P('/move',{'game':g['game'],'move':m})
  except Exception:
   g=P('/move',{'game':g['game'],'move':g['legal_moves'][0]})
