# 26 Dec owner: no lists inside the story. Suggests a story version of ONE list-like part of a script. No script is changed here; the owner's side reads every suggestion first (tr/section.json).
import sys; sys.argv=['x','pilot','none']; exec(open('tr/trd.py',encoding='utf-8').read().split("if __name__=='__main__':")[0]); MAXW=0; STOPF=SP+'tr/STOP_SECTION'
import hashlib
SW='''TEXT ONLY, no image or video.
You write spoken films that teach civil services students through story. Below is one finished film. A viewer HEARS it once. The lines marked >> are the weak part: there the story stops and points are read out like a list ({what}). Everything else is good and stays exactly as it is.

THE FILM:
{film}

Write ONLY the lines marked >> again, so that the same points are met inside the film's own story.
- Carry the part with a person, place, thing or question that is ALREADY in this film{who}. Do not bring in a new named person.
- Each point must come because something happens or because the point before it leads there: this, so this; but then this. No "first, second, third" reading, unless the film counts real numbered things that the student must remember in that order.
- Keep EVERY fact, name, number, date, article and exam term of the old lines, with the same meaning. Add no new fact, date, number or claim. Do not say that a real person did, said or felt something that the film does not already say.
- An imagined moment must sound imagined ("picture", "think of"), never like a real event.
- Same line names, one new line for each >> line, none left out. Each line is about as long as the old one, at most 6 words longer.
- Short plain spoken English, one thought at a time. A new term gets a few plain words the first time. No fine phrases, no riddles, no rhetorical questions one after another.
- The first new line must follow naturally from the line before the part, and the last must lead naturally into the line after it.
{note}
Answer only with the lines:
<line name> | <new line>
DONE'''
SK='''TEXT ONLY, no image or video.
You are a strict fact and language editor. Part of a teaching film was written again. Compare.

THE FILM AROUND IT (new part marked >>):
{film}

OLD PART:
{old}

NEW PART:
{new}

Report each real fault, one per line, or none:
FAULT | <line name> | LOST (a fact, name, number, date or term is gone) or CHANGED (a fact or meaning is different) or ADDED (a new claim about the real world that the old part and the film do not have) or INVENTED (a real person is made to do or say something) or UNCLEAR (hard to follow when heard once) or JOIN (does not fit the line before or after) | <what exactly, in few words>
or
FAULT | NONE
DONE'''
SV='''TEXT ONLY, no image or video.
You are an ordinary student who never studied this subject. You HEAR this film once. One part (marked >>) exists in two versions. Judge only which version of the part is easier to follow and remember, and feels like the same story going on. Do not prefer a version because it is longer, shorter or more decorated.

THE FILM BEFORE THE PART:
{before}

VERSION A:
{a}

VERSION B:
{b}

THE FILM AFTER THE PART:
{after}

BETTER | <A or B or SAME> | <why, in few words>
DONE'''
RF=SP+'tr/section.json'; R=json.load(open(RF,encoding='utf-8')) if os.path.exists(RF) else {}; L2=threading.Lock()
def film(r):
    p=next(O+f'{r}_{l}.json' for l in('te','hi','ta','kn','ml') if os.path.exists(O+f'{r}_{l}.json')); return json.load(open(p,encoding='utf-8'))['en']
def ctl():
    z=S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false",pageSize=1,fields='files(id)'))['files']; return json.loads(S.d.files().get_media(fileId=z[0]['id']).execute()) if z else {}
dg=lambda t:set(re.findall(r'\d+(?:[.,]\d+)*',t))
def one(a):
    r,(x,y,what,who)=a; f=film(r); K=list(f); names=[k for k in K if k[1:].isdigit() and x<=int(k[1:])<=y]
    if len(names)<4: return
    was={k:f[k].strip() for k in names}; h=hashlib.md5((json.dumps(was)+str(CV)).encode()).hexdigest()[:6]
    if R.get(r,{}).get('h')==h and R[r].get('end'): return
    show=lambda g:'\n'.join(('>> ' if k in was else '')+f'{k} | {g[k].strip()}' for k in K); pt=lambda g:'\n'.join(f'{k} | {g[k]}' for k in names); note=''; best=None
    for go in(1,2,3):
        P=SW.replace('{what}',what).replace('{who}',f' (one idea: {who})' if who else '').replace('{note}',note).replace('{film}',show(f))
        t=ask(f'se{go}_{r}_{h}',P,lambda t:bool(t) and 'DONE' in t and sum(bool(re.search(rf'(?m)^\W*{k}\W*\|',t)) for k in names)>=len(names)-1)
        if not t: log(r,'no answer',go); return
        n={m[1]:m[2].strip() for m in re.finditer(r'(?m)^\W*(M\d+)\W*\|\s*(.+)$',t) if m[1] in was}
        miss=[k for k in names if k not in n]; num=dg(' '.join(was.values()))-dg(' '.join(n.values())); extra=dg(' '.join(n.values()))-dg(' '.join(f.values()))
        if miss or num or extra: note=f'\nAN EARLIER TRY WAS REFUSED: missing lines {miss}, lost numbers {sorted(num)}, new numbers {sorted(extra)}.\n'; continue
        g={**f,**n}; i0,i1=K.index(names[0]),K.index(names[-1])
        t=ask(f'sf{go}_{r}_{h}',SK.replace('{film}',show(g)).replace('{old}',pt(was)).replace('{new}',pt(n)),lambda t:bool(t) and 'DONE' in t and 'FAULT' in t)
        if not t: return
        bad=[[c.strip() for c in l.split('|')[1:]] for l in t.split('\n') if re.match(r'^\W*FAULT\W*\|',l) and not re.match(r'^\W*FAULT\W*\|\W*NONE',l)]
        if best is None or len(bad)<len(best[1]): best=(n,bad,go)
        if not bad: break
        note='\nAN EARLIER TRY HAD THESE FAULTS, do better:\n'+'\n'.join('- '+' | '.join(b) for b in bad)+'\n'
    if not best: 
        with L2: R[r]=dict(h=h,range=[x,y],was=was,new={},votes=[],bad=[['no try kept every number']],end=True)
        log(r,'SECTION no good try'); return
    n,bad,go=best; votes=[]
    for v in(1,2,3,4):
        sw=v%2==0; A_,B_=(pt(n),pt(was)) if sw else (pt(was),pt(n))
        t=ask(f'sv{v}_{r}_{h}',SV.replace('{before}','\n'.join(f[k].strip() for k in K[:i0])).replace('{a}',A_).replace('{b}',B_).replace('{after}','\n'.join(f[k].strip() for k in K[i1+1:])),lambda t:bool(t) and bool(re.search(r'BETTER\W*\|\W*(A|B|SAME)\b',t)))
        m=re.search(r'BETTER\W*\|\W*(A|B|SAME)\b\W*\|?(.*)',t or '')
        if m: votes.append(['same' if m[1]=='SAME' else 'new' if (m[1]=='A')==sw else 'old',m[2].strip()[:120]])
    with L2: R[r]=dict(h=h,range=[x,y],was=was,new=n,votes=votes,bad=bad,go=go,end=len(votes)>=3); json.dump(R,open(RF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(RF+'.t',RF)
    log(r,'SECTION lines',len(n),'try',go,'faults',len(bad),'votes',[v[0] for v in votes])
def safe(a):
    try: one(a)
    except SystemExit: raise
    except Exception as e: log(a[0],'error',type(e).__name__,str(e)[:100])
S._refresh(True); threading.Thread(target=keeper,daemon=True).start(); last=None; CV=0
while True:
    try:
        c=ctl(); s=c.get('sec') or {}; k=json.dumps(s,sort_keys=True)
        if s.get('ids') and k!=last:
            last=k; CV=s.get('ver',1); T=list(s['ids'].items()); log('SECTION ver',CV,'to do',len(T))
            for turn in range(3):
                with TPX(300) as X: list(X.map(safe,T))
                if all(R.get(r,{}).get('end') for r,_ in T): break
            log('SECTION END',sum(bool(R.get(r,{}).get('end')) for r,_ in T),'of',len(T))
    except SystemExit: raise
    except Exception as e: log('SECTION loop',type(e).__name__,str(e)[:100])
    time.sleep(60)
