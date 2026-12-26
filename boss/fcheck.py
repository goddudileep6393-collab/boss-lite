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
    if t and kk.startswith('fc2_d_'):
        if seen(t): BL.pop(a, None)
        elif BLINDW.search(t) or 'brows' in t.lower():
            if a not in BL: say('web limited: account', a, '| limited now', len(BL) + 1)
            BL[a] = time.time()
    return t
def pick(avoid=()): return _pick(list(avoid) + [a for a, t in list(BL.items()) if time.time() - t < 2700])
_ask = ask
def ask(k, p, ok, tries=3): return _ask('fc2_' + k, p, ok, tries)
STORY = ("\n\nThese statements come from story films. What a made-up ordinary person does, says or feels, and the weather or lamp "
         "in a picture, is the story and not a fact to check.")
O_ = O
# 26 Dec: ONLY the disputed lines (vp/disputed.json), not every sentence of every held script
os.makedirs('vp/fcheck2', exist_ok=True)
J_ = lambda f: json.load(open(f, encoding='utf-8'))
D = {}
for i, k, why in J_('vp/disputed.json'): D.setdefault(i, []).append((k, why))
held = sorted(D, key=lambda i: len(D[i]))
def one_(i):
    f = f'vp/fcheck2/{i}.json'
    if os.path.exists(f): return
    try:
        E = J_(O + f'{i}_te.json')['en']; ks = list(E); rows = [(k, w) for k, w in D[i] if k in E]
        h = LV + f'hero/bak/{i}.json'; q = J_(h).get('question', '') if os.path.exists(h) else ''
        C = [E[k].strip() + (f'  (the line before it: "{E[ks[ks.index(k)-1]].strip()[-160:]}")' if ks.index(k) else '') for k, w in rows]
        R = websure(f'd_{i}', (q or 'an Indian competitive exam topic') + STORY, C)
        out = [dict(label=k, why_held=w, state=s, text=t, sources=src_) for (k, w), (s, t, src_) in zip(rows, R)]
        cnt = {s: sum(x['state'] == s for x in out) for s in ('OK', 'CORRECTED', 'UNCONFIRMED')}
        json.dump(dict(id=i, facts=out, count=cnt, at=time.strftime('%F %T')), open(f + '.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(f + '.t', f)
        say(i, 'lines', len(out), cnt)
    except SystemExit: pass
    except Exception as e: say(i, 'ERROR', type(e).__name__, str(e)[:150])
say('held scripts to re-check', len(held))
S._refresh(True); threading.Thread(target=keeper, daemon=True).start()
with _TP(8) as x: list(x.map(one_, held))
say('FCHECK END', len([i for i in held if os.path.exists(f'vp/fcheck2/{i}.json')]), 'of', len(held))
