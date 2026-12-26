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
if __name__ == '__main__': exec(s)
