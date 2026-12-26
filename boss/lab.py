# 27 Dec: starts new helper programs of this repo without restarting the whole run (a restart costs 15 minutes of every account).
import os, sys, json, time, subprocess
H=os.path.dirname(os.path.abspath(__file__)); G=os.path.dirname(H); P={}
while True:
    try:
        r=subprocess.run(['git','-C',G,'pull','--ff-only','-q'],capture_output=True,text=True,timeout=60)
        if r.returncode: print(time.strftime('%T'),'pull',r.stderr[-150:],flush=True)
        for n in json.load(open(H+'/lab_list.json')):      # entries like "deepadd.py" or "deepadd.py#2" (a new number starts the newer text of the file)
            f=n.split('#')[0]
            if n in P or os.path.basename(f)!=f or not os.path.exists(H+'/'+f): continue
            for o in [o for o in P if o.split('#')[0]==f and P[o].poll() is None]: P[o].terminate()
            P[n]=subprocess.Popen([sys.executable,'-u',H+'/'+f],stdout=open(f'boss_logs/{f[:-3]}.log','a',encoding='utf-8'),stderr=subprocess.STDOUT); print(time.strftime('%T'),'started',n,P[n].pid,flush=True)
    except Exception as e: print(time.strftime('%T'),type(e).__name__,str(e)[:120],flush=True)
    time.sleep(60)
