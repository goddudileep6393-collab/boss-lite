import glob
# English improvement (owner 26 Dec), no web search needed: every weak script, then every ready script below 8.
# Each script runs on its own: rewrite -> the same two listeners -> next round from the best version so far (up to 4 rounds).
# REPORT ONLY: vp/weak2/result2.json. No script, translation or list is changed. Resumable.
import os, sys, re, json, time, threading
sys.argv = ['x', 'pilot', 'none']
exec(open('tr/scr.py', encoding='utf-8').read().split("\nif __name__=='__main__':")[0])
MAXW = 0; j_ = lambda f: json.load(open(f, encoding='utf-8'))
os.makedirs('vp/weak2', exist_ok=True); RESF = 'vp/weak2/result2.json'; RES = j_(RESF) if os.path.exists(RESF) else {}; RLK = threading.Lock()
RULES = '''They HEAR it once, in their own language, and cannot go back.
- One idea per sentence. Short, plain, spoken words.
- A hard name or term: say in a few simple words what it is the first time, or leave it out if the exam does not need it.
- Tell every step once, in the order it happens. No side remarks that break the thread.
- When the film moves to a new person, place, time or idea, say why in a few words.
- Keep every important fact, number, year and name an exam could ask. Add NO new fact and change NO fact.'''
FULL = '''TEXT ONLY, no image or video.
You are rewriting the English narration of a short explainer film for Indian students preparing for government exams. ''' + RULES + '''
Listeners complained about these places:
{complaints}

Give back EVERY line below with the same label, in the same order, one per line:  LABEL | new text
Never skip or merge a label; a line may be shortened or may carry the next step of the story. Then write DONE.

{rows}'''
LIGHT = '''TEXT ONLY, no image or video.
This English narration of a short explainer film for Indian students preparing for government exams is almost good. ''' + RULES + '''
Two listeners complained ONLY about these places (S = sentence number shown at the start of the lines):
{complaints}

Repair only these places, and a neighbour line where the repair needs it. Leave every other line exactly as it is.
Give back ONLY the lines you change, one per line:  LABEL | new text
Use only labels from the list, never a new one. Then write DONE.

{rows}'''
LRX = r'(?m)^\W*(HOOK|M\d+[a-z]?)\W*\|\s*(?:S\d+\s*\|\s*)?(.+?)\s*$'
dig = lambda x: set(re.findall(r'\d+', x.replace(',', '')))
def note_(*a): print(time.strftime('%T'), *a, flush=True)
def listen(i, tag, E):
    G = groups(E); b = LV + f'hero/bak/{i}.json'; tp = j_(b).get('topic', '') if os.path.exists(b) else ''
    p = Q1.replace('{topic}', tp or '(not given)').replace('{rows}', '\n'.join(f'S{n+1}: ' + ' '.join(E[k] for k in g) for n, g in enumerate(G)))
    fin = lambda t: 'DONE' in (t or '')[-300:] and 'FILM' in (t or '')
    with TPX(2) as x: A = list(x.map(lambda q: ask(q, p, fin), [f'{tag}a_{i}', f'{tag}b_{i}']))
    out = []
    for a in A:
        m = re.search(r'(?m)^\W*FILM\W*\|\W*(\d+(?:\.\d+)?)[^|\n]*\|\s*(.*)$', a or '')
        if not m: return None
        P = [[int(x), min(int(y or x), len(G)), t, w.strip(), h.strip()] for x, y, t, w, h in re.findall(r'(?m)^\W*S\s*(\d+)(?:\s*[-–]\s*S?\s*(\d+))?\W*\|\W*(NAME|JUMP|REPEAT|PILE|ODD)\W*\|\s*([^|\n]*)\|?\s*(.*)$', a)]
        if not P and 'NONE' not in a: return None
        out.append({'score': float(m[1]), 'weak': m[2].strip(), 'problems': P})
    return out
def improve(i, rnd, E, rs):
    light = min(r['score'] for r in rs) >= 7; G = groups(E); at = {k: n + 1 for n, g in enumerate(G) for k in g}
    comp = [('- S%d-S%d %s: %s -> %s' % (x, y, t, w, h)) for r in rs for x, y, t, w, h in r['problems'][:10]]
    if not light: comp = ['- Overall: ' + r['weak'] for r in rs] + comp
    p = (LIGHT if light else FULL).replace('{complaints}', '\n'.join(comp)).replace('{rows}', '\n'.join(f'{k} | ' + (f'S{at[k]} | ' if light else '') + v.strip() for k, v in E.items()))
    get_ = lambda t: {k: v.strip(' *') for k, v in re.findall(LRX, t or '')}
    def ok(t):
        g_ = get_(t)
        if 'DONE' not in (t or '')[-300:] or not g_ or not set(g_) <= set(E) or (not light and set(g_) != set(E)): return False
        return not dig(' '.join(g_.values())) - dig(' '.join(E.values()))
    t = ask(f'{"w3l" if light else "w2"}_{rnd}_{i}' if light or rnd == 1 else f'w3f_{rnd}_{i}', p, ok, 4)
    return {**E, **{k: v + ' ' for k, v in get_(t).items()}} if ok(t) else None
WKS26 = set(j_('tr/weak.json'))
def full_(i):
    try:
        with RLK: Z = RES.setdefault(i, {'rounds': {}})
        E0 = j_(O + f'{i}_te.json')['en']; best = (E0, j_(f'tr/scr/{i}.json')['readers'])
        val = lambda rs: (min(r['score'] for r in rs), sum(r['score'] for r in rs), -sum(len(r['problems']) for r in rs))
        for rnd in ((1, 2, 3, 4, 8, 9, 10, 11) if i in WKS26 else (1, 2, 3, 4)):   # weak scripts get 8 tries
            z = Z['rounds'].get(str(rnd))
            if not z:
                new = improve(i, rnd, *best)
                if not new: note_(i, 'round', rnd, 'no usable rewrite'); return
                rs = listen(i, f'w3s{rnd}', new)
                if not rs: note_(i, 'round', rnd, 'no score'); return
                z = {'en': new, 'readers': rs, 'scores': [r['score'] for r in rs]}
                with RLK: Z['rounds'][str(rnd)] = z; json.dump(RES, open(RESF + '.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(RESF + '.t', RESF)
                note_(i, 'round', rnd, 'scores', z['scores'])
            if val(z['readers']) > val(best[1]): best = (z['en'], z['readers'])
            if val(best[1])[0] >= 8: Z['passed'] = rnd; return
    except SystemExit: pass
    except Exception as e: note_(i, 'ERROR', type(e).__name__, str(e)[:120])
# 26 Dec: a rewrite that lost (or invented) a number or a name gets it back, and is heard again by both listeners
READ26 = set('303b 319 283a 132 898 512a 933b 378 202 675b 526 121 139 446b 704'.split())   # read by hand, fine as they are
VOC26 = set()
def diff26(E, N):
    a, b = ' '.join(E.values()), ' '.join(N.values()); nu = lambda t: set(re.findall(r'\d+', t.replace(',', '')))
    cap = lambda t: {w for w in re.findall(r'(?<![.?!"\u201c] )(?<!^)\b[A-Z][A-Za-z\-]+', t)}
    f = lambda x, y: sorted(w for w in cap(x) if w.lower() not in y.lower() and w.lower() not in VOC26)
    return sorted(nu(a) - nu(b)) + f(a, b), sorted(nu(b) - nu(a)) + f(b, a)
REST26 = """A reviewer rewrote an Indian competitive-exam story script. The rewrite is good, but some facts got lost or were added. Fix ONLY that.
MISSING from the rewrite (they are in the old script and must be back, with the same fact as in the old script): {lost}
NOT in the old script (take them out, or go back to the old wording): {extra}
Change as few lines as you can. Every sentence must stay simple, natural spoken English that connects with the lines before and after it. Keep each line about as long as it is now. No new facts, no new names, no new numbers.
Lines: LABEL | OLD TEXT | REWRITE
{rows}
Answer only the lines you change, one per line, as: LABEL | new text
Write DONE on the last line."""
def restore26(i):
    try:
        Z = RES[i]; E0 = j_(O + f'{i}_te.json')['en']
        for t_ in (5, 6, 7):
            cur = Z['rounds'][str(Z['passed'])]['en']; lost, extra = diff26(E0, cur)
            if set(E0) != set(cur) or not (lost or extra): return
            get_ = lambda t: {k: v.strip(' *') for k, v in re.findall(LRX, t or '')}
            def ok(t):
                g_ = get_(t)
                if 'DONE' not in (t or '')[-300:] or not g_ or not set(g_) <= set(E0) or len(g_) > 25: return False
                l2, e2 = diff26(E0, {**cur, **{k: v + ' ' for k, v in g_.items()}}); return len(l2) + len(e2) < len(lost) + len(extra)
            t = ask(f'rs26_{t_}_{i}', REST26.replace('{lost}', ', '.join(lost) or 'none').replace('{extra}', ', '.join(extra) or 'none').replace('{rows}', '\n'.join(f'{k} | {E0[k].strip()} | {cur[k].strip()}' for k in E0)), ok, 3)
            if not ok(t): note_(i, 'facts not put back', lost[:6], extra[:6]); return
            new = {**cur, **{k: v + ' ' for k, v in get_(t).items()}}; rs = listen(i, f'rs26s{t_}', new)
            if not rs: note_(i, 'facts back, no score'); return
            z = {'en': new, 'readers': rs, 'scores': [r['score'] for r in rs]}; note_(i, 'facts put back, scores', z['scores'], 'left', *diff26(E0, new))
            with RLK:
                Z['rounds'][str(t_)] = z
                if min(z['scores']) >= 8: Z['passed'] = t_
                json.dump(RES, open(RESF + '.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(RESF + '.t', RESF)
            if min(z['scores']) < 8: return
    except SystemExit: pass
    except Exception as e: note_(i, 'RESTORE ERROR', type(e).__name__, str(e)[:120])
low = lambda i: min(r['score'] for r in j_(f'tr/scr/{i}.json')['readers'])
has = {f[:-5] for f in os.listdir('tr/scr') if f.endswith('.json')}
weakset = [i for i in j_('tr/weak.json') if i in has and os.path.exists(O + f'{i}_te.json') and low(i) < 8]
lows = [i for i in sorted(has - set(j_('tr/weak.json'))) if os.path.exists(O + f'{i}_te.json') and low(i) < 8 and i not in ('006b',)]
work_ = sorted(weakset, key=lambda i: -low(i)) + lows
note_('weak', len(weakset), 'others below 8', len(lows))
S._refresh(True); threading.Thread(target=keeper, daemon=True).start()
for pass_ in range(1, 9):   # a script stopped by a Drive refusal or an unusable answer is tried again
    todo_ = [i for i in work_ if 'passed' not in RES.get(i, {}) and len([r for r in RES.get(i, {}).get('rounds', {}) if int(r) not in (5, 6, 7)]) < (8 if i in WKS26 else 4)]
    if not VOC26:
        for f_ in glob.glob(O + '*_te.json'):
            try: VOC26 |= set(re.findall(r'\b[a-z]{3,}\b', ' '.join(j_(f_)['en'].values())))
            except Exception: pass
    WK26 = set(j_('tr/weak.json')); NT26 = set(j_('vp/notouch26.json')); fix_ = [i for i, v in RES.items() if (i in WK26 or i not in NT26) and 'passed' in v and i not in READ26 and '7' not in v['rounds'] and any(diff26(j_(O + f'{i}_te.json')['en'], v['rounds'][str(v['passed'])]['en']))]
    rx_ = TPX(60); rf_ = [rx_.submit(restore26, i) for i in fix_]; note_('facts to put back', len(fix_), fix_[:40])
    if not todo_ and not fix_: break
    note_('pass', pass_, 'to do', len(todo_))
    with TPX(260) as x: list(x.map(full_, todo_))
    [q_.result() for q_ in rf_]
    with RLK: json.dump(RES, open(RESF + '.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(RESF + '.t', RESF)
    time.sleep(60)
note_('WEAK2 END | reached 8 from both', sum('passed' in v for v in RES.values()), 'of', len(work_))
