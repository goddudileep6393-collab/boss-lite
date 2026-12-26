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
A = "adb -s localhost:5555 "; IMG = "redroid/redroid:" + (os.environ.get("TAG") or "13.0.0_64only-latest")
log("machine", sh("uname -m; uname -r").replace("\n", " ")); log("binder", sh("sudo apt-get update -qq > /dev/null 2>&1; sudo apt-get install -y -qq adb linux-modules-extra-$(uname -r) > /dev/null 2>&1; sudo modprobe binder_linux devices=binder,hwbinder,vndbinder; lsmod | grep -c binder; grep -c binder /proc/filesystems", 240).replace("\n", " ")[-250:])
log("get phone", sh(f"docker pull -q {IMG}", 400)[-150:]); log("start", sh(f"docker run -d --privileged --name ph -p 127.0.0.1:5555:5555 {IMG} androidboot.redroid_width=1080 androidboot.redroid_height=2340 androidboot.redroid_dpi=440 androidboot.redroid_gpu_mode=guest", 60)[-200:])
for _ in range(30):
    sh("adb connect localhost:5555", 10)
    if sh(A + "shell getprop sys.boot_completed", 10) == "1": break
    time.sleep(4)
up = sh(A + "shell getprop sys.boot_completed", 15) == "1"; log("phone started", up, "| chips", sh(A + "shell getprop ro.product.cpu.abilist"))
if not up: log("state", sh("docker ps -a --format '{{.Status}}'; docker logs ph 2>&1 | tail -5; sudo dmesg | tail -5")[-600:]); sys.exit(1)
r = sh(A + f"install -g {W}app.apk", 400); log("install", r[-200:].replace(PK, "APP"))
def shot(n):
    sh(A + f"exec-out screencap -p > {W}out/{n}.png", 40); sh(A + "shell uiautomator dump /sdcard/u.xml", 40); sh(A + f"pull /sdcard/u.xml {W}out/{n}.xml", 20)
    x = open(W + f"out/{n}.xml", encoding="utf-8", errors="replace").read() if os.path.exists(W + f"out/{n}.xml") else ""; return x
if "Success" in r:
    sh(A + "logcat -c"); sh(A + f"shell monkey -p {PK} -c android.intent.category.LAUNCHER 1")
    for n in range(1, 8):
        time.sleep(14); x = shot(f"s{n}"); alive = bool(sh(A + f"shell pidof {PK}")); front = PK in sh(A + "shell dumpsys activity activities | grep -m1 -E 'mResumedActivity|topResumedActivity'"); log("look", n, "app running", alive, "in front", front, "texts", len(re.findall(r'text="[^"]+"', x)))
    open(W + "out/log.txt", "w").write(sh(A + "logcat -d -t 6000", 60)); log("crash lines", len(re.findall(r"FATAL EXCEPTION|Fatal signal", open(W + "out/log.txt").read())))
sh(f"cd {W} && tar czf out.tgz out"); n = "vphone_out_arm_" + time.strftime("%H%M%S") + ".tgz"
D.d.files().create(body={"name": n, "parents": [FOLDER]}, media_body=MediaFileUpload(W + "out.tgz"), fields="id").execute(num_retries=5); log("saved", n)
