# listening check + automatic repair for every finished real script that has no final result yet
exec(open('vp/autofix.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])
F=set(json.load(open('vp/first100.json'))); SKIP=set('083 233 362 395 857b'.split()); bad={}
while True:
    for d in sorted(os.listdir(V)):
        i=d[4:]; lg=f'zprod{i}.log'
        if i not in F or i in SKIP or bad.get(i,0)>=2 or os.path.exists(f'vp/final_{i}.json') or not os.path.exists(lg) or 'ALLDONE' not in open(lg,encoding='utf-8',errors='ignore').read(): continue
        try:
            if not os.path.exists(f'vp/asr_{i}.json'): run(['vp/asrcheck.py',i,','.join(LS)])
            fix(i)
        except Exception as e: bad[i]=bad.get(i,0)+1; log(i,'ERROR',type(e).__name__,str(e)[:200])
    time.sleep(120)
