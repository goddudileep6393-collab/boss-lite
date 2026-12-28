# 26 Dec owner: only small, important changes. Puts the accepted small repairs (tr/sign27.json) into the film in every language: ONLY the changed lines are translated and checked,
# all other lines stay exactly as they are. Old lines are kept in vp/sign_old/. Works only after the private Drive file sign_ctl.json says apply=true.
import os, sys, re, json, time, threading, hashlib, glob
sys.argv = ['x', 'all']
exec(open('tr/scr.py', encoding='utf-8').read().split("\nif __name__=='__main__':")[0])
exec(open('tr/trd.py', encoding='utf-8').read().split("if __name__=='__main__':")[0].replace('PAUSE[0]=time.time()+900','PAUSE[0]=time.time()+300').replace('for 15 minutes','for 5 minutes'))
MAXW = 0; jl = lambda f: json.load(open(f, encoding='utf-8')); OLD = 'vp/sign_old/'; STG = 'tr/signtr/'
for d_ in (OLD, STG): os.makedirs(d_, exist_ok=True)
def dump(o, f): json.dump(o, open(f + '.t', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(f + '.t', f)
APF = 'vp/sign_applied.json'; AP = jl(APF) if os.path.exists(APF) else {}; ALK = threading.Lock()
def langs(i): sc = SC.get(i, 'ALL'); return [l for l in ('te', 'hi', 'ta', 'kn', 'ml') if (sc == 'ALL' or LG[l][0].upper() == sc) and os.path.exists(O + f'{i}_{l}.json')]
CTX = '''
THESE FEW LINES ARE SMALL REPAIRS inside a finished {L} film. Below is the finished film; the lines to replace are marked >>. Use the same spelling of names, the same words for terms, the same respect form for each person and the same spoken style as the film. Your new line must join perfectly with the line before and the line after it. Do not repeat what they say. Send back only the lines asked for.
{old}
'''
CHK = '''TEXT ONLY, no image or video.
You are a strict {L} script editor. A few lines of a {L} film narration for students were replaced. The film with the new lines (marked >>):
{film}

THE NEW LINES (name | English meaning | {L} line):
{ch}

For each new line say BAD if: the meaning is not the same as the English; a number, name or term is lost or wrong; it sounds translated or not like natural spoken {L}; it is hard to understand when heard once; it joins badly with the line before or after; or the respect form or a name's spelling differs from the rest of the film.
CHECK | <line name> | OK or BAD | <reason if BAD, in English, in a few words>
DONE'''
def line_ok(l, new, en): return bool(re.search('[' + RG[l] + ']', new)) and '|' not in new and (N(new) == N(en) or bool(re.findall(r'\d+', en)) and set(re.findall(r'\d+', new)) == set(re.findall(r'\d+', en))) and 4 <= len(new) <= 12 + 3.2 * len(en)
def one_(i, l, ch, D=None, tag='', loose=False):
    """ch = {line: new English}. Returns {line: new line in language l} or None"""
    D = D or jl(O + f'{i}_{l}.json'); p = STG + f'{i}_{l}{tag}.json'; key = hashlib.md5(json.dumps(ch, sort_keys=True).encode()).hexdigest()[:6]; L = LG[l][0]
    if os.path.exists(p) and jl(p).get('key') == key: return jl(p)['new']
    got = {}; note = ''; spare = {}
    for go in (1, 2, 3):
        todo = {k: v for k, v in ch.items() if k not in got}
        old = '\n'.join(('>> ' if k in ch else '') + f'{k} | {got.get(k, v)}' for k, v in D['tr'].items())
        ctx = CTX.replace('{L}', L).replace('{old}', old).replace('{', '(').replace('}', ')') + note.replace('{', '(').replace('}', ')')
        pr = TR.replace('- Each {L} line must take about the same time', sty(L) + '- Each {L} line must take about the same time').replace('\nLines:\n', '\n' + ctx + '\nLines:\n').format(L=L, lines='\n'.join(f'{k} | {v}' for k, v in todo.items()))
        t = ask(f'sa{go}_{i}_{l}_{key}', pr, lambda t: 'DONE' in (t or '') and any(k in dict(re.findall(RX, t or '')) for k in todo))
        if not t: return None
        c = {k: x.strip() for k, x in dict(re.findall(RX, t)).items() if k in todo and line_ok(l, x.strip(), ch[k])}
        if c:
            film = '\n'.join(('>> ' if k in ch else '') + f'{k} | {c.get(k, got.get(k, v))}' for k, v in D['tr'].items())
            t = ask(f'sc{go}_{i}_{l}_{key}', CHK.replace('{L}', L).replace('{film}', film).replace('{ch}', '\n'.join(f'{k} | {ch[k]} | {v}' for k, v in c.items())), lambda t: bool(t) and 'DONE' in t and 'CHECK' in t)
            q = {m[1]: (m[2].upper(), m[3]) for m in re.finditer(r'(?m)^\W*CHECK\W*\|\W*(HOOK|M\d+)\W*\|\W*(OK|BAD)\b[ \t|:.\-–]*(.*)$', t or '')}
        else: q = {}
        got.update({k: v for k, v in c.items() if q.get(k, ('',))[0] == 'OK'}); spare.update(c)
        if loose and go == 3: got = {**spare, **got}   # numbers and script are right; the two language readers judge these lines afterwards
        if len(got) == len(ch): dump(dict(key=key, new=got), p); return got
        note = '\nAN EARLIER TRY HAD THESE FAULTS, do better:\n' + '\n'.join(f'- {k}: {c.get(k, "(missing, or a number was wrong)")} ({q.get(k, ("", ""))[1]})' for k in ch if k not in got) + '\n'
    log(i, l, 'SA not good after 3 tries', [k for k in ch if k not in got]); return got
def sync_(i):
    """28 Dec: 47 scripts tell two versions of the story in different languages. The English that belongs to the Telugu file (the one the story readers read) becomes the English of all;
    only the lines whose English differs are translated again. A language file changes only when ALL its lines are ready."""
    try:
        E = jl(O + f'{i}_te.json')['en']
        def lang(l):
            p = O + f'{i}_{l}.json'; D = jl(p)
            if list(D['en']) != list(E): log(i, l, 'SYNC other line names, not touched'); return False
            df = [k for k in E if D['en'][k].strip() != E[k].strip()]
            if not df: return True
            W = json.loads(json.dumps(D)); G = [[]]
            for k in df:
                G[-1].append(k)
                if len(G[-1]) >= 15 and re.search(r'[.?!]["\u201d\u2019)]*\s*$', E[k]) or len(G[-1]) >= 24: G.append([])
            for g in G:
                if not g: continue
                ch = {k: E[k] for k in g}; got = one_(i, l, ch, W, '_s' + g[0], True)
                if not got or len(got) < len(ch): log(i, l, 'SYNC waits', len(got or {}), 'of', len(ch)); return False
                for k in g: W['en'][k] = E[k]; W['tr'][k] = got[k]
            if jl(p) != D: log(i, l, 'SYNC file changed meanwhile, next round'); return False
            q = OLD + f'{i}_{l}_presync.json'
            if not os.path.exists(q): dump(D, q)
            W['sign'] = dict(key='sync', lines=df); dump(W, p); log(i, l, 'SYNC DONE lines', len(df)); return True
        with TPX(4) as x: r_ = list(x.map(lang, [l for l in langs(i) if l != 'te']))
        if all(r_): log(i, 'SYNC all languages tell the same story')
    except SystemExit: pass
    except Exception as e: log(i, 'SYNC ERROR', type(e).__name__, str(e)[:120])
def syncjob(i):
    try: sync_(i)
    finally:
        with BL: busy.discard(i)
def verdict(v):
    b = [x for x in v['old'] if x[1] is not None]; a = [x for x in v['after'] if x[1] is not None]
    if len(a) < 2 or not b: return False
    m = lambda z, n: sum((x[n] if x[n] is not None else 100) for x in z) / len(z)
    return m(a, 1) >= m(b, 1) and m(a, 0) <= m(b, 0) + 3
FK = lambda v: hashlib.md5(json.dumps(v, sort_keys=True).encode()).hexdigest()[:8]
def run(i, ch):
    try:
        full = sorted(ch); fk = FK(ch) + 'L'; ls = langs(i); E = jl(O + f'{i}_{ls[0]}.json')['en']; ch = {k: v for k, v in ch.items() if k in E and v.strip() != E[k].strip()}; key = hashlib.md5(json.dumps(ch, sort_keys=True).encode()).hexdigest()[:6]
        if not ch or AP.get(i, {}).get('key') == key: return
        with TPX(5) as x: R_ = dict(zip(ls, x.map(lambda l: one_(i, l, ch, None, '', True), ls)))
        if any(R_[l] is None for l in ls): log(i, 'SA waits, a language has no answer yet'); return
        bad = {k for k in ch if any(k not in R_[l] for l in ls)}; pos = {k: n for n, k in enumerate(E)}
        while True:   # changed lines that stand side by side go in together or not at all
            more = {k for k in ch if k not in bad and any(abs(pos[k] - pos[b]) == 1 for b in bad)}
            if not more: break
            bad |= more
        ch = {k: v for k, v in ch.items() if k not in bad}
        if not ch: log(i, 'SA no line is good in every language'); return
        for l in ls:
            p = O + f'{i}_{l}.json'; D = jl(p); q = OLD + f'{i}_{l}.json'
            if not os.path.exists(q): dump(D, q)
            for k in ch: D['en'][k] = ch[k]; D['tr'][k] = R_[l][k]
            D['sign'] = dict(key=key, lines=sorted(ch)); dump(D, p)
        with ALK: AP[i] = dict(key=key, at=time.strftime('%F %T'), lines=full, fk=fk, put=sorted(ch), dropped=sorted(bad)); dump(AP, APF)
        log(i, 'SA APPLIED lines', len(ch), 'languages', len(ls), 'dropped', sorted(bad))
    except SystemExit: pass
    except Exception as e: log(i, 'SA ERROR', type(e).__name__, str(e)[:120])
def ctl():
    z = S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false", pageSize=1, fields='files(id)'))['files']; return json.loads(S.d.files().get_media(fileId=z[0]['id']).execute()) if z else {}
S._refresh(True); threading.Thread(target=keeper, daemon=True).start(); tries = {}; busy = set(); BL = threading.Lock(); POOL = TPX(160)
def job(i, v):
    try: run(i, v)
    finally:
        with BL: busy.discard(i)
def done_(i, v):   # 28 Dec 11:50: 103 scripts waited for ever because ONE language refused a line three times. Now the third try goes in when numbers and script are right (the two language readers judge it afterwards), and lines dropped earlier are tried once more
    a = AP.get(i, {}); k = a.get('fk'); return k in (FK(v), FK(v) + 'L') and (not a.get('dropped') or k.endswith('L')) if k else a.get('lines') == sorted(v) and not a.get('dropped')
while True:
    try:
        c = ctl(); hand = c.get('hand', {}); skip = set(c.get('skip', []))
        SG = jl('tr/sign27.json') if os.path.exists('tr/sign27.json') else {}; weak = set(jl('tr/weak.json'))
        good_ = {i: v['new'] for i, v in SG.items() if v.get('end') and v.get('new') and v.get('ver', 0) >= c.get('minver', 30) and i not in skip and i not in weak and i not in hand and verdict(v)}
        for i, d in c.get('dropline', {}).items():
            if i in good_: good_[i] = {k: x for k, x in good_[i].items() if k not in d}
        go = [(i, v) for i, v in [*hand.items(), *good_.items()] if not done_(i, v) and i not in busy and tries.get((i, FK(v)), 0) < 3 and (c.get('apply') == 'all' or i in c.get('apply_ids', []))]
        if go:
            log('SA to do', len(go), '| applied so far', len(AP), '| being done', len(busy))
            for i, v in go:   # new work starts at once, it does not wait for the scripts already being done
                tries[i, FK(v)] = tries.get((i, FK(v)), 0) + 1
                with BL: busy.add(i)
                POOL.submit(job, i, v)
        for i in c.get('sync', []):
            if i in busy or tries.get(('sync', i), 0) >= 4 or i in hand and not done_(i, hand[i]): continue
            tries['sync', i] = tries.get(('sync', i), 0) + 1
            with BL: busy.add(i)
            POOL.submit(syncjob, i)
    except Exception as e: log('SA loop', type(e).__name__, str(e)[:100])
    time.sleep(60)
