# records the approved scripts with the app's own Read aloud button. List and results are private Drive files; this log shows only counts.
import os
HERE = os.path.dirname(os.path.abspath(__file__)); V = open(HERE + "/vlogin.py", encoding="utf-8").read()
V = V.replace('\nexec(code)\n', """\ncode = code.replace('subprocess.Popen(f"{S}/emulator', 'EMU = subprocess.Popen(f"{S}/emulator', 1).replace('emu.txt 2>&1", shell=True)', 'emu.txt 2>&1", shell=True, start_new_session=True)', 1); assert 'EMU = ' in code and 'start_new_session' in code\nexec(code)\n""", 1)
exec(V[:V.index('PAGE = """')]); exec(V[V.index("def ui_():"):V.index("def login(")])
import html, array, imageio_ffmpeg
UIT = [0]
def ui_():   # a stuck screen reading ends by itself after 12 s and is tried again (27 Dec: one hanging call blocked phones 1-5)
    for k in range(3):
        try:
            x = adb("shell", "rm -f /sdcard/u.xml; timeout -s 9 12 uiautomator dump /sdcard/u.xml >/dev/null 2>&1; cat /sdcard/u.xml", t=25).decode("utf-8", "replace")
            if "<node" in x: return x
        except subprocess.TimeoutExpired: UIT[0] += 1
        time.sleep(1.5)
    return ""
NUM = int(os.environ["NUM"]); OF = int(os.environ["OF"]); END = time.time() + 60 * int(os.environ.get("MINUTES", "300")); FF = imageio_ffmpeg.get_ffmpeg_exe()
fetch("vrec_jobs.json", W + "jobs.json"); JB = json.load(open(W + "jobs.json", encoding="utf-8")); OUT = JB["folder"]
if NUM == 99: exec(open(HERE + "/vtalk.py", encoding="utf-8").read()); sys.exit(0)   # the one phone for trying the voice chat
def have():
    r, t = set(), None
    while True:
        q = D._ex(D.d.files().list(q=f"'{OUT}' in parents and trashed=false", pageSize=1000, pageToken=t, fields="nextPageToken,files(name)")); r |= {f["name"] for f in q["files"]}; t = q.get("nextPageToken")
        if not t: return r
def up(p, n): D.d.files().create(body={"name": n, "parents": [OUT]}, media_body=MediaFileUpload(p), fields="id").execute(num_retries=5)
nrm = lambda a: " ".join(a.replace("\u200c", "").replace("\u200b", "").replace("\u200d", "").split())
texts = lambda x: [html.unescape(z) for z in re.findall(r'(?:text|content-desc)="([^"]*)"', x)]
def listen(tap, most):   # the phone sends sound data only while something plays: so press by the clock, never wait for data first
    b = []; st = {"on": 0, "last": 0}; fm = pb.AudioFormat(samplingRate=44100, channels=pb.AudioFormat.Stereo, format=pb.AudioFormat.AUD_FMT_S16); call = ST.streamAudio(fm, timeout=most + 60)
    def read():
        try:
            for p in call:
                b.append(p.audio); a = array.array("h"); a.frombytes(p.audio[:len(p.audio) // 2 * 2])
                if max((abs(z) for z in a[::40]), default=0) > 300: st["last"] = time.time(); st["on"] = st["on"] or st["last"]
        except Exception: pass
    th = threading.Thread(target=read, daemon=True); th.start(); time.sleep(1); tap(); t0 = time.time(); again = 0
    while time.time() - t0 < most:
        time.sleep(.5); now = time.time()
        if st["on"] and now - st["last"] > 5: break
        if not st["on"] and now - t0 > 14 * (again + 1):
            if again == 2: break
            again += 1; tap()   # the very first press on a fresh phone sometimes plays nothing
    call.cancel(); th.join(5); return b"".join(b), round(st["last"] - st["on"], 1) if st["on"] else 0, bool(st["on"] and time.time() - st["last"] > 4.5), again
NOTE = []; NID = [None]
def note(x):   # a small private status file, so that trouble is seen while the phone still runs
    NOTE.append([time.strftime("%H:%M:%S"), x]); open(W + "s.json", "w").write(json.dumps(NOTE[-60:])); m = MediaFileUpload(W + "s.json")
    try:
        if NID[0]: D.d.files().update(fileId=NID[0], media_body=m).execute()
        else: NID[0] = D.d.files().create(body={"name": f"zz_status_{NUM}.json", "parents": [OUT]}, media_body=m, fields="id").execute()["id"]
    except Exception as e: log("note", type(e).__name__)
def shot(tag):   # private picture of the phone when something is wrong
    try:
        p = ST.getScreenshot(pb.ImageFormat(format=pb.ImageFormat.PNG), timeout=20).image; im = Image.open(io.BytesIO(p)).convert("RGB"); im.thumbnail((540, 1200)); im.save(W + "s.jpg", quality=70); up(W + "s.jpg", f"zz_shot_{NUM}_{tag}_{time.strftime('%H%M%S')}.jpg")
    except Exception as e: log("shot", type(e).__name__)
SHOTS = [0]; NB = [0]; SIL = [0]
def health():   # machine and phone load, so that a slow phone can be explained
    def cpu(): return [int(z) for z in open("/proc/stat").readline().split()[1:9]]
    a = cpu(); time.sleep(2); b = [y - x for x, y in zip(a, cpu())]; t = max(1, sum(b)); o = {"cpu": re.search(r"model name\s*: (.*)", open("/proc/cpuinfo").read())[1][:40], "n": os.cpu_count(), "idle%": round(100 * b[3] / t), "steal%": round(100 * b[7] / t), "load": open("/proc/loadavg").read()[:14], "hung reads": UIT[0]}
    t0 = time.time(); o["ui"] = len(re.findall("<node", ui_())); o["ui s"] = round(time.time() - t0, 1)
    try: o["top"] = [" ".join(l.split()[8:12]) for l in adb("shell", "top -b -n 1 -m 6 | tail -6", t=20).decode("utf-8", "replace").splitlines()]
    except Exception as e: o["top"] = type(e).__name__
    return o
def reboot():   # a frozen phone: put the saved phone back and start this program again with the time that is left
    n = int(os.environ.get("REBOOTS", "0")) + 1
    if n > 8: log("too many phone restarts: stop"); sh(A + "emu kill", 20); sys.exit(1)
    shot("frozen"); log("phone restart", n)
    try: sh(A + "emu kill", 20)
    except Exception: pass
    time.sleep(8)
    try: os.killpg(EMU.pid, 9)   # only the phone this program started
    except ProcessLookupError: pass
    time.sleep(4); os.environ.update(REBOOTS=str(n), MINUTES=str(max(6, int((END - time.time()) / 60)))); sys.stdout.flush(); os.execv(sys.executable, [sys.executable, "-u", os.path.abspath(__file__)])
def down(): adb("shell", "input", "swipe", "540", "1300", "540", "500", "250"); time.sleep(1.2)   # to the end of the answer, where the button is
def tapread():   # reads the screen again each time, so the press lands on the button
    m = re.findall(r'content-desc="Read aloud"[^>]*bounds="([^"]+)"', ui_())
    if m: adb("shell", "input", "tap", *mid(m[-1])); P_["taps"].append(m[-1])
    else: P_["taps"].append("gone")
    if SHOTS[0] < 6: SHOTS[0] += 1; threading.Timer(3, shot, ["tap"]).start()
P_ = {}
DG = re.compile(r"[0-9₹%°$£]|\bRs\b"); RU = ("రూపా", "రుపా", "रुप", "रूप", "ரூபா", "ರೂಪಾ", "rupee")
UNIT = {"percent": ("శాతం", "प्रतिशत", "फीसद", "फ़ीसद", "சதவீத", "சதவிகித", "ಶೇಕಡ", "ಪ್ರತಿಶತ", "ಪರ್ಸೆಂಟ್", "percent"), "crore": ("కోట", "కోటి", "करोड़", "கோடி", "ಕೋಟಿ", "crore"), "lakh": ("లక్ష", "लाख", "லட்ச", "இலட்ச", "ಲಕ್ಷ", "lakh")}
UNIT.update({k + "s": v for k, v in list(UNIT.items()) if k != "percent"})
def unit_ok(x, y):   # "25 crore" may become the word for crore in the same language, but only right after a number and only if that word is really there
    Y = " ".join(y).lower()
    for i, z in enumerate(x):
        if DG.search(z): continue
        u = re.sub(r"\W+$", "", z.lower())
        if u not in UNIT or i == 0 or not DG.search(x[i - 1]) or not any(q in Y for q in UNIT[u]): return False
    return True
PU = " ,.!?…;:—–-।'\"“”‘’"
CEN = {   # the word for the hundreds in a year: 27 Dec the app wrote 1857 as 1957, 1885 as 1985
 11: ("పదకొండు వందల|నూట", "ग्यारह सौ", "ஆயிரத்து நூ", "ಸಾವಿರದ ನೂರ|ಸಾವಿರದ ಒಂದು ?ನೂರ|ಹನ್ನೊಂದು ?ನೂರ", "eleven"),
 12: ("పన్నెండు వందల|వెయ్యి రెండు వందల", "बारह सौ", "இருநூ|இரு நூ", "ಇನ್ನೂರ|ಎರಡು ?ನೂರ", "twelve"),
 13: ("పదమూడు వందల|మూడు వందల", "तेरह सौ", "முந்நூ|முன்னூ", "ಮುನ್ನೂರ|ಮೂರು ?ನೂರ", "thirteen"),
 14: ("పద్నాలుగు వందల|పధ్నాలుగు వందల|నాలుగు వందల", "चौदह सौ", "நானூ|நாநூ", "ನಾನೂರ|ನಾಲ್ಕು ?ನೂರ", "fourteen"),
 15: ("పదిహేను వందల|ఐదు వందల", "(?:पंद्रह|पन्द्रह|पंद्रह) सौ", "ஐநூ|ஐந்நூ", "ಐನೂರ|ಐದು ?ನೂರ", "fifteen"),
 16: ("పదహారు వందల|ఆరు వందల", "सोलह सौ", "அறுநூ", "ಆರುನೂರ|ಆರು ನೂರ", "sixteen"),
 17: ("పదిహేడు వందల|పదహేడు వందల|ఏడు వందల", "(?:सत्रह|सत्तरह) सौ", "எழுநூ", "ಏಳುನೂರ|ಏಳು ನೂರ", "seventeen"),
 18: ("పద్దెనిమిది వందల|పద్ధెనిమిది వందల|ఎనిమిది వందల", "(?:अठारह|अट्ठारह) सौ", "எண்ணூ|எட்டுநூ|எட்டு நூ", "ಎಂಟುನೂರ|ಎಂಟು ನೂರ|ಎಂಟ್ನೂರ", "eighteen"),
 19: ("పంతొమ్మిది వందల|తొమ్మిది వందల", "(?:उन्नीस|उन्नीस) सौ", "தொள்ளாயிர", "ಒಂಬೈನೂರ|ಒಂಬತ್ತು ?ನೂರ|ಒಂಭೈನೂರ", "nineteen")}
LG = [""]
def century(out):   # each year 1100-1999 keeps its own hundreds; other centuries may not appear more often than in the text
    l = ("te", "hi", "ta", "kn", "en").index(LG[0]) if LG[0] in ("te", "hi", "ta", "kn", "en") else -1
    if l < 0: return True
    for x, y in out:
        Y = [int(z[:2]) for z in re.findall(r"(?<![\d.])(1[1-9]\d\d)(?![\d.]*\d)", re.sub(r"\d+,\d+", "", x))]; y = y.lower()
        for c in set(Y):
            if len(re.findall(CEN[c][l], y)) < Y.count(c): return False
    return True
def nopun(s):   # marks at the edges of words do not count, the words do; a dash alone is no word
    return " ".join(w for w in (z.strip(PU) for z in nrm(s.replace("…", "… ").replace("...", "… ")).split()) if w)
def marks(s): return {m: s.count(m) for m in "?!…,."}
def punok(T, g):   # the app may change marks and numbers, never a word; questions stay questions
    f, o = numok(nopun(T), nopun(g))
    if not f and g.count("?") < T.count("?"): f = "question mark lost"
    if not f and re.search(r"[!?…]\s*[!?]{2,}", g): f = "marks doubled"
    return f, o
def numok(T, g):   # the app may only turn numbers and symbols into words: every other word must stay, in the same order. Gives (fault, list of changes)
    import difflib
    a, b = nrm(T).split(), nrm(g).split(); out = []
    for t, i1, i2, k1, k2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if t == "equal":
            if any(DG.search(z) for z in a[i1:i2]): return "number left", out
            continue
        x, y = a[i1:i2], b[k1:k2]
        if not x or not y: return "word added or lost", out
        if not unit_ok(x, y): return "other word changed", out
        if any(DG.search(z) for z in y): return "number left", out
        if len(y) > 14 * len(x): return "too much added", out
        if re.search(r"₹|\bRs\b", " ".join(x)) and not any(q in " ".join(y).lower() for q in RU): return "rupee word lost", out
        out.append([" ".join(x), " ".join(y)])
    return "", out
def one(j):
    T = j["t"]; P = {"why": ""}; press(ui_(), ["New chat"]); b = []
    for _ in range(12):
        time.sleep(2.5); x = ui_()
        if "responding" in x: press(x, ["Close app"] if "Pixel Launcher" in x else ["Wait"]); continue
        if "Turn on notifications" in x: press(x, ["Close sheet"]); continue
        b = boxes(x) or [(m[0], m[1]) for m in re.finditer(r'<node [^>]*text="(?:Ask Meta AI…|Reply…)"[^>]*bounds="([^"]+)"[^>]*>', x)]
        if b: break
    if not b: P["why"] = "no box"; P["seen"] = [z[:40] for z in texts(x) if z][:14]; NB[0] += 1; NB[0] <= 4 and shot("nobox"); P["login"] = bool(re.search(r"Log in or create|Get started with Meta AI|Password", x)); return P
    adb("shell", "input", "tap", *mid(b[-1][1])); time.sleep(1.2)
    ST.setClipboard(pb.ClipData(text=j.get("ask", "Reply with exactly the text below, word for word. Do not add, remove or change anything.\n\n") + T), timeout=10); time.sleep(.6); adb("shell", "input", "keyevent", "279"); time.sleep(1.5)
    for k_ in range(5):
        x = ui_()
        if press(x, ["Send"]): break
        if "responding" in x: press(x, ["Close app"] if "Pixel Launcher" in x else ["Wait"])
        elif k_ == 2: adb("shell", "input", "tap", *mid(b[-1][1])); time.sleep(1); adb("shell", "input", "keyevent", "279")   # paste once more
        time.sleep(2)
    else: P["why"] = "no send"; P["seen"] = [z[:40] for z in texts(x) if z][-14:]; shot("nosend"); P["stuck"] = True; return P
    c = []; got = []
    for _ in range(22):
        time.sleep(3); x = ui_(); c = texts(x)
        if j.get("ask"): got += [z for z in c if len(z) > 40 and j["ask"][:40] not in z and z not in got]   # what the app wrote, for the check
        m = re.findall(r'content-desc="Read aloud"[^>]*bounds="([^"]+)"', x)
        if m and int(mid(m[-1])[1]) < 1900: break
        if m or any(nrm(z) == nrm(T) for z in c): P["same"] = P.get("same") or any(nrm(z) == nrm(T) for z in c); down()   # a long answer hides the button below
    if j.get("ask"):
        P["got"] = got[-4:]; LG[0] = j["n"].split("_")[1]; R_ = [(punok if j.get("pun") else numok)(T, z) for z in got]; R_ = [("wrong century", o) if not f and not century(o) else (f, o) for f, o in R_]; k_ = [n for n, z in enumerate(R_) if not z[0]]
        if k_: P["same"] = True; P["pairs"] = R_[k_[-1]][1]; P["marks"] = [marks(T), marks(got[k_[-1]])]; P["got"] = [got[k_[-1]]]; T = got[k_[-1]]
        elif "Read aloud" in c:
            if got and re.match(r"Sorry, I can.t", got[-1]): SKIP.add(j["n"])   # the app refuses this part: not asked again
            P["same"] = False; P["why"] = "words: " + (R_[-1][0] if R_ else "nothing read"); return P   # not recorded; asked again
    if "Read aloud" not in c: P["why"] = "no button"; P["same"] = P.get("same") or any(nrm(z) == nrm(T) for z in c); P["seen"] = [z[:40] for z in c if z][-12:]; j_ = " ".join(z for z in c if len(z) < 200); P["limit"] = bool(re.search(r"limit|try again later|too many", j_, re.I)); return P
    m = re.findall(r'content-desc="Read aloud"[^>]*bounds="([^"]+)"', x)
    if not j.get("ask"): P["same"] = P.get("same") or any(nrm(z) == nrm(T) for z in c)
    P_["taps"] = P["taps"] = []; snd, sec, ended, again = listen(tapread, 240); w = len(T.split()); P.update(sec=sec, ended=ended, words=w, again=again)
    hol = 0
    if snd:
        a = array.array("h"); a.frombytes(snd[:len(snd) // 2 * 2]); B_ = 8820   # 50 ms pieces of 44100 stereo... two channels
        L_ = [max(map(abs, a[z:z + B_ // 2:20]), default=0) > 300 for z in range(0, len(a), B_ // 2)]
        while L_ and not L_[0]: L_.pop(0)
        while L_ and not L_[-1]: L_.pop()
        hol = round(1 - sum(L_) / len(L_), 2) if L_ else 1; P["holes"] = hol
    if hol > .35 and sec > 5: P["why"] = "sound full of holes"; SKIP.add(j["n"]); return P
    if not sec or not ended or sec < w * .22 or sec > w * .9 + 6: P["why"] = "sound short, cut or too long"; P["seen"] = [z[:40] for z in texts(ui_()) if z][-14:]; shot("nosound"); return P
    P["snd"] = snd; return P
[sh(A + f"shell settings put global {z} 0") for z in ("window_animation_scale", "transition_animation_scale", "animator_duration_scale")]; sh(A + "shell settings put global hide_error_dialogs 1"); sh(A + "shell settings put secure anr_show_background 0"); log("list", len(JB["jobs"])); note("ready"); H_ = health(); log("health", H_); note(H_); bad = 0; row = 0; n_ok = 0; todo = [j for j in JB["jobs"]]; TRY = {}; SKIP = set()
mine = lambda H: [j for j in sorted(todo, key=lambda j: (j["pri"], j["n"])) if j["n"] + ".mp3" not in H and TRY.get(j["n"], 0) < 3 and j["n"] not in SKIP]
while time.time() < END - 300:
    try: fetch("vrec_jobs.json", W + "jobs2.json"); todo = json.load(open(W + "jobs2.json", encoding="utf-8"))["jobs"]   # the newest list, about every 15 minutes
    except Exception as e: log("list kept", type(e).__name__)
    H = have(); L = mine(H); L = [j for i, j in enumerate(sorted(todo, key=lambda j: (j["pri"], j["n"]))) if i % OF == NUM - 1 and j in L] or L[(NUM - 1) * max(1, len(L) // OF):][:1] or L[:1]   # own share first, then help the others
    if not L: log("nothing left"); break
    P0 = [j for j in mine(H) if j["pri"] == 0]; L = P0[NUM - 1::OF] + [j for j in L if j["pri"]]
    for j in L[:12]:
        if time.time() > END - 300: break
        TRY[j["n"]] = TRY.get(j["n"], 0) + 1
        try: P = one(j)
        except Exception as e: P = {"why": type(e).__name__}
        snd = P.pop("snd", None)
        if snd and (P["same"] or (TRY[j["n"]] >= 2 and not j.get("ask"))):
            r = subprocess.run([FF, "-v", "error", "-y", "-f", "s16le", "-ar", "44100", "-ac", "2", "-i", "-", "-ac", "1", "-b:a", "160k", W + "x.mp3"], input=snd)
            up(W + "x.mp3", j["n"] + ".mp3"); open(W + "x.json", "w").write(json.dumps({**P, "h": j["h"], "at": time.time(), "num": NUM})); up(W + "x.json", j["n"] + ".json"); n_ok += 1; bad = 0; row = 0
        else: bad += 1; row += 1
        SIL[0] = SIL[0] + 1 if P.get('words') and not P.get('sec') else (0 if P.get('sec') else SIL[0])
        if P.get("why", "").startswith("sound short") and P.get("words") and P["sec"] and (P["sec"] < P["words"] * .1 or P["sec"] > P["words"]): SKIP.add(j["n"])   # refused or read very slowly: it is the same on every phone
        log("done", n_ok, "try", TRY[j["n"]], {k: v for k, v in P.items() if k not in ("got", "pairs")}); note([j["n"], n_ok, TRY[j["n"]], P])
        if P.get("login"): log("signed out: stop"); sh(A + "emu kill", 20); sys.exit(0)
        if P.get("limit"): log("Meta says slow down: rest 10 min"); time.sleep(600)
        elif SIL[0] >= 2: note('two takes with no sound at all: phone restart'); reboot()
        elif row >= 5: H_ = health(); log("health", H_); note(H_); reboot()
        elif bad >= 3 or P.get("stuck"): sh(A + f"shell am force-stop {PK}"); time.sleep(2); sh(A + f"shell monkey -p {PK} -c android.intent.category.LAUNCHER 1"); time.sleep(12); bad = 0
log("finished", n_ok); sh(A + "emu kill", 20)
