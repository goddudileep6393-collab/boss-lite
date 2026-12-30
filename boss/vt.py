# voice test: private audio comes from and goes back to our private Drive; nothing is printed or stored in the repo
import os,sys,json,subprocess,time,glob,urllib.request,io,shutil
from concurrent.futures import ThreadPoolExecutor
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
X=json.loads(os.environ["DRIVE_LANE"]);CR=Credentials(None,refresh_token=X["refresh_token"],token_uri="https://oauth2.googleapis.com/token",client_id=X["client_id"],client_secret=X["client_secret"]);H=os.getcwd();P=sys.executable;d=build("drive","v3",credentials=CR,cache_discovery=False)
q=lambda s:d.files().list(q=s+" and trashed=false",fields="files(id,name)").execute(num_retries=5)["files"]
F=q("name='EDUORBEX_BOSS_WORK' and mimeType='application/vnd.google-apps.folder'")[0]["id"];open("in.zip","wb").write(d.files().get_media(fileId=q(f"name='rvc_vt_in.zip' and '{F}' in parents")[0]["id"]).execute(num_retries=5))
subprocess.run("unzip -q in.zip -d in",shell=True,check=True);J=json.load(open("in/j.json"))
for f in glob.glob("in/*/*.mp3"):subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1",f[:-3]+"wav"],check=True);os.remove(f)
B="https://huggingface.co/Nekochu/RVC-VCTK_Voice-sample/resolve/main/"
p="Applio/backend/infer/pipeline.py";s=open(p).read();s=s.replace("self.x_pad = config.x_pad","self.x_pad = 0.3").replace("self.t_pad = self.sample_rate * self.x_pad","self.t_pad = int(self.sample_rate * self.x_pad)").replace("self.t_pad_tgt = tgt_sr * self.x_pad","self.t_pad_tgt = int(tgt_sr * self.x_pad)");assert "int(tgt_sr" in s;open(p,"w").write(s)
subprocess.run(f"cd Applio && {P} core.py prerequisites --no-exe",shell=True,capture_output=True)
def one(v):
    n,pth,ix,pitch,src=v
    for u,e in((pth,"pth"),(ix,"index")):urllib.request.urlretrieve(B+u,f"{n}.{e}")
    os.makedirs("o_"+n,exist_ok=True);r=subprocess.run(f"cd Applio && {P} core.py batch-infer --input-folder {H}/in/{src} --output-folder {H}/o_{n} --pth-path {H}/{n}.pth --index-path {H}/{n}.index --f0-method rmvpe --pitch {pitch} --index-rate 0.30 --protect 0.4 --volume-envelope 0.2 --embedder-model contentvec --export-format WAV",shell=True,capture_output=True,text=True,env=dict(os.environ,OMP_NUM_THREADS="1"))
    c=len(glob.glob(f"o_{n}/*"));print(n,"files",c,flush=True)
    if not c:print(r.stderr[-600:])
t=time.time()
with ThreadPoolExecutor(4) as ex:list(ex.map(one,J))
print("took",round(time.time()-t));subprocess.run("zip -q -r out.zip o_*",shell=True,check=True)
d.files().create(body={"name":"rvc_vt_out.zip","parents":[F]},media_body=MediaFileUpload("out.zip")).execute(num_retries=5);print("DONE")
