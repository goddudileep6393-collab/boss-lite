# several voice scripts at once (owner 26 Dec): one picker, PAR makers in parallel, one keeper for the voice workers.
# The workers already use the tab-closing method (send, close, reopen to collect); tabs = 20 is set in startv.py at restore.
exec(open('vp/line2.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])
sys.path.insert(0,SP+'stor'); import gh
PAR=int(os.environ.get('VOICE_PAR','2')); WA=('28','30','31','32','43')
queue=sys.argv[1:]; run={}; fails=collections.Counter(); lastk=0
def workers():
    live=[x['display_title'] for st in('in_progress','queued') for x in gh.g(f'/actions/runs?status={st}&per_page=100')['workflow_runs'] if x['name']!='meta-dl' and not re.search(r'/w(3[3-9]|4[0-2])_',x['display_title'])]
    need=[a for a in WA if not any(f'/w{a}_' in x for x in live)][:max(0,12-len(live))]
    if need: log('workers',subprocess.run([sys.executable,SP+'startv.py',*need],capture_output=True,text=True,timeout=300,cwd=SP).stdout.replace('\n',' | ')[-300:])
while True:
    for i,p in list(run.items()):
        if p.poll() is None: continue
        ok='ALLDONE' in open(f'zprod{i}.log',encoding='utf-8',errors='ignore').read(); log('end',i,'finished' if ok else f'STOPPED EARLY rc {p.returncode}'); del run[i]
        if not ok: fails[i]+=1
    while len(run)<PAR:
        if queue: i=queue.pop(0)
        else:
            break   # HOLD 26 Dec: no new script voices until the explanation check is done; remove this line to go on
            b=[x for x in pick() if x[1] not in run and fails[x[1]]<2]
            B1=set(json.load(open('vp/batches.json'))[0]); b.sort(key=lambda x:x[1] not in B1)
            if not b: break
            i=b[0][1]
            if not make(i): fails[i]=9; continue
            log(i,'ready scripts',len(b))
        run[i]=subprocess.Popen([sys.executable,'-u',f'zprod{i}.py'],stdout=open(f'zprod{i}.log','a',encoding='utf-8'),stderr=subprocess.STDOUT); log('start',i,'| running',len(run))
        time.sleep(45)   # one start at a time: each new script reads the words already used by the ones before it
    if run and time.time()-lastk>120:
        lastk=time.time()
        try: workers()
        except Exception as e: log('retry',type(e).__name__,str(e)[:80])
    if not run and not queue: log('held: word test finished, script voices wait'); time.sleep(900)
    time.sleep(30)
