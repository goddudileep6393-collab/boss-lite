# one Google test phone with the Play Store and a password-protected screen page, for a hand-made voice test. The address and password go ONLY to a private Drive file. This log never shows them, nor anything typed.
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
r = sh(f'echo no | {B}avdmanager create avd -n t -k "{IMG}" -d pixel_5 --force', 90); L = sh(f"{S}/emulator/emulator -list-avds", 30); log("phone made", "t" in L.split(), "" if "t" in L.split() else r[-250:])
if "t" not in L.split(): sys.exit(1)
subprocess.Popen(f"{S}/emulator/emulator -avd t -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -memory 8192 -cores 4 -partition-size 8192 -grpc 8554 > {W}out/emu.txt 2>&1", shell=True)
for _ in range(60):
    if sh(A + "shell getprop sys.boot_completed", 15) == "1": break
    time.sleep(5)
log("phone started", sh(A + "shell getprop sys.boot_completed", 15) == "1", "| chips", sh(A + "shell getprop ro.product.cpu.abilist"))
[sh(A + "shell input keyevent 24") for _ in range(16)]
log("play store", "com.android.vending" in sh(A + "shell pm list packages com.android.vending"), "| gemini", "bard" in sh(A + "shell pm list packages com.google.android.apps.bard"), "| google app", sh(A + "shell dumpsys package com.google.android.googlequicksearchbox | grep -m1 versionName"))
sh(A + "shell settings put system screen_off_timeout 2147483647"); sh(A + "shell svc power stayon true"); sh(A + "logcat -G 64K")
sys.path.insert(0, W + "pb"); os.makedirs(W + "pb", exist_ok=True); PR = S + "/emulator/lib/"
log("control parts", sh(f"python -m grpc_tools.protoc -I{PR} --python_out={W}pb --grpc_python_out={W}pb {PR}emulator_controller.proto", 60)[-200:] or "ok")
ST = None
try:
    import grpc, emulator_controller_pb2 as pb, emulator_controller_pb2_grpc as pg
    ST = pg.EmulatorControllerStub(grpc.insecure_channel("localhost:8554", options=[("grpc.max_receive_message_length", 64 << 20)]))
except Exception as e: log("control", type(e).__name__)
sh(A + "shell am start -a android.intent.action.VIEW -d market://details?id=com.google.android.apps.bard"); time.sleep(8)
USER, PW, KEY = "phone", secrets.token_urlsafe(9), secrets.token_urlsafe(12); REC = {"on": False, "data": b"", "err": ""}; STOP = threading.Event(); BAD = [0]; SH = threading.Lock()
def adb(*a, t=30): return subprocess.run(["adb" if False else S + "/platform-tools/adb", *a], capture_output=True, timeout=t).stdout
def rec(sec):
    REC.update(on=True, data=b"", err=""); t = time.time(); b = []
    try:
        fm = pb.AudioFormat(samplingRate=44100, channels=pb.AudioFormat.Stereo, format=pb.AudioFormat.AUD_FMT_S16); call = ST.streamAudio(fm, timeout=sec + 5)
        for p in call:
            b.append(p.audio)
            if time.time() - t > sec or not REC["on"]: call.cancel(); break
    except Exception as e: REC["err"] = type(e).__name__ + " " + str(e)[:150]
    f = io.BytesIO(); w = wave.open(f, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(b"".join(b)); w.close(); REC.update(on=False, data=f.getvalue())
def mic(pcm):   # plays a sound into the phone's microphone
    fm = pb.AudioFormat(samplingRate=16000, channels=pb.AudioFormat.Mono, format=pb.AudioFormat.AUD_FMT_S16)
    try: ST.injectAudio((pb.AudioPacket(format=fm, audio=pcm[k:k + 9600]) for k in range(0, len(pcm), 9600)), timeout=300)
    except Exception as e: REC["err"] = "mic " + type(e).__name__ + " " + str(e)[:150]
PAGE = """<!doctype html><meta name=viewport content='width=device-width,initial-scale=1'><title>Phone</title><style>body{margin:0;background:#111;color:#eee;font:16px sans-serif;text-align:center}img{height:74vh;touch-action:none;border:1px solid #444;user-select:none}input{font-size:17px;padding:8px;width:58%}button{font-size:16px;padding:9px 12px;margin:3px}</style>
<div style=padding:8px><b>Gemini test phone</b><br>Tap a box in the picture, type below it, press Send.</div><img id=s draggable=false><div><input id=t type=password autocomplete=off placeholder='type here'><button onclick=snd()>Send</button><br><label><input type=checkbox style=width:auto onchange="t.type=this.checked?'text':'password'"> show what I type</label></div>
<div><button onclick="k('back')">Back</button><button onclick="k('home')">Home</button><button onclick="k('del')">Delete 1</button><button onclick="k('clear')">Clear box</button><button onclick="k('enter')">Enter</button></div><script>
const s=document.getElementById('s'),t=document.getElementById('t');let d;const P=(u,b)=>fetch(u,{method:'POST',body:JSON.stringify(b),headers:{'X-K':'__KEY__'}});
async function loop(){try{const r=await fetch('s.jpg?'+Date.now());if(r.ok){const u=URL.createObjectURL(await r.blob());const o=s.src;s.src=u;if(o)setTimeout(()=>URL.revokeObjectURL(o),500)}}catch(e){}setTimeout(loop,150)}loop();
const xy=e=>{const r=s.getBoundingClientRect();return[(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height]};s.onpointerdown=e=>{d=xy(e);e.preventDefault()};s.onpointerup=e=>{if(d){P('touch',{a:d,b:xy(e)});d=null}};
function snd(){P('text',{t:t.value});t.value=''}t.onkeydown=e=>{if(e.key=='Enter')snd()};function k(n){P('key',{n})}</script>"""
KEYS = {"back": ["4"], "home": ["3"], "del": ["67"], "enter": ["66"], "paste": ["279"], "clear": ["123"] + ["67"] * 60}
def ui_(): adb("shell", "uiautomator", "dump", "/sdcard/u.xml"); return adb("shell", "cat", "/sdcard/u.xml").decode("utf-8", "replace")
def mid(b): v = [int(x) for x in re.findall(r"\d+", b)]; return [str((v[0] + v[2]) // 2), str((v[1] + v[3]) // 2)]
def typ(t): adb("shell", "input", "text", "'" + t.replace("'", "'\\''").replace("%s", "%%s").replace(" ", "%s") + "'")
def boxes(x): return [(n, re.search(r'bounds="([^"]+)"', n)[1]) for n in re.findall(r"<node [^>]+>", x) if 'class="android.widget.EditText"' in n]
def press(x, names):
    for w in names:
        m = re.search(r'(?:text|content-desc)="' + w + r'"[^>]*bounds="([^"]+)"', x)
        if m: adb("shell", "input", "tap", *mid(m[1])); return True
    return False
class HH(BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def out(s, c, b, t="text/plain; charset=utf-8", h={}):
        b = b if isinstance(b, bytes) else str(b).encode(); s.send_response(c); s.send_header("Content-Type", t); s.send_header("Content-Length", str(len(b))); s.send_header("Cache-Control", "no-store"); [s.send_header(*x) for x in h.items()]; s.end_headers(); s.wfile.write(b)
    def ok(s):
        if BAD[0] > 40: s.out(429, "locked"); return False
        g = s.headers.get("Authorization", ""); w = "Basic " + base64.b64encode(f"{USER}:{PW}".encode()).decode()
        if hmac.compare_digest(g.encode(), w.encode()): return True
        if g: BAD[0] += 1; time.sleep(1)
        s.out(401, "password needed", h={"WWW-Authenticate": 'Basic realm="phone"'}); return False
    def do_GET(s):
        if not s.ok(): return
        u = urlparse(s.path); q = parse_qs(u.query)
        try:
            if u.path == "/": s.out(200, PAGE.replace("__KEY__", KEY), "text/html; charset=utf-8")
            elif u.path == "/s.jpg":
                with SH: b = adb("exec-out", "screencap", "-p")
                f = io.BytesIO(); im = Image.open(io.BytesIO(b)).convert("RGB"); im.thumbnail((720, 1600)); im.save(f, "JPEG", quality=70); s.out(200, f.getvalue(), "image/jpeg")
            elif u.path == "/ui": adb("shell", "uiautomator", "dump", "/sdcard/u.xml"); s.out(200, adb("shell", "cat", "/sdcard/u.xml"))
            elif u.path == "/rec": s.out(200, json.dumps(dict(on=REC["on"], bytes=len(REC["data"]), err=REC["err"], control=ST is not None)))
            elif u.path == "/rec.wav": s.out(200, REC["data"], "audio/wav")
            else: s.out(404, "no")
        except Exception as e: s.out(500, type(e).__name__)
    def do_POST(s):
        if not s.ok(): return
        if not hmac.compare_digest(s.headers.get("X-K", "").encode(), KEY.encode()): return s.out(403, "no")
        try:
            b = json.loads(s.rfile.read(min(int(s.headers.get("Content-Length", 0)), 6000000)) or b"{}"); p = urlparse(s.path).path
            if p == "/touch":
                (a, c), (e, f) = b["a"], b["b"]; v = [str(int(float(x) * m)) for x, m in ((a, 1080), (c, 2340), (e, 1080), (f, 2340))]
                adb("shell", "input", *(["tap", *v[:2]] if abs(a - e) + abs(c - f) < .02 else ["swipe", *v, "300"]))
            elif p == "/text":   # plain letters are typed; the shell gets them safely quoted
                t = str(b["t"])
                if t.isascii(): adb("shell", "input", "text", "'" + t.replace("'", "'\\''").replace("%s", "%%s").replace(" ", "%s") + "'")
                else: ST.setClipboard(pb.ClipData(text=t), timeout=10); time.sleep(.6); adb("shell", "input", "keyevent", "279")
            elif p == "/mic": threading.Thread(target=mic, args=(base64.b64decode(b["pcm"]),), daemon=True).start()
            elif p == "/key": adb("shell", "input", "keyevent", *KEYS[b["n"]])
            elif p == "/rec": threading.Thread(target=rec, args=(min(int(b.get("sec", 60)), 900),), daemon=True).start()
            elif p == "/recstop": REC["on"] = False
            elif p == "/stop": STOP.set()
            else: return s.out(404, "no")
            s.out(200, "ok")
        except Exception as e: s.out(500, type(e).__name__)
threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", 8099), HH).serve_forever, daemon=True).start()
sh(f"curl -sSL -o {W}cf https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 && chmod +x {W}cf", 90)
URL = ""
for n in range(6):   # an address counts only when it opens from outside
    CF = subprocess.Popen([W + "cf", "tunnel", "--no-autoupdate", "--protocol", "http2", "--url", "http://127.0.0.1:8099"], stdout=open(f"{W}cf{n}.txt", "w"), stderr=subprocess.STDOUT); u = ""; ok = False
    for _ in range(25):
        time.sleep(2); m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", open(f"{W}cf{n}.txt").read())
        if m: u = m[0]; break
    time.sleep(8)
    for _ in range(8 if u else 0):
        h = u[8:]; ip = re.search(r'"data":"(\d+\.\d+\.\d+\.\d+)"', sh(f"curl -s -m 8 -H 'accept: application/dns-json' 'https://1.1.1.1/dns-query?name={h}&type=A'"))
        if ip and sh(f"curl -s -m 10 -o /dev/null -w '%{{http_code}}' --resolve {h}:443:{ip[1]} {u}/") == "401": ok = True; break
        time.sleep(4)
    log("address try", n + 1, "found", bool(u), "opens", ok)
    if ok: URL = u; break
    CF.kill(); time.sleep(5)
log("page ready", bool(URL)); from googleapiclient.http import MediaIoBaseUpload
body = MediaIoBaseUpload(io.BytesIO(json.dumps(dict(url=URL, user=USER, pw=PW, key=KEY, at=time.time())).encode()), mimetype="application/json"); o = q1(f"name='gphone_link.json' and '{FOLDER}' in parents")
D.d.files().update(fileId=o[0]["id"], media_body=body).execute() if o else D.d.files().create(body={"name": "gphone_link.json", "parents": [FOLDER]}, media_body=body, fields="id").execute()
STOP.wait(int(os.environ.get("MINUTES", "170")) * 60); log("closed"); sh(A + "emu kill", 20)
