# 27 Dec owner: the Meta workers also DECIDE the doubtful lines of the strict readers; only what they cannot agree on goes to Claude.
# Two workers see each doubtful line with 2 to 4 unnamed versions in a different order. Result only in tr/choose28.json; no script is changed here.
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/final28.py',encoding='utf-8').read().split("\nif __name__=='__main__':")[0])
CAP=5
STOPF=SP+'tr/STOP_CHOOSE28'; HF=SP+'tr/choose28.json'; ch_W=json.load(open(HF,encoding='utf-8')) if os.path.exists(HF) else {}; ch_L=threading.Lock(); ch_V=1; ch_RUN=set()
ch_P='''TEXT ONLY, no image or video.
You are the last {L} editor of a teaching film for students in India. The student HEARS each line once. For some lines there are several versions, written by different people. Decide which one is recorded. For every place you see the English meaning, the {L} line before, the versions, and the {L} line after.

{places}

For every place:
1. Say in English what EACH version really says. A version is BAD when a fact, number, name, time, cause or person is changed, lost or added, when "can / may / must / not / only / least / some" is changed, when it is not clear who does what, when it has a grammar mistake or a broken sentence, or when it repeats or breaks the line before or after. Words may stand in the line before or after inside the same sentence; that is fine.
2. Say the versions that are left aloud between their neighbours. BEST = the one that a good {L} teacher would really say: everyday spoken words, easy at first hearing. English exam terms in English letters are wanted. When two are equally good, take the shorter one.
Answer only, one line for every place, nothing else:
PLACE | <number> | BEST <letter> | BAD <letters of the bad versions, or NONE> | <reason, few English words>
DONE'''
def ch_weak(l,x):   # the lines the strict readers doubt
    a,b=x; m=min(z[0] for z in x if z); return m<=6 or bool(a and a[1]=='OLD') or bool(a and b) or l in('te','kn') and m<=7
def ch_one(n,w,f):
    i,l=n.rsplit('_',1); D=json.load(open(O+n+'.json',encoding='utf-8')); en=D['en']; K=list(en); T={**{k:(v or '').strip() for k,v in D['tr'].items()},**w['new']}; h=f['h']; P=[]
    for k in K:
        x=f['weak'].get(k); o_=(w.get('openread') or {}).get(k)   # 28 Dec: a line that was still open after four rounds always comes here, with the readers' own better lines
        if k in (w.get('openread') or {}): x=[(z if z else None) for z in (x or [None,None])]; x=[x[y] or ([6.0,'NEW',o_[y][0],o_[y][1]] if y<len(o_) else None) for y in (0,1)]
        elif not x or not ch_weak(l,x): continue
        op=[['OLD',w['was'][k].strip()],['NEW',w['new'][k].strip()]]
        if op[0][1]==op[1][1]: op=op[:1]
        for nm,z in zip(('A','B'),x):
            v=z[3].strip(' *`"') if z else ''
            if v and v not in [o[1] for o in op] and not la_bad(l,[k],{k:w['new'][k]},{k:v}): op.append([nm,v])
        if len(op)>1: P.append((k,op))
    if P:
        def go(j):
            pl=[]; mp=[]
            for x,(k,op) in enumerate(P):
                o=sorted(op,key=lambda z:hashlib.md5(f'{j}{n}{k}{z[1]}'.encode()).hexdigest()); o=o if j==1 or o!=sorted(op,key=lambda z:hashlib.md5(f'1{n}{k}{z[1]}'.encode()).hexdigest()) else o[::-1]; mp.append([z[0] for z in o]); a=K.index(k)
                pl.append(f"PLACE {x+1}\nENGLISH: {en[k].strip()}\nBEFORE: {T[K[a-1]] if a else '(start)'}\n"+'\n'.join(f'{"PQRS"[y]}: {z[1]}' for y,z in enumerate(o))+f"\nAFTER: {T[K[a+1]] if a+1<len(K) else '(end)'}")
            rx=lambda t:{int(m[1]):m for m in re.finditer(r'(?m)^\W*PLACE\W*\|?\W*(\d+)\W*\|\W*BEST\W*([PQRS])\b\W*\|\W*BAD\W*(NONE|[PQRS ,and]*)\W*\|?\s*(.*?)\s*$',t or '')}
            t=ask(f'ch{ch_V}{j}_{n}_{hashlib.md5("".join(pl).encode()).hexdigest()[:6]}',ch_P.replace('{L}',la_NM[l]).replace('{places}','\n\n'.join(pl)),lambda t:bool(t) and 'DONE' in t[-300:] and len(rx(t))>=.9*len(P))
            if not t: return None
            q=rx(t); r=[]
            for x in range(len(P)):
                m=q.get(x+1); nm=lambda c:mp[x]["PQRS".index(c)] if "PQRS".index(c)<len(mp[x]) else '?'; r.append([nm(m[2]),[nm(c) for c in re.findall('[PQRS]',m[3] if m[3]!='NONE' else '')],m[4][:120]] if m else None)
            return r
        with TPX(2) as X_: V=list(X_.map(go,(1,2)))
        if any(v is None for v in V): log(n,'CHOOSE waits'); return
    pk={k:dict(op=dict(op),v=[V[0][x],V[1][x]]) for x,(k,op) in enumerate(P)}
    with ch_L: ch_W[n]=dict(ver=ch_V,h=h,pick=pk,at=time.strftime('%F %T')); json.dump(ch_W,open(HF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(HF+'.t',HF)
    log(n,'CHOOSE places',len(pk),'same choice',sum(bool(p['v'][0] and p['v'][1] and p['v'][0][0]==p['v'][1][0]) for p in pk.values()))
# 28 Dec: where the two choosers cannot agree, a third worker sees only their two favourites. Result in p['third'] = [name or 'NONE', bad list, reason]; auto.py decides if it is used.
def ch_need(p):
    v=p['v']; op=p['op']
    if 'third' in p or not all(v): return None
    (a,ba,_),(b,bb,_)=v
    if a==b or a not in op or b not in op: return None
    return [a,b] if (a in ba+bb and b in ba+bb and not [n for n in op if n not in ba+bb]) else None
def ch_third(n,w):
    e=ch_W[n]; P=[(k,q) for k,p in e['pick'].items() for q in [ch_need(p)] if q]
    if not P: return
    i,l=n.rsplit('_',1); D=json.load(open(O+n+'.json',encoding='utf-8')); en=D['en']; K=list(en); T={**{k:(x or '').strip() for k,x in D['tr'].items()},**w['new']}; P=[(k,q) for k,q in P if k in K]; pl=[]; mp=[]
    for x,(k,q) in enumerate(P):
        o=sorted(q,key=lambda z:hashlib.md5(f'3{n}{k}{z}'.encode()).hexdigest()); mp.append(o); a=K.index(k); op=e['pick'][k]['op']
        pl.append(f"PLACE {x+1}\nENGLISH: {en[k].strip()}\nBEFORE: {T[K[a-1]] if a else '(start)'}\n"+'\n'.join(f'{"PQ"[y]}: {op[z]}' for y,z in enumerate(o))+f"\nAFTER: {T[K[a+1]] if a+1<len(K) else '(end)'}")
    if not pl: return
    rx=lambda t:{int(m[1]):m for m in re.finditer(r'(?m)^\W*PLACE\W*\|?\W*(\d+)\W*\|\W*BEST\W*([PQ])\b\W*\|\W*BAD\W*(NONE|[PQ ,and]*)\W*\|?\s*(.*?)\s*$',t or '')}
    t=ask(f'ct{ch_V}_{n}_{hashlib.md5("".join(pl).encode()).hexdigest()[:6]}',ch_P.replace('{L}',la_NM[l]).replace('{places}','\n\n'.join(pl)),lambda t:bool(t) and 'DONE' in t[-300:] and len(rx(t))>=.9*len(P))
    if not t: return
    z=rx(t)
    with ch_L:
        for x,(k,q) in enumerate(P):
            m=z.get(x+1)
            if m: e['pick'][k]['third']=[mp[x]['PQ'.index(m[2])],[mp[x]['PQ'.index(c)] for c in re.findall('[PQ]',m[3] if m[3]!='NONE' else '')],m[4][:120]]
        json.dump(ch_W,open(HF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(HF+'.t',HF)
    log(n,'THIRD places',len(P))
ch_TRY=collections.Counter()
def ch_safe3(n,w):
    try: ch_third(n,w)
    except SystemExit: raise
    except Exception as e: log(n,'THIRD error',type(e).__name__,str(e)[:120])
    finally: ch_RUN.discard(n)
def ch_safe(n,w,f):
    try: ch_one(n,w,f)
    except SystemExit: raise
    except Exception as e: log(n,'CHOOSE error',type(e).__name__,str(e)[:120])
    finally: ch_RUN.discard(n)
if __name__=='__main__':
    S._refresh(True); threading.Thread(target=keeper,daemon=True).start(); POOL_=TPX(120); ch_T=set('053_ml 128_ta 361a_kn 013_ml 019_ta 019_te 068b_te 099_te 118_ml 136_ml 136_ta 008_te'.split())
    while True:
        try:
            a_=json.load(open(LF,encoding='utf-8')); b_=json.load(open(FF,encoding='utf-8')); ok_=[n for n in a_ if a_[n].get('end')=='PASS' and a_[n].get('ver')==4]; pu=(la_ctl().get('lang') or {}).get('put') or {}
            td=[n for n in ok_ if n in b_ and b_[n].get('ver')==fi_V and b_[n]['h']==fi_h(a_[n]) and n not in ch_RUN and not (ch_W.get(n,{}).get('ver')==ch_V and ch_W[n]['h']==b_[n]['h'])]
            c_=collections.Counter(n.rsplit('_',1)[0] for n in ok_); td.sort(key=lambda n:(n not in ch_T,n in pu,-c_[n.rsplit('_',1)[0]])); log('CHOOSE new',len(td),'running',len(ch_RUN))
            for n in td[:max(0,130-len(ch_RUN))]: ch_RUN.add(n); POOL_.submit(ch_safe,n,a_[n],b_[n])
            t3=[n for n,e in list(ch_W.items()) if n in a_ and n not in ch_RUN and ch_TRY[n]<3 and e.get('ver')==ch_V and e['h']==fi_h(a_[n]) and any(ch_need(p) for p in e['pick'].values())]; log('THIRD new',len(t3)) if t3 else 0
            for n in t3[:max(0,130-len(ch_RUN))]: ch_TRY[n]+=1; ch_RUN.add(n); POOL_.submit(ch_safe3,n,a_[n])
        except SystemExit: raise
        except Exception as e: log('CHOOSE loop',type(e).__name__,str(e)[:120])
        time.sleep(60)
