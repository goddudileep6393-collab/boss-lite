# 27 Dec: one step of the last wording checks, on named files only. python lw_step.py apply|fix|swap|final|mood <names,...>
# The step programs are the unchanged ones of tr/; what differs is named here line by line.
import sys, os
MODE, NAMES = sys.argv[1], sys.argv[2].split(',')
R0 = lambda f: open(f, encoding='utf-8').read().split("\nif __name__=='__main__':")[0] + "\n"
def sub(s, a, b): assert s.count(a) == 1, (a[:60], s.count(a)); return s.replace(a, b)
SAFE = '''
def put_lines(n,D,T0,new):   # write only the lines this step changed; a line another program changed meanwhile stays as that program left it
    f=O+n+'.json'; Z=json.load(open(f,encoding='utf-8')); c={k:v for k,v in new.items() if v!=T0[k] and Z['tr'].get(k)==T0[k] and Z['en'][k]==D['en'][k]}
    if c: Z['tr'].update(c); open(f+'.t','w',encoding='utf-8').write(json.dumps(Z,ensure_ascii=False,indent=0)); os.replace(f+'.t',f); put(f's2work/prod1/lang/{n}.json',open(f,'rb').read())
    return len(c)
'''
if MODE == 'fix':
    sys.argv = ['x', '-', '60']; exec(R0('tr/fix100.py')); go = lambda n: work(tuple(n.rsplit('_', 1)))
elif MODE == 'swap':
    s = R0('tr/swapfix.py')
    s = sub(s, "T=D['tr']; old=", "T=D['tr']; T0=dict(T); old=")
    s = sub(s, "assert json.load(open(f,encoding='utf-8'))['tr']==T; T.update(new); open(f+'.t','w',encoding='utf-8').write(json.dumps(D,ensure_ascii=False,indent=0)); os.replace(f+'.t',f); put(f's2work/prod1/lang/{n}.json',open(f,'rb').read())", "put_lines(n,D,T0,new)")
    s = sub(s, "def fin(n,d)", SAFE + "def fin(n,d)"); exec(s)
elif MODE == 'final':
    s = R0('tr/fxfinal.py')
    # only sentences of this repair (fx result), and only when the English of the line is still the one it was made for
    s = sub(s, "T=D['tr']; g_=", "T=D['tr']; T0=dict(T); BE=json.load(open(bk_,encoding='utf-8'))['en'] if os.path.exists(bk_) else D['en']; B={**T,**z['before'],**{k:v for k,v in B.items() if BE.get(k)==D['en'].get(k) and k in T}}; g_=")
    a = s.index("            open(f+'.t','w'"); b = s.index("\n", a); s = s[:a] + "            put_lines(n,D,T0,T)" + s[b:]
    s = sub(s, "def fin(n,d)", SAFE + "def fin(n,d)"); exec(s)
elif MODE == 'mood':
    sys.argv = ['x', 'all', '20']; s = R0('tr/emo.py')
    s = sub(s, "    if x[3]=='question rises' and '?' not in line: return 'not a question'\n", "    if x[3]=='question rises' and '?' not in line: x[3]='open'   # the question goes on in the next line\n")
    s = sub(s, "if os.path.exists(out) or os.path.exists(STOPF): return", "if os.path.exists(STOPF): return")
    s = sub(s, "T=script(i); OKR={}; bad={}", "T=script(i); OKR=seed(i,T); bad={}\n        if os.path.exists(out) and len(OKR)==len(T): return")
    s = sub(s, "more='' if not rnd else", "more='' if not OKR else")
    s = sub(s, "def plan(i):", '''def seed(i,T):   # rows of an earlier plan stay when they still fit their line
    r={}
    for p in (EMD+i+'.txt',PIL+i+'.txt'):
        if not os.path.exists(p) or r: continue
        for l in open(p,encoding='utf-8'):
            x=[c.strip() for c in l.split('|')]
            if len(x)==4 and x[0] in T and not why(T[x[0]],x): r[x[0]]=x
    return r
def plan(i):'''); exec(s); go = plan
elif MODE == 'apply':
    ARG = ['run']; sys.argv = ['x', 'run']; exec(R0('tr/fhapply.py')); jl = lambda p: json.load(open(p, encoding='utf-8'))
    def void(n, L):   # a check made on an older text is moved away, never deleted
        for d in L:
            q = f'tr/{d}/{n}.json'
            if os.path.exists(q): os.makedirs('tr/stale_bk/' + d, exist_ok=True); os.replace(q, f'tr/stale_bk/{d}/{n}.json')
    def go(n):   # same as fhapply, but a line changed since the check (approved repairs) keeps its newer text, together with its whole sentence
        try:
            f = O + n + '.json'; D = jl(f)
            old = D.get('repaired') or {}
            if old and not (old.get('by') == 'lw_step' and old.get('kept_newer', 0) > .25 * len(D['tr'])): return
            if old:   # 27 Dec: marked by the first version of this step although its checks were made on an older text
                D.pop('repaired'); void(n, 'fhb mn sf fx fxs fxok'.split()); open(f + '.t', 'w', encoding='utf-8').write(json.dumps(D, ensure_ascii=False, indent=0)); os.replace(f + '.t', f); log(n, 'LW mark taken back, all checks again'); return
            miss = [d for d in ('mn', 'sf') if not os.path.exists(f'tr/{d}/{n}.json')]
            if miss: log(n, 'LW check missing', miss); return
            m, z = jl(f'tr/mn/{n}.json'), jl(f'tr/sf/{n}.json'); cur = D['tr']
            if set(m['base']) != set(cur): log(n, 'LW other line names'); return
            ch = {k for k in cur if cur[k] != m['base'][k]}; G = jl(f"tr/scr/{n.split('_')[0]}.json")['groups']; off = set(ch)
            for g in G:
                if set(g) & ch: off |= set(g)
            T = dict(m['base']); T.update(m['repairs_used']); lg = n.split('_')[1]
            for k, v in m['accepted'].items():
                if T[k] == m['before'][k]: T[k] = marks(lg, v)
                else: off |= next((set(g) for g in G if k in g), {k})
            for g in G:
                if any(z['base'].get(k) != T.get(k) for k in g): off |= set(g)
            T.update({k: marks(lg, v) for k, v in z['accepted'].items()}); hp = f'tr/hand/{n}.json'; T.update({k: v for k, v in (jl(hp) if os.path.exists(hp) else {}).items() if k in T})
            if len(ch) > .25 * len(cur): void(n, 'fhb mn sf fx fxs fxok'.split()); log(n, 'LW old check, all again', len(ch), 'of', len(cur)); return
            if len(off) > .25 * len(cur): void(n, 'sf fx fxs fxok'.split()); log(n, 'LW old student check, again', len(off), 'of', len(cur)); return
            T = {k: (cur[k] if k in off else T[k]) for k in cur}
            bad = [k for k in T if not (T[k] or '').strip() or re.search('[\u0c3e-\u0c4c][\u0c3e-\u0c45]', T[k]) and T[k] != cur[k]]
            if bad: log(n, 'LW bad line', bad); return
            if not os.path.exists(BKP + n + '.json'): open(BKP + n + '.json', 'wb').write(open(f, 'rb').read())
            Z = jl(f)
            if Z['tr'] != cur: log(n, 'LW changed just now'); return
            c = sum(T[k] != cur[k] for k in T); Z.update(tr=T, repaired={'at': time.strftime('%F %T'), 'by': 'lw_step', 'lines': c, 'kept_newer': len(off)})
            open(f + '.t', 'w', encoding='utf-8').write(json.dumps(Z, ensure_ascii=False, indent=0)); os.replace(f + '.t', f); put(f's2work/prod1/lang/{n}.json', open(f, 'rb').read()); log(n, 'LW APPLIED lines', c, 'newer lines kept', len(off))
        except Exception as e: log(n, 'LW error', type(e).__name__, str(e)[:100])
if __name__ == '__main__':
    S._refresh(True); threading.Thread(target=keeper, daemon=True).start()
    with TPX(8 if MODE == 'apply' else 150) as x: list(x.map(go, NAMES))
    log('LW', MODE, 'END', len(NAMES)); os._exit(0)
