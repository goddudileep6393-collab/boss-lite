# 27 Dec: weak scripts by SMALL repairs, no whole rewrites (owner 26 Dec). Two listeners hear the script as it is now. 8+ from both -> it leaves the weak list
# and lastword.py gives it the last checks. Below 8 -> at most 14 lines are improved at the places both named; the result is a SUGGESTION (tr/weak27.json), read before use.
import os, sys, re, json, time, threading, hashlib
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/weak2.py', encoding='utf-8').read().split('\nWKS26 = ')[0])
STOPF = SP + 'tr/STOP_WEAK27'; RF = 'tr/weak27.json'; WR = j_(RF) if os.path.exists(RF) else {}; K = threading.Lock()
def keep_(i, d):
    with K: WR[i] = d; json.dump(WR, open(RF + '.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(RF + '.t', RF)
def ctl():
    z = S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false", pageSize=1, fields='files(id)'))['files']; return json.loads(S.d.files().get_media(fileId=z[0]['id']).execute()) if z else {}
names_ = lambda t: {w for w in re.findall(r'(?<![.?!"\u201c] )(?<!^)\b[A-Z][A-Za-z\-]+', t)}
SMALL = LIGHT.replace('Repair only these places, and a neighbour line where the repair needs it.', 'Change at most 14 lines in all: the places where a listener is really lost. Say who, where, when or why in plain words, or join the line to the one before. Keep the film a story: no headings, no "First", "Next", "Remember", "Pause", "Group one", no repeated labels. Keep every name, number, year, article and term of the lines you change.')
assert 'at most 14 lines' in SMALL
def improve_(i, h, rnd, E, rs):
    G = groups(E); at = {k: n + 1 for n, g in enumerate(G) for k in g}
    comp = [f'- S{x}-S{y} {t}: {w} -> {x_}' for r in rs for x, y, t, w, x_ in r['problems'][:8]] or ['- Overall: ' + r['weak'] for r in rs]
    p = SMALL.replace('{complaints}', '\n'.join(comp)).replace('{rows}', '\n'.join(f'{k} | S{at[k]} | {v.strip()}' for k, v in E.items()))
    get_ = lambda t: {k: v.strip(' *') for k, v in re.findall(LRX, t or '')}
    def ok(t):
        g_ = get_(t); a = ' '.join(E[k] for k in g_ if k in E); b = ' '.join(g_.values())
        return 'DONE' in (t or '')[-300:] and bool(g_) and set(g_) <= set(E) and len(g_) <= 16 and not dig(b) - dig(' '.join(E.values())) and not dig(a) - dig(b) and not [w for w in names_(a) if w.lower() not in b.lower()]
    t = ask(f'w7r{rnd}_{i}_{h}', p, ok, 4); return {k: v for k, v in get_(t).items() if v != E[k].strip()} if ok(t) else None
def go(i):
    try:
        E = {k: v for k, v in j_(O + f'{i}_te.json')['en'].items()}; h = hashlib.md5(' '.join(v.strip() for v in E.values()).encode()).hexdigest()[:6]
        if WR.get(i, {}).get('h') == h and WR[i].get('end'): return
        rs = listen(i, f'w7l_{h}', E)
        if not rs: return
        sc = [r['score'] for r in rs]; d = dict(h=h, scores=sc, readers=rs, at=time.strftime('%F %T'))
        if min(sc) >= 8:
            L = j_('tr/weak.json')
            if i in L: json.dump([x for x in L if x != i], open('tr/weak.json.t', 'w', encoding='utf-8')); os.replace('tr/weak.json.t', 'tr/weak.json')
            s = j_(f'tr/scr/{i}.json'); s['readers'] = rs; json.dump(s, open(f'tr/scr/{i}.json.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(f'tr/scr/{i}.json.t', f'tr/scr/{i}.json')
            keep_(i, {**d, 'end': True, 'out': True}); note_(i, 'WEAK27 leaves the weak list', sc); return
        val = lambda q: (min(r['score'] for r in q), sum(r['score'] for r in q), -sum(len(r['problems']) for r in q)); cur, new, best = E, {}, rs
        for rnd in (1, 2, 3):
            n = improve_(i, h, rnd, cur, best)
            if not n: break
            t = {**cur, **n}; q = listen(i, f'w7n{rnd}_{h}', t)
            if not q: return
            if val(q) > val(best): cur, best = t, q; new.update(n)
            if val(best)[0] >= 8 or len(new) > 22: break
        keep_(i, {**d, 'new': new, 'was': {k: E[k].strip() for k in new}, 'after': [r['score'] for r in best], 'end': True}); note_(i, 'WEAK27 small repair', sc, '->', [r['score'] for r in best], 'lines', len(new))
    except SystemExit: pass
    except Exception as e: note_(i, 'WEAK27 ERROR', type(e).__name__, str(e)[:120])
if __name__ == '__main__':
    S._refresh(True); threading.Thread(target=keeper, daemon=True).start()
    while True:
        try:
            if ctl().get('story_off'): note_('WEAK27 off: the English is accepted'); time.sleep(600); continue
            c = ctl(); hand = c.get('hand', {}); L = j_('tr/weak.json'); en = lambda i: j_(O + f'{i}_te.json')['en']; AP = j_('vp/sign_applied.json') if os.path.exists('vp/sign_applied.json') else {}
            wait_ = [i for i in L if i in hand and any(k in en(i) and en(i)[k].strip() != v.strip() and k not in AP.get(i, {}).get('dropped', []) for k, v in hand[i].items())]   # approved lines on their way in: heard after that
            T = [i for i in L if i not in wait_]; note_('WEAK27 weak', len(L), 'waiting for their approved lines', len(wait_), wait_[:12])
            with TPX(80) as x: list(x.map(go, T))
        except SystemExit: raise
        except Exception as e: note_('WEAK27 loop', type(e).__name__, str(e)[:120])
        time.sleep(240)
