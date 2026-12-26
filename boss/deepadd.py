# 27 Dec: depth. Two readers named the same missing exam point; ONE existing line is changed so that the film says it in plain words.
# Suggestions only (tr/deepadd.json): nothing goes into a script here. New facts are checked on the web by two accounts (OK only).
import os, sys, re, json, time, threading, hashlib
src = open('n10/new10.py', encoding='utf-8').read().split("\ndef script(t):")[0]
exec(src)
from concurrent.futures import ThreadPoolExecutor as TPX_
DA='''TEXT ONLY, no image or video.
You improve a finished teaching film for civil services students. A viewer HEARS it once. It is good, but it never says these exam points:
{pts}

THE FILM (each line has a name):
{film}

For each point choose the ONE place where the film is already talking about that very thing, and change ONE existing line there so that the viewer also hears the exact exam name with a few plain words of meaning.
- If the film already says the point clearly, or it has no natural place, or it belongs to a neighbouring topic, answer NO for it. That is better than forcing it in.
- Keep everything the old line says: every fact, name and number stays. Add at most 14 words. No list of more than three names.
- The sentence must run on from the line before and into the line after, exactly like the film's own voice. Lines are cut in the middle of sentences: read the neighbours.
- Do not write "picture", "remember", "note that", "for the exam". Do not make a person say or do anything new.
- A bare name is not enough: the same line or its neighbour must say in plain words what the name means. If it does not fit within 14 words, take only the most important part of the point.
- Laws must be right for today, December 2026: a replaced law is named as the old one (for example, the Income-tax Act 1961 was replaced by the Income-tax Act 2025 from 1 April 2026; IPC, CrPC and the Evidence Act were replaced on 1 July 2024).
- Add only what you are sure every standard textbook says. No extra dates or numbers beyond the point itself.
{note}
Answer only with these lines, one for each point:
<point number> | <line name> | <the whole new line> | <the new fact alone, as one full sentence that can be checked>
or
<point number> | NO | <why>
DONE'''
DK='''TEXT ONLY, no image or video.
You are a strict editor of spoken films. Some lines of this film were changed (marked >>) to add an exam term. A viewer hears it ONCE and never studied the subject.

THE FILM WITH THE NEW LINES:
{film}

THE OLD LINES:
{old}

For each changed line decide. GOOD only if all are true: nothing from the old line is lost or changed; the sentence is correct and runs on from the line before and into the line after; the new term is understood at once because plain words explain it; it stands where the film speaks about that thing; it does not break the story or overload the line; nothing is said twice in the film.
Answer only with one line for each:
<line name> | GOOD or BAD | <why, in few words>
DONE'''
RF='tr/deepadd.json'; R=json.load(open(RF,encoding='utf-8')) if os.path.exists(RF) else {}; LK=threading.Lock()
def dump_():
    json.dump(R,open(RF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(RF+'.t',RF)
def ctl():
    z=S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false",pageSize=1,fields='files(id)'))['files']; return json.loads(S.d.files().get_media(fileId=z[0]['id']).execute()) if z else {}
def film(i,hand):
    p=next(O+f'{i}_{l}.json' for l in('te','hi','ta','kn','ml') if os.path.exists(O+f'{i}_{l}.json')); f={k:v.strip() for k,v in json.load(open(p,encoding='utf-8'))['en'].items()}
    f.update({k:v.strip() for k,v in hand.get(i,{}).items() if k in f}); return f
def write(i,pts,hand,ver):
    if R.get(i,{}).get('ver')==ver and R[i].get('w'): return
    f=film(i,hand); h=hashlib.md5((json.dumps(pts)+str(ver)).encode()).hexdigest()[:6]; note=''; keep={}; no={}
    P='\n'.join(f'{n}. {p[0]}'+(f' ({p[1]})' if len(p)>1 else '')+(f'  [maybe after {p[2]}]' if len(p)>2 else '') for n,p in enumerate(pts,1))
    for go in(1,2):
        t=ask(f'da{go}_{i}_{h}',DA.replace('{pts}',P).replace('{note}',note).replace('{film}','\n'.join(f'{k}: {v}' for k,v in f.items())),lambda x:bool(x) and 'DONE' in x and bool(re.search(r'(?m)^\W*\d+\W*\|',x)))
        if not t: say(i,'DEEP no answer'); return
        new={}
        for l in t.split('\n'):
            c=[x.strip() for x in l.strip().strip('|').split('|')]
            if len(c)<3 or not re.fullmatch(r'\W*\d+\W*',c[0]): continue
            n=int(re.search(r'\d+',c[0])[0]); k=c[1].strip('* ')
            if k=='NO': no[n]=c[2][:150]; continue
            if n in keep or k not in f or len(c)<4 or k in {x[0] for x in keep.values()} or k in {x[0] for x in new.values()}: continue
            if len(c[2].split())>len(f[k].split())+18 or set(re.findall(r'\d+',f[k]))-set(re.findall(r'\d+',c[2])): continue
            new[n]=(k,c[2],c[3])
        if not new: break
        g=dict(f); g.update({x[0]:x[1] for x in [*keep.values(),*new.values()]}); ch={x[0] for x in new.values()}
        t=ask(f'dk{go}_{i}_{h}',DK.replace('{film}','\n'.join(('>> ' if k in ch else '')+f'{k}: {v}' for k,v in g.items())).replace('{old}','\n'.join(f'{k}: {f[k]}' for k in f if k in ch)),lambda x:bool(x) and 'DONE' in x and bool(re.search(r'\|\W*(GOOD|BAD)\b',x)))
        if not t: return
        q={m[1]:(m[2],m[3].strip(' |*')) for m in re.finditer(r'(?m)^\W*(\w+)\W*\|\W*(GOOD|BAD)\b(.*)$',t)}
        keep.update({n:x for n,x in new.items() if q.get(x[0],('',))[0]=='GOOD'}); bad=[(n,x,q.get(x[0],('',''))[1]) for n,x in new.items() if n not in keep]
        if not bad: break
        note='\nAN EARLIER TRY HAD FAULTS, choose better or answer NO:\n'+'\n'.join(f'- point {n}, {x[0]}: {x[1]} ({w})' for n,x,w in bad)+'\n'
    with LK: R[i]=dict(ver=ver,w=True,pts=pts,no=no,lines=[dict(k=x[0],was=f[x[0]],new=x[1],fact=x[2],pt=pts[n-1][0] if n<=len(pts) else '',web=None) for n,x in keep.items()]); dump_()
    say(i,'DEEP written',len(keep),'of',len(pts))
def web(n,Z):
    try:
        for (i,x),r in zip(Z,websure(f'dw{n}','several exam topics; each statement stands alone',[x['fact'] for _,x in Z])): x['web']=r[0]; x['webtext']=r[1]; x['src']=[s[:160] for s in r[2]][:3]
        with LK: dump_()
        say('DEEP web',n,[x['web'] for _,x in Z])
    except SystemExit: pass
    except Exception as e: say('DEEP web',n,type(e).__name__,str(e)[:120])
def safe(a):
    try: write(*a)
    except SystemExit: pass
    except Exception as e: say(a[0],'DEEP',type(e).__name__,str(e)[:120])
S._refresh(True); threading.Thread(target=keeper,daemon=True).start(); last=None; W8=TPX_(120); sent=set()
def feed(final=False):   # facts go to the web check in groups of 8 as soon as they are written
    with LK: q=[(i,x) for i,v in R.items() for x in v.get('lines',[]) if x['web'] is None and (i,x['k'],x['new']) not in sent]
    while len(q)>=8 or (final and q):
        Z,q=q[:8],q[8:]; sent.update((i,x['k'],x['new']) for i,x in Z); W8.submit(web,hashlib.md5(json.dumps([x['fact'] for _,x in Z]).encode()).hexdigest()[:7],Z)
while True:
    try:
        c=ctl(); s=c.get('dp') or {}; k=json.dumps(s,sort_keys=True)
        if s.get('ids') and k!=last:
            last=k; ver=s['ver']; hand=c.get('hand',{}); T=list(s['ids'].items()); say('DEEP ver',ver,'to do',len(T))
            for turn in range(3):
                with TPX_(200) as X:
                    F=[X.submit(safe,(i,p,hand,ver)) for i,p in T]
                    while not all(x.done() for x in F): time.sleep(10); feed()
                if all(R.get(i,{}).get('ver')==ver for i,_ in T): break
            feed(True); say('DEEP END',sum(R.get(i,{}).get('ver')==ver for i,_ in T),'of',len(T))
    except SystemExit: raise
    except Exception as e: say('DEEP loop',type(e).__name__,str(e)[:120])
    time.sleep(45)
