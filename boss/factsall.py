# All confirmed fact corrections in one job (26 Dec). facts1225 / b / c shared one set of done-marks, and only c ran on the boss.
# Done here = the corrected English really stands in the file. Same writer, checker and saving code as facts1225c. No web needed.
import re, os, json, sys, subprocess
def lists():
    M = {}
    for f in ('1225', '1225b', '1225c'):
        s = open(f'tr/facts{f}.py', encoding='utf-8').read(); L = s[:re.search(r"(?m)^.*?P1='''", s).start()].split('\n')
        n = next(i for i, l in enumerate(L) if l.startswith('C='))
        ns = {'json': json, 're': re, 'os': os, 'SP': os.getcwd() + '/'}; exec('\n'.join(l for l in L[n:] if not l.startswith('NM=')), ns)
        for r, d in ns['C'].items():
            for k, v in d.items():
                if v or not M.get(r, {}).get(k): M.setdefault(r, {})[k] = v   # a later correction wins; "Keralam" never replaces one
    return M
MC = lists()
for r, d in (json.load(open('vp/decided.json', encoding='utf-8')) if os.path.exists('vp/decided.json') else {}).items():
    for k, v in d.items():
        if not MC.get(r, {}).get(k) or (r, k) == ('742', 'M86'): MC.setdefault(r, {})[k] = v   # agreed by two checks on 25 Dec, never put in
WK_ = set(json.load(open('tr/weak.json'))) | set(json.load(open('vp/weak2/applied.json', encoding='utf-8')) if os.path.exists('vp/weak2/applied.json') else {}); MC = {r: d for r, d in MC.items() if r not in WK_}   # weak scripts get new text; applyweak.py looks after their facts
s = open('tr/facts1225c.py', encoding='utf-8').read()
def sub1(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
sub1("C=json.load(open(SP+'n10/set3.json',encoding='utf-8'))", "C=MC")
sub1("tr/facts3_ok/", "tr/facts_ok4/"); s = s.replace("'gd{rnd}_", "'gm{rnd}_").replace("'ge{rnd}_", "'gp{rnd}_")
sub1("assert w!=e or 'Keralam' in e,(n,k); NE[k]=w", "\n        if w.strip()!=e.strip(): NE[k]=w")
sub1("    todo=dict(NE); prob={}; NT={}\n", "    if not NE: open(OKD+n,'w').write('1'); return\n    todo=dict(NE); prob={}; NT={}\n")
sub1("    log('FA END files ok'", "    for h_ in ('hold_facts','hold_facts2'):\n        p_=SP+f'vp/{h_}.json'; json.dump([i for i in json.load(open(p_)) if i not in C],open(p_,'w'))\n    subprocess.run([sys.executable,'-u',HERE_+'/numbulk.py'])\n    log('FA END files ok'")
sub1('with TPX(60) as X', 'with TPX(110) as X')
HERE_ = os.path.dirname(os.path.abspath(__file__))
def free26():   # a script leaves the fact hold as soon as every correction stands in every language it has (before: only when the whole job ended)
    O_ = '/C/Users/goddu/eduorbex_safety_1217/live/lang/out2/'; import glob
    base = next((p for p in ('C:/Users/goddu/eduorbex_safety_1217/live/lang/out2/', os.path.expanduser('~/mb') + O_) if os.path.isdir(p)), None); assert base
    ok = lambda n: any(os.path.exists(f'tr/{d}/{n}') for d in ('facts_ok4', 'facts3_ok')); F = []
    for r, d in MC.items():
        L = [os.path.basename(f)[:-5] for f in glob.glob(base + r + '_??.json')]; good = bool(L)
        for n in L:
            en = json.load(open(base + n + '.json', encoding='utf-8'))['en']
            if not ok(n) or any((v and en.get(k, '').strip() != v.strip()) or (not v and re.search(r'\bKerala\b', en.get(k, ''))) for k, v in d.items()): good = False; break
        if good: F.append(r)
    n = 0
    for h in ('hold_facts', 'hold_facts2', 'hold_facts3'):
        p = f'vp/{h}.json'
        if not os.path.exists(p): continue
        H = json.load(open(p)); K = [i for i in H if i not in F]
        if len(K) != len(H): open(p + '.new', 'w').write(json.dumps(K)); os.replace(p + '.new', p); n += len(H) - len(K)
    return F, n
def freeloop():
    import time
    while True:
        time.sleep(150)
        try:
            F, n = free26()
            if n: print(time.strftime('%H:%M:%S'), 'FA released now', n, flush=True)
        except Exception as e: print('free26', type(e).__name__, str(e)[:80], flush=True)
if __name__ == '__main__':
    import threading; threading.Thread(target=freeloop, daemon=True).start(); exec(s)
