# 27 Dec owner: the last reading of passed language files is done by the Meta workers; only doubtful lines go to Claude.
# Two independent readers judge EVERY changed line of a passed file. Result only in tr/final28.json; no script is changed here.
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/lang28.py',encoding='utf-8').read().split("\nif __name__=='__main__':")[0])
STOPF=SP+'tr/STOP_FINAL28'; FF=SP+'tr/final28.json'; fi_W=json.load(open(FF,encoding='utf-8')) if os.path.exists(FF) else {}; fi_L=threading.Lock(); fi_V=1; fi_RUN=set()
fi_TOP='''TEXT ONLY, no image or video.
You are the last {L} proofreader of a teaching film before the voice is recorded. After you nobody checks it. The student HEARS each line once. Each line: name | English meaning | {L} line that is spoken. A sentence may run over two or three lines, and words may stand in the line just before or after inside the same sentence; that is fine. The everyday spoken style is wanted. English exam terms in English letters are wanted.

{film}

Only the lines marked >> are new and must be checked. '''
fi_A=fi_TOP+'''Under each of them stands the OLD line it replaces.
Say every marked line aloud together with the line before and after it, and check:
- Is the grammar right: verb and person, singular and plural, he/she/respect form, case endings, a finished sentence?
- Is every word a real {L} word, spelled so that a voice can read it, and does it fit its place?
- Does it join the lines around it, and is each person spoken of in the same way as in the rest of the film?
- Is it at least as good and as correct as the OLD line?
DOUBT only for a real mistake that you can name, or when the OLD line was clearly better. Not for taste.
Answer only, one line for EVERY marked line, none left out:
LINE | <line name> | OK
or LINE | <line name> | DOUBT | <the exact mistake, in English, few words> | <the correct {L} line>
DONE'''
fi_B=fi_TOP+'''
For every marked line do this: first write in English what the {L} words really say, as a student understands them (not what the English column wants them to say). Then compare with the English meaning of that line and its neighbours.
DOUBT = a fact, number, name, time, cause, person, "can / may / must / not" or who does what is changed, lost or added; or a student could understand something wrong or cannot tell what is meant. A freer wording with the same meaning is OK.
Answer only, one line for EVERY marked line, none left out:
LINE | <line name> | <what it really says, in English> | OK
or LINE | <line name> | <what it really says, in English> | DOUBT | <what is wrong, few English words> | <the correct {L} line>
DONE'''
def fi_parse(t,M):
    A={}
    for z in t.split('\n'):
        p=[x.strip(' *`') for x in z.split('|')]; p=p[1:] if p and not p[0] else p
        if len(p)<3 or 'LINE' not in p[0]: continue
        m=re.search(r'HOOK|M\d+',p[1]); v=next((j for j in range(2,len(p)) if re.fullmatch(r'(OK|DOUBT)\W*',p[j])),None)
        if m and m[0] in M and v: A[m[0]]=('',) if p[v].startswith('OK') else ('DOUBT',*(p[v+1:v+3]+['',''])[:2])
    return A
def fi_one(n,w):
    i,l=n.rsplit('_',1); D=json.load(open(O+n+'.json',encoding='utf-8')); en=D['en']; K=list(en); M=[k for k in K if k in w['new']]; T={**{k:(v or '').strip() for k,v in D['tr'].items()},**w['new']}; h=fi_h(w)
    if not M: V=[{},{}]
    else:
        row=lambda k,o:f"{'>> ' if k in M else ''}{k} | {en[k].strip()} | {T[k]}"+(f"\n   OLD: {w['was'][k]}" if o and k in M else '')
        def go(j):
            q=(fi_A,fi_B)[j].replace('{L}',la_NM[l]).replace('{film}','\n'.join(row(k,j==0) for k in K)); t=ask(f'fi{fi_V}{"AB"[j]}_{n}_{h}',q,lambda t:bool(t) and 'DONE' in t[-300:] and len(fi_parse(t,M))==len(M)); return fi_parse(t,M) if t else None
        with TPX(2) as X_: V=list(X_.map(go,(0,1)))
        if any(v is None for v in V): log(n,'FINAL waits'); return
    db={k:[[("grammar","meaning")[j],*V[j][k][1:]] for j in (0,1) if V[j][k][0]] for k in M}; db={k:v for k,v in db.items() if v}
    with fi_L: fi_W[n]=dict(ver=fi_V,h=h,lines=len(M),doubt=db,at=time.strftime('%F %T')); json.dump(fi_W,open(FF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(FF+'.t',FF)
    log(n,'FINAL lines',len(M),'doubt',len(db))
fi_h=lambda w:hashlib.md5(json.dumps([w['was'],w['new']],sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:6]
def fi_safe(n,w):
    try: fi_one(n,w)
    except SystemExit: raise
    except Exception as e: log(n,'FINAL error',type(e).__name__,str(e)[:120])
    finally: fi_RUN.discard(n)
if __name__=='__main__':
    S._refresh(True); threading.Thread(target=keeper,daemon=True).start(); POOL_=TPX(120)
    while True:
        try:
            fi_P=json.load(open(LF,encoding='utf-8')); al=[n for n in fi_P if fi_P[n].get('end')=='PASS' and fi_P[n].get('ver')==4]; td=[n for n in al if n not in fi_RUN and not (fi_W.get(n,{}).get('ver')==fi_V and fi_W[n]['h']==fi_h(fi_P[n]))]
            td.sort(key=lambda n:'put' not in fi_P[n]); log('FINAL new',len(td),'running',len(fi_RUN),'of',len(al))
            for n in td: fi_RUN.add(n); POOL_.submit(fi_safe,n,fi_P[n])
        except SystemExit: raise
        except Exception as e: log('FINAL loop',type(e).__name__,str(e)[:120])
        time.sleep(60)
