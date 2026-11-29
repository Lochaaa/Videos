import re, json, math
ROOT="/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar"
S="/private/tmp/claude-503/-Users-srikanthsamudrala-Documents-Projects-video-ai/fe3a61ff-e33a-4474-86e4-fe36696b1113/scratchpad"
TOTAL=1211.24
sil=[]
for l in open(S+"/sil.txt"):
    m=re.search(r"silence_end: ([0-9.]+) \| silence_duration: ([0-9.]+)",l); e=float(m.group(1)); d=float(m.group(2)); sil.append((e-d,e,d))
text=open(ROOT+"/script-final-v1-te.md").read().split('---',1)[1].replace("తిరుక్కోవలూర్","")
secs=re.split(r'\n(?=\d\. )',text.strip())
units=[]  # narration sentences with flags
pending_pas=[]; 
for si,sec in enumerate(secs,1):
    body=sec.strip().split("\n",1)[1]
    first=True
    for part in re.split(r'(〔[^〕]*〕)',body):
        part=part.strip()
        if not part: continue
        if part.startswith('〔'): pending_pas.append(part); continue
        for s in re.split(r'(?<=\.)\s+',part):
            s=s.strip()
            if not s: continue
            units.append({"sec":si,"text":s,"sec_start":first,"pas_before":pending_pas}); pending_pas=[]; first=False
def w(u): return len(re.sub(r'[\s.,—:0-9…]','',u["text"]))
def speech_to_time(x):
    acc=0; prev=0
    for a,b,d in sil:
        seg=a-prev
        if acc+seg>=x: return prev+(x-acc)
        acc+=seg; prev=b
    return prev+(x-acc)
speech_total=TOTAL-sum(d for a,b,d in sil)-sil[0][0]*0
W=[w(u) for u in units]; tot=sum(W)
expected=[]; cum=0
for x in W[:-1]:
    cum+=x; expected.append(speech_to_time(cum/tot*speech_total))
flag=[ (units[i+1]["sec_start"] or bool(units[i+1]["pas_before"])) for i in range(len(units)-1)]
P=[((a+b)/2,d) for a,b,d in sil]; K=len(expected); N=len(P); INF=1e18
def c(i,j):
    t,d=P[j]; base=((t-expected[i])/6.0)**2
    if flag[i]: return base - 10*math.log(1+d*2) + (25 if d<1.8 else 0)
    return base - 3*math.log(1+d*3) + (6 if d>3.0 else 0)
cost=[[INF]*N for _ in range(K)]; back=[[-1]*N for _ in range(K)]
for j in range(N): cost[0][j]=c(0,j)
for i in range(1,K):
    best=INF; bj=-1
    for j in range(N):
        if j>0 and cost[i-1][j-1]<best: best=cost[i-1][j-1]; bj=j-1
        if best<INF: cost[i][j]=best+c(i,j); back[i][j]=bj
j=min(range(N),key=lambda j:cost[K-1][j]); assign=[0]*K
for i in range(K-1,-1,-1): assign[i]=j; j=back[i][j]
# speech start/end per unit: start after previous pause end, end at pause start
starts=[sil[0][1] if sil[0][0]<0.6 else 0.0]+[sil[j][1] for j in assign]
ends=[sil[j][0] for j in assign]+[TOTAL if sil[-1][1]<TOTAL-0.3 else sil[-1][0]]
from collections import defaultdict
cnt=defaultdict(int); out=[]
for i,u in enumerate(units):
    cnt[u["sec"]]+=1
    out.append({"id":f"N{u['sec']:02d}-{cnt[u['sec']]:03d}","sec":u["sec"],"text":u["text"],"start":round(starts[i],2),"end":round(ends[i],2),
                "pasuram_before":u["pas_before"],"gap_before":round(starts[i]-(ends[i-1] if i else 0),2)})
json.dump(out,open(S+"/narr-timing.json","w"),ensure_ascii=False,indent=1)
for si in range(1,10):
    ss=[o for o in out if o['sec']==si]; print(si,len(ss),"sents",ss[0]['start'],"->",ss[-1]['end'],"gap before section",ss[0]['gap_before'])
for o in out:
    if o['pasuram_before']: print("pasuram before",o['id'],"gap",o['gap_before'],o['text'][:40])
flags=[P[assign[i]][1] for i in range(K) if flag[i]]; print("flagged pauses:",[round(x,1) for x in flags])
