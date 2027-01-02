# GitHub: texts, drawings, pictures of all films -> ready app files -> storage with one-time links (no storage key here, links are never printed)
import os,re,io,json,gzip,time,zipfile,hashlib,base64,collections,threading,requests
from concurrent.futures import ThreadPoolExecutor as TP
from PIL import Image
from google.oauth2.credentials import Credentials;from googleapiclient.discovery import build;from googleapiclient.http import MediaIoBaseDownload
T=threading.local();LG=['en','te','hi','ta','kn','ml'];t0=time.time()
def dr(n):
    a=T.__dict__.setdefault('d',{})
    if n not in a:a[n]=build('drive','v3',credentials=Credentials.from_authorized_user_info(json.loads(os.environ[n])),cache_discovery=False)
    return a[n]
def get(n,i):
    b=io.BytesIO();m=MediaIoBaseDownload(b,dr(n).files().get_media(fileId=i),chunksize=64<<20);k=False
    while not k:_,k=m.next_chunk(num_retries=8)
    return b.getvalue()
def ls(n,fo):return {f['name']:f['id'] for f in dr(n).files().list(q=f"'{fo}' in parents and trashed=false",fields='files(id,name)',pageSize=500).execute(num_retries=8)['files']}
Z=zipfile.ZipFile(io.BytesIO(get('DRIVE_APP',os.environ['JOB'])));J=lambda p:json.loads(Z.read(p));CF=J('cfg.json');Z0=ls('DRIVE_LANE',CF['zipt']);P0=ls('DRIVE_APP',CF['pcut']);assert sum(n.startswith('zipt6_') and n.endswith('.zip') for n in Z0)>=8 and sum(n.startswith('zipt6_nt_') for n in Z0)>=2,'inputs not complete';GT={};GC={};NT={};PI={}
for n,i in Z0.items():
    m=re.match(r'zipt6_(gt|gc|nt)_\w+\.zip$',n)
    if m:
        z=zipfile.ZipFile(io.BytesIO(get('DRIVE_LANE',i)));D=dict(gt=GT,gc=GC,nt=NT)[m[1]]
        for k in z.namelist():D[k]=z.read(k)
for n,i in P0.items():
    if re.match(r'pcut_out_\d+_\d+\.zip$',n):
        z=zipfile.ZipFile(io.BytesIO(get('DRIVE_APP',i)))
        for k in z.namelist():
            m=re.search(r'([0-9]+[a-z]?)[/_]p?(\d)\.webp$',k)
            if m:PI[m[1],int(m[2])]=z.read(k)
assert len({s for s,j in PI if j==0})>=.9*len(CF['films']),'covers not complete'
print('texts',len(GT),'drawings',len(GC),'pictures',len(PI),round(time.time()-t0),'s',flush=True)
LN={};DIC={l:{} for l in LG[1:]};NI=J('nt_items.json')   # LN[lang][question] = {key: text}; DIC = short labels that stand on many drawings
for k,v in NI.items():
    for l in LG[1:]:
        f=f'nt_{k}_{l}.json'
        if f not in NT:continue
        t=json.loads(NT[f])['t']
        if k[0]=='d':DIC[l].update({x:t[a] for a,x in v['L'] if t.get(a)});continue
        E=dict(v['L'])
        for a,x in t.items():
            r,y=a.split('|',1)
            if x:LN.setdefault((l,r),{})[E.get(a) if y[0]=='L' else y]=x
GS=J('gs.json');print('step translations',len(LN),'common labels',{l:len(v) for l,v in DIC.items()},flush=True)
SC=J('sc.json');PL=J('pl.json');IT=J('items.json');PQ=J('pq.json');NOEN=set(CF['noen']);BY=collections.defaultdict(dict);R0={};lk=threading.Lock();bad=[]
for k,v in IT.items():
    m=re.match(r'[qs](\w+?)_\d+$',k)
    if m:BY[m[1]][k]=v
PK={}   # name -> bytes; packed into a few files at the end
def put(k,b,t):
    with lk:PK[k]=gzip.compress(b,6) if k.endswith(('.json','.js')) else bytes(b)
def send(k,b,t):
    for _ in range(2):
        r=requests.put(CF['urls'][k],data=b,headers={'Content-Type':t,'Cache-Control':'public, max-age=300'},timeout=900)
        if r.status_code==200 and r.headers.get('ETag','').strip('"')==hashlib.md5(b).hexdigest():return
        time.sleep(3)
    raise RuntimeError('put '+str(r.status_code))
def one(s):
    I=J(f'ix/{s}.json');R={};dump=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
    for l in LG[:5]:
        if l not in I or l=='en' and s in NOEN:continue
        o=[];pl=PL['te' if l=='en' else l][s]
        for i in sorted(SC[l][s],key=int):
            v=SC[l][s][i];v=[v,v] if isinstance(v,str) else v;q=[]
            for k in('N','P'):
                f=next((f'{s}_{l}_{i}_{y}{e}' for y in(k,'S','N','P') for e in('.mp3','.m4a') if f'{s}_{l}_{i}_{y}{e}' in I[l]),None)
                if f:q.append((f'../f/{s}/{f}',round(max(.3,(I[l][f][1]-300)*8/48000-.1),2)))
            if len(q)==2:o.append([v[0],v[1],q[0][0],q[1][0],[[f'../f/{s}/{s}_{k}',round(x,3)] for k,x,_ in pl.get(i,[])],q[0][1],q[1][1]])
        R[l]=o
    N=len(R['te']);st=[round(j*N/8) for j in range(8)];K=sorted(SC['en'][s],key=int);en=[SC['en'][s][i] for i in K];en=[v if isinstance(v,str) else v[0] for v in en];T={};fr=lambda x:round(next((n for n,i in enumerate(K) if int(i)>=int(x)),0)/len(K),4)
    for k,v in BY[s].items():
        E={'en':dict(v['L'])}
        for l in LG[1:]:f=f'gt_{k}_{l}.json';E[l]=json.loads(GT[f])['t'] if f in GT else {}
        for key in E['en']:T[(k[0],key)]=[E['en'][key]]+[E[l].get(key) for l in LG[1:]]
    G=J(f'gk/{s}.json') if f'gk/{s}.json' in Z.namelist() else dict(ask=[],fact=[],mind=[]);js=[];Q=[]
    for a,g0 in enumerate(G['ask']):
        r=f'{s}_{a}';c=None;pic=''
        if f'gc_{r}P.json' in GC and r in PQ:c=json.loads(GC[f'gc_{r}P.json']);pic='data:image/webp;base64,'+base64.b64encode(Z.read('cut/'+PQ[r]+'.webp')).decode()
        elif f'gc_{r}.json' in GC:c=json.loads(GC[f'gc_{r}.json'])
        need=[T.get(('q',f'{a}|{k}')) for k in('q','a','w0','w1','w2','n0','n1','n2','h','y')]
        if any(z is None for z in need):continue
        tr=[None]*6;rr=r+'P' if pic else r
        if c:
            for i,y in enumerate(c['steps']):
                x=GS.get(f'{rr}|{i}')
                if x and ' ~ ' in x:y[0],y[1]=[w_.strip() for w_ in x.replace('##PICTURE','').strip().split(' ~ ',1)]
        for li,l in enumerate(LG[1:],1):
            if not c:continue
            z=LN.get((l,rr));KS=c['steps']
            if z and all(z.get(f'{i}|{k}') for i in range(len(KS)) for k in 'ts') and f'{len(KS)}|t' not in z:
                lb={e:x for e,x in z.items() if e and not re.match(r'\d+\|[ts]$',e)};lb.update({e:x for e,x in DIC[l].items() if e not in lb and any(q_+e+q_ in c['code'] for q_ in '"\'`')});tr[li]=dict(s=[[z[f'{i}|t'],z[f'{i}|s']] for i in range(len(KS))],l=lb)
        q=dict(zip(('q','a','w0','w1','w2','n0','n1','n2','h','y'),need));q['i']=r if c else '';q['tl']=[1]+[int(bool(x)) for x in tr[1:]];q['lv']={'EASY':1,'MEDIUM':2,'HARD':3}.get(g0.get('lv'),2)
        if g0.get('s'):q['l']=fr(g0['s'][0])
        Q.append(q)
        if c:js.append(f"{json.dumps(r)}:{{steps:{json.dumps([list(y) for y in c['steps']],ensure_ascii=False)},pic:{json.dumps(pic)},tr:{json.dumps(tr,ensure_ascii=False)},f:()=>{{{c['code']}\nreturn{{STEPS,draw}}}}}}".replace('</','<\\/'))
    g=lambda k:T.get(('s',k));fact=[[g(f'fact|{i}|{k}') for k in('t','x','why')] for i in range(len(G['fact']))];fact=[f for f in fact if all(f)];mind=[]
    for i,m0 in enumerate(G['mind']):
        h=g(f'mind|{i}|0');L=[g(f'mind|{i}|1|{j}') for j in range(9)];L=[x for x in L if x]
        if h and L:mind.append([h,L,fr(m0[2][0]) if len(m0)>2 and m0[2] else None])
    ti=g('topic') or [G.get('topic')]+[None]*5;W=[PI.get((s,j)) for j in range(8)];has=int(W[0] is not None);n=2
    put(f't/{s}.json',dump(dict(id=s,ti=ti,F=R,en=en,st=st,pics=[f'c/{s}.webp']+[f'f/{s}.webp']*7 if has else ['']*8,q=Q,fact=fact,mind=mind)),'application/json');put(f't/{s}.js',('GK={'+',\n'.join(js)+'};').encode(),'text/javascript; charset=utf-8')
    if has:
        S=Image.new('RGB',(320,1440))
        for j,b in enumerate(W):
            if b:S.paste(Image.open(io.BytesIO(b)).convert('RGB').resize((320,180),Image.LANCZOS),(0,180*j))
        b=io.BytesIO();S.save(b,'webp',quality=74);put(f'c/{s}.webp',W[0],'image/webp');put(f'f/{s}.webp',b.getvalue(),'image/webp');n=4
    m=[round(sum(y[5] for y in R[l])/60,1) if l in R else 0 for l in LG]
    with lk:R0[s]=dict(ti=ti,q=len(Q),want=len(G['ask']),dr=len(js),tl=[sum(q['tl'][i] for q in Q if q['i']) for i in range(6)],fact=len(fact),pic=has,m=m,puts=n,gap=[sum(1 for q in Q if not q['q'][li]) for li in range(6)])
def w(s):
    try:one(s)
    except Exception as e:bad.append((s,type(e).__name__,str(e)[:60]))
with TP(6) as e:list(e.map(w,CF['films']))
assert len(R0)>=.95*len(CF['films']),('too many films failed',len(bad),bad[:5])
V=str(int(t0));IX={'v':V,'p':{}};GR={'texts':('t/','.json'),'draw':('t/','.js'),'cover':('c/','.webp'),'pics':('f/','.webp')};out=[]
for g,(x,e) in GR.items():
    o=0;B=bytearray();IX['p'][g]={}
    for s in sorted(R0):
        k=f'{x}{s}{e}'
        if k in PK:IX['p'][g][s]=[o,len(PK[k])];B+=PK[k];o+=len(PK[k])
    for s,(i,n) in IX['p'][g].items():assert bytes(B[i:i+n])==PK[f'{x}{s}{e}']
    out.append((g+'.bin',bytes(B)));print(g,len(IX['p'][g]),'parts',round(len(B)/1e6,1),'MB',flush=True)
for n,b in out:send(n,b,'application/octet-stream')
send('index.json',json.dumps(dict(IX,R=R0,bad=bad),ensure_ascii=False,separators=(',',':')).encode(),'application/json');print('uploads 5')
print('films',len(R0),'questions',sum(x['q'] for x in R0.values()),'of',sum(x['want'] for x in R0.values()),'drawings',sum(x['dr'] for x in R0.values()),'with pictures',sum(x['pic'] for x in R0.values()),'steps translated per language',[sum(x['tl'][i] for x in R0.values()) for i in range(6)],'bad',len(bad),[b[:2] for b in bad[:5]],round(time.time()-t0),'s')
