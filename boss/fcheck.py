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
    if t and kk.startswith('fc1_w_'):
        if seen(t): BL.pop(a, None)
        elif 'brows' in t.lower():
            if a not in BL: say('web limited: account', a, '| limited now', len(BL) + 1)
            BL[a] = time.time()
    return t
def pick(avoid=()): return _pick(list(avoid) + [a for a, t in list(BL.items()) if time.time() - t < 2700])
_ask = ask
def ask(k, p, ok, tries=3): return _ask('fc1_' + k, p, ok, tries)
STORY = ("\n\nThese statements come from story films. What a made-up ordinary person does, says or feels, and the weather or lamp "
         "in a picture, is the story and not a fact to check.")
O_ = O
def sentences(E):
    g, c = [], []
    for k in E:
        c.append(k)
        if re.search(r"[.?!…][\"”’')]*\s*$", E[k]): g.append(c); c = []
    return g + ([c] if c else [])
PICK = ("TEXT ONLY, no image or video.\nBelow are the numbered sentences of an explainer film for exam students. List the numbers of the sentences "
        "that state something about the real world that could be true or false (a name, number, date, place, law, science, history, how something works). "
        "Leave out pure story: what a made-up person does or feels, scene painting, questions.\nAnswer with one line only:  FACTS: 1, 2, 3\nThen the word DONE.\n\n{rows}")
os.makedirs('vp/fcheck', exist_ok=True)
J_ = lambda f: json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []
held = sorted(set().union(*[set(J_(f'vp/{n}.json')) for n in ('hold_facts', 'hold_facts2', 'hold_facts3', 'hold_facts_wait')]))
W_ = set(J_('tr/weak.json'))
held = [i for i in held if i not in W_ and os.path.exists(O + f'{i}_te.json')]   # weak ones are rewritten first
def one_(i):
    f = f'vp/fcheck/{i}.json'
    if os.path.exists(f): return
    try:
        E = J_(O + f'{i}_te.json')['en']; G = sentences(E); S_ = [' '.join(E[k].strip() for k in g) for g in G]
        h = LV + f'hero/bak/{i}.json'; q = J_(h).get('question', '') if os.path.exists(h) else ''
        a = ask(f'pick_{i}', PICK.replace('{rows}', '\n'.join(f'{n+1}. {s}' for n, s in enumerate(S_))), lambda x: DN(x) and re.search(r'FACTS\W*\d', x))
        idx = sorted({int(x) - 1 for x in re.findall(r'\d+', re.search(r'FACTS\W*([\d,\s\-]+)', a)[1]) if 0 < int(x) <= len(S_)}) if a else []
        if not idx: say(i, 'no list of facts'); return
        C = [S_[n] + (f'  (the sentence before it: "{S_[n-1][-160:]}")' if n else '') for n in idx]
        R = websure(f'w_{i}', (q or 'an Indian competitive exam topic') + STORY, C)
        out = [dict(labels=G[n], state=s, text=t, sources=src_) for n, (s, t, src_) in zip(idx, R)]
        cnt = {s: sum(x['state'] == s for x in out) for s in ('OK', 'CORRECTED', 'UNCONFIRMED')}
        json.dump(dict(id=i, facts=out, count=cnt, at=time.strftime('%F %T')), open(f + '.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(f + '.t', f)
        say(i, 'facts', len(out), cnt)
    except SystemExit: pass
    except Exception as e: say(i, 'ERROR', type(e).__name__, str(e)[:150])
say('held scripts to re-check', len(held))
S._refresh(True); threading.Thread(target=keeper, daemon=True).start()
with _TP(8) as x: list(x.map(one_, held))
say('FCHECK END', len([i for i in held if os.path.exists(f'vp/fcheck/{i}.json')]), 'of', len(held))
