# 27 Dec owner: keep every rule, but tell it as a part of the story, not like a rule book. ONLY the places the story readers (holes27) named are repaired.
# One worker writes, two others compare old and new without knowing which is which and check the facts. The result is a SUGGESTION (tr/story27.json): read before use, no script is changed here.
import os,sys
exec(open(os.path.dirname(os.path.abspath(__file__))+'/holes27.py',encoding='utf-8').read().split('\nFIRST=')[0])
STOPF=SP+'tr/STOP_STORY27'; SF=SP+'tr/story27.json'; W=json.load(open(SF,encoding='utf-8')) if os.path.exists(SF) else {}; L3=threading.Lock()
num=lambda k:0 if k=='HOOK' else int(k[1:]); key=lambda n:'HOOK' if n==0 else f'M{n}'
digs=lambda t:set(re.findall(r'\d+(?:[.,:/]\d+)*',t))
caps=lambda t:{w for w in re.findall(r"(?<![.?!:\"'\u201c] )(?<!^)\b[A-Z][A-Za-z\-]{2,}",t)}
WP='''TEXT ONLY, no image or video.
You repair a few lines of a teaching film that is HEARD once by a student. The film is a story. At the places below the story stops: the voice reads rules like a rule book, jumps, or leaves a hole.

THE FILM (each line has a name):
{film}

THE ONE THREAD of this film: {thread}
Every repaired line must stay with this thread: the listener must never forget it.

PLACES TO REPAIR (what listeners said; they can be wrong):
{places}

How to repair:
- KEEP every rule, number, year, name, article and term of those lines. Nothing may be lost: students need them for an exam.
- Tell the rule as a PART OF THE STORY. The person already in the film meets it: asks, pays, waits, is refused, holds the paper, or it decides what happens to them next. Example. Rule book: "Nobody must write an opinion." Story: "Then she asks the officer: do you think someone stole the money? He need not say. He must give records, not opinions."
- If nobody in the film can really meet the rule, say WHY it was needed or what it changed, in one plain cause and effect, and join it to the line before.
- Add NO new fact, number, date or result. Never invent an action or words for a REAL person or a real event. Only an invented person of the film may ask or do a small everyday thing.
- Use only the line names of those places, each at most once, in the same order. Short spoken sentences, about as long as now. Do not talk about the film, do not give the listener orders.
- The first and last repaired line must join smoothly to the lines around them.
- If a place is already good, leave it out.

Answer only with the changed lines, nothing else:
<line name> | <new line>
or the one word KEEP if nothing needs a change
DONE'''
TP='''TEXT ONLY, no image or video.
Below is the narration of a teaching film, heard once by a student. A good film follows ONE thread from the first line to the last: one person, or one object, or one place or event. Everything the student must learn happens to that thread, or is needed to understand what happens to it next.

THE FILM (each line has a name):
{film}

1. What is the one thread? Name the person, object, place or event that the film opens with and should follow.
2. Where is the thread really DROPPED: six or more lines in a row that have nothing to do with it, so that the listener forgets it? A stretch that explains why something happens to the thread is NOT a drop. A real history told in order about the same event is NOT a drop. At most 4 places; a good film has none.
3. Does the ending come back to the thread?
Answer only:
THREAD | <the thread, few words>
DROP | <first line name> - <last line name> | <what the film talks about there instead> | <how the thread could stay in it, one short idea, no new facts>
or DROP | NONE
END | <YES or NO>
DONE'''
JP='''TEXT ONLY, no image or video.
A teaching film is heard once by a student. Here is one part of it in two versions, A and B. Lines around the part are the same in both.

WHAT THE FILM IS (its first lines): {top}

VERSION A:
{a}

VERSION B:
{b}

1. The film should follow one thread: {thread}. In which version does the listener stay with it, and do the rules and facts feel like a part of the story, with no rule-book list, no jump and no hole, and still easy to understand? A, B or SAME.
2. Compare the facts. Does one version have a rule, number, date, name or claim that the other lost, changed or added? A small everyday act of an invented person is not a fact. Write OK, or name the difference.
Answer only:
BETTER | <A, B or SAME> | <why, few words>
FACTS | <OK or the difference>
DONE'''
def places(r):
    v=list(R[r]['v'].values()); a,b=[z['faults'] for z in v]; hit=lambda f,G:any(num(f[0])<=num(g[1])+1 and num(g[0])<=num(f[1])+1 for g in G)
    P=[f for x,y in((a,b),(b,a)) for f in x if hit(f,y) or f[2] in('RULES','JUMP','HOLE')]; return sorted(P,key=lambda f:num(f[0]))
def fix(r):
    f=film(r); K=list(f); h=hashlib.md5(' '.join(f.values()).encode()).hexdigest()[:6]
    if R.get(r,{}).get('h')!=h or len(R[r]['v'])<2 or W.get(r,{}).get('h')==h: return
    th=ask(f'st27t_{r}_{h}',TP.replace('{film}','\n'.join(f'{k}: {v.strip()}' for k,v in f.items())),lambda t:bool(t) and all(x in t for x in('THREAD','DROP','END','DONE')))
    if not th: log(r,'no thread answer'); return
    m=re.search(r'(?m)^\W*THREAD\W*\|\s*(.+?)\s*$',th); thread=m[1] if m else 'the person or object of the first lines'; e_=re.search(r'(?m)^\W*END\W*\|\W*(YES|NO)',th); end=e_[1] if e_ else '?'
    drop=[]
    for a,b,w,i_ in re.findall(r'(?m)^\W*DROP\W*\|\W*(HOOK|M\d+)\W+(HOOK|M\d+)\W*\|\s*(.*?)\s*\|\s*(.*?)\s*$',th):
        if a in K and b in K and num(b)-num(a)>=5: drop.append([a,b,'THREAD LOST',f'the film leaves its thread and talks about {w}. Idea: {i_}'])
    P=sorted(places(r)+drop,key=lambda p:num(p[0])); rec=dict(thread=thread,end=end,drop=drop)
    if not P:
        with L3: W[r]=dict(h=h,places=[],new={},was={},votes=[],good=False,clean=True,at=time.strftime('%F %T'),**rec); json.dump(W,open(SF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(SF+'.t',SF)
        log(r,'STORY clean | thread',thread[:80],'| end',end); return
    may={key(n) for p in P for n in range(num(p[0])-1,num(p[1])+2)}&set(K)
    get=lambda t:{k:v.strip(' *') for k,v in re.findall(r'(?m)^\W*(HOOK|M\d+)\W*\|\s*(.+?)\s*$',t or '')}
    def okw(t):
        if not t or 'DONE' not in t[-300:]: return False
        g=get(t)
        if not g: return 'KEEP' in t
        o=' '.join(f[k] for k in g if k in f); n=' '.join(g.values()); al=' '.join(f.values())
        return set(g)<=may and digs(o)<=digs(n) and digs(n)<=digs(al) and not[w for w in caps(o) if w.lower() not in n.lower()] and len(n)<=1.7*len(o)+60
    q='\n'.join(f'{p[0]} - {p[1]} | {p[2]} | {p[3] if len(p)>3 else ""}' for p in P)
    t=ask(f'st27w_{r}_{h}',WP.replace('{film}','\n'.join(f'{k}: {v.strip()}' for k,v in f.items())).replace('{thread}',thread).replace('{places}',q),okw,4)
    if not okw(t): log(r,'no usable repair'); return
    g={k:v for k,v in get(t).items() if v!=f[k].strip()}; d=dict(**rec,h=h,places=P,new=g,was={k:f[k].strip() for k in g},votes=[],at=time.strftime('%F %T'))
    if g:
        X=sorted({n for k in g for n in range(num(k)-3,num(k)+4) if key(n) in f}); show=lambda m:'\n'.join(('' if i==0 or X[i-1]==n-1 else '...\n')+m.get(key(n),f[key(n)]).strip() for i,n in enumerate(X)); old,new=show({}),show(g)
        for j in(1,2):
            A,B=(old,new) if j==1 else (new,old)
            z=ask(f'st27j{j}_{r}_{h}',JP.replace('{thread}',thread).replace('{top}',' '.join(list(f.values())[:8])).replace('{a}',A).replace('{b}',B),lambda t:bool(t) and 'BETTER' in t and 'FACTS' in t and 'DONE' in t)
            if not z: log(r,'no judge',j); return
            b=re.search(r'(?m)^\W*BETTER\W*\|\W*(A|B|SAME)\b',z); c=re.search(r'(?m)^\W*FACTS\W*\|\s*(.+?)\s*$',z); w=b[1] if b else '?'
            d['votes'].append(['new' if w==('B' if j==1 else 'A') else 'same' if w=='SAME' else 'old',c[1] if c else '?'])
    d['good']=bool(g) and all(v[0]=='new' and re.match(r'\W*OK\b',v[1]) for v in d['votes'])
    with L3: W[r]=d; json.dump(W,open(SF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(SF+'.t',SF)
    log(r,'STORY','good' if d['good'] else 'keep old' if not g else 'read','lines',len(g),d['votes'],'| thread',thread[:60],'| lost',len(drop),'| end',end)
def ctl():
    z=S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false",pageSize=1,fields='files(id)'))['files']; return json.loads(S.d.files().get_media(fileId=z[0]['id']).execute()) if z else {}
def safe(r):
    try: fix(r)
    except SystemExit: raise
    except Exception as e: log(r,'error',type(e).__name__,str(e)[:100])
if __name__=='__main__':
    S._refresh(True); threading.Thread(target=keeper,daemon=True).start()
    while True:
        try:
            R.clear(); R.update(json.load(open(RF,encoding='utf-8'))); hand=ctl().get('hand',{}); af=SP+'vp/sign_applied.json'; AP=json.load(open(af,encoding='utf-8')) if os.path.exists(af) else {}; weak=set(json.load(open(SP+'tr/weak.json')))
            def waits(r):
                f=film(r); return any(k in f and f[k].strip()!=v.strip() and k not in AP.get(r,{}).get('dropped',[]) for k,v in hand.get(r,{}).items())
            T=[r for r in R if len(R[r]['v'])==2 and r not in weak and W.get(r,{}).get('h')!=R[r]['h'] and not waits(r)]
            log('STORY to do',len(T),'done',len(W),'good',sum(x['good'] for x in W.values()))
            with TPX(120) as X: list(X.map(safe,T))
        except SystemExit: raise
        except Exception as e: log('STORY loop',type(e).__name__,str(e)[:120])
        time.sleep(180)
