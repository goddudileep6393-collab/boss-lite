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
XP='''TEXT ONLY, no image or video.
This is the English narration of a short explainer film for Indian students. The story and the facts are good. But first-time listeners were lost at some places. Make SMALL repairs so that a person who hears it ONCE understands it.

THE FILM (each line has a name, and its own picture on screen):
{film}

WHAT LISTENERS SAID:
{said}

RULES
1. Within the first 6 to 12 lines one line must say in plain words what the film is about, with the real name of the subject, for example: "This is the story of how people won the Right to Information, RTI." Keep the opening question; do not give away the answer. If the film already says it early, change nothing there.
2. At every real jump of time, place, person or idea, let the first line of the new part say the connection in a few words.
3. The first time a law, body, person or hard word comes, say its name and in a few words what it is. Replace a riddle by plain words.
4. One line near the end must give the answer in plain words, if no line does so now.
4b. Often a person's story is suddenly cut by a dry list of rules, fees or exceptions, as if another speaker were reading a rule book. Tie such a line to the person and the moment in a few words, for example: "Kamla pays a small fee. At a central government office it is ten rupees." Say "if she were ..." for a rule that is not her own case. Keep every number and rule: students need them for the exam.
5. Ignore complaints that are small or wrong. Change as few lines as possible: 3 to 14. Every other line stays exactly as it is.
6. Keep all facts, numbers, years and names. Add NO new fact. Do not guess a connection: use only what the film says or what is certain general knowledge, like the full form of a short name.
7. A changed line must still fit its picture and still join with the line before and after it. It may be at most 12 words longer than the old line. Short, spoken sentences. No line may be emptied.

Answer only with the changed lines, nothing else:
LINE | <line name> | <the full new line>
DONE'''
VP_='''TEXT ONLY, no image or video.
A few lines of a film narration for students were changed. Be strict. Film with the NEW lines:
{film}

CHANGED LINES (name | old | new):
{ch}

For each changed line answer: does the new line say anything false, add a fact that the film does not support, lose a fact that is not said elsewhere in the film, repeat what the next or previous line already says, or join badly with its neighbours?
CHECK | <line name> | OK or BAD | <reason if BAD, in a few words>
DONE'''
F0=json.load(open(SP+'tr/flow26.json',encoding='utf-8')); RF=SP+'tr/sign26.json'; R=json.load(open(RF,encoding='utf-8')) if os.path.exists(RF) else {}; L2=threading.Lock(); BAD_={}
def film(r):
    p=next(O+f'{r}_{l}.json' for l in('te','hi','ta','kn','ml') if os.path.exists(O+f'{r}_{l}.json')); return json.load(open(p,encoding='utf-8'))['en']
show=lambda f:'\n'.join(f'{k}: {v.strip()}' for k,v in f.items()); LN=r'(HOOK|M\d+)'
flok=lambda t:bool(t) and 'DONE' in t and all(x in t for x in('ABOUT','KNOWN','LOST','END','RETELL'))
def view(t,K):
    g=lambda k:(re.findall(rf'(?m)^\W*{k}\W*\|\W*(.+)$',t) or [''])[-1].strip(); kn=re.search(LN,g('KNOWN')); sc=re.search(r'\d+(\.\d+)?',g('RETELL')); return (round(100*K.index(kn[0])/len(K)) if kn and kn[0] in K else None, float(sc[0]) if sc else None)
def one(r):
    f=film(r); K=list(f); h=hashlib.md5(' '.join(f.values()).encode()).hexdigest()[:6]
    if R.get(r,{}).get('h')==h and R[r].get('end'): return
    said=[]; old=[]
    for v in F0.get(r,{}).get('v',{}).values():
        old.append((v['pos'],v['retell'])); said.append(f"- The listener was sure of the subject only at line {v['known']}."); said+=[f'- {x[0]}: {x[2]}' for x in v['lost'] if len(x)>2]
    t=ask(f'sg26j_{r}_{h}',JP.replace('{film}',show(f)),lambda t:bool(t) and 'DONE' in t and 'JUMP' in t)
    J_=[m.groups() for m in re.finditer(r'(?m)^\W*JUMP\W*\|\W*'+LN+r'\W*\|\s*(.+?)\s*\|\s*(.+)$',t or '')]; said+=[f'- JUMP at {a}: {b}. Connection: {c}' for a,b,c in J_]
    note=''; new={}
    for go in(1,2):
        t=ask(f'sg26x{go}_{r}_{h}',XP.replace('{film}',show(f)).replace('{said}','\n'.join(said)+note),lambda t:bool(t) and 'DONE' in t); got_=bool(t)
        c={m[1]:m[2].strip() for m in re.finditer(r'(?m)^\W*LINE\W*\|\W*'+LN+r'\W*\|\s*(.+)$',t or '')}
        c={k:v for k,v in c.items() if k in f and v and v!=f[k].strip() and '|' not in v and len(v.split())<=len(f[k].split())+14 and set(N(v))<=set(N(' '.join(f.values())))}
        if not c: continue
        g={**f,**c}; t=ask(f'sg26c{go}_{r}_{h}',VP_.replace('{film}',show(g)).replace('{ch}','\n'.join(f'{k} | {f[k].strip()} | {v}' for k,v in c.items())),lambda t:bool(t) and 'DONE' in t and 'CHECK' in t)
        q={m[1]:(m[2].upper(),m[3]) for m in re.finditer(r'(?m)^\W*CHECK\W*\|\W*'+LN+r'\W*\|\W*(OK|BAD)\b\W*(.*)$',t or '')}
        bad={k:q.get(k,('BAD','no answer'))[1] for k in c if q.get(k,('BAD',''))[0]!='OK'}; new.update({k:v for k,v in c.items() if k not in bad})
        BAD_[r]=set(bad)
        if not bad: break
        note='\n\nAN EARLIER REPAIR HAD THESE FAULTS, do not repeat them:\n'+'\n'.join(f'- {k}: "{c[k]}" ({b})' for k,b in bad.items())+'\nThese repairs are already accepted, leave them out: '+', '.join(new)
    g={**f,**new}; hh=hashlib.md5(' '.join(g.values()).encode()).hexdigest()[:6]; after=[]
    if new:
        for n in(1,2):
            t=ask(f'sg26v{n}_{r}_{hh}',FP.replace('{film}',show(g)),flok)
            if t: after.append(view(t,K))
    with L2:
        R[r]=dict(h=h,old=old,after=after,jumps=J_,new=new,was={k:f[k] for k in new},left=sorted(BAD_.get(r,[])),end=len(after)==2 or (got_ and not new and not BAD_.get(r))); json.dump(R,open(RF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(RF+'.t',RF)
    log(r,'SIGN lines',len(new),'before',old,'after',after)
FIRST='282a,112,163,856a,280,760,512b,628a,061,302,277,358,360a,727,945,099,222,233,362,395'.split(',')
def safe(a):
    try: one(a)
    except SystemExit: raise
    except Exception as e: log(a,'error',type(e).__name__,str(e)[:90])
S._refresh(True); threading.Thread(target=keeper,daemon=True).start()
WK_=set(json.load(open(SP+'tr/weak.json')))   # weak scripts are rewritten first, their turn comes after that
rest=[r for r in F0 if r not in FIRST and r not in WK_]; log('SIGN to do',len(FIRST),'+',len(rest),'| weak, later',len(WK_))
def grp(l,n):
    with TPX(n) as X: list(X.map(safe,l))
p_=threading.Thread(target=grp,args=(FIRST,20)); p_.start(); time.sleep(60)   # suggestions only: no script is changed here
for turn in range(3):
    grp(rest,500); p_.join(); grp(FIRST,20); left_=[r for r in FIRST+rest if not R.get(r,{}).get('end')]; log('SIGN turn',turn,'done',len(R),'not finished',len(left_))
    if not left_: break
log('SIGN ALL END',len(R)); os._exit(0)
