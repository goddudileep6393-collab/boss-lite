# Weak scripts (owner 26 Dec): Meta rewrites the English, the same two listeners score it, up to 3 rounds. Uses the idle text workers,
# needs no web search. REPORT ONLY: results in vp/weak2/result.json; no script, translation or list is changed. Resumable.
import os, sys, re, json, time, threading
J_ = lambda f: json.load(open(f, encoding='utf-8'))
sys.argv = ['x', 'pilot', 'none']
exec(open('tr/scr.py', encoding='utf-8').read().split("\nif __name__=='__main__':")[0])
MAXW = 0; O0, _ask = O, ask
RD = 'vp/weak2/'; os.makedirs(RD, exist_ok=True); RF = RD + 'result.json'
R = J_(RF) if os.path.exists(RF) else {}; LK_ = threading.Lock()
def save():
    with LK_: json.dump(R, open(RF + '.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(RF + '.t', RF)
WPROMPT = '''TEXT ONLY, no image or video.
You are rewriting the English narration of a short explainer film for Indian students preparing for government exams. They HEAR it once, in their own language, and cannot go back.
Rewrite so that it is very easy to follow:
- One idea per sentence. Short, plain, spoken words.
- A hard name or term: say in a few simple words what it is the first time, or leave the name out if the exam does not need it.
- Tell every step once, in the order it happens. Remove repeated steps and side remarks that break the thread.
- When the film moves to a new person, place, time or idea, say why in a few words.
- Keep every important fact, number, year and name an exam could ask. Add NO new fact and change NO fact.
Listeners complained about these places:
{complaints}

Give back EVERY line below with the same label, in the same order, one per line:  LABEL | new text
Never skip or merge a label; a line may be shortened or may carry the next step of the story. Then write DONE.

{rows}'''
def nums(x): return set(re.findall(r'\d+', x.replace(',', '')))
def score(d, i, tag):
    g = globals(); g['O'] = d; g['SC'] = d + 'scr_'; g['ask'] = lambda k, p, ok, *a: _ask(tag + k, p, ok, *a)
    rone(i)
def rewrite(i, rnd, E, rs):
    comp = []
    for r in rs:
        comp.append('- Overall: ' + r['weak']); comp += [f'- {t}: {w} -> {h}' for x, y, t, w, h in r['problems'][:10]]
    p = WPROMPT.replace('{complaints}', '\n'.join(comp)).replace('{rows}', '\n'.join(f'{k} | {v.strip()}' for k, v in E.items()))
    def ok(t):
        got = dict(re.findall(r'(?m)^\W*(HOOK|M\d+\w?)\W*\|\s*(.+?)\s*$', t or ''))
        return 'DONE' in (t or '')[-300:] and set(E) <= set(got) and not (nums(' '.join(got[k] for k in E)) - nums(' '.join(E.values())))
    a = _ask(f'w2_{rnd}_{i}', p, ok)
    if not ok(a): return None
    got = dict(re.findall(r'(?m)^\W*(HOOK|M\d+\w?)\W*\|\s*(.+?)\s*$', a))
    return {k: got[k].strip(' *') + ' ' for k in E}
weak = J_('tr/weak.json')
def first_(i):
    f = f'tr/scr/{i}.json'
    return J_(f)['readers'] if os.path.exists(f) else []
wk_ids = sorted([i for i in weak if first_(i) and os.path.exists(O0 + f'{i}_te.json') and min(r['score'] for r in first_(i)) < 8], key=lambda i: -sum(r['score'] for r in first_(i)))
say = lambda *a: print(time.strftime('%T'), *a, flush=True)
say('weak scripts to rewrite', len(wk_ids))
S._refresh(True); threading.Thread(target=keeper, daemon=True).start()
for rnd in (1, 2, 3):
    todo = [i for i in wk_ids if str(rnd) not in R.get(i, {}) and not R.get(i, {}).get('passed') and (rnd == 1 or str(rnd - 1) in R.get(i, {}))]
    d = RD + f'r{rnd}/'; os.makedirs(d, exist_ok=True)
    def one_(i):
        try:
            prev = R.get(i, {}).get(str(rnd - 1))
            E = prev['en'] if prev else J_(O0 + f'{i}_te.json')['en']
            new = rewrite(i, rnd, E, prev['readers'] if prev else first_(i))
            if new is None: say(i, 'round', rnd, 'no usable rewrite'); return
            json.dump({'en': new}, open(d + f'{i}_te.json', 'w', encoding='utf-8'), ensure_ascii=False)
            return i, new
        except SystemExit: return
        except Exception as e: say(i, 'ERROR', type(e).__name__, str(e)[:100])
    say('round', rnd, 'rewriting', len(todo))
    with TPX(12) as x: made = [m for m in x.map(one_, todo) if m]
    def two(m):
        i, new = m
        try:
            score(d, i, f'w2s{rnd}_'); f = d + f'scr_{i}.json'
            if not os.path.exists(f): return
            rs = J_(f)['readers']; s = [r['score'] for r in rs]
            R.setdefault(i, {})[str(rnd)] = dict(en=new, readers=rs, scores=s)
            if min(s) >= 8: R[i]['passed'] = rnd
            save(); say(i, 'round', rnd, 'scores', s)
        except SystemExit: pass
        except Exception as e: say(i, 'ERROR', type(e).__name__, str(e)[:100])
    with TPX(12) as x: list(x.map(two, made))
    say('round', rnd, 'end | passed 8+', sum(bool(v.get('passed')) for v in R.values()), 'of', len(wk_ids))
say('WEAK2 END')
