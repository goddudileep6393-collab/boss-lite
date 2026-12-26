# The last scripts no job was picking up (owner 26 Dec): wording checks of scripts outside every batch, and missing voice mood marks.
# Uses the same programs as the others, one after the other. Resumable: each program skips what already has its result file.
import os, sys, json, subprocess, time
L = ("te", "hi", "ta", "kn", "ml")
IDS = "167b 389 460 448a 448b 932a 944 975 988a 989 990b 006b 014 023b 028 030b 036 037 025".split()
MOOD = "615a 629 801 987b".split()
O = os.path.expanduser("~") + "/mb/C/Users/goddu/eduorbex_safety_1217/live/lang/out2/"
EM = os.path.expanduser("~") + "/mb/C/my video/temp/claude/s/480250230144/scratchpad/emomap/out/"
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def run(*a):
    try: say(a[0], "rc", subprocess.run([sys.executable, "-u", *a], timeout=2 * 3600).returncode)
    except subprocess.TimeoutExpired: say(a[0], "stopped after 2 hours")
rep = lambda n: os.path.exists(O + n + ".json") and json.load(open(O + n + ".json", encoding="utf-8")).get("repaired")
names = [f"{i}_{l}" for i in IDS for l in L if os.path.exists(O + f"{i}_{l}.json") and not os.path.exists(f"tr/fxok/{i}_{l}.json")]
say("wording files to finish", len(names))
for prog, folder in (("tr/fh2.py", "fhb"), ("tr/mean.py", "mn"), ("tr/stufix.py", "sf")):
    t = [n for n in names if not rep(n) and not os.path.exists(f"tr/{folder}/{n}.json")]
    if t: say(folder, "to do", len(t)); run(prog, "pilot", ",".join(t))
ap = [n for n in names if not rep(n) and os.path.exists(f"tr/sf/{n}.json")]
if ap: run("tr/fhapply.py", "run", ",".join(ap))
if names:
    json.dump(IDS, open("vp/small.json", "w")); run("tr/fix100.py", "vp/small.json", "10")
m = [i for i in MOOD if not os.path.exists(EM + i + ".txt")]
if m: run("tr/emo.py", "pilot", ",".join(m))
say("SMALL END | wording files left", sum(not os.path.exists(f"tr/fxok/{n}.json") for n in names), "| mood marks left", sum(not os.path.exists(EM + i + ".txt") for i in MOOD))
