# speed test only: how many Play Store phones run together on one machine. No sign-in, no page. Only counts are logged.
import os, sys, json, time, subprocess, re, io, secrets, threading, hmac, base64, wave
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
HERE = os.path.dirname(os.path.abspath(__file__)); exec(open(HERE + "/drive_only.py", encoding="utf-8").read())
from PIL import Image
D = LaneS3(); q1 = lambda q: D._ex(D.d.files().list(q=q + " and trashed=false", orderBy="modifiedTime desc", pageSize=50, fields="files(id,name)"))["files"]
FOLDER = q1("name='EDUORBEX_BOSS_WORK' and mimeType='application/vnd.google-apps.folder'")[0]["id"]; W = "/tmp/vp/"; os.makedirs(W + "out", exist_ok=True); T0 = time.time()
def log(*a): print(round(time.time() - T0), *a, flush=True)
def sh(c, t=60):
    try: r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=t, errors="replace"); return (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired: return "TIMEOUT"
S = os.environ.get("ANDROID_HOME") or "/usr/local/lib/android/sdk"; B = S + "/cmdline-tools/latest/bin/"; A = S + "/platform-tools/adb "; IMG = "system-images;android-34;google_apis_playstore;x86_64"
sh(f"yes | {B}sdkmanager --licenses", 90); sh(f'{B}sdkmanager "emulator" "platform-tools" "{IMG}"', 600); log("image", os.path.isdir(S + "/" + IMG.replace(";", "/")))
os.environ["ANDROID_AVD_HOME"] = W + "avd"; os.makedirs(W + "avd", exist_ok=True)
def busy(t=8):
    f = lambda: [int(z) for z in open("/proc/stat").readline().split()[1:9]]
    a = f(); time.sleep(t); b = [y - x for x, y in zip(a, f())]; return round(100 - 100 * (b[3] + b[4]) / max(1, sum(b)))
log("machine", sh("nproc; free -m | awk 'NR==2{print $2}'").split())
for k in range(1, 5):
    p = 5552 + 2 * k; a = f"{S}/platform-tools/adb -s emulator-{p} "; t = time.time()
    sh(f'echo no | {B}avdmanager create avd -n t{k} -k "{IMG}" -d "Nexus 4" --force', 90)
    subprocess.Popen(f"{S}/emulator/emulator -avd t{k} -port {p} -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -memory 3072 -cores 2 > {W}out/emu{k}.txt 2>&1", shell=True)
    while time.time() - t < 300 and sh(a + "shell getprop sys.boot_completed", 10) != "1": time.sleep(4)
    up = sh(a + "shell getprop sys.boot_completed", 10) == "1"; log("phone", k, "on", up, round(time.time() - t), "s")
    time.sleep(45); q = time.time(); sh(a + "shell am start -a android.settings.SETTINGS", 30); r = round(time.time() - q, 1)
    log("phones", k, "| machine busy %", busy(), "| free MB", sh("free -m | awk 'NR==2{print $7}'"), "| opening a screen takes", r, "s")
    if not up: break
alive = [sh(f"{S}/platform-tools/adb -s emulator-{5552 + 2 * k} shell getprop sys.boot_completed", 10) == "1" for k in range(1, 5)]; log("still running", sum(alive)); time.sleep(40); log("quiet busy %", busy(20))
