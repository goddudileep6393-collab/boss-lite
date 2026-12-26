# 24 Dec: 025 Kuchipudi, first production reel, exactly the approved 055e method.
# 23 Dec owner: "choose a script and complete entire reel just like this" = 055e, same method as test4 (22 Dec word-by-word prompt + a LITTLE stronger, 1.10). Resumable. Workers are started ONLY by the Boss.
import sys
SCR='C:/my video/temp/claude/s/491876707452/scratchpad/'; S=open(SCR+'ztest2.py',encoding='utf-8').read(); DRY3='dry' in sys.argv; sys.argv=['x']
HEAD=S[:S.index("PC=[]\nfor rl,Ls")]; exec(HEAD.replace('test2_1223','prodtough26')); tr=json.load(open('C:/Users/goddu/eduorbex_safety_1217/live/lang/out2/025_te.json',encoding='utf-8'))['tr']; EMO_={};LT={}
TPL=open(SCR+'vm/PROMPT_192a_word1.txt',encoding='utf-8').read()
EM55={}
for p_ in ('../../emomap/out/025.txt','../../emomap/lout/025.txt'):
    if os.path.exists(p_):
        for l in open(p_,encoding='utf-8-sig'):
            c=l.split('|')
            if len(c)>3: EM55.setdefault(c[0].strip(),c[3].strip())
FIX={'M26':[('17వ','పదిహేడవ')],'M48':[('20వ','ఇరవయ్యవ')],'M69':[('1963 లో','పంతొమ్మిది వందల అరవై మూడులో'),('school','స్కూల్')],'M35':[('classical','క్లాసికల్')],'M43':[('items','ఐటమ్స్')],'M44':[('items','ఐటమ్స్')],'M46':[('stage','స్టేజ్')],'M47':[('programme','ప్రోగ్రామ్')],'M61':[('light','లైట్')],'M68':[('academy','అకాడమీ')],'M71':[('set items','సెట్ ఐటమ్స్')],'M91':[('item','ఐటమ్')]}
SAVED={k:v for k,v in tr.items() if k=='HOOK' or re.fullmatch(r'M\d+',k)}
for k,F in FIX.items():
    for a,b in F: assert SAVED[k].count(a)==1,(k,a,SAVED[k]); SAVED[k]=SAVED[k].replace(a,b)
assert not [k for k,v in SAVED.items() if re.search('[A-Za-z0-9]',v)],[ (k,v) for k,v in SAVED.items() if re.search('[A-Za-z0-9]',v)]
def order(k): return 0 if k=='HOOK' else int(k[1:])
def sub(p,r,x):
    y,c=re.subn(p,lambda m:r,x,count=1,flags=re.S); assert c==1,p; return y
NOLAUGH={'M4','M5b','M9','M59','M61','M82','M84','M86'}; PC=[]
for ln in open(SCR+'notes_fix2.txt',encoding='utf-8'):
    if not ln.strip(): continue
    L,mood,W=ln.strip().split('|'); L=L.split(); W=re.split(r'(?<=[.?!])\s+',W); pun=[re.sub(r'\s*\([^)]*\)','',q).strip() for q in W]; t=' '.join(pun)
    e=EM55.get(L[-1],'falls') if t[-1] in '.?!' else 'open'; p={'t':t,'L':L,'end':e,'P':None,'use':None}
    if mood.startswith('REUSE'): p['use']='zt/test4_1223/'+mood.split()[1]+'.mp3'; PC.append(p); continue
    w=len(t.split()); n=len(pun); s=syl(t)/6.4; x=TPL
    assert w<=18 and syl(t)<=53 and n<=5,(L,w,syl(t))
    x=sub(r'ONLY the 3 sentences','ONLY the words' if n==1 else f'ONLY the {n} sentences',x)
    x=sub(r'SENTENCES \(17 words in total\)',f'SENTENCES ({w} words in total)',x)
    x=sub(r'1\. సుత్తి పడింది\.\n.*?ముగింపు శబ్దం\.\n','\n'.join(f'{i}. {q}' for i,q in enumerate(pun,1))+'\n',x)
    x=sub(r'All 17 words are spoken in about 7 to 7\.5 seconds',f'All {w} words are spoken in about {s:.1f} seconds',x)
    x=sub(r'In a natural speaking range',"This time the feeling is a LITTLE stronger than usual, but he is still explaining to a friend, never acting. In a natural speaking range",x)
    x=sub(r'overall mood: quiet grief, an ending:\n1\..*?\(settles\)\n',f'overall mood: {mood}:\n'+'\n'.join(f'{i}. {q}' for i,q in enumerate(W,1))+'\n',x)
    assert 'సుత్తి' not in x and 'ముగింపు' not in x
    if L[0] in NOLAUGH: x=x.replace('no coughs, music or effects.','no laugh or chuckle anywhere, no coughs, music or effects.')
    p['P']=x; PC.append(p)
SEL=[6, 10, 14, 45, 56, 60]
RISK={'కథ':'కథఅ','కథలు':'కథఅలు','కథకి':'కథఅకి','సత్యభామ':'సత్యభామఅ','చీర':'చీరఅ','ప్రేమ':'ప్రేమఅ','దూత':'దూతఅ','ప్రదర్శన':'ప్రదర్శనఅ','పొడవైన':'పొడవైనఅ','తన':'తనఅ','వెనుక':'వెనుకఅ','వేదిక':'వేదికఅ','పాత':'పాతఅ','సాధన':'సాధనఅ','మాటా':'మాటా'}
GUIDE={'ఎవరూ':'e-va-roo','కళాపాలు':'ka-laa-paa-lu (one l sound, never kallaa)','సత్యభామదీ':'sat-ya-bhaa-ma-dee','కృష్ణుడిదీ':'krish-nu-di-dee','కథకు':'ka-tha-ku','నేర్చుకునేవాళ్ళూ':'ner-chu-ku-nay-vaal-loo','పళ్లెం':'pal-lem (heavy retroflex L, tongue curled back)'}
END_="Before you send it, check two things"; NOTE="PRONUNCIATION: an extra vowel letter at the end of a word only shows that the word's last vowel must be fully heard. Say it as one natural vowel, never as a separate word and never stretched.\n\n"
for p in PC:
    x=p['P']; c=0
    for a,b in RISK.items(): x,k=re.subn('(?<![\u0C00-\u0C7F])'+a+'(?![\u0C00-\u0C7F])',b,x); c+=k
    if c: assert x.count(END_)==1; x=x.replace(END_,NOTE+END_)
    gd=[f"{w} = {r}" for w,r in GUIDE.items() if w in p['t']]
    if gd: assert x.count(END_)==1; x=x.replace(END_,"SAY THESE WORDS EXACTLY LIKE THIS (aa, ee, oo are long vowels, held clearly longer): "+"; ".join(gd)+".\n\n"+END_)
    p['P']=x; p['kind']='te fix'; p['resp']=c//2
LG={'en':('Indian English','natural everyday Indian English, the way educated people in Hyderabad talk','Hyderabad',0),'te':('Telugu','natural everyday Hyderabad Telugu','Hyderabad',0),'kn':('Kannada','natural everyday Bengaluru Kannada','Bengaluru',10),'ta':('Tamil','natural everyday Chennai Tamil','Chennai',9),'ml':('Malayalam','natural everyday Kerala Malayalam','Kochi',9),'hi':('Hindi','natural everyday Hindi','Delhi',6)}
def sy(t): return len(re.findall('[\u0905-\u0914\u0C05-\u0C14\u0B85-\u0B94\u0C85-\u0C94\u0D05-\u0D14]|[\u0915-\u0939\u0C15-\u0C39\u0B95-\u0BB9\u0C95-\u0CB9\u0D15-\u0D3A](?![\u094D\u0C4D\u0BCD\u0CCD\u0D4D])',t))
LO='C:/Users/goddu/eduorbex_safety_1217/live/lang/out2/'
def chunks(lg,rid):
    f=LO+f'{rid}_{lg}.json'
    if not os.path.exists(f): return []
    d=json.load(open(f,encoding='utf-8'))['tr']; t=' '.join(d[k] for k in sorted([k for k in d if k=='HOOK' or re.fullmatch('M[0-9]+',k)],key=order)[:40]); C=[]; cur=''
    for q in re.split('(?<=[.?!।])[ ]+',t):
        if sy(q)>32: q=q.replace(', ',',\x00')
        for u in q.split('\x00'):
            if cur and sy(cur+u)>32: C.append(cur.strip()); cur=''
            cur+=u+' '
            if u[-1:] in '.?!।' and sy(cur)>=18: C.append(cur.strip()); cur=''
    return [c for c in C if 16<=sy(c)<=34 and not re.search('[A-Za-z0-9"“‘]',c)]
SP6='C:/my video/temp/claude/s/491876707452/scratchpad/'
sy0=sy
def sy(t): return sy0(t)+int(1.25*len(re.findall('[aeiouy]+',t.lower())))+3*len(re.findall('[0-9]+',t))
PC=[]; LATE=[]
for q_ in json.load(open(SP6+'vp/tough26.json',encoding='utf-8')):
        lg,kind,tgt,t,gd=q_['lg'],q_['kind'],q_['t'],q_['v'],''
        nm_,sp,city,_w=LG[lg]
        if 1:
            W=[q.strip() for q in re.split('(?<=[.?!।])[ ]+',t) if q.strip()]; w=len(t.split()); n=len(W); x=TPL; sec=max(3,sy(t)/(4.8 if kind=='slow' else 6.0))
            x=sub(r'ONLY the 3 sentences','ONLY the words' if n==1 else f'ONLY the {n} sentences',x); x=sub('SENTENCES .17 words in total.',f'SENTENCES ({w} words in total)',x)
            L3=chr(10).join(f'{i}. {q}' for i,q in enumerate(W,1))+chr(10); i_=x.index('1. సుత్తి పడింది.'); j_=x.index('ముగింపు శబ్దం.')+len('ముగింపు శబ్దం.')+1; x=x[:i_]+L3+x[j_:]
            x=x.replace('All 17 words are spoken in about 7 to 7.5 seconds',f'All {w} words are spoken in about {sec:.0f} seconds'); i_=x.index('overall mood: quiet grief'); j_=x.index('(settles)',i_)+len('(settles)')+1; x=x[:i_]+'overall mood: '+q_['mood']+':'+chr(10)+L3+x[j_:]
            x=x.replace('natural everyday Hyderabad Telugu',sp).replace('Telugu',nm_).replace('at 145 to 155 words per minute','at a relaxed natural speed').replace('about 145 to 155 words per minute - never dragging or boring',f'the normal speed of a native {nm_} storyteller - never rush or swallow a syllable')
            assert '145' not in x and (lg=='te' or 'script' in kind or 1); x=x.replace('VOICE (the same man in every clip we make): A warm man of about 34',f'VOICE (the same man in every clip we make): A warm man of about 34, born and raised in {city}, {nm_} is his mother tongue, no accent of any other language,'); assert city in x
            z=f"PRONUNCIATION: pure native {nm_}. Every syllable and every word ending is fully heard, long and short vowels and double consonants are kept exactly."+chr(10)
            if lg=='ta' and 'ழ' in t: z+='The letter ழ is the special Tamil zh: tongue curled back without touching, never la, La, sa or ya.'+chr(10)
            if gd: z+='PRONUNCIATION NOTE (never read this note aloud): '+gd+'.'+chr(10)
            if 0: z+='A hyphen inside a word is not a pause: it only shows that both parts must be fully heard.'+chr(10)
            if 'script' in kind and lg!='te': z+='One word is written in a neighbouring script only to show its exact sound: read it as a normal '+nm_+' word, with no pause and no other accent.'+chr(10)
            if kind=='ENGLISH word': z+='The words in English capital letters are normal '+nm_+' words, written by their sound. Say them as pure native '+nm_+' words inside the sentence, never as English and never letter by letter. AA, EE, OO = long vowels.'+chr(10)
            if kind=='extra vowel': z+='An extra vowel letter only shows that this ending is fully heard: say one natural word.'+chr(10)
            if 'roman' in kind: z+=('The sentences are' if kind=='roman line' else 'One word is')+' '+nm_+' written in English letters only to show the exact sounds. Speak pure native '+nm_+', never English, no English accent. aa, ee, oo = long vowels; a single a, i, u = short; double letters are held; every last vowel is heard.'+chr(10)
            if 'long' in kind: z+='An extra vowel letter only shows that this vowel is fully heard: say one natural word, never a separate sound.'+chr(10)
            if 'respell' in kind:
                ws=sorted({q.strip('.,?!') for q in t.split() if re.search('[\u0C95-\u0CB9][.,?!]*$',q)},key=len,reverse=True)
                if not ws: continue
                for w_ in ws: x=re.sub('(?<![\u0C80-\u0CFF])'+w_+'(?![\u0C80-\u0CFF])',w_+'ಅ',x)
                z+='An extra ಅ at the end of a word only shows that its last short a must be heard: say it as one natural vowel, never as a separate word.'+chr(10)
            assert x.count(END_)==1; x=x.replace(END_,z+chr(10)+END_); (LATE if kind=='no explanation' else PC).append({'t':tgt,'L':q_['L'],'end':q_['end'],'P':x,'use':None,'kind':lg+' '+kind,'resp':sy(tgt)})
SEL=[]; PC+=LATE
json.dump([{k:p[k] for k in ('t','L','end','use','kind','resp')} for p in PC],open(OUTD+'pieces.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
if DRY3:
    N_=[p for p in PC if p['P']]; print('coverage exact; pieces',len(PC),'to make',len(N_),'words',sum(len(p['t'].split()) for p in PC),'syl min/max',min(syl(p['t']) for p in N_),max(syl(p['t']) for p in N_)); print(sorted({p['end'] for p in PC})); print(N_[4]['P'][:260],'...',N_[1]['P'][-1150:]); sys.exit()
T0=time.time(); el=lambda: round((time.time()-T0)/60,1); ACS=['28','30','31','32','43','44']; SF=OUTD+'state.json'
STT=json.load(open(SF)) if os.path.exists(SF) else {'ST':time.strftime('%d%H%M'),'jobs':{}}; ST=STT['ST']; JL=threading.RLock()
def save():
    with JL: json.dump(STT,open(SF+'.t','w')); os.replace(SF+'.t',SF)
nm=lambda n,t:f'00prodtough26_{ST}_{n+1}t{t}'; FILE=lambda n,t:OUTD+f'p{n+1:02d}_t{t}.mp3'; KEYS=set()
def fastref(force=False):   # 24 Dec: one small question (this job's files changed since the last look), not 1,500 names every 20 s -> Drive per-minute limit
    with s3.L:
        if not force and time.time()-s3.t<20: return
        now=time.time(); base=f"'{s3.folder}' in parents and trashed=false and (name contains '00prodtough26_{ST}' or name contains 'prodtough26_{ST}')"
        full=not getattr(s3,'tf',0) or now-s3.tf>1800
        q=base if full else base+" and modifiedTime > '"+time.strftime('%Y-%m-%dT%H:%M:%S',time.gmtime(s3.t-90))+"'"
        new={}; tok=None
        while True:
            r=s3._ex(s3.d.files().list(q=q,pageSize=1000,pageToken=tok,fields='nextPageToken,files(id,name,modifiedTime,size)'))
            for f in r.get('files',[]):
                o=new.get(f['name']); new[f['name']]=f if not o or f['modifiedTime']>o['modifiedTime'] else o
            tok=r.get('nextPageToken')
            if not tok: break
        if full: s3.idx=new; s3.tf=now
        else: s3.idx.update(new)
        s3.t=now
_g=g
def g(*a,**k):
    if 'POST' in a: return _g(*a,**k)   # never send a start request twice
    for i in range(6):
        try: return _g(*a,**k)
        except Exception as ex:
            if i==5: raise
            log('github read retry',type(ex).__name__); time.sleep(4*(i+1))
def runs(): return [r['display_title'] for w in ('meta_worker','meta_dl') for r in g(R+f'/actions/workflows/{w}.yml/runs?per_page=60')['workflow_runs'] if r['status']!='completed']
class _NoR2:   # 24 Dec owner: R2 and B2 are never used for workers or work, Google Drive only
    def __getattr__(self,n): raise RuntimeError('BLOCKED: R2 is not allowed ('+n+')')
s3.real=_NoR2(); type(s3)._lane=lambda self,k:True
s3._refresh=fastref; s3.t=0; s3.tf=0; B_=M.T.B
def PR(n,t):   # second and later takes: say clearly what must be heard to the very end
    x=PC[n]['P']
    if t<2 or 'SENTENCES (' not in x: return x   # 25 Dec: the short syllable prompt has no such heading
    v=x[x.index('SENTENCES ('):]; q=[re.sub(r'^\d+\. ','',l).strip() for l in v.split('\n') if re.match(r'\d+\. ',l)][:len([z for z in re.split('(?<=[.?!।])[ ]+',PC[n]['t']) if z.strip()])]
    if not q: return x
    return x.replace(END_,'LAST TIME PART OF THE TEXT WAS NOT SPOKEN. All '+str(len(q))+' sentence(s) must be heard completely, also the short ones. The last sentence is: "'+q[-1]+'" - it may be unfinished on purpose; say every word of it and stop there. Listen to your own MP3 before you send it: if any word of it is missing, make it again.\n\n'+END_,1)
def queue(n,t):
    k=f'{n},{t}'
    if k in STT['jobs']: return
    a=ACS[(n+t)%len(ACS)]; putA(a,{"name":nm(n,t),"prompt":PR(n,t),"out":f"s2work/ai_lane/{nm(n,t)}/","max_min":15,"stable_s":45,"mode":"thinking"})
    with JL: STT['jobs'][k]={'a':a,'q':time.time(),'try':0,'st':'wait'}
def dl(L,k):
    tag=f'prodtough26_{ST}_{int(time.time())}'; J=[]; dn=f's2work/ai_lane/dl/{tag}/done'
    try:
        for n,t in L:
            o=f's2work/ai_lane/dl/{tag}_{n+1}t{t}/f'; KEYS.add(o); J.append(((n,t),{'session':f"s2work/meta_tunnel/session_{STT['jobs'][f'{n},{t}']['a']}.json",'chat':chat_of(nm(n,t)),'out':o}))
        KEYS.add(dn); assert g(R)['private'] is False
        s3.put_object(Bucket=B_,Key=f's2work/ai_lane/dl/dl_{tag}.json',Body=json.dumps({'list':[j for _,j in J],'done':dn,'folder':s3.folder}).encode()); time.sleep(2)
        g(R+'/actions/workflows/meta_dl.yml/dispatches',{'ref':'main','inputs':{'job':f's2work/ai_lane/dl/dl_{tag}.json'}},'POST'); t0=time.time(); left=list(J)
        while left and time.time()-t0<1500+60*len(J):
            time.sleep(10); fin=s3._find(dn)
            for q in list(left):
                if s3._find(q[1]['out']):
                    d=s3.get_object(Bucket=B_,Key=q[1]['out'])['Body'].read(); open(FILE(*q[0])+'.t','wb').write(d); os.replace(FILE(*q[0])+'.t',FILE(*q[0])); left.remove(q)
            if fin: break
        log('batch',k,'got',len(J)-len(left),'of',len(J),'min',el())
    except Exception as e: log('batch',k,'ERROR',type(e).__name__,str(e)[:90])
    finally:
        for q in J: KEYS.discard(q[1]['out'])
        KEYS.discard(dn)
        for q in L: BUSY.discard(tuple(q))
Q='Strict Telugu voice director. Listen to this narration on its own. A flat reading is 3, a good YouTube storyteller is 8. Reply ONLY JSON: {"emotion":1-10,"natural":1-10,"why":"max 15 words"}'
def ju(f):
    for _ in range(3):
        try: j=json.loads(re.search(r'\{.*\}',gem('x',[{"text":Q},{"inline_data":{"mime_type":"audio/mp3","data":mp3b(f)}}]),re.S)[0]); return float(j['emotion']),float(j['natural'])
        except Exception: pass
BADM={'cut','cough','repeat','echo','two','sfx','laugh','laughter','chuckle','sigh','gasp'}
BADF=SP6+'vp/prodtough26_bad.json'
def badlist(): return {tuple(x) for x in json.load(open(BADF))} if os.path.exists(BADF) else set()   # takes the listening check found wrong: [piece, take]
def chk(n,t):   # 24 Dec: free laptop check - too fast (words missing) or long silence inside = not ok, made again
    import subprocess as sp_, numpy as np_
    from pace import FF as FF_
    a=np_.frombuffer(sp_.run([FF_,'-v','error','-i',FILE(n,t),'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np_.int16).astype(float)
    if (n+1,t) in badlist(): log(n+1,'take',t,'BAD heard wrong'); return dict(ok=False,emo=0,nat=0)
    if len(a)<8000: return dict(ok=False,emo=0,nat=0)
    e=np_.array([np_.sqrt((a[i:i+320]**2).mean()) for i in range(0,len(a)-320,320)]); on=np_.where(e>max(e.max()*.04,60))[0]; d=float((on[-1]-on[0])*.02); v=PC[n]['resp']/max(d,.1); g_=float(np_.diff(on).max()*.02) if len(on)>1 else 9
    ok=(v<=7.2 or PC[n]['resp']<9 or (t>=3 and v<=7.8)) and g_<=.9   # 25 Dec: from the 3rd take a slightly fast one is accepted (one clip held 4 accounts for half an hour)
    if not ok: log(n+1,'take',t,'BAD speed',round(v,1),'gap',round(g_,2))
    return dict(ok=ok,emo=9,nat=9)
CK={}; CE={}; CP=TT(3); BUSY=set(); TH=[]; bk=0; lastw=0; m1=False; lastlog=0; ACT=[n for n,p in enumerate(PC) if p['P']]
save(); log('jobs in the queue',len(STT['jobs']),'min',el())
def good(n): return [r for r in (CK[k].result() for k in CK if k[0]==n and CK[k].done() and not CK[k].exception()) if r['ok']]
def fine(n): return any(r['emo']>=4.5 and r['nat']>=5 for r in good(n))
while time.time()-T0<9*3600:
  try:
    jobs={tuple(map(int,k.split(','))):v for k,v in list(STT['jobs'].items())}; ans=[]
    for k,v in jobs.items():
        if os.path.exists(FILE(*k)):
            v['st']='got'
            if k not in CK or (CK[k].done() and CK[k].exception() and CE.get(k,0)<3): CE[k]=CE.get(k,0)+1; CK[k]=CP.submit(chk,*k)
    fastref()
    for q_ in list(s3.idx):   # 25 Dec: results that came after we stopped waiting
        m_=re.search(r'dl/prodtough26_'+ST+r'_\d+_(\d+)t(\d+)/f$',q_)
        if m_ and (kk_:=(int(m_[1])-1,int(m_[2]))) in jobs and not os.path.exists(FILE(*kk_)) and kk_ not in BUSY:
            d_=s3.get_object(Bucket=B_,Key=q_)['Body'].read()
            if len(d_)>2000: open(FILE(*kk_)+'.t','wb').write(d_); os.replace(FILE(*kk_)+'.t',FILE(*kk_)); jobs[kk_]['st']='got'; log(kk_[0]+1,'take',kk_[1],'late result collected')
    pend=[k for k,v in jobs.items() if v['st']=='wait']
    for k in pend:
        for f_ in ('result.json','answer.md','chat.json'): KEYS.add(f's2work/ai_lane/{nm(*k)}/{f_}')
    for k in [k for k in jobs if jobs[k]['st']!='wait']:
        for f_ in ('result.json','answer.md','chat.json'): KEYS.discard(f's2work/ai_lane/{nm(*k)}/{f_}')
    for k in pend:
        if k in BUSY: continue
        b_=f's2work/ai_lane/{nm(*k)}/'; s_='done' if b_+'answer.md' in s3.idx else 'sent' if b_+'result.json' in s3.idx else None   # 24 Dec: from the list only, no download per job
        if s_ not in (None,'sent','started') and s3._find(f's2work/ai_lane/{nm(*k)}/chat.json'):
            if jobs[k]['try']>=3: jobs[k]['st']='lost'; log(k[0]+1,'take',k[1],'no file came')
            elif time.time()-jobs[k].get('last',0)>120: ans.append(k)
        elif (s_ in ('sent','started') and time.time()-jobs[k].setdefault('s0',time.time())>45*60) or (s_ not in (None,'sent','started') and time.time()-jobs[k].setdefault('n0',time.time())>600): jobs[k]['st']='lost'; log(k[0]+1,'take',k[1],'lost',s_)
    vw=[a for a in ACS if any(f'/w{a}_' in q for q in RL)] if (RL:=runs()) is not None else []; act=sum(x.is_alive() for x in TH); room=max(2,5-len(vw))-act
    if ans and room>0 and (len(ans)>=10 or time.time()-lastw>240):
        L=ans[:24]; lastw=time.time(); bk+=1
        for k in L: BUSY.add(k); jobs[k]['try']+=1; jobs[k]['last']=time.time()
        q=threading.Thread(target=dl,args=(L,bk),daemon=True); q.start(); TH.append(q)
    WAIT_=sum(1 for k,v in jobs.items() if v['st']=='wait' and f's2work/ai_lane/{nm(*k)}/answer.md' not in s3.idx)   # 24 Dec: at most 20 open chats per account (4 accounts)
    left=0; FIRST_=any(f'{n},1' not in STT['jobs'] for n in ACT)
    for n in ACT:
        mine=[k for k in jobs if k[0]==n]; open_=[k for k in mine if jobs[k]['st']=='wait' or (jobs[k]['st']=='got' and (k not in CK or not CK[k].done()))]
        if fine(n) and not open_: continue   # 25 Dec owner: ONE version only; a new one is made only when a piece has a mistake
        if len(mine)==1 and FIRST_: left+=1; continue
        if open_: left+=1; continue
        if len(mine)<7 and WAIT_<80: queue(n,len(mine)+1); WAIT_+=1; left+=1; log(n+1,'retake',len(mine)+1)
    save()
    if not m1 and all(good(n) for n in ACT[:9]): m1=True; log('MINUTE1 READY min',el())
    if time.time()-lastlog>300: lastlog=time.time(); log('progress: good pieces',sum(bool(good(n)) for n in ACT),'of',len(ACT),'| files',sum(v['st']=='got' for v in jobs.values()),'of',len(jobs),'| workers',vw,'min',el())
    if not left: break
    LERR=0
  except Exception as e:
    LERR=globals().get('LERR',0)+1; log('loop error',type(e).__name__,str(e)[:120])
    if LERR>=20: log('STOPPED: same error 20 times'); os._exit(3)
  time.sleep(12)
log('NO GOOD TAKE:',[(n+1,PC[n]['L']) for n in ACT if not good(n)],'| WEAK:',[n+1 for n in ACT if good(n) and not fine(n)]); log('ALLDONE min',el()); os._exit(0)
