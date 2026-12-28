# 26 Dec owner: "the reel starts with one thing, then says right to speech; I could not understand what it is about". Read-only check of every script's EXPLANATION as an ordinary first-time viewer. No script is changed here.
import sys; ARG=sys.argv[1:]; sys.argv=['x','pilot','none']; exec(open('tr/trd.py',encoding='utf-8').read().split("if __name__=='__main__':")[0]); MAXW=0; STOPF=SP+'tr/STOP_FLOW26'
import collections
FP='''TEXT ONLY, no image or video.
You are an ordinary grown-up viewer in a small Indian town. You are curious, but you have never studied this subject. A film is playing. You HEAR the text below once. You cannot stop, go back or read it. Be honest like a real viewer, not kind.

THE FILM (each line has a name):
{film}

Answer only with these lines, nothing else:
ABOUT | <one simple sentence: what is the whole film about?>
KNOWN | <name of the first line where a viewer can be SURE what the whole film is about, because its real subject is said in plain words. The opening story alone does not count.>
Then up to 6 places where a first-time viewer really loses the thread, the most serious first:
LOST | <line name> | <SUBJECT if the film moves to another subject, time or person and does not say why it matters here; RIDDLE if a figure of speech or hint is never said in plain words; UNNAMED if the thing the film is about (a law, event, person, process) is talked about but its name is not said; NOWHERE if a name or idea arrives without who or what it is; REASON if why or how is missing> | <what the viewer does not understand, in simple words> | <a better line, about as long as the old one, only facts from the film>
or LOST | NONE
END | <CLEAR if the ending or the lines just before it answer the film's question in plain words, else OPEN>
RETELL | <1 to 10: could you retell the film to a friend in the right order, with the reason for each step? 10 = easily, 7 = I would leave out important links, 5 = I only remember the opening story>
DONE'''
RF=SP+'tr/flow26.json'; R=json.load(open(RF,encoding='utf-8')) if os.path.exists(RF) else {}; L2=threading.Lock()
ok=lambda t:bool(t) and 'DONE' in t and all(x in t for x in('ABOUT','KNOWN','LOST','END','RETELL'))
def film(r):
    p=next(O+f'{r}_{l}.json' for l in('te','hi','ta','kn','ml') if os.path.exists(O+f'{r}_{l}.json')); return json.load(open(p,encoding='utf-8'))['en']
def one(a):
    r,n=a; f=film(r); K=list(f); h=hashlib.md5(' '.join(f.values()).encode()).hexdigest()[:6]
    if R.get(r,{}).get('h')==h and str(n) in R[r]['v']: return
    t=ask(f'fl26{n}_{r}_{h}',FP.replace('{film}','\n'.join(f'{k}: {v.strip()}' for k,v in f.items())),ok)
    if not t: log(r,n,'no answer'); return
    g=lambda k:(re.findall(rf'(?m)^\W*{k}\W*\|\W*(.+)$',t) or [''])[-1].strip(); kn=re.search(r'HOOK|M\d+',g('KNOWN')); sc=re.search(r'\d+(\.\d+)?',g('RETELL'))
    v=dict(about=g('ABOUT'),known=kn[0] if kn else '',pos=round(100*K.index(kn[0])/len(K)) if kn and kn[0] in K else None,end=g('END')[:5],retell=float(sc[0]) if sc else None,lost=[[x.strip() for x in l.split('|')[1:]] for l in t.split('\n') if re.match(r'^\W*LOST\W*\|',l) and re.search(r'HOOK|M\d+',l)])
    with L2:
        if R.get(r,{}).get('h')!=h: R[r]=dict(h=h,lines=len(K),v={})
        R[r]['v'][str(n)]=v; json.dump(R,open(RF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(RF+'.t',RF)
    log(r,n,'FLOW retell',v['retell'],'known at',v['pos'],'% lost',len(v['lost']),'end',v['end'])
import hashlib,glob as gl_
FIRST='282a,856a,280,760,512b,628a,061,302,277,358,360a,727,945,099,222,233,362,395,330,391'.split(',')
out_=sorted({m[1] for p in gl_.glob(O+'*.json') for m in [re.match(r'(\w+)_(?:te|hi|ta|kn|ml)\.json$',os.path.basename(p))] if m})
b_=[i for y in json.load(open('vp/batches.json')) for i in y]; ids=[i for i in dict.fromkeys(FIRST+b_+out_) if i in set(out_)]
def safe(a):
    try: one(a)
    except SystemExit: raise
    except Exception as e: log(*a,'error',type(e).__name__,str(e)[:80])
S._refresh(True); threading.Thread(target=keeper,daemon=True).start(); log('FLOW to do',len(ids))
try:   # 28 Dec: the English is read and accepted by the owner's agents: with story_off set this check rests, and the two log lines let the waiting jobs start at once
    z_=S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false",pageSize=1,fields='files(id)'))['files']; off_=bool(z_ and json.loads(S.d.files().get_media(fileId=z_[0]['id']).execute()).get('story_off'))
except Exception as e: off_=False; log('off?',type(e).__name__)
if off_: log('FLOW turn 0 off: English already accepted'); log('FLOW END',len(R)); os._exit(0)
for turn in range(6):
    T=[(r,n) for r in ids[:20] for n in(1,2)]+[(r,1) for r in ids[20:]]+[(r,2) for r in ids[20:]]
    with TPX(400) as X: list(X.map(safe,T))
    miss=[(r,n) for r in ids for n in(1,2) if str(n) not in R.get(r,{}).get('v',{})]; log('FLOW turn',turn,'scripts',len(R),'missing answers',len(miss))
    if not miss: break
    time.sleep(120)
log('FLOW END',len(R)); os._exit(0)
