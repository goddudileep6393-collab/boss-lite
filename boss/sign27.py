# 26 Dec owner: "the reel starts with one thing, then says right to speech; I could not understand what it is about". Read-only check of every script's EXPLANATION as an ordinary first-time viewer. No script is changed here.
import sys; ARG=sys.argv[1:]; sys.argv=['x','pilot','none']; exec(open('tr/trd.py',encoding='utf-8').read().split("if __name__=='__main__':")[0]); MAXW=0; STOPF=SP+'tr/STOP_SIGN26'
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
import hashlib
JP='''TEXT ONLY, no image or video.
You are an ordinary viewer in a small Indian town who never studied this subject. You HEAR this film once and cannot go back. Look ONLY for jumps: a line where the film goes to another time (above all backwards), place, person or idea, and a first-time listener would ask "why are we here now?" or "how is this connected?".

THE FILM (each line has a name):
{film}

Answer only with these lines, at most 5, the worst first:
JUMP | <line name where the new part begins> | <from what to what> | <the connection the film should say, in one simple sentence, only facts from the film>
or JUMP | NONE
DONE'''
F0=json.load(open(SP+'tr/flow26.json',encoding='utf-8')); RF=SP+'tr/sign27.json'; R=json.load(open(RF,encoding='utf-8')) if os.path.exists(RF) else {}; L2=threading.Lock(); BAD_={}; CT={}
def film(r):
    p=next(O+f'{r}_{l}.json' for l in('te','hi','ta','kn','ml') if os.path.exists(O+f'{r}_{l}.json')); return json.load(open(p,encoding='utf-8'))['en']
show=lambda f:'\n'.join(f'{k}: {v.strip()}' for k,v in f.items()); LN=r'(HOOK|M\d+)'
flok=lambda t:bool(t) and 'DONE' in t and all(x in t for x in('ABOUT','KNOWN','LOST','END','RETELL'))
def view(t,K):
    g=lambda k:(re.findall(rf'(?m)^\W*{k}\W*\|\W*(.+)$',t) or [''])[-1].strip(); kn=re.search(LN,g('KNOWN')); sc=re.search(r'\d+(\.\d+)?',g('RETELL')); return (round(100*K.index(kn[0])/len(K)) if kn and kn[0] in K else None, float(sc[0]) if sc else None)
def said_(r,K,J_):
    """only the serious complaints: subject late, SUBJECT/UNNAMED/RIDDLE, other kinds only when both viewers stop at the same place"""
    V=list(F0.get(r,{}).get('v',{}).values()); P=[v['pos'] for v in V if v['pos'] is not None]; o=[]
    if P and sum(P)/len(P)>=12: o.append(f"- The listeners were sure of the subject only at line {', '.join(v['known'] for v in V)}. The real subject: {V[0]['about']}")
    if any(v['end']!='CLEAR' for v in V): o.append('- The ending did not answer the question clearly for a listener.')
    ix={k:n for n,k in enumerate(K)}
    for a,v in enumerate(V):
        for x in v['lost']:
            if len(x)<3 or x[0] not in ix: continue
            both=any(abs(ix.get(y[0],-99)-ix[x[0]])<=1 for b,w in enumerate(V) if b!=a for y in w['lost'])
            if x[1].split(' ')[0] in('SUBJECT','UNNAMED','RIDDLE') or both: o.append(f'- {x[0]}: {x[2]}'+(' (both listeners)' if both else ''))
    return o+[f'- JUMP at {a}: {b}. Possible connection: {c}' for a,b,c in J_]
def both_(r,K):
    """second round (owner 26 Dec): ONLY the places where both first-time viewers got lost at the same place"""
    V=list(F0.get(r,{}).get('v',{}).values()); ix={k:n for n,k in enumerate(K)}; o=[]
    if len(V)!=2: return None
    for x in V[0]['lost']:
        for y in V[1]['lost']:
            if len(x)>2 and len(y)>2 and x[0] in ix and y[0] in ix and abs(ix[x[0]]-ix[y[0]])<=1: o.append((ix[x[0]],f"- {x[0]}: one said: {x[2]} | the other said: {y[2]}")); break
    return [t for _,t in sorted(o)]
def one(r):
    f=film(r); K=list(f); h=hashlib.md5(' '.join(f.values()).encode()).hexdigest()[:6]; ver=CT['ver']
    if R.get(r,{}).get('h')==h and R[r].get('ver')==ver and R[r].get('end'): return
    old=[(v['pos'],v['retell']) for v in F0.get(r,{}).get('v',{}).values()]
    if len(old)==2 and all((x[0] or 0)<15 and (x[1] or 0)>=8 for x in old):   # already clear: nothing is changed
        with L2: R[r]=dict(h=h,ver=ver,old=old,after=[],jumps=[],new={},kind={},was={},left={},end=True)
        return
    if CT.get('mode')=='both':
        said=both_(r,K); J_=[]
        if said is None or F0[r].get('h')!=h: log(r,'BOTH waits for its viewer test'); return
        if not said:
            with L2: R[r]=dict(h=h,ver=ver,old=old,after=[],jumps=[],new={},kind={},was={},left={},end=True)
            return
    else:
        t=ask(f'sg26j_{r}_{h}',JP.replace('{film}',show(f)),lambda t:bool(t) and 'DONE' in t and 'JUMP' in t)
        J_=[m.groups() for m in re.finditer(r'(?m)^\W*JUMP\W*\|\W*'+LN+r'\W*\|\s*(.+?)\s*\|\s*(.+)$',t or '')]; said=said_(r,K,J_)
    note=''; new={}; kind={}; bad={}; got_=False; nums=set(N(' '.join(f.values())))
    for go in(1,2):
        t=ask(f'sg{ver}x{go}_{r}_{h}',CT['XP'].replace('{film}',show(f)).replace('{said}','\n'.join(said))+note,lambda t:bool(t) and 'DONE' in t); got_=got_ or bool(t); c={}
        for m in re.finditer(r'(?m)^\W*LINE\W*\|\W*'+LN+r'\W*\|\s*([A-F])\b[^|]*\|\s*(.+)$',t or ''):
            k,z,v=m[1],m[2],m[3].strip()
            if k in f and k not in new and v and v!=f[k].strip() and '|' not in v and len(v.split())<=len(f[k].split())+(16 if z=='A' else 9) and set(N(v))<=nums and set(N(f[k]))<=set(N(v))|set(N(' '.join(f[q] for q in K if q!=k))): c[k]=v; kind[k]=z
        if not c: break
        g={**f,**new,**c}; t=ask(f'sg{ver}c{go}_{r}_{h}',CT['CP'].replace('{film}',show(g)).replace('{ch}','\n'.join(f'{k} | {f[k].strip()} | {v}' for k,v in c.items())),lambda t:bool(t) and 'DONE' in t and 'CHECK' in t)
        q={m[1]:(m[2].upper(),m[3]) for m in re.finditer(r'(?m)^\W*CHECK\W*\|\W*'+LN+r'\W*\|\W*(OK|BAD)\b[ \t|:.\-–]*(.*)$',t or '')}
        bad={k:(c[k],q.get(k,('BAD','no answer'))[1]) for k in c if q.get(k,('BAD',''))[0]!='OK'}; new.update({k:v for k,v in c.items() if k not in bad})
        if not bad: break
        note='\n\nYOUR EARLIER REPAIR HAD THESE FAULTS. Repair these places again, better, or leave them out:\n'+'\n'.join(f'- {k}: "{a}" ({b})' for k,(a,b) in bad.items())+'\nAlready accepted, do not send again: '+(', '.join(f'{k}: {v}' for k,v in new.items()) or 'none')
    g={**f,**new}; hh=hashlib.md5(' '.join(g.values()).encode()).hexdigest()[:6]; after=[]
    if new and CT.get('mode')!='both':   # in the second round the normal viewer test follows after applying
        for n in(1,2):
            t=ask(f'sg26v{n}_{r}_{hh}',FP.replace('{film}',show(g)),flok)
            if t: after.append(view(t,K))
    with L2:
        R[r]=dict(h=h,ver=ver,old=old,after=after,jumps=J_,new=new,kind={k:kind[k] for k in new},was={k:f[k] for k in new},left=bad,end=len(after)==2 or (got_ and (not new or CT.get('mode')=='both'))); json.dump(R,open(RF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(RF+'.t',RF)
    log(r,'SIGN',ver,'lines',len(new),'refused',len(bad),'before',old,'after',after)
FIRST='282a,112,163,856a,280,760,512b,628a,061,302,277,358,360a,727,945,099,222,233,362,395'.split(',')
def safe(a):
    try: one(a)
    except SystemExit: raise
    except Exception as e: log(a,'error',type(e).__name__,str(e)[:90])
S._refresh(True); threading.Thread(target=keeper,daemon=True).start()
WK_=set(json.load(open(SP+'tr/weak.json')))   # weak scripts are rewritten first, their turn comes after that
rest=[r for r in F0 if r not in FIRST and r not in WK_]; log('SIGN to do',len(FIRST),'+',len(rest),'| weak, later',len(WK_))
late=lambda r:sum(v['pos'] or 0 for v in F0[r]['v'].values())
def grp(l,n):
    with TPX(n) as X: list(X.map(safe,l))
def ctl():
    z=S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false",pageSize=1,fields='files(id)'))['files']; return json.loads(S.d.files().get_media(fileId=z[0]['id']).execute()) if z else None
last=None
while True:   # suggestions only; the instructions come from a private Drive file, so they can be improved without a restart
    try: c=ctl()
    except Exception as e: log('ctl',type(e).__name__); c=None
    if c and (c['ver'],c['mode'],tuple(c.get('extra',[])),tuple(c.get('only',[])))!=last:
        last=(c['ver'],c['mode'],tuple(c.get('extra',[])),tuple(c.get('only',[]))); CT.clear(); CT.update(c); log('SIGN ver',*last[:2]); (grp(FIRST,20),log('SIGN PILOT END',c['ver'])) if c['mode']=='pilot' else None
        if c['mode']=='both':
            F0.clear(); F0.update(json.load(open(SP+'tr/flow26.json',encoding='utf-8')))   # the newest viewer results
            w_=[r for r in F0 if r not in WK_ and (not c.get('only') or r in c['only'])]; log('SIGN BOTH to do',len(w_)); grp(w_,650); log('SIGN BOTH END',sum(R.get(r,{}).get('ver')==c['ver'] and bool(R[r].get('end')) for r in w_),'of',len(w_))
        if c['mode']=='extra':   # only the scripts named in 'extra' (the weak ones), nothing else is asked again
            w_=[r for r in c.get('extra',[]) if r in F0 and r in WK_]; log('SIGN EXTRA to do',len(w_)); grp(w_,80); log('SIGN EXTRA END',sum(bool(R.get(r,{}).get('end')) for r in w_),'of',len(w_))
        if c['mode']=='all':
            for turn in range(3):
                grp(sorted(rest,key=late,reverse=True)+FIRST+list(c.get('extra',[])),650); left_=[r for r in FIRST+rest if not (R.get(r,{}).get('end') and R[r].get('ver')==c['ver'])]; log('SIGN turn',turn,'done',len(R),'not finished',len(left_))
                if not left_: break
            log('SIGN ALL END',len(R))
    time.sleep(30)
