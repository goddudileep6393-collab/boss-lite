# 22 Dec boss-lite: get/put one file in the SAME Google Drive lane folder the workers use (key under s2work/ai_lane/_boss/). Counts only in logs.
import os, sys, json, io
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
d = json.loads(os.environ["DRIVE_LANE"])
c = Credentials(None, refresh_token=d["refresh_token"], token_uri="https://oauth2.googleapis.com/token", client_id=d["client_id"], client_secret=d["client_secret"], scopes=["https://www.googleapis.com/auth/drive.file"])
D = build("drive", "v3", credentials=c, cache_discovery=False); F = d["folder"]
def find(name):
    r = D.files().list(q=f"'{F}' in parents and name='{name}' and trashed=false", fields="files(id,modifiedTime)", orderBy="modifiedTime desc").execute()["files"]
    return r[0]["id"] if r else None
op, name, path = sys.argv[1], "s2work/ai_lane/_boss/" + sys.argv[2], sys.argv[3]
if op == "get":
    i = find(name)
    if not i: print("missing", sys.argv[2]); sys.exit(2)
    with open(path, "wb") as f:
        dl = MediaIoBaseDownload(f, D.files().get_media(fileId=i), chunksize=64 << 20); done = False
        while not done: _, done = dl.next_chunk()
    print("got", sys.argv[2], os.path.getsize(path))
else:
    i = find(name); m = MediaFileUpload(path, resumable=True, chunksize=64 << 20)
    if i: D.files().update(fileId=i, media_body=m).execute()
    else: D.files().create(body={"name": name, "parents": [F]}, media_body=m).execute()
    print("put", sys.argv[2], os.path.getsize(path))
