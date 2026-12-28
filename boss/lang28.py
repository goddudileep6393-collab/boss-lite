# 27 Dec owner: every language matters; a script is voice ready only when ALL its languages pass. One script in one language at a time:
# two readers name faults -> an editor repairs ONLY those lines -> code locks numbers and names -> a judge who does not know which is old compares -> a fresh reader says PASS or not. At most 3 rounds.
# ONE CLIP PER LINE, the same clip under all languages (owner 27 Dec): a small move to the next or previous line INSIDE one sentence is fine (owner 27 Dec: a little is no problem, natural speech first); never into another sentence, never two lines away; a line may not grow much longer than its clip.
# Result = SUGGESTION in tr/lang28.json. A script changes only through sign_ctl.json lang.put (read and accepted lines), and only where the old line is still the same.
import os,sys
exec(open(os.path.dirname(os.path.abspath(__file__))+'/holes27.py',encoding='utf-8').read().split('\nFIRST=')[0])
CAP=18   # 28 Dec: 390 of 390 were always in use, so 10 -> 14
# 27 Dec: several programs share the 20 tabs of an account; each program counts only its own chats, so each one gets a part (10+5+5+9, a short queue is wanted)
def pick(avoid=()):
    while not os.path.exists(STOPF):
        with LK:
            c=[a for a in LIVE if OUT[a]<CAP and a not in avoid] or [a for a in LIVE if OUT[a]<CAP]
            if c: a=min(c,key=lambda a:(OUT[a],random.random())); OUT[a]+=1; return a
        time.sleep(10)
    raise SystemExit
STOPF=SP+'tr/STOP_LANG28'; LF=SP+'tr/lang28.json'; la_W=json.load(open(LF,encoding='utf-8')) if os.path.exists(LF) else {}; la_L=threading.Lock(); la_OLD=SP+'vp/lang_old/'; os.makedirs(la_OLD,exist_ok=True)
la_NM={'te':'Telugu','hi':'Hindi','ta':'Tamil','kn':'Kannada','ml':'Malayalam'}; la_KIND='MEANING|UNCLEAR|ORDER|STYLE|WORDS|NAME|SHIFT'
la_BOOK={'te':'మరియు|యొక్క','hi':'तथा|एवं|किंतु|परंतु','ta':'மற்றும்','kn':'ಮತ್ತು ಅದು ಕೂಡ','ml':'എന്നിരുന്നാലും'}   # words nobody says when talking
la_MON='January|February|March|April|May|June|July|August|September|October|November|December'
la_NAT={'te':'జనవరి|ఫిబ్రవరి|మార్చి|ఏప్రిల్|జూన్|జూలై|ఆగస్టు|సెప్టెంబర్|అక్టోబర్|నవంబర్|డిసెంబర్','hi':'जनवरी|फ़?रवरी|मार्च|अप्रैल|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर','ta':'ஜனவரி|பிப்ரவரி|மார்ச்|ஏப்ரல்|ஜூன்|ஜூலை|ஆகஸ்ட்|செப்டம்பர்|அக்டோபர்|நவம்பர்|டிசம்பர்','kn':'ಜನವರಿ|ಫೆಬ್ರವರಿ|ಮಾರ್ಚ್|ಏಪ್ರಿಲ್|ಜೂನ್|ಜುಲೈ|ಆಗಸ್ಟ್|ಸೆಪ್ಟೆಂಬರ್|ಅಕ್ಟೋಬರ್|ನವೆಂಬರ್|ಡಿಸೆಂಬರ್','ml':'ജനുവരി|ഫെബ്രുവരി|മാർച്ച്|ഏപ്രിൽ|ജൂൺ|ജൂലൈ|ഓഗസ്റ്റ്|സെപ്റ്റംബർ|ഒക്ടോബർ|നവംബർ|ഡിസംബർ'}
# "millions" said as "lakhs" is ten times too small
la_LAKH={'hi':(r'लाखों','दसियों'),'te':(r'లక్షల','పదుల|పది'),'ta':(r'லட்ச','பத்து'),'kn':(r'ಲಕ್ಷಾಂತರ|ಲಕ್ಷಗಟ್ಟಲೆ','ಹತ್ತ'),'ml':(r'ലക്ഷക്കണക്കിന|ലക്ഷങ്ങൾ','പത്തു|ദശ')}
la_TEN={'hi':'दसियों लाख','te':'పదుల లక్షల','ta':'பல பத்து லட்சம்','kn':'ಹತ್ತಾರು ಲಕ್ಷ','ml':'പത്തുലക്ഷക്കണക്കിന്'}
la_LATM=re.compile(rf'\b({la_MON})\b(?!\s+[A-Z][a-z])')   # February Revolution, August Offer stay English
def la_must(l,en,T):
    m={}; al=' '.join(T.values())
    if la_LATM.search(al) and re.search(la_NAT[l],al):
        for k,v in T.items():
            if la_LATM.search(v): m[k]=f'the month is in English letters here and in {la_NM[l]} letters in other lines: write the month in {la_NM[l]} letters, same day and year'
    r_=sum(map(len,T.values()))/max(1,sum(len(en[k].strip()) for k in T))
    for k,v in T.items():
        if len(v)>60 and len(v)>1.9*r_*len(en[k].strip()): m[k]='too long for its film clip, which is as short as the English line: say it shorter, nothing important lost'
    for k,v in T.items():
        z=re.search(rf'(?<![{RG[l]}])({la_BOOK[l]})(?![{RG[l]}])',v)
        if z: m[k]=f'"{z[1]}" is a written word that nobody says when talking: say it the spoken way'
    a,b=la_LAKH[l]
    for k,v in T.items():
        if re.search(r'\bmillions\b',en.get(k,''),re.I) and re.search(a,v) and not re.search(b,v): m[k]=f'"millions" was made ten times too small; say {la_TEN[l]} or an equally large amount'
    return m
la_F='''TEXT ONLY, no image or video.
You are a {L} speaker who edits the voice text of teaching films for students in India. The student HEARS each line once. Below is one finished film, each line as: name | English meaning | {L} line that is spoken. A sentence may run over two or three lines.

{film}

Find the {L} lines that a good {L} teacher would NOT say like this. Kinds:
MEANING = the {L} says something else than the English: a fact, number, size, name, time, cause or person is changed, lost or added. ("millions" is tens of lakhs, not lakhs.)
UNCLEAR = when heard once, a student cannot tell what is meant, or who does what; or the sentence is broken or unfinished.
ORDER = the words stand in English order, or an English picture-phrase was translated word by word.
STYLE = the film changes between everyday spoken {L} and written, bookish {L}, or the respect form for the same person changes. The right style is the everyday spoken style that most of the film has. If one part of the film has the other style, name EVERY line of that part.
WORDS = an ordinary English word where every {L} speaker uses the {L} word. Exam terms, names of laws, bodies, treaties and subjects must STAY in English, with their explanation.
NAME = the same person, place or term is written in two ways in the film.
SHIFT = one picture is shown for each line, the same picture in all languages. SHIFT is a fault ONLY when the person, object, place or action of the English line is heard two or more lines away, or in another sentence. A small move to the line just before or after inside the same sentence is NO fault.
Do not hunt for matters of taste. A line that is simply good stays. A good film has few faults or none.

Answer only:
FAULT | <line name> | <MEANING, UNCLEAR, ORDER, STYLE, WORDS, NAME or SHIFT> | <what is wrong, in English, few words> | <the better {L} line>
one line for each fault, or FAULT | NONE
Then ALWAYS name the 8 weakest lines of the film, also when it is good. Say every line aloud in your mind and compare it with how a {L} teacher really talks:
WEAK | <line name> | <1 to 10: 10 = exactly how a teacher says it, 8 = natural, 7 = correct, but nobody would say it like this, 5 = sounds translated, 3 = hard to understand> | <what is not natural, few English words> | <the better {L} line>
SCORE | <1 to 10: how natural and clear is it for a student who hears it? 10 = like a born storyteller, 8 = good, 6 = sounds translated>
DONE'''
la_E='''TEXT ONLY, no image or video.
You are the best {L} storyteller for students. In the film below only the lines marked >> need a repair. Each line: name | English meaning | {L} line that is spoken.

{film}

WHY THEY NEED A REPAIR (and what others suggested; suggestions can be wrong):
{why}

Write the marked lines again in natural {L}, as a good teacher SAYS it.
- The meaning of the English stays complete: every fact, number, year, name and cause. Nothing is added.
- Digits stay digits. Exam terms, names of laws, bodies, treaties and subjects that are in English letters stay in English letters.
- Same spelling of names, same respect form for each person and same everyday spoken style as most of the film.
- Each line must join the line before and after it. 
- One picture is shown for each line, the same picture in all languages. Natural {L} comes first: when one sentence runs over two or three marked lines, words may move to the line just before or just after inside that sentence, if {L} needs that order. Move as little as possible. Never move anything two lines away or into another sentence. The main person or object stays in its own line when that sounds just as natural.
- About as long as now. No written, bookish forms. No sentence that keeps the English word order.
- If a marked line is already good, send it back unchanged.{note}

Answer only, for every marked line:
<line name> | <{L} line>
DONE'''
la_J='''TEXT ONLY, no image or video.
A few lines of a {L} teaching film exist in two versions, A and B. The student hears the film once. For every place you see the English meaning, the line before and after, and both versions.

{places}

For every place answer:
1. Which version would a good {L} teacher really say, easy to understand at first hearing and joined well to the lines around it? A, B or SAME.
2. Is the meaning of the English complete and right in A? In B? A lost or changed fact, number, name or exam term is BAD. Lines are separated by / and one picture is shown for each line. A small move to the neighbour line inside one sentence is OK. BAD only if the person, object, place or action is heard two or more lines away or in another sentence.
Answer only, for every place:
PLACE | <number> | <A, B or SAME> | A <OK or BAD> | B <OK or BAD> | <reason, few English words>
DONE'''
la_dg=lambda t:sorted(re.findall(r'\d+(?:\.\d+)?',re.sub(r'(?<=\d),(?=\d)','',t)))
la_cap=lambda t:{w for w in re.findall(r"[A-Z][A-Za-z\-]{2,}",t) if not re.fullmatch(la_MON,w)}
def la_runs(ks,K):   # lines that stand side by side are one place
    P=[]
    for k in sorted(ks,key=K.index):
        if P and K.index(k)==K.index(P[-1][-1])+1: P[-1].append(k)
        else: P.append([k])
    return P
def la_bad(l,run,T,new):
    o=' '.join(T[k] for k in run); n=' '.join(new[k] for k in run)
    if any(not new[k].strip() or '|' in new[k] or not re.search('['+RG[l]+']',new[k]) for k in run): return 'a line is empty or not in the language'
    if la_dg(o)!=la_dg(n): return 'the numbers changed: before '+', '.join(la_dg(o))+' now '+', '.join(la_dg(n))
    lost=[w for w in la_cap(o) if w.lower() not in n.lower()]
    if lost: return 'these English names or terms were lost: '+', '.join(lost)
    if not .55*len(o)-6<=len(n)<=1.5*len(o)+15: return 'much longer or shorter than before'
    for k in run:   # one clip for each line: the line keeps its numbers, its names and about its length
        near=' '.join(new[z] for z in run[max(0,run.index(k)-1):run.index(k)+2]); miss=[d for d in la_dg(T[k]) if d not in la_dg(near)]
        if miss: return f'the number {miss[0]} moved too far away from line {k}'
        if len(new[k])>1.6*len(T[k])+14: return f'line {k} became too long for its picture'
    for a in RG:   # letters of another Indian language
        if a!=l and re.search('['+RG[a].replace('\u0964','')+']',re.sub('[\u0964\u0965]','',n)): return 'letters of another language'
    return ''
la_show=lambda en,T,K,mark=():'\n'.join(('>> ' if k in mark else '')+f'{k} | {en[k].strip()} | {T[k].strip()}' for k in K)
def la_read(q,n,l,en,T,K,mark=None):
    pr=la_F
    if mark:   # 28 Dec 16:00: this film was read in full and passed; only the marked lines are new since then
        nw_=min(8,max(2,-(-len(mark)//2)))
        pr=pr.replace('Find the {L} lines that a good','Most of this film was checked before and is fine. Only the lines marked >> are NEW, and nobody has checked them: compare each one word by word with its English, say it aloud together with the line before and the line after it, and see that it joins them.\nAmong the lines marked >> find the {L} lines that a good').replace('Then ALWAYS name the 8 weakest lines of the film',f'Then ALWAYS name the {nw_} weakest of the lines marked >>').replace('SCORE | <1 to 10: how natural and clear is it','SCORE | <1 to 10: how natural and clear are the marked lines')
    t=ask(q,pr.replace('{L}',la_NM[l]).replace('{film}',la_show(en,T,K,mark or ())),lambda t:bool(t) and 'DONE' in t[-400:] and 'SCORE' in t and 'FAULT' in t and len(re.findall(r'(?m)^\W*WEAK\W*\|',t))>=(min(5,nw_) if mark else 5))   # an answer without the weakest lines is a lazy answer
    if not t: return None
    ww=[(m[1],float(m[2]),m[3].strip(' *'),m[4].strip(' *')) for m in re.finditer(r'(?m)^\W*WEAK\W*\|\W*(HOOK|M\d+)\W*\|\W*(\d+(?:\.\d+)?)\W*\|([^|\n]*)\|\s*(.+?)\s*$',t) if m[1] in T]
    F=[(m[1],m[2],m[3].strip(' *'),m[4].strip(' *')) for m in re.finditer(rf'(?m)^\W*FAULT\W*\|\W*(HOOK|M\d+)\W*\|\W*({la_KIND})\W*\|([^|\n]*)\|\s*(.+?)\s*$',t) if m[1] in T]
    F+=[(k,'UNCLEAR' if g<=5 else 'WEAK',w,b) for k,g,w,b in ww if g<=7 and k not in {x[0] for x in F}]; s=re.findall(r'(?m)^\W*SCORE\W*\|\W*(\d+(?:\.\d+)?)',t)
    if mark: F=[x for x in F if x[0] in mark or x[1] in('MEANING','UNCLEAR') and any(K[z] in mark for z in (K.index(x[0])-1,K.index(x[0])+1) if 0<=z<len(K))]
    return F,float(s[-1]) if s else 0
def la_save(n,d):
    with la_L: la_W[n]=d; json.dump(la_W,open(LF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(LF+'.t',LF)
la_h=lambda D:hashlib.md5((' '.join(D['en'].values())+' '.join(D['tr'].values())).encode()).hexdigest()[:6]
la_BASE=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/base_h.json',encoding='utf-8')) if os.path.exists(os.path.dirname(os.path.abspath(__file__))+'/base_h.json') else {}
la_x=lambda t:hashlib.md5((t or '').strip().encode()).hexdigest()[:5]
def la_marks(n,D):
    # 28 Dec: a film that PASSED as a whole and then got a few new lines was read again from the start by five to ten readers. Now only the new lines are read (with the whole film around them).
    # base_h.json = fingerprints of every line on 27 Dec 05:01, before all these passes: a line that differs from it and is not a line this check itself accepted is counted as new, so nothing new can be missed.
    w=la_W.get(n) or {}; b=la_BASE.get(n); K=list(D['en'])
    if not b or w.get('end')!='PASS' or w.get('ver')!=4 or str(w.get('at'))<'2026-12-27 05:05' or len(b)!=2*5*len(K) or set(K)!=set(D['tr']): return None
    nw=w.get('new') or {}; M=[k for x,k in enumerate(K) if la_x(D['en'][k])!=b[10*x:10*x+5] or la_x(D['tr'][k])!=b[10*x+5:10*x+10] and (D['tr'][k] or '').strip()!=(nw.get(k) or '').strip() or k in nw and (D['tr'][k] or '').strip()!=nw[k].strip()]
    return set(M) if 0<len(M)<=min(35,.4*len(K)) else None
def la_one(n):
    i,l=n.rsplit('_',1); D=json.load(open(O+n+'.json',encoding='utf-8')); en,T0=D['en'],{k:(v or '').strip() for k,v in D['tr'].items()}; K=list(en); h=la_h(D); L=la_NM[l]
    if la_W.get(n,{}).get('h')==h and la_W[n].get('ver')==4: return
    if set(K)!=set(T0): log(n,'LA line names differ'); return
    T=dict(T0); R_=[]; log_=[]; first=None; keep=set(); MK=la_marks(n,D); r0_=1 if MK else 2; mh_=hashlib.md5(' '.join(sorted(MK)).encode()).hexdigest()[:3] if MK else ''
    for rnd in (1,2,3,4):
        c=hashlib.md5(('v4'+' '.join(T.values())).encode()).hexdigest()[:6]
        with TPX(3) as X_: V=list(X_.map(lambda j:la_read(f'lb{j}_{n}_{c}{mh_}' if MK else f'la{j}_{n}_{c}',n,l,en,T,K,MK),(1,2,3) if rnd==1 and not MK else (1,2)))
        if any(v is None for v in V): log(n,'LA waits for a reader'); return
        sc=[v[1] for v in V]; must=la_must(l,en,T); must={k:v for k,v in must.items() if not MK or k in MK}; first=first or sc; hit={}
        for F,_ in V:
            for k,kd,w,b in F: hit.setdefault(k,[]).append((kd,w,b))
        both={k for k in hit if sum(any(f[0]==k and f[1] in('MEANING','UNCLEAR') for f in F) for F,_ in V)>1}   # two different readers call this line wrong or unclear
        hard={k for k,z in hit.items() if any(x[0] in('MEANING','UNCLEAR') for x in z) or len(z)>1}; R_.append(dict(score=sc,faults={k:z for k,z in hit.items()},must=must))
        if not must and min(sc)>=8 and not (hard-keep) and (rnd>=r0_ or not (set(hit)-keep)): la_save(n,dict(ver=4,h=h,end='PASS',**({'short':len(MK)} if MK else {}),first=first,score=sc,new={k:T[k] for k in K if T[k]!=T0[k]},was={k:T0[k] for k in K if T[k]!=T0[k]},rounds=R_,log=log_,at=time.strftime('%F %T'))); log(n,'LANG PASS',first,'->',sc,'lines',sum(T[k]!=T0[k] for k in K)); return
        if rnd==4: break
        todo=set(hit)|set(must)
        if rnd>=r0_ and min(sc)>=8: todo=hard|set(must)   # 27 Dec 14:00: from the second reading on only lines called wrong, unclear or named twice; two thirds of the later repairs were only taste
        if not todo: continue
        why='\n'.join([f'{k}: {x[0]}, {x[1]}. Suggestion: {x[2]}' for k in K for x in hit.get(k,[])]+[f'{k}: MUST be repaired: {w}' for k,w in must.items()]); note=''; ok_={}
        for go in (1,2):
            left={k for r in la_runs(todo,K) if not all(k in ok_ for k in r) for k in r}
            if not left: break
            t=ask(f'le{go}_{n}_{c}',la_E.replace('{L}',L).replace('{film}',la_show(en,{**T,**ok_},K,left)).replace('{why}',why).replace('{note}',note),lambda t:bool(t) and 'DONE' in t[-300:] and bool(re.search(r'(?m)^\W*(HOOK|M\d+)\W*\|',t)))
            if not t: log(n,'LA waits for the editor'); return
            G={k:v.strip(' *') for k,v in re.findall(r'(?m)^\W*(HOOK|M\d+)\W*\|\s*(.+?)\s*$',t) if k in left}; G={k:v.split(' | ')[-1].strip() for k,v in G.items()}; P=[]; why_=[]
            for r in la_runs(left,K):
                nw={k:G.get(k,T[k]) for k in r}
                if all(nw[k]==T[k] for k in r): keep|=set(r); ok_.update(nw); continue
                b=la_bad(l,r,T,nw)
                if b: why_.append(f'{r[0]}-{r[-1]}: {b}'); continue
                P.append((r,nw))
            if P:
                pl=[]; sw=[]
                for x,(r,nw) in enumerate(P):
                    s_=(x+go+rnd)%2==1; sw.append(s_); A,B_=(T,nw) if not s_ else (nw,T); a=K.index(r[0]); z=K.index(r[-1])
                    pl.append(f"PLACE {x+1}\nENGLISH: {' / '.join(en[k].strip() for k in r)}\nBEFORE: {T[K[a-1]] if a else '(start)'}\nA: {' / '.join(A[k] for k in r)}\nB: {' / '.join(B_[k] for k in r)}\nAFTER: {T[K[z+1]] if z+1<len(K) else '(end)'}")
                t=ask(f'lj{go}_{n}_{hashlib.md5(" ".join(pl).encode()).hexdigest()[:6]}',la_J.replace('{L}',L).replace('{places}','\n\n'.join(pl)),lambda t:bool(t) and 'DONE' in t[-300:] and 'PLACE' in t)
                if not t: log(n,'LA waits for the judge'); return
                Q={int(m[1]):m for m in re.finditer(r'(?m)^\W*PLACE\W*\|\W*(\d+)\W*\|\W*(A|B|SAME)\W*\|\W*A\W*(OK|BAD)\W*\|\W*B\W*(OK|BAD)\W*\|?\s*(.*)$',t)}
                for x,(r,nw) in enumerate(P):
                    m=Q.get(x+1); s_=sw[x]
                    if not m: why_.append(f'{r[0]}-{r[-1]}: not judged'); continue
                    nok=m[3 if s_ else 4]=='OK'; ook=m[4 if s_ else 3]=='OK'; b='new' if m[2]==('A' if s_ else 'B') else 'same' if m[2]=='SAME' else 'old'; force=set(r)&set(must)
                    log_.append([rnd,r[0],r[-1],b,nok,ook,m[5][:80]])
                    if nok and (b=='new' or force and b=='same' or force or not ook): ok_.update(nw)
                    elif ook and b!='new' and not force: keep|=set(r); ok_.update({k:T[k] for k in r})
                    else: why_.append(f'{r[0]}-{r[-1]}: {m[5]}')
            if not why_: break
            note='\n\nAN EARLIER TRY WAS NOT ACCEPTED:\n'+'\n'.join(why_)
        T.update(ok_)
        # 27 Dec: every fresh reader names other small lines, so asking for a film without any remark never ends. From the second reading on: both readers give 8 or more,
        # no line is called wrong by both, and EVERY named line was repaired or cleared by the blind judge -> the film passes without one more full reading.
        if rnd>=r0_ and min(sc)>=8 and not both and not [k for k in todo if k not in ok_] and not [k for k in la_must(l,en,T) if not MK or k in MK]:
            la_save(n,dict(ver=4,h=h,end='PASS',**({'short':len(MK)} if MK else {}),settled=sorted(todo,key=K.index),first=first,score=sc,new={k:T[k] for k in K if T[k]!=T0[k]},was={k:T0[k] for k in K if T[k]!=T0[k]},rounds=R_,log=log_,at=time.strftime('%F %T'))); log(n,'LANG PASS',first,'->',sc,'lines',sum(T[k]!=T0[k] for k in K),'settled',len(todo)); return
    la_save(n,dict(ver=4,h=h,end='READ',first=first,score=sc,new={k:T[k] for k in K if T[k]!=T0[k]},was={k:T0[k] for k in K if T[k]!=T0[k]},open=sorted((hard-keep)|set(must),key=K.index),rounds=R_,log=log_,at=time.strftime('%F %T'))); log(n,'LANG READ',first,'->',sc,'open',len((hard-keep)|set(must)))
def la_ctl():
    z=S._ex(S.d.files().list(q=f"name='sign_ctl.json' and '{S.folder}' in parents and trashed=false",pageSize=1,fields='files(id)'))['files']; return json.loads(S.d.files().get_media(fileId=z[0]['id']).execute()) if z else {}
def la_put(P):   # accepted lines only: {name:{line:[old,new]}}
    for n,c in P.items():
        f=O+n+'.json'; D=json.load(open(f,encoding='utf-8')); g={k:x[1] for k,x in c.items() if (D['tr'].get(k) or '').strip()==x[0].strip()!=x[1].strip()}
        if not g: continue
        if not os.path.exists(la_OLD+n+'.json'): open(la_OLD+n+'.json','w',encoding='utf-8').write(json.dumps(D,ensure_ascii=False))
        pas=la_W.get(n,{}); same_=pas.get('h')==la_h(D); D['tr'].update(g); D['lang28']=dict(at=time.strftime('%F %T'),lines=sorted(set((D.get('lang28') or {}).get('lines',[]))|set(g))); open(f+'.t','w',encoding='utf-8').write(json.dumps(D,ensure_ascii=False,indent=0)); os.replace(f+'.t',f)
        if pas.get('end')=='PASS' and same_: la_save(n,{**pas,'h':la_h(D),'put':time.strftime('%F %T')})
        log(n,'LANG PUT lines',len(g),'of',len(c))
def note(t):   # 27 Dec: 30 silent chats in a row -> 5 minutes without new chats (was 15)
    with LK:
        if t: MISS[0]=0
        elif not os.path.exists(STOPF):
            MISS[0]+=1
            if MISS[0]>=30 and time.time()>PAUSE[0]: PAUSE[0]=time.time()+300; MISS[0]=0; log('30 chats silent even after reminders: pausing new chats for 5 minutes')
def la_openread():
    # 28 Dec 19:50: 96 files with readers' notes 7 and 8 (373 open lines) waited for nobody and held 66 scripts: they go the same way now (was: both 8 or more, 15 lines)
    # 28 Dec: 170 files (108 good stories) ended READ: both readers gave 8 or more, but a few lines were still named after four rounds. They waited for a hand reading that nobody did. Now the
    # last proofreaders (final28) and the two choosers (choose28) get them like a passed file, and every open line goes to the choosers with the readers' own better lines.
    ch_=0
    for n,w in list(la_W.items()):
        if w.get('end')!='READ' or w.get('ver')!=4 or min(w.get('score') or [0])<7 or len(w.get('open') or [])>45 or n in la_RUN: continue
        try: D=json.load(open(O+n+'.json',encoding='utf-8'))
        except Exception: continue
        if la_h(D)!=w['h']: continue
        T0={k:(v or '').strip() for k,v in D['tr'].items()}; op={}; f=w['rounds'][-1]['faults']; nw=dict(w['new']); ws=dict(w['was'])
        for k in w['open']:
            nw.setdefault(k,T0[k]); ws.setdefault(k,T0[k]); op[k]=[[x[1],x[2]] for x in f.get(k,[]) if len(x)>2 and x[2]][:2]
        ch_+=1; log(n,'LANG OPEN lines to the choosers',len(op))
        with la_L: la_W[n]={**w,'end':'PASS','new':nw,'was':ws,'openread':op}
    if ch_:
        with la_L: json.dump(la_W,open(LF+'.t','w',encoding='utf-8'),ensure_ascii=False); os.replace(LF+'.t',LF)
la_RUN=set()
def la_safe(n):
    try: la_one(n)
    except SystemExit: raise
    except Exception as e: log(n,'LA error',type(e).__name__,str(e)[:120])
    finally: la_RUN.discard(n)
if __name__=='__main__':
    S._refresh(True); threading.Thread(target=keeper,daemon=True).start()
    POOL_=TPX(450)   # a script joins as soon as it is on the list; nobody waits for the slowest one
    while True:
        try:
            c=la_ctl().get('lang') or {}; la_put({n:x for n,x in (c.get('put') or {}).items() if n not in la_RUN}); al=[f'{i}_{l}' for i in c.get('ids',[]) for l in la_NM if os.path.exists(O+f'{i}_{l}.json')]
            la_openread()
            T_=[n for n in al if n not in la_RUN and not (la_W.get(n,{}).get('ver')==4 and la_W[n]['h']==la_h(json.load(open(O+n+'.json',encoding='utf-8'))))]
            log('LANG new',len(T_),'running',len(la_RUN),'of',len(al),'pass',sum(la_W.get(n,{}).get('end')=='PASS' and la_W[n].get('ver')==4 for n in al))
            dd_={n:json.load(open(O+n+'.json',encoding='utf-8')) for n in T_} if len(la_RUN)<420 else {}; op_=collections.Counter(n.rsplit('_',1)[0] for n in T_); sh_={n:la_marks(n,d) for n,d in dd_.items()}
            if dd_: log('LANG waiting: short checks',sum(bool(v) for v in sh_.values()),'full',sum(not v for v in sh_.values()))
            T_.sort(key=lambda n:(not sh_.get(n),op_[n.rsplit('_',1)[0]],n))   # short checks first, and the scripts with the fewest open languages
            for n in T_[:max(0,420-len(la_RUN))] if dd_ else []: la_RUN.add(n); POOL_.submit(la_safe,n)
        except SystemExit: raise
        except Exception as e: log('LANG loop',type(e).__name__,str(e)[:120])
        time.sleep(60)
