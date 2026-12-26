# order of the text programs (owner 26 Dec): explanation check -> repair suggestions for all -> the other text work
import sys, os, time
F = sys.argv[1]; MARK = {'flow.log': ('FLOW turn 0', 'FLOW END'), 'sign.log': ('SIGN turn 0', 'SIGN ALL END')}[F]; t0 = time.time()
while time.time() - t0 < (3000 if F == 'flow.log' else 9000):
    try:
        s = open('boss_logs/' + F, encoding='utf-8', errors='ignore').read()
        if any(m in s for m in MARK): break
    except Exception: pass
    time.sleep(20)
print('starts now, after', F, time.strftime('%H:%M:%S'), flush=True)
os.execv(sys.executable, [sys.executable, '-u', *sys.argv[2:]])
