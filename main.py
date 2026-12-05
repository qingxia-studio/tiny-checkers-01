import json,os,sys,urllib.request as u,urllib.error as e
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
R=[i//4 for i in range(32)]
C=[(i%4)*2+(i//4)%2 for i in range(32)]
A=[];L=[]
for i in range(32):
 for dr,df in ((-1,-1),(-1,1),(1,-1),(1,1)):
  r,c=R[i]+dr,C[i]+df;a=-1;l=-1
  if 0<=r<8 and 0<=c<8:
   a=r*4+(c-r%2)//2;r2,c2=r+dr,c+df
   if 0<=r2<8 and 0<=c2<8:l=r2*4+(c2-r2%2)//2
  A.append(a);L.append(l)
ADV=(0,2,4,6,9,13,18,0)
TT={};ND=[0];LM=[25000];MAXD=7;CD=[0];MC=[0];NT=[0]
DR=((),(2,3),(0,1,2,3),(0,1),(0,1,2,3));OW=((1,2),(3,4));EN=((3,4),(1,2))
def _cap(b,i,p,s,pa,tk,out):
 hit=False
 for d in DR[p]:
  j=A[i*4+d];l=L[i*4+d]
  if j>=0 and l>=0 and b[j] in EN[s] and b[l]==0:
   nb=b[:];nb[l]=nb[i];nb[i]=0;nb[j]=0
   if (p==1 and R[l]==7) or (p==3 and R[l]==0):
    out.append((tuple(pa+[l]),tuple(tk+[j])));hit=True;continue
   _cap(nb,l,p,s,pa+[l],tk+[j],out);hit=True
 if not hit and tk:out.append((tuple(pa),tuple(tk)))
def gen(b,s):
 cap=[]
 for i,p in enumerate(b):
  if p in OW[s]:_cap(b,i,p,s,[i],[],cap)
 if cap:return cap
 mv=[]
 for i,p in enumerate(b):
  if p in OW[s]:
   for d in DR[p]:
    j=A[i*4+d]
    if j>=0 and b[j]==0:mv.append(((i,j),()))
 return mv
def ap(b,m):
 pa,tk=m;nb=b[:];p=nb[pa[0]];nb[pa[0]]=0
 for j in tk:nb[j]=0
 q=pa[-1]
 if p==1 and R[q]==7:p=2
 if p==3 and R[q]==0:p=4
 nb[q]=p;return nb
def ev(b,s):
 t=0;bo=0;be=0;n=0;ko=0;ke=0
 for i,p in enumerate(b):
  if not p:continue
  n+=1;own=p in OW[s];v=0
  if p==1:
   a=R[i];v=100+(ADV[a] if a else 0)
   if a==0:
    if s==0:bo+=1
    else:be+=1
  elif p==3:
   a=7-R[i];v=100+(ADV[a] if a else 0)
   if a==0:
    if s==1:bo+=1
    else:be+=1
  else:
   v=175+(12 if 2<=R[i]<=5 and 2<=C[i]<=5 else -4)
   if own:ko+=1
   else:ke+=1
  t+=v if own else -v
 t+=8*min(bo,3)-8*min(be,3)
 if n<=8:t+=20*(ko-ke)
 return t+6
def key(m,b):
 pa,tk=m;cr=1 if ((b[pa[0]]==1 and R[pa[-1]]==7) or (b[pa[0]]==3 and R[pa[-1]]==0)) else 0
 return (len(tk),sum(1 for j in tk if b[j] in (2,4)),cr)
def srch(b,s,d,al,be,pl):
 ND[0]+=1;NT[0]+=1
 if ND[0]>LM[0] or NT[0]>30000:raise StopIteration
 k=(tuple(b),s,d)
 if k in TT:
  sc,fl,bm=TT[k]
  if fl==0:return sc
  if fl==1 and sc>=be:return sc
  if fl==2 and sc<=al:return sc
 ms=gen(b,s)
 if not ms:return -10000+pl
 if d==0:
  if ms[0][1] and pl<16:d=1
  else:return ev(b,s)
 ms.sort(key=lambda m:key(m,b),reverse=True)
 bs=-10**9;bm=ms[0]
 for m in ms:
  v=-srch(ap(b,m),1-s,d-1,-be,-al,pl+1)
  if v>bs:bs=v;bm=m
  if bs>al:al=bs
  if al>=be:break
 fl=0 if al<be else 1 if bs>=be else 2
 if len(TT)<300000:TT[k]=(bs,fl,bm)
 return bs
def best(b,s):
 MC[0]+=1;LM[0]=25000 if MC[0]<60 else 8000
 ms=gen(b,s)
 if len(ms)==1:return ms[0]
 ms.sort(key=lambda m:key(m,b),reverse=True)
 bm=ms[0];NT[0]=0
 for d in range(1,MAXD+1):
  ND[0]=0
  try:
   al=-10**9;cur=ms[0]
   for m in ms:
    v=-srch(ap(b,m),1-s,d-1,-10**9,-al,1)
    if v>al:al=v;cur=m
   bm=cur;CD[0]=d
  except StopIteration:break
 return bm
def sq(n):return F[C[n]]+str(R[n]+1)
def mstr(m):return "".join(sq(n) for n in m[0])
def parse(pos):
 return [0 if c=='.' else 1 if c=='b' else 2 if c=='B' else 3 if c=='w' else 4 for c in pos.split()[0]]
def post(p,bo):
 r=u.Request(U+p,data=json.dumps(bo).encode(),headers={"content-type":"application/json"})
 try:
  with u.urlopen(r) as x:return json.load(x)
 except e.HTTPError as ex:sys.exit(f"{p}: HTTP {ex.code}")
while True:
 g=post("/game",{});MC[0]=0
 if g["status"]=="done":break
 while g["status"]=="your_move":
  b=parse(g["position"]);s=0 if g["position"].split()[1]=="b" else 1
  m=best(b,s);mv=mstr(m)
  if mv not in g["legal_moves"]:mv=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":mv})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
