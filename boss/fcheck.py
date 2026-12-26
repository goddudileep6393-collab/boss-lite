# Fact re-check of every script held for a fact question (owner 26 Dec). Web search only, two accounts per fact, and the
# owner's rule: a reply from an account with limited / no web search does not count, the same facts go to another account.
# REPORT ONLY: results in vp/fcheck/<id>.json. It releases nothing and changes no script text. Resumable.
import os, sys, re, json, threading, time
src = open('n10/new10.py', encoding='utf-8').read().split("\ndef script(t):")[0]
exec(src)                                     # trd (ask), BLINDW, seen(), websure(), prompts
# owner's rule: an account that answers "browsing limited" gets no web check for 45 minutes; the facts go to another one
BL = {}
_wait, _pick = wait, pick
def wait(kk, a, lim):
    t = _wait(kk, a, lim)
    if t and kk.startswith('fc3_p'):
        if seen(t): BL.pop(a, None)
        elif BLINDW.search(t) or 'brows' in t.lower():
            if a not in BL: say('web limited: account', a, '| limited now', len(BL) + 1)
            BL[a] = time.time()
    return t
def pick(avoid=()): return _pick(list(avoid) + [a for a, t in list(BL.items()) if time.time() - t < 2700])
_ask = ask
def ask(k, p, ok, tries=3): return _ask('fc3_' + k, p, ok, 15 if '_j_' not in k else tries)   # a limited account answers fast: up to 15 accounts per question
STORY = ("\n\nThese statements come from story films. What a made-up ordinary person does, says or feels, and the weather or lamp "
         "in a picture, is the story and not a fact to check.")
O_ = O
# 26 Dec: ONLY the disputed lines (vp/disputed.json), not every sentence of every held script
os.makedirs('vp/fcheck2', exist_ok=True)
J_ = lambda f: json.load(open(f, encoding='utf-8'))
D = {}
for i, k, why in J_('vp/disputed.json'): D.setdefault(i, []).append((k, why))
os.makedirs('vp/fcheck4', exist_ok=True)
L_ = [(i, k, w) for i in sorted(D) for k, w in D[i]]
def claim(i, k):
    E = J_(O + f'{i}_te.json')['en']; ks = list(E); n = ks.index(k); h = LV + f'hero/bak/{i}.json'
    q = J_(h).get('question', '') if os.path.exists(h) else ''
    return E[k].strip() + f'  (film topic: {q[:120]}; the lines around it: "{" ".join(E[x].strip() for x in ks[max(0, n-2):n+2])[:300]}")'
def pool(n):
    f = f'vp/fcheck4/{n}.json'
    if os.path.exists(f): return
    try:
        Z = [z for z in L_[n*8:n*8+8] if z[1] in J_(O + f'{z[0]}_te.json')['en']]
        R = websure(f'q{n}', 'several exam topics; each statement names its own film topic' + STORY, [claim(i, k) for i, k, w in Z])
        if any(not r[2] for r in R): say('pool', n, 'some lines have no browsing answer yet'); return
        json.dump([dict(id=i, label=k, why_held=w, state=r[0], text=r[1], sources=r[2]) for (i, k, w), r in zip(Z, R)], open(f + '.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(f + '.t', f)
        say('pool', n, {s: sum(r[0] == s for r in R) for s in ('OK', 'CORRECTED', 'UNCONFIRMED')})
    except SystemExit: pass
    except Exception as e: say('pool', n, 'ERROR', type(e).__name__, str(e)[:150])
if not L_: say('FCHECK END nothing left to check'); os._exit(0)
N_ = (len(L_) + 7) // 8; say('disputed lines', len(L_), 'pools', N_)
S._refresh(True); threading.Thread(target=keeper, daemon=True).start()
for turn in range(4):      # browsing limits lift with time: what is left is asked again
    with _TP(N_) as x: list(x.map(pool, range(N_)))
    left = [n for n in range(N_) if not os.path.exists(f'vp/fcheck4/{n}.json')]
    say('turn', turn + 1, 'pools left', len(left))
    if not left: break
    time.sleep(1800)
say('FCHECK END')
