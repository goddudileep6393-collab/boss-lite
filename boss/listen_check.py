# 21 Dec owner: "listener check" - Meta reads a translated reel as a student hearing it once, marks only hard-to-follow lines + gives a simpler line.
# Same facts only. Usage: LANE=drive python listen_check.py te 000 [more ids]. Results: lang/listen/{rid}_{lg}.json. Nothing is changed in the scripts.
import sys,os,json,re,itertools
A=sys.argv[1:]; LGX=A[0]; RIDS=A[1:]
exec(open('C:/Users/goddu/eduorbex_safety_1217/live/lang/tr_run.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])
import judge; CY=itertools.cycle([int(x) for x in os.environ.get('LC_ACC','27,29').split(',')]); judge.pick=lambda: next(CY)
OUT='C:/Users/goddu/eduorbex_safety_1217/live/lang/listen/'; os.makedirs(OUT,exist_ok=True)
Q=("You are a {L}-speaking exam student who will HEAR this {L} narration once, with no subtitles. Mark ONLY lines that are really hard to follow when heard once: "
 "an English saying translated word for word, a very long sentence with several ideas, unnatural translated word order, English words a student would not know. "
 "Do not mark fine lines. IMPORTANT: ONE video is shared by all languages, so the simpler line must say EXACTLY the same thing as the ENGLISH line - same meaning, same people, things, places, actions and order of ideas (what is on screen must still match) - only the wording gets simpler and more natural. "
 "Do not change facts, numbers, names or exam terms. Keep the length within 15% of the old {L} line (the voice must fit the same clip). Give a simpler natural spoken {L} line. "
 "Form: LABEL | what is hard | simpler {L} line. If none, write NO HARD LINES. End with DONE.\n\nENGLISH:\n{en}\n\n{LU}:\n{tr}")
def one(rid):
    if os.path.exists(OUT+f'{rid}_{LGX}.json') and json.load(open(OUT+f'{rid}_{LGX}.json',encoding='utf-8')).get('parts_missing',1)==0: return   # boss-lite: resume, skip finished reels
    d=json.load(open(O+f'{rid}_{LGX}.json',encoding='utf-8')); L,_=LG[LGX]; ks=list(d['tr']); rows=[]
    D=lambda s:sorted(re.findall(r'\d+',s))
    def part(z):
        kk=ks[z:z+20]; en='\n'.join(f'{k} | {d["en"].get(k,"")}' for k in kk); tr='\n'.join(f'{k} | {d["tr"][k]}' for k in kk)
        t=ask(f'listen3_{rid}_{LGX}_{z}',Q.format(L=L,LU=L.upper(),en=en,tr=tr),lambda t:'DONE' in (t or ''))
        if not t: return None
        return [(a,p.strip(),b.strip(' *')) for a,p,b in re.findall(r'(?m)^\W*(HOOK|M\d+)\W*\|([^|\n]*)\|\s*(.+)$',t) if a in kk]
    with TPX(10) as x: R=list(x.map(part,range(0,len(ks),20)))
    miss=sum(r is None for r in R)
    for r in R:
        for a,p,b in (r or []): rows.append(dict(label=a,hard=p,old=d['tr'][a],new=b,en=d['en'].get(a,''),numbers_ok=D(b)==D(d['tr'][a]),len_ok=0.85<=len(b)/max(1,len(d['tr'][a]))<=1.15))
    json.dump({'id':rid,'lang':LGX,'rows':rows,'parts_missing':miss},open(OUT+f'{rid}_{LGX}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(rid,LGX,'hard lines',len(rows),'parts missing',miss,flush=True)
with TPX(40) as x: list(x.map(one,RIDS))
print('END',flush=True)
