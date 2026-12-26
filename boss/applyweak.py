# 26 Dec (owner: finish all 988, weak ones in parallel). A weak script whose rewrite has 8+ from BOTH listeners is put in place:
# safety check -> fresh translation in 5 languages (the first translator, unchanged) -> swap in one step (old files kept in vp/weak2/old)
# -> the same checks every other script had: student check, meaning check, repair, numbers as words, voice mood marks.
# Only scripts of tr/weak.json. A rewrite with a new or lost number, a lost name or a written fact correction waits for reading.
import os, sys, re, json, time, threading, subprocess, shutil
sys.argv = ['x', 'all']
exec(open('tr/scr.py', encoding='utf-8').read().split("\nif __name__=='__main__':")[0])
groups_ = groups
exec(open('tr/trd.py', encoding='utf-8').read().split("if __name__=='__main__':")[0])
MAXW = 0; jl = lambda f: json.load(open(f, encoding='utf-8')); LIVEO = O; OLD = 'vp/weak2/old/'; STG = 'vp/weak2/stage/'
EMO = 'C:/my video/temp/claude/s/480250230144/scratchpad/emomap/out/'
for d_ in (OLD, STG): os.makedirs(d_, exist_ok=True)
APF = 'vp/weak2/applied.json'; AP = jl(APF) if os.path.exists(APF) else {}; ALK = threading.Lock()
READ = set('303b 319 283a 132 898 512a 933b 378 202 675b 526 121 139 446b 983c 704 635b 330 391 465 633 845b'.split())   # read by me on 26 Dec
def dump(o, f): json.dump(o, open(f + '.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(f + '.t', f)
VOC = set()
def guard(i, E, new, MCk):
    a, b = ' '.join(E.values()), ' '.join(new.values()); nu = lambda t: set(re.findall(r'\d+', t.replace(',', '')))
    cap = lambda t: {w for w in re.findall(r'(?<![.?!"\u201c] )(?<!^)\b[A-Z][A-Za-z\-]+', t)}
    if set(E) != set(new): return 'labels'
    if nu(a) != nu(b): return 'numbers ' + str(sorted(nu(a) ^ nu(b))[:6])
    x = [w for w in cap(b) if w.lower() not in a.lower() and w.lower() not in VOC]; y = [w for w in cap(a) if w.lower() not in b.lower() and w.lower() not in VOC]
    if x or y: return f'names new {x[:5]} lost {y[:5]}'
    if any(v for v in MCk.values()): return 'has a fact correction'
    return ''
def best_(v): return v['rounds'][str(v['passed'])]
def langs(i): sc = SC.get(i, 'ALL'); return [l for l in ('te', 'hi', 'ta', 'kn', 'ml') if sc == 'ALL' or LG[l][0].upper() == sc]
def swap(i, new, readers, was):
    global O
    for l in langs(i):
        n = f'{i}_{l}'
        if os.path.exists(LIVEO + n + '.json') and not os.path.exists(OLD + n + '.json'): shutil.copy(LIVEO + n + '.json', OLD + n + '.json')
        for d in ('fxok', 'fx', 'fhb', 'mn', 'sf', 'num'):
            p = f'tr/{d}/{n}.json'
            if os.path.exists(p): os.makedirs(OLD + d, exist_ok=True); os.replace(p, OLD + f'{d}/{n}.json')
        os.replace(STG + n + '.json', LIVEO + n + '.json')
    if os.path.exists(EMO + i + '.txt'): os.replace(EMO + i + '.txt', OLD + i + '_mood.txt')
    s = jl(f'tr/scr/{i}.json'); dump(s, OLD + i + '_scr.json'); g = groups_(new); s.update(groups=g, sentences=len(g), readers=readers); dump(s, f'tr/scr/{i}.json')
    if os.path.exists(f'n10/clips/{i}.json'): os.replace(f'n10/clips/{i}.json', OLD + i + '_clips.json')   # its picture texts belong to the old lines
    with ALK:
        dump([x for x in jl('tr/weak.json') if x != i], 'tr/weak.json'); AP[i] = dict(at=time.strftime('%F %T'), checked=False); dump(AP, APF)
    log(i, 'APPLIED languages', len(langs(i)))
rep = lambda n: os.path.exists(LIVEO + n + '.json') and jl(LIVEO + n + '.json').get('repaired')
def sub_(*a):
    try: log(a[0], 'rc', subprocess.run([sys.executable, '-u', *a], timeout=5400).returncode)
    except subprocess.TimeoutExpired: log(a[0], 'stopped after 90 minutes')
def chain(ids):   # same programs and order as smallfix.py
    names = [f'{i}_{l}' for i in ids for l in langs(i) if not os.path.exists(f'tr/fxok/{i}_{l}.json')]
    m = [i for i in ids if not os.path.exists(EMO + i + '.txt')]; t_ = threading.Thread(target=lambda: m and sub_('tr/emo.py', 'pilot', ','.join(m))); t_.start()
    for prog, folder in (('tr/fh2.py', 'fhb'), ('tr/mean.py', 'mn'), ('tr/stufix.py', 'sf')):
        t = [n for n in names if not rep(n) and not os.path.exists(f'tr/{folder}/{n}.json')]
        if t: log(folder, 'to do', len(t)); sub_(prog, 'pilot', ','.join(t))
    ap = [n for n in names if not rep(n) and os.path.exists(f'tr/sf/{n}.json')]
    if ap: sub_('tr/fhapply.py', 'run', ','.join(ap))
    if names: dump(ids, 'vp/applyweak_ids.json'); sub_('tr/fix100.py', 'vp/applyweak_ids.json', '40')
    t_.join(); sub_(os.path.dirname(os.path.abspath(__file__)) + '/numbulk.py')
    for i in ids:
        if all(os.path.exists(f'tr/fxok/{i}_{l}.json') for l in langs(i)) and os.path.exists(EMO + i + '.txt'):
            with ALK: AP[i]['checked'] = True; dump(AP, APF)
    log('CHAIN END checked', sum(v['checked'] for v in AP.values()), 'of', len(AP))
def trans(i):
    try:
        v = RES_[i]; z = best_(v); new = {k: x.strip() for k, x in z['en'].items()}
        if i in KER: new = {k: re.sub(r'\bKerala\b', 'Keralam', x) for k, x in new.items()}
        for l in langs(i):
            p = STG + f'{i}_{l}.json'
            if os.path.exists(p) and jl(p)['en'] != new: os.remove(p)
        with TPX(5) as x: list(x.map(lambda l: one((i, l, new)), langs(i)))
        if all(os.path.exists(STG + f'{i}_{l}.json') for l in langs(i)): swap(i, new, z['readers'], v)
        else: log(i, 'translation not complete yet')
    except SystemExit: pass
    except Exception as e: log(i, 'APPLY ERROR', type(e).__name__, str(e)[:120])
def chainloop():   # the last checks run beside the translation, not after the whole batch (26 Dec 14:40)
    time.sleep(20)
    while True:
        try:
            with ALK: left = [i for i, v in AP.items() if not v['checked']]
            if left: chain(left)
        except BaseException as e: log('chain', type(e).__name__, str(e)[:100])
        time.sleep(60)
def main():
    global O, RES_, KER, VOC
    sys.argv = ['x', 'all']; MCk = jl('vp/mc_weak.json') if os.path.exists('vp/mc_weak.json') else {}; KER = {i for i, d in MCk.items() if any(v is None for v in d.values())}
    for f in glob.glob(LIVEO + '*_te.json'):
        try: VOC |= set(re.findall(r'\b[a-z]{3,}\b', ' '.join(jl(f)['en'].values())))
        except Exception: pass
    NT = set(jl('vp/notouch26.json'))
    os.environ['ASKPRE'] = 'aw1_'   # new chat names: the old translation answers must not be reused
    S._refresh(True); threading.Thread(target=keeper, daemon=True).start(); O = STG; told = set(); t0 = time.time(); threading.Thread(target=chainloop, daemon=True).start()
    while time.time() - t0 < 3.6 * 3600:
        RES_ = jl('vp/weak2/result2.json') if os.path.exists('vp/weak2/result2.json') else {}; weak = set(jl('tr/weak.json')); go = []
        for i, v in RES_.items():
            if 'passed' not in v or i in AP or i not in weak: continue   # 26 Dec owner: weak scripts only
            why = '' if i in READ else guard(i, jl(LIVEO + f'{i}_te.json')['en'], best_(v)['en'], MCk.get(i, {}))
            if why:
                if i not in told: told.add(i); log(i, 'WAITS FOR READING:', why)
            else: go.append(i)
        go.sort(key=lambda i: i not in weak); go = [i for i in go if i in weak] or go[:16]   # weak scripts first; then rewrites of other scripts below 8 that have no voice, clips or fact correction
        if go: log('to apply', len(go), go); 
        with TPX(16) as x: list(x.map(trans, go))
        time.sleep(90)
if __name__ == '__main__': main()
