# version 4 (27 Dec afternoon): every place is judged for itself, a lost place gets one new try with the reason of the judges, a lost thread and an ending that does not come back are places too.
# 27 Dec owner: keep every rule, but tell it as a part of the story, not like a rule book. ONLY the places the story readers (holes27) named are repaired.
# One worker writes, two others compare old and new without knowing which is which and check the facts. The result is a SUGGESTION (tr/story27.json): read before use, no script is changed here.
import os,sys
exec(open(os.path.dirname(os.path.abspath(__file__))+'/holes27.py',encoding='utf-8').read().split('\nFIRST=')[0])
CAP=12   # 27 Dec: several programs share the 20 tabs of an account; each program counts only its own chats, so each one gets a part (10+5+5+9, a short queue is wanted)
def pick(avoid=()):
    while not os.path.exists(STOPF):
        with LK:
            c=[a for a in LIVE if OUT[a]<CAP and a not in avoid] or [a for a in LIVE if OUT[a]<CAP]
            if c: a=min(c,key=lambda a:(OUT[a],random.random())); OUT[a]+=1; return a
        time.sleep(10)
    raise SystemExit
STOPF=SP+'tr/STOP_STORY27'; SF=SP+'tr/story27.json'; st_W=json.load(open(SF,encoding='utf-8')) if os.path.exists(SF) else {}; L3=threading.Lock()
st_words=lambda t:__import__('collections').Counter(w for w in re.findall(r"[a-z]{4,}",t.lower().replace("'s",'')) if w not in {'that','this','with','from','they','them','their','have','must','will','what','when','then','than','into','only','also','were','been','more','which','there','would','could','asks','asked','says','said','tells','told'})
def st_pasted(o,n):   # the same word stuck onto line after line
    a,b=st_words(' '.join(o)),st_words(' '.join(n)); return [w for w in b if b[w]-a[w]>(len(n)/2+1 if len(n)<6 else len(n)/3+1)] or (['stuck on'] if len(n)>3 and sum(st_kept(x,y) for x,y in zip(o,n))>len(n)/2 else [])
def st_kept(x,y):   # the old line is still there word for word and something was only added to it
    q=iter(re.findall(r"[a-z0-9']+",y.lower())); return all(w in q for w in re.findall(r"[a-z0-9']+",x.lower()))
st_num=lambda k:0 if k=='HOOK' else int(k[1:]); st_key=lambda n:'HOOK' if n==0 else f'M{n}'
st_digs=lambda t:set(re.findall(r'\d+(?:[.,:/]\d+)*',t))
st_caps=lambda t:{w for w in re.findall(r"(?<![.?!:\"'\u201c] )(?<!^)\b[A-Z][A-Za-z\-]{2,}",t) if w.lower() not in {'but','there','now','before','after','then','when','this','that','these','those','they','the','and','for','from','his','her','she','its','not','one','two','what','who','why','how','where','yet','still','even','only','each','every','some','many','most','all','you','our','their','with','also','here','once','later','today','first'}}
WP='''TEXT ONLY, no image or video.
You repair a few lines of a teaching film that is HEARD once by a student. The film is a story. At the places below the story stops: the voice reads rules like a rule book, jumps, or leaves a hole.

THE FILM (each line has a name):
{film}

The film mainly follows: {thread}

THE ONE PLACE TO REPAIR, lines {a} to {b} (what listeners said; they can be wrong):
{places}

How to repair:
- KEEP every rule, number, year, name, article and term of those lines. Nothing may be lost: students need them for an exam.
- Change at most 5 lines, all of them inside {a} to {b}. All other lines stay exactly as they are.
- Choose the SMALLEST repair that fits the kind of the place:
  JUMP or HOLE = say the missing cause, step or link in plain words, taken from what the film already says elsewhere. One line is often enough. Do NOT put the person of the film into it unless the person is already there.
  FORCED or ASIDE = make the line plain and natural, or join it to the line before. Nothing else. Do NOT add the person.
  THREAD LOST or ENDING = one short line, only where it fits by itself, in which the thread is touched again.
  RULES = do it like a good storyteller. At the start of the place let the person of the film NEED the answer (a worry, a question, a refusal). In the middle let one or two rules DECIDE something for that person. At the end say what it changed. The plain facts between can stay plain.
GOOD: "Nobody must write an opinion." -> "Then she asks the officer: do you think someone stole the money? He need not say. He must give records, not opinions."
GOOD: "Papers that risk the country's security may stay closed. But secrecy is the exception." -> "If her question put the country's security at risk, he could keep the paper closed. But she is asking about a village dam. To hide that, he must give her a reason."
VERY BAD, never do this: pasting the person or object onto fact after fact: "The Act was passed in 2002 to guard trees like hers." "Boards, above Kamla's village, advise the State about such trees." "Goals to be reached by 2030, as falcons keep returning." That is not a story, it is the same list with a name stuck on it. Also very bad: "India avoided default. But their roof still waited." or "Now he understands four sounds.": a comment about the person hung behind a fact. A line that only gets "like hers", "under the tree", "she hears" or a name added must stay as it was.
- If nobody in the film can really meet the rule, one plain line of cause and effect that joins it to the line before is enough.
- Add NO new fact, number, date or result, and no new comparison. Never invent an action or words for a REAL person or a real event. Only an invented person of the film may ask or do a small everyday thing.
- Use only the line names of those places, each at most once, in the same order. Short spoken sentences, about as long as now. Do not talk about the film, do not give the listener orders.
- Every changed line must join smoothly to the line before and after it: a sentence that runs over two lines must still be one correct sentence.
- If the place is already good, answer KEEP. A true history told in order is good.{note}

Answer only in this form:
<line name> | <new line>
or the one word KEEP if nothing needs a change
and after that, always:
NOTE | <two full sentences, about 45 words together: why this is the right repair, or why the old lines are good>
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
NOTE | <two full sentences, about 45 words together: what a listener hears differently in the two versions>
DONE'''   # NOTE: an answer under 200 letters is not seen as finished by the worker and held its tab 16 minutes instead of 8

def st_places(r):
    v=list(R[r]['v'].values()); a,b=[z['faults'] for z in v]; hit=lambda f,G:any(st_num(f[0])<=st_num(g[1])+1 and st_num(g[0])<=st_num(f[1])+1 for g in G)
    P=[f for x,y in((a,b),(b,a)) for f in x if hit(f,y) or f[2] in('RULES','JUMP','HOLE')]; return sorted(P,key=lambda f:st_num(f[0]))
st_have=lambda r,h:st_W.get(r,{}).get('h')==h and (st_W[r].get('clean') and all(st_num(d[1])-st_num(d[0])<12 for d in st_W[r].get('soft',[])) or st_W[r].get('ver')==4 or st_W[r].get('ver')==3 and st_W[r].get('good'))
def st_fix(r):
    f=film(r); K=list(f); h=hashlib.md5(' '.join(f.values()).encode()).hexdigest()[:6]
    if R.get(r,{}).get('h')!=h or len(R[r]['v'])<2 or st_have(r,h): return
    pre=st_W.get(r,{}); pre=pre if pre.get('h')==h and 'thread' in pre else {}
    if pre: thread,end,drop=pre['thread'],pre['end'],pre['drop']+pre.get('soft',[])
    else:
        th=ask(f'st27t_{r}_{h}',TP.replace('{film}','\n'.join(f'{k}: {v.strip()}' for k,v in f.items())),lambda t:bool(t) and all(x in t for x in('THREAD','DROP','END','DONE')))
        if not th: log(r,'no thread answer'); return
        m=re.search(r'(?m)^\W*THREAD\W*\|\s*(.+?)\s*$',th); thread=m[1] if m else 'the person or object of the first lines'; e_=re.search(r'(?m)^\W*END\W*\|\W*(YES|NO)',th); end=e_[1] if e_ else '?'
        drop=[]
        for a,b,w,i_ in re.findall(r'(?m)^\W*DROP\W*\|\W*(HOOK|M\d+)\W+(HOOK|M\d+)\W*\|\s*(.*?)\s*\|\s*(.*?)\s*$',th):
            if a in K and b in K and st_num(b)-st_num(a)>=5: drop.append([a,b,'THREAD LOST',f'the film leaves its thread and talks about {w}. Idea: {i_}'])
    # 27 Dec: a "thread lost" remark of up to 12 lines (20 let a dry rule list through: 157), made only by the thread reader, in a film that both story readers liked (none under 7, average 8) and where neither named a place there, is true history or explanation (half of the repairs ended "keep", the others were decoration): no repair chats for it
    fl_=[z.get('flow') or 0 for z in R[r]['v'].values()]; near=lambda d:any(st_num(q[0])<=st_num(d[1])+1 and st_num(d[0])<=st_num(q[1])+1 for z in R[r]['v'].values() for q in z['faults'])
    if min(fl_)>=7 and sum(fl_)/2>=8: soft=[d for d in drop if st_num(d[1])-st_num(d[0])<12 and not near(d)]; drop=[d for d in drop if d not in soft]
    else: soft=[]
    P=st_places(r); rec=dict(thread=thread,end=end,drop=drop,soft=soft)
    two=lambda lo,hi:all(any(lo<=st_num(f[0])<=hi for f in z['faults'] if [f[0],f[1]] in [[p[0],p[1]] for p in P]) for z in R[r]['v'].values())
    P=sorted(P+drop+([[K[-5],K[-1],'ENDING','the ending does not come back to what the film followed: '+thread]] if end=='NO' and len(K)>8 else []),key=lambda f:st_num(f[0]))
    if not P:
        with L3: st_W[r]=dict(ver=3,h=h,places=[],new={},was={},votes=[],good=False,clean=not drop and end=='YES',at=time.strftime('%F %T'),**rec); json.dump(st_W,open(SF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(SF+'.t',SF)
        log(r,'STORY clean' if not drop and end=='YES' else 'STORY thread to read','| thread',thread[:80],'| lost',len(drop),'| end',end); return
    get=lambda t:{k:v.strip(' *') for k,v in re.findall(r'(?m)^\W*(HOOK|M\d+)\W*\|\s*(.+?)\s*$',t or '')}; al=' '.join(f.values()); Gs=[]
    for p in P:   # places that touch are one place
        lo,hi=st_num(p[0]),st_num(p[1])
        if Gs and lo<=Gs[-1][1]+2: Gs[-1][1]=max(hi,Gs[-1][1]); Gs[-1][2].append(p)
        else: Gs.append([lo,hi,[p]])
    def wrong(x,lo,hi):
        if not x: return ''
        o=' '.join(f[k] for k in x if k in f); n=' '.join(x.values()); lost=[w for w in st_caps(o) if w.lower() not in n.lower()]
        if not set(x)<={st_key(q) for q in range(lo,hi+1)}&set(K): return 'you changed lines outside the place'
        if len(x)>5: return 'you changed more than 5 lines'
        if st_digs(o)-st_digs(n): return 'these numbers were lost: '+', '.join(st_digs(o)-st_digs(n))
        if st_digs(n)-st_digs(al): return 'you added a number that is not in the film'
        if lost: return 'these names or terms were lost: '+', '.join(lost)
        if len(n)>1.7*len(o)+60: return 'the new lines are too long'
        if st_pasted([f[k] for k in x],list(x.values())): return 'you only stuck a name or a few words onto lines that otherwise stayed the same; leave such lines alone and change only a line where something really HAPPENS to the person'
        return ''
    ft='\n'.join(f'{k}: {v.strip()}' for k,v in f.items()); fm=lambda t:bool(t) and 'DONE' in t[-300:] and (bool(get(t)) or 'KEEP' in t)
    show=lambda X,m:'\n'.join(('' if i==0 or X[i-1]==n-1 else '...\n')+m.get(st_key(n),f[st_key(n)]).strip() for i,n in enumerate(X))
    def judge(n_,x):
        X=sorted({n for k in x for n in range(st_num(k)-3,st_num(k)+4) if st_key(n) in f}); old,new=show(X,{}),show(X,x); c=hashlib.md5(new.encode()).hexdigest()[:6]
        def one_(j):
            A,B=(old,new) if j==1 else (new,old); z=ask(f'st4j{j}p{n_}_{r}_{h}_{c}',JP.replace('{top}',' '.join(list(f.values())[:8])).replace('{a}',A).replace('{b}',B),lambda t:bool(t) and 'BETTER' in t and 'FACTS' in t and 'DONE' in t)
            if not z: return None
            q=re.search(r'(?m)^\W*BETTER\W*\|\W*(A|B|SAME)\b\W*\|?\s*(.*?)\s*$',z); c_=re.search(r'(?m)^\W*FACTS\W*\|\s*(.+?)\s*$',z); w=q[1] if q else '?'; nm={'A':'the old text','B':'your text'} if j==1 else {'A':'your text','B':'the old text'}
            y=lambda s:re.sub(r"\b[Vv](?:ersion|ERSION) ([AB])\b|\b([AB])(?= (?:is|has|keeps|tells|sounds|flows|reads|joins|loses|lost|breaks|adds|added|sticks|gives|explains|makes|repeats|connects|feels|and|or|but|changes|drops|says|uses|puts)\b|'s\b|[,;:.)]|$)",lambda m:nm[m[1] or m[2]],s)
            return ['new' if w==('B' if j==1 else 'A') else 'same' if w=='SAME' else 'old',c_[1] if c_ else '?',y(q[2]) if q else '',y(c_[1]) if c_ else '']
        with TPX(2) as X_: return list(X_.map(one_,(1,2)))
    won=lambda V:all(re.match(r'\W*OK\b',v[1]) and v[0]!='old' for v in V) and any(v[0]=='new' for v in V)
    def place(a_):   # -> [status, lines, votes, reasons]; keep = the writer finds nothing to repair, lost = no repair was better than the old lines
        n_,(lo,hi,ps)=a_; lo_,hi_=max(0,lo-1),min(len(K)-1,hi+1); note=''; votes=[]; why=[]; judged=0
        x={k:v for k,v in pre.get('new',{}).items() if k in f and lo_<=st_num(k)<=hi_}   # the earlier suggestion was only judged together with all other places: judge it alone first
        for rnd in range(5):
            if rnd or not x:
                t=ask(f'st4w{n_}r{rnd}_{r}_{h}',WP.replace('{film}',ft).replace('{thread}',thread).replace('{a}',st_key(lo_)).replace('{b}',st_key(hi_)).replace('{places}','\n'.join(f'{p[0]} - {p[1]} | {p[2]} | {p[3] if len(p)>3 else ""}' for p in ps)).replace('{note}',note),fm)
                if not t: return None
                x={k:v for k,v in get(t).items() if k in f and v!=f[k].strip()}
                if not x and get(t) and not set(get(t))&set(f): why.append('unknown line names'); note='\n\nAN EARLIER ANSWER WAS NOT ACCEPTED: its line names are not in the film.'; continue
                if not x: return ['keep',{},votes,why]
            w=wrong(x,lo_,hi_)
            if w: why.append(w); note='\n\nAN EARLIER ANSWER WAS NOT ACCEPTED: '+w+'.'; continue
            V=judge(n_,x)
            if any(v is None for v in V): return None
            votes=V; judged+=1
            if won(V): return ['won',x,votes,why]
            w=' / '.join(dict.fromkeys([v[2] for v in V if v[0]!='new' and v[2]]+[v[3] for v in V if not re.match(r'\W*OK\b',v[1])])); why.append(w)
            if judged>=3: break
            note='\n\nAN EARLIER REPAIR:\n'+'\n'.join(f'{k} | {v}' for k,v in x.items())+'\nTwo listeners compared it with the old lines and did not like it better: '+w+'. Write a different, simpler repair without this fault, or answer KEEP if the old lines are good.'
        return ['lost',{},votes,why]
    with TPX(4) as X_: A_=list(X_.map(place,enumerate(Gs)))
    if any(x is None for x in A_): log(r,'waits for an answer'); return
    g={k:v for x in A_ for k,v in x[1].items()}
    d=dict(**rec,ver=4,h=h,places=P,groups=[dict(a=st_key(q[0]),b=st_key(q[1]),kinds=sorted({p[2] for p in q[2]}),both=two(q[0],q[1]),end=x[0],votes=x[2],why=x[3]) for q,x in zip(Gs,A_)],open=[[st_key(q[0]),st_key(q[1])] for q,x in zip(Gs,A_) if x[0]!='won'],new=g,was={k:f[k].strip() for k in g},votes=[v for x in A_ if x[0]=='won' for v in x[2]],good=bool(g),at=time.strftime('%F %T'))
    with L3: st_W[r]=d; json.dump(st_W,open(SF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(SF+'.t',SF)
    log(r,'STORY4',' '.join(x[0] for x in A_),'lines',len(g),'| thread',thread[:60])
def st_ctl():
    z=S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false",pageSize=1,fields='files(id)'))['files']; return json.loads(S.d.files().get_media(fileId=z[0]['id']).execute()) if z else {}
def safe(r):
    try: st_fix(r)
    except SystemExit: raise
    except Exception as e: log(r,'error',type(e).__name__,str(e)[:100])
def note(t):   # 27 Dec: 30 silent chats in a row -> 5 minutes without new chats (was 15)
    with LK:
        if t: MISS[0]=0
        elif not os.path.exists(STOPF):
            MISS[0]+=1
            if MISS[0]>=30 and time.time()>PAUSE[0]: PAUSE[0]=time.time()+300; MISS[0]=0; log('30 chats silent even after reminders: pausing new chats for 5 minutes')
if __name__=='__main__':
    S._refresh(True); threading.Thread(target=keeper,daemon=True).start()
    while True:
        try:
            if st_ctl().get('story_off'): log('STORY off: the English is read and accepted by the owner\'s agents'); time.sleep(600); continue
            R.clear(); R.update(json.load(open(RF,encoding='utf-8'))); hand=st_ctl().get('hand',{}); af=SP+'vp/sign_applied.json'; AP=json.load(open(af,encoding='utf-8')) if os.path.exists(af) else {}; weak=set()   # 28 Dec: the 69 'weak English' scripts waited for a whole rewrite that the owner replaced by small repairs on 26 Dec; this writer repairs their named places like all others
            def waits(r):
                f=film(r); return any(k in f and f[k].strip()!=v.strip() and k not in AP.get(r,{}).get('dropped',[]) for k,v in hand.get(r,{}).items())
            T=[r for r in R if len(R[r]['v'])==2 and r not in weak and not st_have(r,R[r]['h']) and not waits(r)]
            T.sort(key=lambda r:(bool(st_places(r)),len(st_places(r))))   # scripts without any named place need one answer only: first
            log('no place named',sum(not st_places(r) for r in T))
            log('STORY to do',len(T),'done',len(st_W),'good',sum(x['good'] for x in st_W.values()))
            with TPX(130) as X: list(X.map(safe,T))
        except SystemExit: raise
        except Exception as e: log('STORY loop',type(e).__name__,str(e)[:120])
        time.sleep(180)
