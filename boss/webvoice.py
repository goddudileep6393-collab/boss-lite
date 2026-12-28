# test (owner 28 Dec 21:46: more speed ideas): does the Meta WEBSITE show a voice button for our login, so that voices could run in browser tabs? One free login, one page. The log shows only counts and button names; pictures go to private Drive files.
import os, sys, json, time, io, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import drive_only as DO
from googleapiclient.http import MediaFileUpload
from playwright.sync_api import sync_playwright
c, F = DO._creds(); d = DO.build("drive", "v3", credentials=c, cache_discovery=False); A = os.environ.get("ACC", "40")
def find(n):
    r = d.files().list(q=f"name='{n}' and trashed=false", orderBy="modifiedTime desc", fields="files(id,name,parents)", pageSize=5).execute(num_retries=5)["files"]; return r[0] if r else None
def get(n):
    f = find(n); return d.files().get_media(fileId=f["id"]).execute(num_retries=5) if f else None
OUT = json.loads(os.environ["OUTDIR"]) if os.environ.get("OUTDIR", "").startswith("{") else find("vphone_state_1.tgz")["parents"][0]
def up(p, n): d.files().create(body={"name": n, "parents": [OUT]}, media_body=MediaFileUpload(p), fields="id").execute(num_retries=5)
st = get(f"s2work/meta_tunnel/session_{A}.json"); ua = get(f"s2work/meta_tunnel/ua_{A}.json"); assert st, "no login file"; open("/tmp/st.json", "wb").write(st)
u = json.loads(ua) if ua else {}; ua = u.get("ua") or u.get("userAgent") if isinstance(u, dict) else u
JS = """()=>[...document.querySelectorAll('button,[role=button],a[aria-label]')].filter(b=>b.offsetParent!==null).map(b=>((b.innerText||'').trim().slice(0,30)+' | '+(b.getAttribute('aria-label')||''))).filter(t=>t.length>3).slice(0,80)"""
R = {}
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--autoplay-policy=no-user-gesture-required"])
    k = dict(storage_state="/tmp/st.json", viewport={"width": 1280, "height": 900}, locale="en-IN", timezone_id="Asia/Kolkata", permissions=["microphone"])
    if ua: k["user_agent"] = ua
    x = b.new_context(**k); g = x.new_page(); g.goto("https://www.meta.ai/", wait_until="domcontentloaded", timeout=60000); g.wait_for_timeout(9000)
    R["start"] = g.evaluate(JS); g.screenshot(path="/tmp/a.png"); up("/tmp/a.png", "zz_webvoice_start.png")
    V = [t for t in R["start"] if re.search(r"voice|talk|speak|call|convers|microphone|dictat", t, re.I)]; print("buttons", len(R["start"]), "voice-like", V, flush=True)
    for i, t in enumerate(V[:3]):
        try:
            l = t.split(" | ")[1].strip(); w = t.split(" | ")[0].strip(); (g.get_by_label(l, exact=True) if l else g.get_by_text(w, exact=True)).first.click(timeout=8000); g.wait_for_timeout(9000)
            R["after " + t] = g.evaluate(JS); g.screenshot(path=f"/tmp/b{i}.png"); up(f"/tmp/b{i}.png", f"zz_webvoice_after{i}.png"); print("after", t, "buttons", len(R["after " + t]), "text boxes", g.locator("textarea,[contenteditable=true]").count(), flush=True)
            g.goto("https://www.meta.ai/", wait_until="domcontentloaded", timeout=60000); g.wait_for_timeout(6000)
        except Exception as e: print("click", type(e).__name__, flush=True)
    b.close()
open("/tmp/r.json", "w").write(json.dumps(R)); up("/tmp/r.json", "zz_webvoice.json"); print("finished")
