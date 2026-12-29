# 29 Dec (owner asks): memory of a text machine: 2 browsers with 10 Meta tabs each, one unused login, no question is sent. Only numbers are logged.
import os, sys, json, time, re, threading
HERE = os.path.dirname(os.path.abspath(__file__)); s_ = open(HERE + "/webvoice.py", encoding="utf-8").read(); exec(s_[:s_.index('JS = """')].replace("OUT = json.loads", "0 and json.loads"))
def mem(): m = dict(re.findall(r"(\w+):\s+(\d+)", open("/proc/meminfo").read())); return round((int(m["MemTotal"]) - int(m["MemAvailable"])) / 1048576, 1), round(int(m["MemAvailable"]) / 1048576, 1)
def cpu(t=3):
    f = lambda: [int(z) for z in open("/proc/stat").readline().split()[1:9]]
    a = f(); time.sleep(t); b = [y - x for x, y in zip(a, f())]; return round(100 - 100 * (b[3] + b[4]) / max(1, sum(b)))
print("before: used GB, free GB", mem(), flush=True); H = []
threading.Thread(target=lambda: [H.append(mem()[0]) or time.sleep(1) for _ in range(600)], daemon=True).start()
with sync_playwright() as p:
    n = 0; T = []
    for b_ in range(2):
        b = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"]); k = dict(storage_state="/tmp/st.json", viewport={"width": 1280, "height": 900}, locale="en-IN", timezone_id="Asia/Kolkata")
        if ua: k["user_agent"] = ua
        x = b.new_context(**k)
        for i in range(10):
            g = x.new_page(); T.append(g); n += 1
            try: g.goto("https://www.meta.ai/", wait_until="domcontentloaded", timeout=40000)
            except Exception as e: print("tab", type(e).__name__)
            if n in (1, 5, 10, 15, 20): g.wait_for_timeout(4000); print("tabs", n, "used GB, free GB", mem(), "busy %", cpu(), flush=True)
    for m in range(4): T[0].wait_for_timeout(12000); print("20 tabs waiting", mem(), "busy %", cpu(), flush=True)
    print("lowest and highest used GB", min(H), max(H), flush=True); os._exit(0)
