# speed test only: public VCTK reference audio, no project data
import os,subprocess,time,glob,urllib.request,json,sys,shutil
H=os.getcwd();P=sys.executable;B="https://huggingface.co/Nekochu/RVC-VCTK_Voice-sample/resolve/main/"
for u,m in(("F/p238/rmvpe/Fp238rmvpe.pth","v.pth"),("F/p238/rmvpe/added_IVF1617_Flat_nprobe_1_Fp238rmvpe_v2.index","v.index"),("F/p231/p231.flac","ref.flac")):urllib.request.urlretrieve(B+u,m)
os.makedirs("s",exist_ok=True);subprocess.run("ffmpeg -v error -y -ss 5 -t 176 -i ref.flac -ac 1 -f segment -segment_time 5.5 s/p%03d.wav",shell=True,check=True)
F=sorted(glob.glob("s/*.wav"))[:32]
for i in range(4):os.makedirs(f"m{i}",exist_ok=True)
for i,f in enumerate(F):shutil.copy(f,f"m{i%4}/")
subprocess.run(f"cd Applio && {P} core.py prerequisites --no-exe",shell=True,capture_output=True)
print(subprocess.run("lscpu | grep 'Model name'; lscpu | grep -oE 'amx_bf16|avx512_bf16' | sort -u",shell=True,capture_output=True,text=True).stdout,flush=True)
p="Applio/backend/infer/pipeline.py";s=open(p).read()
s=s.replace("self.x_pad = config.x_pad","self.x_pad = float(os.environ.get('XPAD','1'))").replace("self.t_pad = self.sample_rate * self.x_pad","self.t_pad = int(self.sample_rate * self.x_pad)").replace("self.t_pad_tgt = tgt_sr * self.x_pad","self.t_pad_tgt = int(tgt_sr * self.x_pad)")
assert "XPAD" in s and "int(tgt_sr" in s
a="        with torch.no_grad():";assert a in s
s=s.replace(a,"        with torch.no_grad(), torch.autocast('cpu',dtype=torch.bfloat16,enabled=os.environ.get('BF')=='1'):",1);open(p,"w").write("import os\n"+s)
import librosa,numpy as np
def mel(f):y,r=librosa.load(f,sr=16000);return librosa.power_to_db(librosa.feature.melspectrogram(y=y,sr=r,n_mels=60),ref=1,amin=1e-6)
def run(n,env,f0="rmvpe",ix="0.30"):
    ps=[];t=time.time()
    for i in range(4):
        shutil.rmtree(f"{n}{i}",ignore_errors=True);os.makedirs(f"{n}{i}")
        ps.append(subprocess.Popen(f"cd Applio && {P} core.py batch-infer --input-folder {H}/m{i} --output-folder {H}/{n}{i} --pth-path {H}/v.pth --index-path {H}/v.index --f0-method {f0} --pitch 0 --index-rate {ix} --protect 0.4 --volume-envelope 0.2 --embedder-model contentvec --export-format WAV",shell=True,env=dict(os.environ,OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",**env),stdout=open(f"{n}.log{i}","w"),stderr=subprocess.STDOUT))
    for q in ps:q.wait(700)
    d=time.time()-t;x=0;c=0
    for i in range(4):
        T=sorted(os.path.getmtime(f) for f in glob.glob(f"{n}{i}/*"));c+=len(T)
        if len(T)>1:x+=5.5*(len(T)-1)/(T[-1]-T[0])
    D=[]
    for i in range(4):
        for f in glob.glob(f"{n}{i}/*")[:3]:
            g=f.replace(n+str(i),"base"+str(i),1)
            if os.path.exists(g):a,b=mel(f),mel(g);k=min(a.shape[1],b.shape[1]);D.append(abs(a[:,:k]-b[:,:k]).mean())
    print("RESULT",json.dumps(dict(test=n,files=c,steady_x=round(x,2),with_loading_x=round(176/d,2),diff_db=round(float(np.mean(D)),2) if D else None)),flush=True)
    if c<32:print(open(f"{n}.log0").read()[-1500:],flush=True)
    else:print([l[:160] for l in open(f"{n}.log0") if 'onnx' in l.lower()][:4],flush=True)
run("base",{});run("again",{});run("pad",{"XPAD":"0.3"})
if sys.argv[1]=="a":
    run("padonnx",{"XPAD":"0.3","APPLIO_EXPERIMENTAL_ONNX_INFERENCE":"auto"});run("padonnxfcpe",{"XPAD":"0.3","APPLIO_EXPERIMENTAL_ONNX_INFERENCE":"auto"},f0="fcpe")
else:
    run("padbf16",{"XPAD":"0.3","BF":"1"});run("padnoindex",{"XPAD":"0.3"},ix="0")
print("END")
