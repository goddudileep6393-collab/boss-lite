# numbers -> spoken words, many lines per request. Same prompts and the same two checks as tr/num.py (exec'd from there).
exec(open('tr/num.py',encoding='utf-8').read().split("\nif __name__=='__main__':")[0])
import collections, hashlib
SIZE=50
# 27 Dec phone test: the app reads plain numbers, years, decimals and % rightly; only these forms were read wrongly or are doubtful
RISK=re.compile(r'[₹£$€]|(?<![A-Za-z])Rs\.?\s?\d|(?:రూ|रु|ரூ|ರೂ|രൂ)\.\s?\d|(?<!\d)\d{1,2}:\d{2}(?!\d)|(?<!\d)\d+/\d+(?!\d)|(?<![\d,])\d{1,2},[1-9]\d\d(?![\d,])|(?<!\d)\d{4}\s?[-–]\s?\d{2}(?:\d\d)?(?!\d)|\d\.\d\d|°|\d\s?[+=×÷]\s?\d')
PCT=re.compile(r'\d\s?%')   # Tamil: the word for % was not clear
risky=lambda l,t:bool(RISK.search(t or '') or l=='ta' and PCT.search(t or ''))
def pending():
    R=collections.defaultdict(list); Q={}
    for x in os.listdir(O):
        n=x[:-5]
        if not x.endswith('.json') or n.count('_')!=1: continue
        i,l=n.split('_')
        if l not in LG or i in WEAK or not os.path.exists(SP+f'tr/scr/{i}.json'): continue
        D=json.load(open(O+x,encoding='utf-8'))
        if not D.get('repaired'): continue
        dg={k:t for k,t in D['tr'].items() if risky(l,t)}
        Z=json.load(open(NU+x,encoding='utf-8')) if os.path.exists(NU+x) else {'base':{},'voice':{}}
        have={k:Z['voice'][k] for k,t in dg.items() if Z['base'].get(k)==t and k in Z['voice']}
        if len(have)<len(dg):
            Q[n]=(i,l,dg,have)
            R[l]+=[(n,k,t) for k,t in dg.items() if k not in have]
    return R,Q
def chunk(lg,rows):
    L=LG[lg][0]; done=lambda t:'DONE' in (t or '')[-300:]; T={f'M{m+1}':r for m,r in enumerate(rows)}; good={}
    for rnd in range(3):
        todo={k:v for k,v in T.items() if k not in good}
        if not todo or os.path.exists(STOPF): break
        p=A1.replace('{L}',L).replace('{X}',EX[lg]).replace('{rows}','\n'.join(f'{k} | {v[2]}' for k,v in todo.items()))
        a=ask(f'nbk{rnd}_{lg}_{hashlib.md5(p.encode()).hexdigest()[:10]}',p,done)
        if not a: break
        W={k:x.strip(' *') for k,x in re.findall(r'(?m)^\W*(M\d+)\W*\|\s*(.+?)\s*$',a) if k in todo}
        G={k:w for k,w in W.items() if not re.search(r'[\d०-९౦-౯௦-௯೦-೯൦-൯|]',w) and keepwords(todo[k][2],w)}
        if not G: continue
        p=A2.replace('{L}',L).replace('{rows}','\n'.join(f'{k} | {w}' for k,w in G.items()))
        b=ask(f'nbv{rnd}_{lg}_{hashlib.md5(p.encode()).hexdigest()[:10]}',p,done)
        if not b: break
        V=dict(re.findall(r'(?m)^\W*(M\d+)\W*\|\s*(.*?)\s*$',b))
        good.update({k:back(todo[k][2],w) for k,w in G.items() if same_nums(todo[k][2],V.get(k,''),w)})
    return {(v[0],v[1]):good[k] for k,v in T.items() if k in good}
if __name__=='__main__':
    S.idx={}; S.t=time.time()-900; S.tf=time.time(); S._refresh(); threading.Thread(target=keeper,daemon=True).start()
    R,Q=pending(); C=[(l,r[i:i+SIZE]) for l,r in R.items() for i in range(0,len(r),SIZE)]
    log('lines',sum(map(len,R.values())),'requests',len(C),'files',len(Q))
    got={}; left={n:sum(1 for k in q[2] if k not in q[3]) for n,q in Q.items()}; seen=collections.Counter(); of=collections.Counter()
    for l,r in C:
        for n in {x[0] for x in r}: of[n]+=1
    def save_(n):
        i,l,dg,have=Q[n]; V={**have,**{k:got[(n,k)] for k in dg if (n,k) in got}}
        if not V: return
        json.dump({'id':i,'lang':l,'base':dg,'voice':V,'not_ok':{k:('left',dg[k]) for k in dg if k not in V}},open(NU+n+'.json.t','w',encoding='utf-8'),ensure_ascii=False,indent=0); os.replace(NU+n+'.json.t',NU+n+'.json')
    def one(c):
        try: return c,chunk(*c)
        except SystemExit: return c,{}
        except Exception as e: log('chunk error',type(e).__name__,str(e)[:90]); return c,{}
    with TPX(60) as X:
        from concurrent.futures import as_completed
        for f in as_completed([X.submit(one,c) for c in C]):
            (l,r),res=f.result(); got.update(res); log('done',l,'right',len(res),'of',len(r))
            for n in {x[0] for x in r}:
                seen[n]+=1
                if seen[n]==of[n]: save_(n)
    log('NUM END lines right',len(got),'of',sum(map(len,R.values()))); os._exit(0)
