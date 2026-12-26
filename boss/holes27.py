# 27 Dec owner: rules read out like a rule book, lines like somebody else talking, jumps and holes: where are they in all 988? Read only: no script is changed.
# 26 Dec owner: "the reel starts with one thing, then says right to speech; I could not understand what it is about". Read-only check of every script's EXPLANATION as an ordinary first-time viewer. No script is changed here.
import sys; ARG=sys.argv[1:]; sys.argv=['x','pilot','none']; exec(open('tr/trd.py',encoding='utf-8').read().split("if __name__=='__main__':")[0]); MAXW=0; STOPF=SP+'tr/STOP_HOLES27'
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
S._refresh(True); threading.Thread(target=keeper,daemon=True).start(); log('HOLES to do',len(ids))
for turn in range(200):   # keeps listening: a script whose text changed is read again (one() skips unchanged text)
    T=[(r,n) for r in ids[:20] for n in(1,2)]+[(r,1) for r in ids[20:]]+[(r,2) for r in ids[20:]]
    with TPX(400) as X: list(X.map(safe,T))
    miss=[(r,n) for r in ids for n in(1,2) if str(n) not in R.get(r,{}).get('v',{})]; log('HOLES turn',turn,'scripts',len(R),'missing answers',len(miss))
    time.sleep(120)
log('HOLES END',len(R)); os._exit(0)
