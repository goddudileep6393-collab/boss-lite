# 29 Dec (owner: use the login we already have): starts the saved signed-in phone and puts ONLY the app's own data into a private Drive file, for the ARM phone. This log shows only counts.
import os
HERE = os.path.dirname(os.path.abspath(__file__)); V = open(HERE + "/vlogin.py", encoding="utf-8").read()
exec(V[:V.index('PAGE = """')])
log("root", sh(A + "root", 20)[:60]); time.sleep(5); sh(A + "wait-for-device", 30); log("who", sh(A + "shell id -u"))
x = ""
for _ in range(4):
    sh(A + "shell uiautomator dump /sdcard/u.xml", 30); x = sh(A + "shell cat /sdcard/u.xml", 20)
    if "New chat" in x or "Talk" in x: break
    time.sleep(5)
log("signed in", "New chat" in x or "Talk" in x, "login page", "Log in or create" in x)
sh(A + f"shell am force-stop {PK}"); time.sleep(3); aid = sh(A + "shell settings get secure android_id")
log("accounts of the app in the phone", sh(A + "shell dumpsys account").count("Account {name"), "| sizes", sh(A + f"shell du -sm /data/data/{PK} /data/user_de/0/{PK}").replace(PK, "APP").replace("\n", " "))
log("locked keys of the app", sh(A + f"shell \"dumpsys package {PK} | grep -m1 userId=\""), sh(A + "shell ls -la /data/misc/keystore/persistent.sqlite")[-60:])
r = subprocess.run(A + f"exec-out tar -C / --exclude=cache --exclude=code_cache -czf - data/data/{PK} data/user_de/0/{PK} > {W}login.tgz", shell=True, capture_output=True, timeout=300)
for f in ("settings_ssaid.xml",): sh(A + f"pull /data/system/users/0/{f} {W}{f}", 20)
sh(A + f"shell cp /data/misc/keystore/persistent.sqlite /data/local/tmp/ks.db; {A} pull /data/local/tmp/ks.db {W}ks.db", 30)
try:
    import sqlite3; c = sqlite3.connect(W + "ks.db"); u = int(re.search(r"\d+", sh(A + f"shell \"dumpsys package {PK} | grep -m1 -E 'userId=|appId='\""))[0]); log("keys kept in the phone's lock for the app", c.execute("select count(*) from keyentry where namespace=?", (u,)).fetchone()[0])
except Exception as e: log("keys", type(e).__name__)
log("copied MB", round(os.path.getsize(W + "login.tgz") / 1e6, 1))
json.dump({"android_id": aid}, open(W + "aid.json", "w")); sh(f"cd {W} && tar czf applogin.tgz login.tgz aid.json", 60)
D.d.files().create(body={"name": "vphone_applogin.tgz", "parents": [FOLDER]}, media_body=MediaFileUpload(W + "applogin.tgz"), fields="id").execute(num_retries=5); log("saved"); sh(A + "emu kill", 20)
