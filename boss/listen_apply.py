# 22 Dec owner: check every listener-check suggestion for mistakes, then apply only the good ones. ONE video for all languages ->
# a new line must mean exactly the same as the English line. Usage: LANE=drive python listen_apply.py te [ids...|ALL]
# Backups: lang/out2_bak_listen/. Changed lines list: lang/listen/CHANGED_<lg>.md (for app subtitles + voice text).
import sys,os,json,re,itertools,shutil,glob,time
A=sys.argv[1:]; LGX=A[0]
exec(open('C:/Users/goddu/eduorbex_safety_1217/live/lang/tr_run.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])
import judge; CY=itertools.cycle([int(x) for x in os.environ.get('LC_ACC','27,29').split(',')]); judge.pick=lambda: next(CY)
LS='C:/Users/goddu/eduorbex_safety_1217/live/lang/listen/'; BK='C:/Users/goddu/eduorbex_safety_1217/live/lang/out2_bak_listen/'; os.makedirs(BK,exist_ok=True)
Q=("You are a strict {L} language editor. ONE video is shared by all languages, so each NEW {L} line must say EXACTLY what the ENGLISH line says "
   "(same meaning, people, things, places, actions, numbers, names, order of ideas) and must be correct, natural spoken {L} with no grammar or word mistakes, easy to follow when heard once. "
   "For each LABEL answer: LABEL | OK  or  LABEL | NO | the reason. End with DONE.\n\n{body}")
def one(rid):
    lf=LS+f'{rid}_{LGX}.json'
    if not os.path.exists(lf): return
    L_=json.load(open(lf,encoding='utf-8'))
    if L_.get('applied') or L_.get('parts_missing'): return
    rows=[r for r in L_['rows'] if r.get('numbers_ok') and r.get('len_ok',True)]
    L,_=LG[LGX]; ok=set(); why={}
    if rows:
        body='\n\n'.join(f"{r['label']}\nENGLISH: {r['en']}\nNEW {L}: {r['new']}" for r in rows)
        t=ask(f'lapply_{rid}_{LGX}',Q.format(L=L,body=body),lambda t:'DONE' in (t or ''))
        if not t: print(rid,'no answer',flush=True); return
        for a,v in re.findall(r'(?m)^\W*(HOOK|M\d+)\W*\|\s*(OK|NO)\b',t): (ok.add(a) if v=='OK' else None)
        for a,w in re.findall(r'(?m)^\W*(HOOK|M\d+)\W*\|\s*NO\s*\|\s*(.+)$',t): why[a]=w.strip()
    f=O+f'{rid}_{LGX}.json'; d=json.load(open(f,encoding='utf-8')); ch=[]
    for r in rows:
        if r['label'] in ok and d['tr'].get(r['label'])==r['old']: d['tr'][r['label']]=r['new']; ch.append(r['label'])
    if ch:
        if not os.path.exists(BK+os.path.basename(f)): shutil.copy(f,BK)
        d['listen_changed']=sorted(set(d.get('listen_changed',[]))|set(ch)); d['at']=time.strftime('%Y-%m-%d %H:%M')
        tmp=f+'.t'; json.dump(d,open(tmp,'w',encoding='utf-8'),ensure_ascii=False); os.replace(tmp,f)
    L_['applied']=ch; L_['rejected']={r['label']:why.get(r['label'],'not OK') for r in rows if r['label'] not in ok}
    L_['skipped_len_or_numbers']=[r['label'] for r in L_['rows'] if r not in rows]
    json.dump(L_,open(lf,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    with open(LS+f'CHANGED_{LGX}.md','a',encoding='utf-8') as w:
        for r in rows:
            if r['label'] in ch: w.write(f"- {rid} {r['label']}: {r['old']}  ->  {r['new']}\n")
    print(rid,LGX,'applied',len(ch),'rejected',len(rows)-len(ch),'skipped',len(L_['skipped_len_or_numbers']),flush=True)
ids=A[1:]
if not ids or ids==['ALL']: ids=sorted(os.path.basename(p)[:-len(f'_{LGX}.json')] for p in glob.glob(LS+f'*_{LGX}.json'))
with TPX(30) as x: list(x.map(one,ids))
print('END',flush=True)
