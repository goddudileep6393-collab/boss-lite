# runs a program only after the first round of the explanation check is finished (owner 26 Dec: that check first, at full speed)
import sys, os, time, runpy
P = 'boss_logs/flow.log'; t0 = time.time()
while time.time() - t0 < 4500:
    try:
        if 'FLOW turn 0' in open(P, encoding='utf-8', errors='ignore').read() or 'FLOW END' in open(P, encoding='utf-8', errors='ignore').read(): break
    except Exception: pass
    time.sleep(20)
print('starts after the explanation check', time.strftime('%H:%M:%S'), flush=True)
sys.argv = sys.argv[1:]; os.execv(sys.executable, [sys.executable, '-u', *sys.argv])
