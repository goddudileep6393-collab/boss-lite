# several phones on ONE machine (owner 28 Dec 22:30: test 2 and 3). Every phone gets its own folder, its own ports and its own copy of the voice program. This log shows only counts.
import os, sys, time, subprocess, shutil  # disk is shown too
H = os.path.dirname(os.path.abspath(__file__)); NUMS = [int(x) for x in os.environ["NUM"].split("-")]; K = len(NUMS); PR = []
MEM = {1: 8192, 2: 6000, 3: 4300}.get(K, 3300); COR = {1: 4, 2: 3}.get(K, 2)
def one(s, a, b, n=None):
    c = s.count(a); assert c and (n is None or c == n), (a[:50], c); return s.replace(a, b)
for k, num in enumerate(NUMS):
    d = f"/tmp/slot{k}/boss"; shutil.copytree(H, d, dirs_exist_ok=True); p, g = 5554 + 2 * k, 8554 + k; R = lambda f: open(f"{d}/{f}", encoding="utf-8").read()
    v = R("vphone.py"); v = one(v, 'W = "/tmp/vp/"', f'W = "/tmp/vp{k}/"', 1); v = one(v, 'A = S + "/platform-tools/adb "', f'A = S + "/platform-tools/adb -s emulator-{p} "', 1); v = one(v, "emulator -avd t ", f"emulator -avd t -port {p} "); v = one(v, "-cores 4", f"-cores {COR}")
    open(f"{d}/vphone.py", "w", encoding="utf-8").write(v)
    v = R("vlogin.py"); v = one(v, "-grpc 8554", f"-grpc {g}", 1); v = one(v, "localhost:8554", f"localhost:{g}", 1); v = one(v, "-memory 8192", f"-memory {MEM}", 1); v = one(v, '"/platform-tools/adb", *a]', f'"/platform-tools/adb", "-s", "emulator-{p}", *a]', 1)
    v = one(v, "-name '*.lock' -delete\"", f"-name '*.lock' -delete; sed -i 's#/tmp/vp/#/tmp/vp{k}/#g' {{W}}avd/t.ini\"", 1); open(f"{d}/vlogin.py", "w", encoding="utf-8").write(v)
    if k == 1: time.sleep(150)   # the first phone also installs the phone system for all
    elif k: time.sleep(60)
    PR.append(subprocess.Popen([sys.executable, "-u", f"{d}/vagent.py"], env={**os.environ, "NUM": str(num)}))
t0 = time.time()
while any(x.poll() is None for x in PR):
    time.sleep(60); m = open("/proc/meminfo").read().split(); print("machine", round(time.time() - t0), "load", os.getloadavg()[0], "free MB", int(m[m.index("MemAvailable:") + 1]) // 1024, "disk free GB", shutil.disk_usage("/tmp").free >> 30, "phones on", sum(x.poll() is None for x in PR), flush=True)
