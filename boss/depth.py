# 26 Dec owner: every script must run as one story AND have correct depth. Read-only check; no script is changed here.
import sys; sys.argv=['x','pilot','none']; exec(open('tr/trd.py',encoding='utf-8').read().split("if __name__=='__main__':")[0]); MAXW=0; STOPF=SP+'tr/STOP_DEPTH'
import hashlib
DP='''TEXT ONLY, no image or video.
You are a very good civil services teacher who also knows how to tell a story. The film below explains ONE topic to a student who has never studied it. Judge it honestly and exactly, not kindly and not harshly. Do not look for faults that are not there.

THE FILM (each line has a name):
{film}

Judge these things.
1. DEPTH for this ONE topic: does the film really explain what the thing is, why it came or happens, how it works step by step, one concrete case, what followed from it, and its limits or criticism where that matters? Does it say the exact exam names (the law or amendment number, the article, the body, the scientific name) that every textbook on this topic gives? Do not ask for neighbouring topics; one film cannot cover everything.
2. STORY: does one line of events, one person or one question carry the film from start to end, or does the story stop somewhere and turn into a list of points, rules, names or cases read one after another?
3. OVERLOAD: too many cases, names, numbers or terms for one hearing.
4. REPEAT: the same thing explained twice.

Answer only with these lines, nothing else:
DEPTH | <1 to 10: 10 = a student could answer an exam question on this topic fully, 7 = the core is explained but one important part is missing, 5 = only a pleasant story, 3 = almost nothing explained>
STORY | <1 to 10: 10 = one flowing story to the end, 7 = the story stops for one part, 5 = mostly a list>
MISSING | <the missing thing, exact name> | <why the topic is not complete without it, in few words> | <name of the line after which it belongs>    (at most 3 lines, only essential things; or MISSING | NONE)
LIST | <first line name> - <last line name> | <what is listed there> | <who or what from the film's own story could carry this part>    (at most 2; or LIST | NONE)
REPEAT | <line name> and <line name> | <what is said twice>    (at most 2; or REPEAT | NONE)
CUT | <first line name> - <last line name> | <why this part is not needed for this topic>    (at most 2; or CUT | NONE)
VERDICT | <KEEP if it is good as it is; SMALL if a few changed lines are enough; SECTION if one part must be told again as story; WHOLE only if the film really fails>
DONE'''
RF=SP+'tr/depth.json'; R=json.load(open(RF,encoding='utf-8')) if os.path.exists(RF) else {}; L2=threading.Lock(); KEYS=('MISSING','LIST','REPEAT','CUT')
ok=lambda t:bool(t) and 'DONE' in t and all(re.search(rf'(?m)^\W*{x}\W*\|',t) for x in('DEPTH','STORY','VERDICT')+KEYS)
def film(r):
    p=next(O+f'{r}_{l}.json' for l in('te','hi','ta','kn','ml') if os.path.exists(O+f'{r}_{l}.json')); return json.load(open(p,encoding='utf-8'))['en']
def one(a):
    r,n=a; f=film(r); h=hashlib.md5(' '.join(f.values()).encode()).hexdigest()[:6]
    if str(n) in R.get(r,{}).get('v',{}): return   # one judgement for each script and judge; small later repairs do not ask again
    t=ask(f'dp1{n}_{r}_{h}',DP.replace('{film}','\n'.join(f'{k}: {v.strip()}' for k,v in f.items())),ok)
    if not t: log(r,n,'no answer'); return
    L=lambda k:[[x.strip() for x in l.split('|')[1:]] for l in t.split('\n') if re.match(rf'^\W*{k}\W*\|',l)]
    num=lambda k:(lambda m:float(m[0]) if m else None)(re.search(r'\d+(\.\d+)?',' '.join(L(k)[-1]))); ver=re.search(r'KEEP|SMALL|SECTION|WHOLE',' '.join(L('VERDICT')[-1]))
    v=dict(depth=num('DEPTH'),story=num('STORY'),verdict=ver[0] if ver else '',**{k:[x for x in L(k) if x and x[0].upper()!='NONE'] for k in KEYS})
    with L2: R.setdefault(r,dict(h=h,lines=len(f),v={}))['v'][str(n)]=v; json.dump(R,open(RF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(RF+'.t',RF)
    log(r,n,'DEPTH',v['depth'],'STORY',v['story'],v['verdict'],'missing',len(v['MISSING']),'list',len(v['LIST']))
def safe(a):
    try: one(a)
    except SystemExit: raise
    except Exception as e: log(*a,'error',type(e).__name__,str(e)[:80])
def go():
    try:
        z=S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false",pageSize=1,fields='files(id)'))['files']; return bool(json.loads(S.d.files().get_media(fileId=z[0]['id']).execute()).get('depth_go')) if z else False
    except Exception as e: log('ctl',type(e).__name__); return False
PILOT='059,239,881,498,631,690a,235,756a,134,649,492b,077,282a,143,945,155,607,220,756b,176'.split(',')
ids=sorted({m[1] for p in os.listdir(O) for m in [re.match(r'(\w+)_(?:te|hi|ta|kn|ml)\.json$',p)] if m})
S._refresh(True); threading.Thread(target=keeper,daemon=True).start(); log('DEPTH pilot',len(PILOT))
with TPX(40) as X: list(X.map(safe,[(r,n) for r in PILOT for n in(1,2)]))
log('DEPTH PILOT END',len(R))
while not go(): time.sleep(60)
for turn in range(5):
    T=[(r,n) for n in(1,2) for r in ids if str(n) not in R.get(r,{}).get('v',{})]; log('DEPTH turn',turn,'to do',len(T))
    if not T: break
    with TPX(400) as X: list(X.map(safe,T))
log('DEPTH END',len(R)); os._exit(0)
