# joins one script in one language: voice pieces + the clip of every line -> one vertical video. All data is private (Drive); the log shows counts only.
import os, sys, re, json, io, tarfile, subprocess, time, glob
import numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); exec(open(HERE + "/drive_only.py", encoding="utf-8").read())
import imageio_ffmpeg; FF = imageio_ffmpeg.get_ffmpeg_exe(); RID, LG = sys.argv[1], sys.argv[2]; W = "/tmp/join/"; os.makedirs(W + "c", exist_ok=True); SR = 48000; FPS = 30; SPEED = float(os.environ.get("SPEED", "1.10")); TAG = f"_{SPEED:.2f}x"
D = LaneS3(); q1 = lambda q, n=1000: D._ex(D.d.files().list(q=q + " and trashed=false", orderBy="modifiedTime desc", pageSize=n, fields="files(id,name,size)"))["files"]
FOLDER = q1("name='EDUORBEX_BOSS_WORK' and mimeType='application/vnd.google-apps.folder'")[0]["id"]
def fetch(i, p):
    for t in range(6):
        try:
            with open(p, "wb") as o:
                dl = MediaIoBaseDownload(o, D.d.files().get_media(fileId=i), chunksize=16 << 20); done = False
                while not done: _, done = dl.next_chunk(num_retries=5)
            return
        except Exception:
            if t == 5: raise
            D._reset(); time.sleep(5 * (t + 1))
fetch(q1(f"name='join_{RID}_{LG}.tar.gz' and '{FOLDER}' in parents")[0]["id"], W + "v.tgz"); tarfile.open(W + "v.tgz").extractall(W + "v", filter="data")
sys.path.insert(0, W + "v"); s = open(W + "v/pace.py").read(); open(W + "v/pace.py", "w").write(re.sub(r"(?m)^FF=.*$", f"FF={FF!r}", s))
from tight import tight, load; from pace import pace
PC = json.load(open(W + "v/list.json", encoding="utf-8")); print("pieces", len(PC), "lines", sum(len(p["L"]) for p in PC), flush=True)
GAP = {"open": .18, "quick on": .15, "falls": .35, "firm": .38, "settles": .45, "question rises": .42}
def piece(p):   # same steps as the approved voice joiner: pauses inside a piece about 12 %, same loudness, tiny edge fades
    f = W + "v/" + p["file"]; o = W + f"v/j_{p['n']}.mp3"; pau = float(re.search(r"\(\s*(\d+)%\)", pace(f))[1]) / 100; tight(f, o, min(pau, .12) if pau > .005 else .01)
    if SPEED != 1:   # owner 22 Dec: the finished voice is 10% faster, same pitch
        subprocess.run([FF, "-v", "error", "-y", "-i", o, "-af", f"atempo={SPEED}", "-b:a", "192k", o + ".f.mp3"], check=True); os.replace(o + ".f.mp3", o)
    x = load(o).copy(); e = np.convolve(np.abs(x), np.ones(480) / 480, "same"); on = np.where(e > max(e.max() * .03, 60))[0]; a, b = max(0, on[0] - int(.03 * SR)), min(len(x), on[-1] + int(.10 * SR)); x = x[a:b].copy()
    k = int(.012 * SR); x[:k] *= np.linspace(0, 1, k); x[-k * 3:] *= np.linspace(1, 0, k * 3); return x * (3300 / np.sqrt(np.mean(x[np.abs(x) > 200] ** 2)))
with ThreadPoolExecutor(4) as x: V = list(x.map(piece, PC))
Y, T, t = [], [], 0.0
for n, (p, v) in enumerate(zip(PC, V)):
    g = np.zeros(int(max(.05, GAP.get(p["end"], .3) - .13) / SPEED * SR), np.float32) if n < len(PC) - 1 else np.zeros(int(.8 * SR), np.float32); Y += [v, g]; d = len(v) / SR; wt = [max(3, len(p["text"][k])) for k in p["L"]]; u = t
    for j, k in enumerate(p["L"]):
        e = t + d * sum(wt[:j + 1]) / sum(wt); e = e if j < len(p["L"]) - 1 else t + d + len(g) / SR; T.append([k, u, e]); u = e
    t += d + len(g) / SR
voice = np.concatenate(Y); print("voice minutes", round(t / 60, 2), flush=True)
def clip(a):
    k, s, e = a; o = W + f"c/{k}.mp4"
    if not os.path.exists(o):
        f = q1(f"name='clip_{RID}_{k}.mp4'", 5)
        if not f: return k
        fetch(f[0]["id"], o)
with ThreadPoolExecutor(6) as x: miss = [k for k in x.map(clip, T) if k]
print("clips missing", len(miss), flush=True); assert not miss
F0 = [round(s * FPS) for _, s, _ in T] + [round(t * FPS)]; amb = np.zeros(int(F0[-1] / FPS * SR) + SR, np.float32); slow = []
def seg(j):
    k = T[j][0]; n = F0[j + 1] - F0[j]; d = n / FPS; i = subprocess.run([FF, "-i", W + f"c/{k}.mp4"], capture_output=True, text=True).stderr; h, m, s_ = re.search(r"Duration: (\d+):(\d+):([\d.]+)", i).groups(); L = int(h) * 3600 + int(m) * 60 + float(s_)
    st = min(.25, max(0, L - d - .1)); r = max(1.0, (d + .1) / (L - st)); 
    if r > 1: slow.append((k, round(d, 1), round(L, 1)))
    vf = f"trim=start={st},setpts=(PTS-STARTPTS)*{r:.4f},fps={FPS},scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,format=yuv420p"
    subprocess.run([FF, "-v", "error", "-y", "-i", W + f"c/{k}.mp4", "-an", "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "3500k", "-bufsize", "7000k", "-video_track_timescale", "15360", W + f"s{j:04d}.mp4"], check=True)
    x = np.frombuffer(subprocess.run([FF, "-v", "error", "-ss", str(st), "-i", W + f"c/{k}.mp4", "-t", str(d), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32).copy()
    if len(x) > 4000:
        f = min(len(x) // 2, int(.12 * SR)); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); z = np.sqrt(np.mean(x ** 2)); x *= min(1.0, 260 / max(z, 1)); a = int(F0[j] / FPS * SR); amb[a:a + len(x)] += x[:len(amb) - a]   # scene sound about 22 dB under the voice
with ThreadPoolExecutor(3) as x: list(x.map(seg, range(len(T))))
open(W + "l.txt", "w").write("".join(f"file '{W}s{j:04d}.mp4'\n" for j in range(len(T)))); mix = amb.copy(); mix[:len(voice)] += voice; mix = np.clip(mix[:int(F0[-1] / FPS * SR)], -32000, 32000).astype(np.int16); mix.tofile(W + "a.raw"); out = W + f"video_{RID}_{LG}{TAG}.mp4"
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", W + "l.txt", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", W + "a.raw", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
i = subprocess.run([FF, "-i", out], capture_output=True, text=True).stderr; print("clips shown slower because the line is longer", len(slow), "| MB", round(os.path.getsize(out) / 1e6, 1), re.search(r"Duration: [\d:.]+", i)[0], flush=True)
json.dump({"times": T, "slow": slow}, open(W + "times.json", "w"))
def send(p, name, m):
    for t in range(6):
        try:
            rq = D.d.files().create(body={"name": name, "parents": [FOLDER]}, media_body=MediaFileUpload(p, mimetype=m, resumable=True, chunksize=8 << 20), fields="id,size"); r = None
            while r is None: _, r = rq.next_chunk(num_retries=6)
            assert int(r["size"]) == os.path.getsize(p); return
        except Exception as e:
            print("upload try", t + 1, type(e).__name__, str(e)[:160].replace(FOLDER, "*"), flush=True)
            if t == 5: raise
            D._reset(); time.sleep(10 * (t + 1))
from googleapiclient.http import MediaFileUpload
send(out, os.path.basename(out), "video/mp4"); send(W + "times.json", f"video_{RID}_{LG}{TAG}_times.json", "application/json")
print("JOINED", flush=True)
