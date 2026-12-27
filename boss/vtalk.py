# one phone driven step by step from a private Drive file: used to try the app's own voice chat. Pictures, screen words and sound go only to private Drive files; this log shows no words.
import subprocess as sp_
OUT_ = [None]
def upl(p, n): D.d.files().create(body={"name": n, "parents": [OUT]}, media_body=MediaFileUpload(p), fields="id").execute(num_retries=5)
def snap():
    im = Image.open(io.BytesIO(ST.getScreenshot(pb.ImageFormat(format=pb.ImageFormat.PNG), timeout=20).image)).convert("RGB"); im.thumbnail((540, 1200)); im.save(W + "t.jpg", quality=75)
def words(x): return [[html.unescape(a or b_)[:1500], c] for a, b_, c in re.findall(r'<node [^>]*?text="([^"]*)"[^>]*?content-desc="([^"]*)"[^>]*?bounds="([^"]+)"', x) if a or b_]
R_ = {}
def recstart():
    R_.update(b=[], t=time.time()); R_["call"] = ST.streamAudio(pb.AudioFormat(samplingRate=44100, channels=pb.AudioFormat.Stereo, format=pb.AudioFormat.AUD_FMT_S16), timeout=1200)
    def go():
        try:
            for p in R_["call"]: R_["b"].append((time.time() - R_["t"], p.audio, p.timestamp))
        except Exception: pass
    R_["th"] = threading.Thread(target=go, daemon=True); R_["th"].start()
def recstop(n):
    R_["call"].cancel(); R_["th"].join(5); s = b"".join(z[1] for z in R_["b"]); json.dump([[round(z[0], 4), len(z[1]), z[2], max(array.array("h", z[1][:len(z[1]) // 2 * 2]), default=0)] for z in R_["b"]], open(W + "p.json", "w")); upl(W + "p.json", f"zz_talk_{n}_packets.json"); sp_.run([FF, "-v", "error", "-y", "-f", "s16le", "-ar", "44100", "-ac", "2", "-i", "-", W + "r.flac"], input=s); upl(W + "r.flac", f"zz_talk_{n}.flac")
    sp_.run([FF, "-v", "error", "-y", "-f", "s16le", "-ar", "44100", "-ac", "2", "-i", "-", "-ac", "1", "-b:a", "160k", W + "r.mp3"], input=s); upl(W + "r.mp3", f"zz_talk_{n}.mp3"); return round(len(s) / 176400, 1)
[sh(A + f"shell settings put global {z} 0") for z in ("window_animation_scale", "transition_animation_scale", "animator_duration_scale")]; sh(A + "shell settings put global hide_error_dialogs 1"); sh(A + f"shell pm grant {PK} android.permission.RECORD_AUDIO")
last = -1; t_ = time.time(); log("talk phone ready"); first = {"id": 0, "steps": [["wait", 1]]}
while time.time() - t_ < 60 * int(os.environ.get("MINUTES", "150")):
    try:
        if first: c = first; first = None
        else:
            q = q1(f"name='zz_talk_cmd.json' and '{OUT}' in parents")
            if not q: time.sleep(3); continue
            c = json.loads(D.d.files().get_media(fileId=q[0]["id"]).execute())
        if c["id"] <= last: time.sleep(3); continue
        last = c["id"]; o = []
        for s in c["steps"]:
            k = s[0]
            try:
                if k == "press": o.append([k, press(ui_(), s[1])])
                elif k == "tap": adb("shell", "input", "tap", str(s[1]), str(s[2]))
                elif k == "swipe": adb("shell", "input", "swipe", *map(str, s[1:6]))
                elif k == "key": adb("shell", "input", "keyevent", str(s[1]))
                elif k == "paste": ST.setClipboard(pb.ClipData(text=s[1]), timeout=10); time.sleep(.6); adb("shell", "input", "keyevent", "279")
                elif k == "wait": time.sleep(s[1])
                elif k == "rec": recstart()
                elif k == "quiet":   # wait until the voice has been silent for s[1] seconds, at most s[2]
                    t0 = time.time(); la = t0; seen = False; i0 = len(R_["b"])
                    while time.time() - t0 < s[2]:
                        time.sleep(.5); new = R_["b"][i0:]; i0 += len(new)
                        for _, z, _t in new:
                            a = array.array("h"); a.frombytes(z[:len(z) // 2 * 2])
                            if max(map(abs, a[::40]), default=0) > 300: la = time.time(); seen = True
                        if time.time() - la > (s[1] if seen else s[1] + 15): break
                    o.append([k, seen, round(time.time() - t0, 1)])
                elif k == "stop": o.append([k, recstop(c["id"])])
                elif k == "shot": snap(); upl(W + "t.jpg", f"zz_talk_{c['id']}_{s[1]}.jpg")
                elif k == "sh": o.append([k, adb("shell", s[1]).decode("utf-8", "replace")[-6000:]])
                elif k == "end": sh(A + "emu kill", 20); sys.exit(0)
            except Exception as e: o.append([k, type(e).__name__])
        snap(); upl(W + "t.jpg", f"zz_talk_{c['id']}.jpg"); open(W + "t.json", "w").write(json.dumps({"out": o, "words": words(ui_())})); upl(W + "t.json", f"zz_talk_{c['id']}.json"); log("step", c["id"], "done")
    except Exception as e: log("loop", type(e).__name__); time.sleep(3)
sh(A + "emu kill", 20)
