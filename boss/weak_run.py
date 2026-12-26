# Weak scripts (owner 26 Dec): winning rewrites -> score -> 5 translations -> the same three checks as the others.
# Resumable: every finished step is marked in tr/weak_done.json. Runs with cwd = the program folder.
import os, sys, json, shutil, subprocess, collections, time

PILOT = ["166a", "560", "916a"]          # [] = every weak script
L = ("te", "hi", "ta", "kn", "ml")
LIVE = os.path.expanduser("~") + "/mb/C/Users/goddu/eduorbex_safety_1217/live/lang/"
O, BKP = LIVE + "out2/", LIVE + "orig_before_repair/"
J = lambda p: json.load(open(p, encoding="utf-8"))
def W(p, d):
    json.dump(d, open(p + ".t", "w", encoding="utf-8"), ensure_ascii=False, indent=0); os.replace(p + ".t", p)
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
MARK = "tr/weak_done.json"
done = J(MARK) if os.path.exists(MARK) else {}
def mark(k): done[k] = 1; W(MARK, done)
BK = "tr/weak_bk/"; os.makedirs(BK, exist_ok=True)
ENV = dict(os.environ, ASKPRE="wk1_", PYTHONUTF8="1")   # new chat names: an old answer for the old English must never be reused
assert os.path.exists("tr/ab3.json") and os.path.isdir("tr/rw"), "rewrite files missing"

P = collections.defaultdict(list)
for x in J("tr/ab3.json"): P[(x["id"], x["p"])].append(x)
WIN = collections.defaultdict(set)
for (i, p), v in P.items():
    if all(j["easier"] != "old" for j in v) and not all(j["natural"] == "old" for j in v): WIN[i] |= set(v[0]["labels"])
weak = J("tr/weak.json")
ids = [i for i in (PILOT or weak) if i in weak and all(os.path.exists(O + f"{i}_{l}.json") for l in L) or i in weak and os.path.exists(BK + i + "/en_new.json")]
say("weak scripts in this round", len(ids))

# 1. English: only the winning lines, only where the live line is still the one that was rewritten
for i in ids:
    d = BK + i + "/"
    if not os.path.exists(d + "en_new.json"):
        os.makedirs(d, exist_ok=True)
        for l in L: shutil.copy(O + f"{i}_{l}.json", d + f"{i}_{l}.json")
        rw, en = J(f"tr/rw/{i}.json"), J(O + f"{i}_te.json")["en"]
        ch = {k: v for k, v in rw["new"].items() if k in WIN[i] and en.get(k) == rw["en"].get(k)}
        W(d + "changes.json", {k: [en[k], v] for k, v in ch.items()}); W(d + "en_new.json", {**en, **ch})
        say(i, "English lines to change", len(ch))
    D = J(O + f"{i}_te.json") if os.path.exists(O + f"{i}_te.json") else J(d + f"{i}_te.json")
    new = J(d + "en_new.json")
    if D["en"] != new: D.update(en=new, weak_old=1); W(O + f"{i}_te.json", D)

def stage(name, items, path, args):
    """run one existing program on the items that have no mark yet; a result file without a mark is an old one and is removed"""
    todo = [x for x in items if f"{name}:{x}" not in done]
    if not todo: return
    for x in todo:
        if os.path.exists(path(x)): os.remove(path(x))
    say(name, "start", len(todo))
    r = subprocess.run([sys.executable, "-u", *args(todo)], env=ENV, timeout=4 * 3600)
    for x in todo:
        if os.path.exists(path(x)): mark(f"{name}:{x}")
    say(name, "finished", sum(f"{name}:{x}" in done for x in todo), "of", len(todo), "rc", r.returncode)

# 2. score the new English with the same two listeners
stage("score", ids, lambda i: f"tr/scr/{i}.json", lambda t: ["tr/scr.py", "pilot", ",".join(t)])
for i in ids:
    if f"score:{i}" in done: say(i, "scores after rewrite", [r["score"] for r in J(f"tr/scr/{i}.json")["readers"]])

# 3. translate the whole script again from the new English
names = [f"{i}_{l}" for i in ids if f"score:{i}" in done for l in L]
todo = [n for n in names if f"tr:{n}" not in done]
if todo:
    for n in todo:
        if os.path.exists(O + n + ".json"): os.remove(O + n + ".json")   # a copy is in tr/weak_bk
    W("tr/weak_todo.json", todo)
    code = ("import sys,json,threading\nsys.argv=['x','all']\n"
            "exec(open('tr/trd.py',encoding='utf-8').read().split(\"if __name__=='__main__':\")[0])\n"
            "S._refresh(True); threading.Thread(target=keeper,daemon=True).start()\n"
            "def go(n):\n    i,l=n.split('_'); one((i,l,json.load(open('tr/weak_bk/'+i+'/en_new.json',encoding='utf-8'))))\n"
            "with TPX(10) as x: list(x.map(go,json.load(open('tr/weak_todo.json'))))\n")
    say("translate start", len(todo))
    subprocess.run([sys.executable, "-u", "-c", code], env=ENV, timeout=4 * 3600)
    for n in todo:
        if os.path.exists(O + n + ".json"): mark(f"tr:{n}")
        else: shutil.copy(BK + n.split("_")[0] + f"/{n}.json", O + n + ".json")   # never leave a hole: the old file returns until the retry
    say("translate finished", sum(f"tr:{n}" in done for n in todo), "of", len(todo))

# 4. first-hearing repair -> meaning check -> student check -> put into the files
for name, prog, folder in (("first", "tr/fh2.py", "fhb"), ("meaning", "tr/mean.py", "mn"), ("student", "tr/stufix.py", "sf")):
    have = [n for n in names if f"tr:{n}" in done and (name == "first" or f"first:{n}" in done) and (name != "student" or f"meaning:{n}" in done)]
    stage(name, have, lambda n: f"tr/{folder}/{n}.json", lambda t: [prog, "pilot", ",".join(t)])
ap = [n for n in names if f"student:{n}" in done and f"apply:{n}" not in done]
if ap:
    for n in ap:
        if os.path.exists(BKP + n + ".json"): os.remove(BKP + n + ".json")
    r = subprocess.run([sys.executable, "-u", "tr/fhapply.py", "run", ",".join(ap)], env=ENV, timeout=3600)
    for n in ap:
        if J(O + n + ".json").get("repaired"): mark(f"apply:{n}")
    say("apply finished", sum(f"apply:{n}" in done for n in ap), "of", len(ap), "rc", r.returncode)

# 5. leave the weak list only when all five languages passed and both listeners give 8 or more
weak = J("tr/weak.json")
ok = [i for i in ids if all(f"apply:{i}_{l}" in done for l in L) and min(r["score"] for r in J(f"tr/scr/{i}.json")["readers"]) >= 8]
if ok: W("tr/weak.json", [i for i in weak if i not in ok])
say("left the weak list", len(ok), "of", len(ids), ok[:10])
