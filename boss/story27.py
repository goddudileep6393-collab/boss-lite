# 27 Dec owner: keep every rule, but tell it as a part of the story, not like a rule book. ONLY the places the story readers (holes27) named are repaired.
# One worker writes, two others compare old and new without knowing which is which and check the facts. The result is a SUGGESTION (tr/story27.json): read before use, no script is changed here.
import os,sys
exec(open(os.path.dirname(os.path.abspath(__file__))+'/holes27.py',encoding='utf-8').read().split('\nFIRST=')[0])
STOPF=SP+'tr/STOP_STORY27'; SF=SP+'tr/story27.json'; st_W=json.load(open(SF,encoding='utf-8')) if os.path.exists(SF) else {}; L3=threading.Lock()
st_words=lambda t:__import__('collections').Counter(w for w in re.findall(r"[a-z]{4,}",t.lower().replace("'s",'')) if w not in {'that','this','with','from','they','them','their','have','must','will','what','when','then','than','into','only','also','were','been','more','which','there','would','could'})
def st_pasted(o,n):   # the same word stuck onto line after line
    a,b=st_words(' '.join(o)),st_words(' '.join(n)); return [w for w in b if b[w]-a[w]>len(n)/3+1] or (['stuck on'] if len(n)>3 and sum(st_kept(x,y) for x,y in zip(o,n))>len(n)/2 else [])
def st_kept(x,y):   # the old line is still there word for word and something was only added to it
    q=iter(re.findall(r"[a-z0-9']+",y.lower())); return all(w in q for w in re.findall(r"[a-z0-9']+",x.lower()))
st_num=lambda k:0 if k=='HOOK' else int(k[1:]); st_key=lambda n:'HOOK' if n==0 else f'M{n}'
st_digs=lambda t:set(re.findall(r'\d+(?:[.,:/]\d+)*',t))
st_caps=lambda t:{w for w in re.findall(r"(?<![.?!:\"'\u201c] )(?<!^)\b[A-Z][A-Za-z\-]{2,}",t)}
WP='''TEXT ONLY, no image or video.
You repair a few lines of a teaching film that is HEARD once by a student. The film is a story. At the places below the story stops: the voice reads rules like a rule book, jumps, or leaves a hole.

THE FILM (each line has a name):
{film}

THE ONE THREAD of this film: {thread}
The listener should not lose it for long, but it does not have to be named in every line.

PLACES TO REPAIR (what listeners said; they can be wrong):
{places}

How to repair:
- KEEP every rule, number, year, name, article and term of those lines. Nothing may be lost: students need them for an exam.
- Change FEW lines: only the ones where the story really breaks, at most 14 in the whole film. Most lines of a place can stay exactly as they are.
- Do it like a good storyteller. At the start of the place let the person of the film NEED the answer (a worry, a question, a refusal). In the middle let one or two rules DECIDE something for that person. At the end say what it changed for them. The plain facts between can stay plain.
GOOD: "Nobody must write an opinion." -> "Then she asks the officer: do you think someone stole the money? He need not say. He must give records, not opinions."
GOOD: "Papers that risk the country's security may stay closed. But secrecy is the exception." -> "If her question put the country's security at risk, he could keep the paper closed. But she is asking about a village dam. To hide that, he must give her a reason."
VERY BAD, never do this: pasting the person or object onto fact after fact: "The Act was passed in 2002 to guard trees like hers." "Boards, above Kamla's village, advise the State about such trees." "Goals to be reached by 2030, as falcons keep returning." That is not a story, it is the same list with a name stuck on it. A line that only gets "like hers", "under the tree", "she hears" or a name added must stay as it was.
- If nobody in the film can really meet the rule, one plain line of cause and effect that joins it to the line before is enough.
- Add NO new fact, number, date or result, and no new comparison. Never invent an action or words for a REAL person or a real event. Only an invented person of the film may ask or do a small everyday thing.
- Use only the line names of those places, each at most once, in the same order. Short spoken sentences, about as long as now. Do not talk about the film, do not give the listener orders.
- Every changed line must join smoothly to the line before and after it: a sentence that runs over two lines must still be one correct sentence.
- If a place is already good, leave it out. A true history told in order is good.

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

1. Read both aloud in your head. Which one would a good storyteller really say? A list of rules is weak. But a version that keeps sticking the same person, place or object onto fact after fact ("like hers", "under the tree", "she hears") is WORSE than a plain list. A changed line that breaks the sentence before or after it is also worse. A, B or SAME.
2. Compare the facts. Does one version have a rule, number, date, name or claim that the other lost, changed or added? A small everyday act of an invented person is not a fact. Write OK, or name the difference.
Answer only:
BETTER | <A, B or SAME> | <why, few words>
FACTS | <OK or the difference>
DONE'''
def st_places(r):
    v=list(R[r]['v'].values()); a,b=[z['faults'] for z in v]; hit=lambda f,G:any(st_num(f[0])<=st_num(g[1])+1 and st_num(g[0])<=st_num(f[1])+1 for g in G)
    P=[f for x,y in((a,b),(b,a)) for f in x if hit(f,y) or f[2] in('RULES','JUMP','HOLE')]; return sorted(P,key=lambda f:st_num(f[0]))
st_have=lambda r,h:st_W.get(r,{}).get('h')==h and (st_W[r].get('clean') or st_W[r].get('ver')==2)
def st_fix(r):
    f=film(r); K=list(f); h=hashlib.md5(' '.join(f.values()).encode()).hexdigest()[:6]
    if R.get(r,{}).get('h')!=h or len(R[r]['v'])<2 or st_have(r,h): return
    th=ask(f'st27t_{r}_{h}',TP.replace('{film}','\n'.join(f'{k}: {v.strip()}' for k,v in f.items())),lambda t:bool(t) and all(x in t for x in('THREAD','DROP','END','DONE')))
    if not th: log(r,'no thread answer'); return
    m=re.search(r'(?m)^\W*THREAD\W*\|\s*(.+?)\s*$',th); thread=m[1] if m else 'the person or object of the first lines'; e_=re.search(r'(?m)^\W*END\W*\|\W*(YES|NO)',th); end=e_[1] if e_ else '?'
    drop=[]
    for a,b,w,i_ in re.findall(r'(?m)^\W*DROP\W*\|\W*(HOOK|M\d+)\W+(HOOK|M\d+)\W*\|\s*(.*?)\s*\|\s*(.*?)\s*$',th):
        if a in K and b in K and st_num(b)-st_num(a)>=5: drop.append([a,b,'THREAD LOST',f'the film leaves its thread and talks about {w}. Idea: {i_}'])
    P=sorted(st_places(r)+drop,key=lambda p:st_num(p[0])); rec=dict(thread=thread,end=end,drop=drop)
    if not P:
        with L3: st_W[r]=dict(h=h,places=[],new={},was={},votes=[],good=False,clean=True,at=time.strftime('%F %T'),**rec); json.dump(st_W,open(SF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(SF+'.t',SF)
        log(r,'STORY clean | thread',thread[:80],'| end',end); return
    may={st_key(n) for p in P for n in range(st_num(p[0])-1,st_num(p[1])+2)}&set(K)
    get=lambda t:{k:v.strip(' *') for k,v in re.findall(r'(?m)^\W*(HOOK|M\d+)\W*\|\s*(.+?)\s*$',t or '')}
    def okw(t):
        if not t or 'DONE' not in t[-300:]: return False
        g=get(t)
        if not g: return 'KEEP' in t
        o=' '.join(f[k] for k in g if k in f); n=' '.join(g.values()); al=' '.join(f.values())
        return set(g)<=may and st_digs(o)<=st_digs(n) and st_digs(n)<=st_digs(al) and not[w for w in st_caps(o) if w.lower() not in n.lower()] and len(n)<=1.6*len(o)+60 and len(g)<=14 and not st_pasted([f[k] for k in g],list(g.values()))
    q='\n'.join(f'{p[0]} - {p[1]} | {p[2]} | {p[3] if len(p)>3 else ""}' for p in P)
    t=ask(f'st28w_{r}_{h}',WP.replace('{film}','\n'.join(f'{k}: {v.strip()}' for k,v in f.items())).replace('{thread}',thread).replace('{places}',q),okw,4)
    if not okw(t): log(r,'no usable repair'); return
    g={k:v for k,v in get(t).items() if v!=f[k].strip()}; d=dict(**rec,ver=2,h=h,places=P,new=g,was={k:f[k].strip() for k in g},votes=[],at=time.strftime('%F %T'))
    if g:
        X=sorted({n for k in g for n in range(st_num(k)-3,st_num(k)+4) if st_key(n) in f}); show=lambda m:'\n'.join(('' if i==0 or X[i-1]==n-1 else '...\n')+m.get(st_key(n),f[st_key(n)]).strip() for i,n in enumerate(X)); old,new=show({}),show(g)
        for j in(1,2):
            A,B=(old,new) if j==1 else (new,old)
            z=ask(f'st28j{j}_{r}_{h}',JP.replace('{top}',' '.join(list(f.values())[:8])).replace('{a}',A).replace('{b}',B),lambda t:bool(t) and 'BETTER' in t and 'FACTS' in t and 'DONE' in t)
            if not z: log(r,'no judge',j); return
            b=re.search(r'(?m)^\W*BETTER\W*\|\W*(A|B|SAME)\b',z); c=re.search(r'(?m)^\W*FACTS\W*\|\s*(.+?)\s*$',z); w=b[1] if b else '?'
            d['votes'].append(['new' if w==('B' if j==1 else 'A') else 'same' if w=='SAME' else 'old',c[1] if c else '?'])
    d['good']=bool(g) and all(v[0]=='new' and re.match(r'\W*OK\b',v[1]) for v in d['votes'])
    with L3: st_W[r]=d; json.dump(st_W,open(SF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(SF+'.t',SF)
    log(r,'STORY','good' if d['good'] else 'keep old' if not g else 'read','lines',len(g),d['votes'],'| thread',thread[:60],'| lost',len(drop),'| end',end)
def st_ctl():
    z=S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false",pageSize=1,fields='files(id)'))['files']; return json.loads(S.d.files().get_media(fileId=z[0]['id']).execute()) if z else {}
def safe(r):
    try: st_fix(r)
    except SystemExit: raise
    except Exception as e: log(r,'error',type(e).__name__,str(e)[:100])
if __name__=='__main__':
    S._refresh(True); threading.Thread(target=keeper,daemon=True).start()
    while True:
        try:
            R.clear(); R.update(json.load(open(RF,encoding='utf-8'))); hand=st_ctl().get('hand',{}); af=SP+'vp/sign_applied.json'; AP=json.load(open(af,encoding='utf-8')) if os.path.exists(af) else {}; weak=set(json.load(open(SP+'tr/weak.json')))
            def waits(r):
                f=film(r); return any(k in f and f[k].strip()!=v.strip() and k not in AP.get(r,{}).get('dropped',[]) for k,v in hand.get(r,{}).items())
            T=[r for r in R if len(R[r]['v'])==2 and r not in weak and not st_have(r,R[r]['h']) and not waits(r)]
            T.sort(key=lambda r:bool(st_places(r)))   # scripts without any named place need one answer only: first
            log('no place named',sum(not st_places(r) for r in T))
            log('STORY to do',len(T),'done',len(st_W),'good',sum(x['good'] for x in st_W.values()))
            with TPX(120) as X: list(X.map(safe,T))
        except SystemExit: raise
        except Exception as e: log('STORY loop',type(e).__name__,str(e)[:120])
        time.sleep(180)
