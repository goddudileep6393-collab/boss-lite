# 27 Dec: brings every script that is not weak to "passed": repairs in place -> hard sentences (fix100) -> right line (swapfix) -> last check (fxfinal)
# -> numbers as words -> voice mood marks. Found missing on 27 Dec: no program ran swapfix and fxfinal for scripts outside the first batches.
import os, sys, json, glob, time, subprocess
H = os.path.dirname(os.path.abspath(__file__)); O = 'C:/Users/goddu/eduorbex_safety_1217/live/lang/out2/'; EM = 'C:/my video/temp/claude/s/480250230144/scratchpad/emomap/out/'
O = os.path.expanduser('~') + '/mb/' + O.replace('C:', 'C') if os.name != 'nt' else O; EM = os.path.expanduser('~') + '/mb/' + EM.replace('C:', 'C') if os.name != 'nt' else EM
say = lambda *a: print(time.strftime('%T'), *a, flush=True); J = lambda p: json.load(open(p, encoding='utf-8')); X = os.path.exists
def step(m, N):
    if not N: return
    say(m, len(N)); t = time.time()
    try: rc = subprocess.run([sys.executable, '-u', H + '/lw_step.py', m, ','.join(N)], timeout=3600, env=NEWQ).returncode
    except subprocess.TimeoutExpired: rc = 'over an hour'
    say(m, 'rc', rc, 'min', round((time.time() - t) / 60, 1))
NEWQ = {**os.environ, 'ASKPRE': 'lw3_'}   # own chat names: the check programs would take the saved answer of an OLDER text otherwise
def once():   # 27 Dec: checks that the version before this one may have made from saved answers of an older text are put aside, its line changes are taken back
    if X('tr/lw3.done') or not os.path.isdir('tr/stale_bk'): return
    B = os.path.join(os.path.dirname(O.rstrip('/')), 'orig_before_repair') + '/'; c = 0
    for n in sorted({os.path.basename(p)[:-5] for p in glob.glob('tr/stale_bk/*/*.json')}):
        for d in 'fhb mn sf fx fxs fxok'.split():
            p = f'tr/{d}/{n}.json'
            if X(p): os.makedirs('tr/stale_bk2/' + d, exist_ok=True); os.replace(p, f'tr/stale_bk2/{d}/{n}.json')
        D = J(O + n + '.json')
        if (D.get('repaired') or {}).get('by') == 'lw_step': D.pop('repaired')
        if X(B + n + '.json') and os.path.getmtime(B + n + '.json') > time.time() - 6 * 3600:
            Z = J(B + n + '.json')
            for k in D['tr']:
                if k in Z['tr'] and Z['en'].get(k) == D['en'][k] and Z['tr'][k] != D['tr'][k]: D['tr'][k] = Z['tr'][k]; c += 1
        json.dump(D, open(O + n + '.json.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(O + n + '.json.t', O + n + '.json')
    open('tr/lw3.done', 'w').write(time.strftime('%F %T')); say('put aside, lines taken back', c)
def names():
    W = set(J('tr/weak.json')); return sorted(n for n in (os.path.basename(p)[:-5] for p in glob.glob(O + '*.json')) if n.count('_') == 1 and n.split('_')[0] not in W and n.split('_')[1] in ('te', 'hi', 'ta', 'kn', 'ml') and X(f"tr/scr/{n.split('_')[0]}.json"))
rep = lambda n: bool(J(O + n + '.json').get('repaired'))
def busy_():   # a step started by the version before this one is allowed to finish
    for p in glob.glob('/proc/[0-9]*/cmdline'):
        try:
            if any(x in c for c in [open(p, 'rb').read()] for x in (b'lw_step.py', b'fh2.py', b'tr/mean.py', b'stufix.py')): return True
        except OSError: pass
    return False
def tool(p, folder, N):
    N = [n for n in N if not X(f'tr/{folder}/{n}.json')]
    if not N: return
    say(folder, 'to do', len(N))
    try: say(p, 'rc', subprocess.run([sys.executable, '-u', p, 'pilot', ','.join(N)], timeout=3600, env=NEWQ).returncode)
    except subprocess.TimeoutExpired: say(p, 'over an hour')
# 29 Dec 00:15: OFF. The languages now pass lang28 -> final28 -> choose28 and the owner's agent; after a boss change-over this program rewrote lines of scripts that had already passed (006b, 014, 023b, 028, 030b).
while True: say('LASTWORD off: the languages are passed by lang28/final28/choose28'); time.sleep(1800)
while busy_(): time.sleep(20)
once()
while True:
    try:
        N = names(); L = [n for n in N if not X(f'tr/fxok/{n}.json')]; say('names', len(N), 'not passed', len(L))
        step('apply', [n for n in N if not rep(n) or J(O + n + '.json')['repaired'].get('by') == 'lw_step']); M = [n for n in N if not rep(n)]
        for p_, d_ in (('tr/fh2.py', 'fhb'), ('tr/mean.py', 'mn'), ('tr/stufix.py', 'sf')): tool(p_, d_, M)
        step('apply', M); L = [n for n in names() if not X(f'tr/fxok/{n}.json')]; L = [n for n in L if rep(n) and X(f'tr/sf/{n}.json')]
        step('fix', [n for n in L if not X(f'tr/fx/{n}.json')])
        step('swap', [n for n in L if X(f'tr/fx/{n}.json') and not X(f'tr/fxs/{n}.json')])
        step('final', [n for n in L if X(f'tr/fxs/{n}.json')])
        I = sorted({n.split('_')[0] for n in N}); mp = subprocess.Popen([sys.executable, '-u', H + '/lw_step.py', 'mood', ','.join(I)])
        try: subprocess.run([sys.executable, '-u', H + '/numbulk.py'], timeout=3600)
        except subprocess.TimeoutExpired: say('numbers over an hour')
        mp.wait(3600); N = names(); say('LASTWORD ROUND END not passed', sum(not X(f'tr/fxok/{n}.json') for n in N), 'no mood', sum(not X(EM + i + '.txt') for i in I))
    except Exception as e: say('LASTWORD', type(e).__name__, str(e)[:150])
    time.sleep(420)
