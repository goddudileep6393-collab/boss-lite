# 27 Dec owner: the last reading of passed language files is done by the Meta workers; only doubtful lines go to Claude.
# Two independent readers judge EVERY changed line of a passed file. Result only in tr/final28.json; no script is changed here.
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/lang28.py',encoding='utf-8').read().split("\nif __name__=='__main__':")[0])
CAP=5
STOPF=SP+'tr/STOP_FINAL28'; FF=SP+'tr/final28.json'; fi_W=json.load(open(FF,encoding='utf-8')) if os.path.exists(FF) else {}; fi_L=threading.Lock(); fi_V=2; fi_RUN=set()
fi_TOP='''TEXT ONLY, no image or video.
You are the last {L} proofreader of a teaching film before the voice is recorded. After you nobody checks it. The student HEARS each line once. Each line: name | English meaning | {L} line that is spoken. A sentence may run over two or three lines, and words may stand in the line just before or after inside the same sentence; that is fine. The everyday spoken style is wanted. English exam terms in English letters are wanted.

{film}

Only the lines marked >> are new and must be checked. '''
fi_W1='''
Then ALWAYS name the {N} weakest of the marked lines, the weakest first, also when the film is good. "All good" is not an answer: some lines are always weaker than others.
WEAK | <line name> | <1 to 10: 10 = perfect, 8 = good, 7 = correct but clumsy, 5 = a real mistake or a wrong shade of meaning, 3 = wrong> | <NEW or OLD: which version would you record?> | <the exact weakness, in English, few words> | <the best {L} line>
DONE'''
fi_A=fi_TOP+'''Under each of them stands the OLD line it replaces. The new lines were written by a careless assistant: about one in fifty has a mistake and several are no better than the old line. Your work is to find them.
Say every marked line aloud together with the line before and after it. Look for: wrong verb ending, person, singular or plural, he/she or respect form; a sentence without its verb or its subject; a word that does not exist, is misspelled or is glued wrongly to an English word; a small word that stands alone or stands twice; two words of emphasis on top of each other; a word that a teacher would never use there; a line that no longer joins its neighbours; a line where the OLD one was clearer.'''+fi_W1
fi_B=fi_TOP+'''The new lines were written by a careless assistant: about one in fifty says something wrong. Your work is to find them.
For every marked line first write in English what the {L} words really say, word for word, as a student understands them (not what the English column wants them to say):
SAYS | <line name> | <what it really says, in English>
Then compare each with the English meaning of the line and its neighbours. Look for: a fact, number, name, time, cause or person changed, lost or added; an explanation of a term that is wrong or was added; "can / may / must / not / only / first" changed; it is not clear who does what or what "this" means; a student could understand something else.'''+fi_W1.replace('<NEW or OLD: which version would you record?>','<NEW>')
def fi_parse(t,M):
    A={}
    for z in t.split('\n'):
        p=[x.strip(' *`') for x in z.split('|')]; p=p[1:] if p and not p[0] else p
        if len(p)<5 or 'WEAK' not in p[0]: continue
        m=re.search(r'HOOK|M\d+',p[1]); s=re.match(r'\W*(\d+(?:\.\d+)?)',p[2])
        if m and m[0] in M and s: A.setdefault(m[0],[float(s[1]),'OLD' if 'OLD' in p[3].upper() else 'NEW',p[4],p[5] if len(p)>5 else ''])
    return A
def fi_one(n,w):
    i,l=n.rsplit('_',1); D=json.load(open(O+n+'.json',encoding='utf-8')); en=D['en']; K=list(en); M=[k for k in K if k in w['new']]; T={**{k:(v or '').strip() for k,v in D['tr'].items()},**w['new']}; h=fi_h(w); N_=min(len(M),max(4,-(-len(M)//4)))
    if not M: V=[{},{}]
    else:
        row=lambda k,o:f"{'>> ' if k in M else ''}{k} | {en[k].strip()} | {T[k]}"+(f"\n   OLD: {w['was'][k]}" if o and k in M else '')
        def go(j):
            q=(fi_A,fi_B)[j].replace('{L}',la_NM[l]).replace('{N}',str(N_)).replace('{film}','\n'.join(row(k,j==0) for k in K)); good=lambda t:bool(t) and 'DONE' in t[-300:] and len(fi_parse(t,M))>=N_-1 and (j==0 or len(re.findall(r'(?m)^\W*SAYS\W*\|',t))>=.9*len(M))
            t=ask(f'fi{fi_V}{"AB"[j]}_{n}_{h}',q,good); return fi_parse(t,M) if t else None
        with TPX(2) as X_: V=list(X_.map(go,(0,1)))
        if any(v is None for v in V): log(n,'FINAL waits'); return
    wk={k:[V[0].get(k),V[1].get(k)] for k in M if k in V[0] or k in V[1]}
    with fi_L: fi_W[n]=dict(ver=fi_V,h=h,lines=len(M),weak=wk,at=time.strftime('%F %T')); json.dump(fi_W,open(FF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(FF+'.t',FF)
    log(n,'FINAL lines',len(M),'weak named',len(wk),'7 or less',sum(min(x[0] for x in v if x)<=7 for v in wk.values()))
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
            fi_c=la_ctl().get('lang') or {}; td=[n for n in td if fi_c.get('final_all') or n in (fi_c.get('put') or {})]
            fi_n=collections.Counter(n.rsplit('_',1)[0] for n in al); td.sort(key=lambda n:-fi_n[n.rsplit('_',1)[0]]); log('FINAL new',len(td),'running',len(fi_RUN),'of',len(al))
            for n in td[:max(0,130-len(fi_RUN))]: fi_RUN.add(n); POOL_.submit(fi_safe,n,fi_P[n])
        except SystemExit: raise
        except Exception as e: log('FINAL loop',type(e).__name__,str(e)[:120])
        time.sleep(60)
