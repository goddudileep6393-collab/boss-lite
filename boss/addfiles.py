# 28 Dec: 675b has no Malayalam at all: it is translated here line group by line group.
import os
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/signapply.py', encoding='utf-8').read().split("\nwhile True:")[0])
def main_():   # inside a function: its short names hid a name the keep-alive thread uses
    B_ = O.rstrip('/').rsplit('/', 1)[0] + '/out/'
    for i in ('006b', '014', '023b', '028', '030b', '036', '037'):   # lang/scope.json says TELUGU only: the copies this program added at 19:33 go away again (the originals stay in out/)
        for l in ('hi', 'ta', 'kn', 'ml'):
            p = O + f'{i}_{l}.json'
            if SC.get(i) == 'TELUGU' and os.path.exists(p) and os.path.exists(B_ + f'{i}_{l}.json'): os.remove(p); log(i, l, 'ADD taken away again')
    try:
        i, l = '675b', 'ml'; p = O + f'{i}_{l}.json'
        if not os.path.exists(p):
            E = jl(O + f'{i}_te.json')['en']; W = dict(id=i, lang=l, en=dict(E), tr={k: '' for k in E}); G = [[]]
            for k in E:
                G[-1].append(k)
                if len(G[-1]) >= 15 and re.search(r'[.?!]["\u201d\u2019)]*\s*$', E[k]) or len(G[-1]) >= 24: G.append([])
            for g in [g for g in G if g]:
                ch = {k: E[k] for k in g}; got = {}
                for n in range(4):
                    got = one_(i, l, ch, W, '_n' + g[0], True) or {}
                    if len(got) == len(ch): break
                if len(got) < len(ch): log(i, l, 'ADD waits at', g[0], len(got), 'of', len(ch)); break
                W['tr'].update(got); log(i, l, 'ADD lines ready', sum(bool(x) for x in W['tr'].values()), 'of', len(E))
            else: dump(W, p); log(i, l, 'ADD done, whole film translated')
    except Exception as e: log('ADD ERROR', type(e).__name__, str(e)[:150])
main_(); log('ADD end'); os._exit(0)
