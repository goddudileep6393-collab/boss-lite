# opens one app file (kept privately on Drive) on a virtual phone. Pictures and texts go back to Drive only; this log shows short states.
import os, sys, json, time, subprocess, re, io
HERE = os.path.dirname(os.path.abspath(__file__)); exec(open(HERE + "/drive_only.py", encoding="utf-8").read())
from googleapiclient.http import MediaFileUpload
D = LaneS3(); q1 = lambda q: D._ex(D.d.files().list(q=q + " and trashed=false", orderBy="modifiedTime desc", pageSize=50, fields="files(id,name)"))["files"]
FOLDER = q1("name='EDUORBEX_BOSS_WORK' and mimeType='application/vnd.google-apps.folder'")[0]["id"]; W = "/tmp/vp/"; os.makedirs(W + "out", exist_ok=True); T0 = time.time()
def log(*a): print(round(time.time() - T0), *a, flush=True)
def fetch(n, p):
    with open(p, "wb") as o:
        dl = MediaIoBaseDownload(o, D.d.files().get_media(fileId=q1(f"name='{n}' and '{FOLDER}' in parents")[0]["id"]), chunksize=32 << 20); done = False
        while not done: _, done = dl.next_chunk(num_retries=5)
def sh(c, t=60):
    try: r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t, errors="replace"); return (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired: return "TIMEOUT"
fetch("vphone_app.apk", W + "app.apk"); fetch("vphone_cfg.json", W + "cfg.json"); C = json.load(open(W + "cfg.json")); C["api"] = os.environ.get("API") or C["api"]; PK = C["package"]; log("files here")
# 29 Dec: 26 Dec stopped only because adb was not installed. Now: 1 phone, then a 2nd and a 3rd on the same ARM machine, without any login. Only counts are logged.
IMG = "redroid/redroid:" + (os.environ.get("TAG") or "13.0.0_64only-latest"); RES = {}
log("machine", sh("uname -m; uname -r; nproc; free -g | awk 'NR==2{print $2}'").replace("\n", " "))
sh("sudo apt-get update -qq", 120); sh("sudo apt-get install -y -qq adb", 200); log("adb", sh("adb version | head -1"))
sh("sudo apt-get install -y -qq linux-modules-extra-$(uname -r)", 200); sh("sudo modprobe binder_linux devices=binder,hwbinder,vndbinder"); log("binder", sh("grep -c binder /proc/filesystems"))
if "version" not in sh("adb version"): sys.exit("no adb")
log("get phone", sh(f"docker pull -q {IMG}", 400)[-80:])
def busy():
    f = lambda: [int(z) for z in open("/proc/stat").readline().split()[1:9]]
    a = f(); time.sleep(6); b = [y - x for x, y in zip(a, f())]; return round(100 - 100 * (b[3] + b[4]) / max(1, sum(b)))
def start(k):
    port = 5554 + k; A = f"adb -s localhost:{port} "; t = time.time()
    sh(f"docker run -d --privileged --name ph{k} -p 127.0.0.1:{port}:5555 {IMG} androidboot.redroid_width=720 androidboot.redroid_height=1560 androidboot.redroid_dpi=294 androidboot.redroid_fps=15 androidboot.redroid_gpu_mode=guest", 60)
    ok = False
    while time.time() - t < 240 and not ok:
        sh(f"adb connect localhost:{port}", 10); ok = sh(A + "shell getprop sys.boot_completed", 10) == "1"; time.sleep(2)
    log("phone", k, "started", ok, "in", round(time.time() - t), "s | chips", sh(A + "shell getprop ro.product.cpu.abilist"))
    if not ok: log("state", sh(f"docker ps -a --format '{{{{.Status}}}}'; docker logs ph{k} 2>&1 | tail -5")[-400:]); return None
    r = sh(A + f"install -g {W}app.apk", 300); log("phone", k, "install", r[-160:].replace(PK, "APP")); return A if "Success" in r else None
def look(k, A, n):
    f = f"{W}out/p{k}_{n}"; sh(A + f"exec-out screencap -p > {f}.png", 40); t = time.time(); sh(A + "shell uiautomator dump /sdcard/u.xml", 40); d = round(time.time() - t, 1); sh(A + f"pull /sdcard/u.xml {f}.xml", 20)
    x = open(f + ".xml", encoding="utf-8", errors="replace").read() if os.path.exists(f + ".xml") else ""
    log("phone", k, n, "app running", bool(sh(A + f"shell pidof {PK}")), "| screen read s", d, "| texts", len(re.findall(r'text="[^"]+"', x)), "| login screen", "Log in or create" in x or "Get started" in x or "Log in" in x, "| frozen", "responding" in x)
# 29 Dec 05:20 owner: three machines at once, with 1, 2 and 3 phones. All phones of a machine start together
from concurrent.futures import ThreadPoolExecutor
NP = int(os.environ.get("PHONES") or 1)
with ThreadPoolExecutor(4) as X: PH = {k: a for k, a in zip(range(1, NP + 1), X.map(start, range(1, NP + 1))) if a}
log("PHONES ready", len(PH), "of", NP)
for A in PH.values(): sh(A + "shell pm disable-user --user 0 com.android.bluetooth"); sh(A + "shell svc bluetooth disable")   # its false Bluetooth restarts all the time
for rnd in (1, 2):   # the app is opened fresh three times on all phones together
    for A in PH.values(): sh(A + f"shell am force-stop {PK}"); SAY = sh(A + f"shell monkey --pct-syskeys 0 -p {PK} -c android.intent.category.LAUNCHER 1")
    log("round", rnd, "opened", "injected: 1" in SAY, "machine busy %", busy()); time.sleep(20)
    if PH:
        with ThreadPoolExecutor(NP) as X: list(X.map(lambda z: look(z[0], z[1], f"round{rnd}"), PH.items()))
    log("round", rnd, "waiting: machine busy %", busy(), "| memory free GB", sh("free -g | awk 'NR==2{print $7}'"))
for k, A in PH.items():
    L = sh(A + "logcat -d -t 6000", 60); open(f"{W}out/log{k}.txt", "w").write(L); log("phone", k, "crash lines", len(re.findall(r"FATAL EXCEPTION|Fatal signal", L)), "| sound outputs", sh(A + "shell dumpsys media.audio_flinger | grep -c 'Output thread'"))
A = next(iter(PH.values()), None)   # SOUNDINFO: how this phone plays sound (for the recording)
if A: open(W + "out/sound.txt", "w").write("\n=====\n".join(sh(A + "shell " + c) for c in ("'cat /vendor/etc/audio_policy_configuration.xml'", "'ls -la /vendor/lib64/hw /system/lib64/hw | grep -i audio; ls /vendor/etc | grep -i audio; ls /product/media/audio/ringtones | head -5; id; getprop ro.build.version.sdk'", "dumpsys media.audio_policy | head -150", "dumpsys media.audio_flinger | head -120", "pm list packages")))
sh(f"cd {W} && tar czf out.tgz out"); n = f"vphone_out_arm{NP}_" + time.strftime("%H%M%S") + ".tgz"
D.d.files().create(body={"name": n, "parents": [FOLDER]}, media_body=MediaFileUpload(W + "out.tgz"), fields="id").execute(num_retries=5); log("saved", n)
