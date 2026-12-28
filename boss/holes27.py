# 27 Dec owner: rules read out like a rule book, lines like somebody else talking, jumps and holes: where are they in all 988? Read only: no script is changed.
# 26 Dec owner: "the reel starts with one thing, then says right to speech; I could not understand what it is about". Read-only check of every script's EXPLANATION as an ordinary first-time viewer. No script is changed here.
import sys; ARG=sys.argv[1:]; sys.argv=['x','pilot','none']; exec(open('tr/trd.py',encoding='utf-8').read().split("if __name__=='__main__':")[0]); MAXW=0; STOPF=SP+'tr/STOP_HOLES27'
# 27 Dec: 27 of 100 answers were second answers to a question that already had a good one (35 of 100 tab minutes). The 22 minutes began while the question
# still stood in the queue, and an answer that came later was never looked at. Now the clock starts when the chat is SENT, and earlier tries are read again all the time.
def ak_read(kk,ok):   # a good answer of this chat or of its reminder, else ''
    for z in('','f'):
        b=f's2work/ai_lane/{kk}{z}'
        if b+'/answer.md' in S.idx:
            t=pagefull26_(get(b+'/answer.md'),b,ok) if 'pagefull26_' in globals() else get(b+'/answer.md')
            if ok(t): return t
    return ''
def wait(kk,a,lim,old=(),ok=None):
    t0=time.time(); sent=None; t=''; p=f's2work/ai_lane/{kk}/'
    while not os.path.exists(STOPF):
        now=time.time()
        if now-(sent or t0)>(lim if sent else 40)*60: break
        time.sleep(15); t=get(p+'answer.md')
        if t: break
        for o in old:
            u=ak_read(o,ok)
            if u: return u
        st=json.loads(get(p+'result.json') or '{}').get('state','')
        if st and not sent: sent=time.time()
        if st and st not in('sent','started'): time.sleep(5); S._refresh(); t=get(p+'answer.md') or (time.sleep(25) or get(p+'answer.md')); break
        if a not in LIVE and time.time()-t0>8*60 and not st: break
    return t
def ak_open(kk):   # a chat of an earlier start of this program that is still in the queue or still thinking: its account, else None
    b=f's2work/ai_lane/{kk}/result.json'; age=lambda k:time.time()-_dt(S.idx[k]['modifiedTime']).timestamp()
    if b in S.idx:
        try: j=json.loads(get(b) or '{}'); return int(re.search(r'(\d+)',j['account'])[1]) if j.get('state') in('sent','started') and age(b)<22*60 else None
        except Exception: return None
    for a in ACC:
        k=W(a)+f'inbox/{kk}.json'
        if k in S.idx and age(k)<30*60: return a
def ask(k,p,ok,tries=3):
    k=os.environ.get('ASKPRE','')+k; used=[]; r0=0; names=[]; S._refresh()
    for r in range(40):
        kk=f'{k}_{r}'; t=ak_read(kk,ok)
        if t: return t
        b=f's2work/ai_lane/{kk}'
        if b+'/result.json' in S.idx or b+'/answer.md' in S.idx or ak_open(kk) is not None: r0=r+1; names.append(kk)
    if r0:
        kk=names[-1]; a=ak_open(kk)
        if a is not None and f's2work/ai_lane/{kk}/answer.md' not in S.idx:
            with LK: OUT[a]=OUT.get(a,0)+1
            try: t=wait(kk,a,22,names[:-1],ok); t=t if ok(t) else ak_read(kk,ok)
            finally:
                with LK: OUT[a]-=1
            if ok(t): return t
        if not get(f's2work/ai_lane/{kk}/answer.md'):
            t=remind(kk,ok)
            if ok(t): return t
    for r in range(r0,r0+tries):
        kk=f'{k}_{r}'
        while time.time()<PAUSE[0] and not os.path.exists(STOPF): time.sleep(10)
        a=pick(used); used.append(a)
        try:
            put(W(a)+f'inbox/{kk}.json',json.dumps({'name':kk,'prompt':p,'out':f's2work/ai_lane/{kk}/','max_min':15,'stable_s':45,'mode':'thinking','need':'DONE'})); t=wait(kk,a,22,names,ok); note(t)
            if ok(t): return t
            names.append(kk); t=ak_read(kk,ok)
            if t: return t
        finally:
            with LK: OUT[a]-=1
    return ''
import collections
FP='''TEXT ONLY, no image or video.
You are a careful story editor. Below is the narration of a teaching film. A viewer HEARS it once and knows nothing about the subject. Read it slowly, twice.

THE FILM (each line has a name):
{film}

Find only REAL faults, places where an ordinary viewer is lost, bored or thrown out of the story. A film that is good has none; then say NONE. Do not hunt for small matters of taste. At most 6, the most serious first. Kinds:
RULES = three or more lines in a row that read out rules, powers, limits, conditions, dates or names like a rule book or a list, and nobody in the story does or meets them. (Fine, NOT a fault: a person in the story asks, pays, waits or is refused, and the rule is felt there. Fine: a clear explanation of how or why something works.)
ASIDE = a line that sounds like another speaker: it talks about the film itself, gives the listener an order about the film, or drops a side remark that belongs to nobody in the story.
JUMP = the film goes to another time, place, person or idea and neither that line nor its neighbours say why.
HOLE = a step, reason or result is missing, or a question the film asks is never answered, so the story does not hold together.
FORCED = a line that names the subject or an exam term but is pushed in: it breaks the sentence before from the sentence after, or it is clumsy to hear.

Answer only with these lines, nothing else, one for each fault:
FAULT | <first line name> - <last line name> | <RULES, ASIDE, JUMP, HOLE or FORCED> | <what is wrong, in simple words> | <the smallest repair: one or two better lines, only facts from the film>
or FAULT | NONE
FLOW | <1 to 10: does it run as one connected story from the first line to the last? 10 = perfectly, 7 = good with one or two weak places, 5 = pieces side by side>
DONE'''
RF=SP+'tr/holes27.json'; R=json.load(open(RF,encoding='utf-8')) if os.path.exists(RF) else {}; L2=threading.Lock()
ok=lambda t:bool(t) and 'DONE' in t and all(x in t for x in('FAULT','FLOW'))
def film(r):
    p=next(O+f'{r}_{l}.json' for l in('te','hi','ta','kn','ml') if os.path.exists(O+f'{r}_{l}.json')); return json.load(open(p,encoding='utf-8'))['en']
def one(a):
    r,n=a; f=film(r); K=list(f); h=hashlib.md5(' '.join(f.values()).encode()).hexdigest()[:6]
    if R.get(r,{}).get('h')==h and str(n) in R[r]['v']: return
    t=ask(f'ho27{n}_{r}_{h}',FP.replace('{film}','\n'.join(f'{k}: {v.strip()}' for k,v in f.items())),ok)
    if not t: log(r,n,'no answer'); return
    sc=re.findall(r'(?m)^\W*FLOW\W*\|\W*(\d+(?:\.\d+)?)',t); q=[[x.strip(' *') for x in l.split('|')] for l in t.split('\n') if re.match(r'^\W*FAULT\W*\|',l)]
    q=[x[1:] if not x[0] else x for x in q]; flt=[]
    for x in q:
        m=re.findall(r'HOOK|M\d+',x[1]) if len(x)>3 else []; m=[z for z in m if z in K]
        if m and re.match(r'RULES|ASIDE|JUMP|HOLE|FORCED',x[2]): flt.append([m[0],m[-1],re.match(r'[A-Z]+',x[2])[0],*x[3:5]])
    v=dict(flow=float(sc[-1]) if sc else None,faults=flt,none=bool(re.search(r'(?m)^\W*FAULT\W*\|\W*NONE',t)))
    with L2:
        if R.get(r,{}).get('h')!=h: R[r]=dict(h=h,lines=len(K),v={})
        R[r]['v'][str(n)]=v; json.dump(R,open(RF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(RF+'.t',RF)
    log(r,n,'HOLES',v['flow'],[x[2] for x in flt])
import hashlib,glob as gl_
FIRST='282a,856a,280,760,512b,628a,061,302,277,358,360a,727,945,099,222,233,362,395,330,391'.split(',')
out_=sorted({m[1] for p in gl_.glob(O+'*.json') for m in [re.match(r'(\w+)_(?:te|hi|ta|kn|ml)\.json$',os.path.basename(p))] if m})
b_=[i for y in json.load(open('vp/batches.json')) for i in y]; ids=[i for i in dict.fromkeys(FIRST+b_+out_) if i in set(out_)]
def safe(a):
    try: one(a)
    except SystemExit: raise
    except Exception as e: log(*a,'error',type(e).__name__,str(e)[:80])
READY='002,007,008,009,010b,012b,013,015,019,024,025,027,030a,031,035,038,048a,049,051b,052a,053,055a,055d,057,058,059,061,064,068b,069,071,072,073,077,086,089,091,097,098b,099,101,103,108,112,114,115,118,119a,125,126,128,133,134,136,137,140,142,143,147b,151a,155,158,161,162,163,168,169,176,177,183a,185a,185b,187,189,192a,194,198a,215,219a,226a,227a,227b,231,234,235,236,240b,244,250a,252,253,254,255a,255b,256,261,266,268,270a,278,279,287,297,298,300a,301a,305a,306b,318,324,328,331,335a,338,340b,352a,358,359a,361a,376,380,382,387,392,397,399,401b,408,410,413,415,421,423,424b,426b,429,431b,433,436,437,441,443,450,453,457,466,467,468,470,474,477a,477b,478,480,483a,483b,484a,485,491b,492c,495,496,499a,499b,502a,502b,507b,508,511,514,516,517a,517b,520,521a,522,525a,525b,527,529a,531,532,535a,541b,542,548b,551a,551b,552,554,556,557,558,565,569,572,574,576,581,590,596,598,600a,610b,612,613,614,616,618,619,631,632,634b,636b,637a,640,643,644a,644b,645,649,650,653,654b,656a,657a,659a,664a,664b,665a,665b,666a,671,674a,676a,677a,679a,679b,681,683,687a,688,690a,693,695,699a,700a,706,714,718,721,723b,724,731,734a,737,740,743,748,756a,759,760,761b,766,768,774,775,779,783,784,789b,794,796,798,804,808,811,814,823,838,839b,844,846b,857a,870,873,876a,878b,879,880,881,882b,885,887a,888,889,890a,891,894,899,900,907,908,909,910,920,926b,929,934,936,942,948,950,952,954,958,962,963,969,980,983a,987a,988b,990a,991,994,997a,999'.split(',')   # unchanged scripts, finished first by both readers
S._refresh(True); threading.Thread(target=keeper,daemon=True).start(); log('HOLES to do',len(ids))
for turn in range(200):   # keeps listening: a script whose text changed is read again (one() skips unchanged text)
    while True:   # 28 Dec: the English is read and accepted by the owner's agents: this reader rests while story_off is set
        try:
            z_=S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false",pageSize=1,fields='files(id)'))['files']
            if not (z_ and json.loads(S.d.files().get_media(fileId=z_[0]['id']).execute()).get('story_off')): break
            log('OFF: English already accepted')
        except SystemExit: raise
        except Exception as e: log('off?',type(e).__name__)
        time.sleep(600)
    rd=[r for r in READY if r in set(ids)]; need=[(r,n) for n in(1,2) for r in rd if str(n) not in R.get(r,{}).get('v',{})]; early=turn<3 and len(need)>6
    T=need if early else [(r,1) for r in ids]+[(r,2) for r in ids]
    with TPX(400) as X: list(X.map(safe,T))
    miss=[(r,n) for r in ids for n in(1,2) if str(n) not in R.get(r,{}).get('v',{})]; log('HOLES turn',turn,'scripts',len(R),'missing answers',len(miss))
    time.sleep(5 if early else 120)
log('HOLES END',len(R)); os._exit(0)
