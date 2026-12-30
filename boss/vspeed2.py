# speed test only: public VCTK reference audio, no project data
import os,subprocess,time,glob,urllib.request,json,sys
k=int(sys.argv[1]);n=int(sys.argv[2]);f0=sys.argv[3];H=os.getcwd();P=sys.executable;T0=time.time()
B="https://huggingface.co/Nekochu/RVC-VCTK_Voice-sample/resolve/main/M/p226/"
for u,m in(("rmvpe/Mp226rmvpe.pth","v.pth"),("rmvpe/added_IVF1161_Flat_nprobe_1_Mp226rmvpe_v2.index","v.index"),("p226.flac","ref.flac")):urllib.request.urlretrieve(B+u,m)
for i in range(n):
    os.makedirs(f"m{i%k}",exist_ok=True);subprocess.run(f"ffmpeg -v error -y -ss {5+i*40} -t 40 -i ref.flac -ac 1 m{i%k}/p{i}.wav",shell=True,check=True)
subprocess.run(f"cd Applio && {P} core.py prerequisites --no-exe",shell=True,capture_output=True)
print("ready",round(time.time()-T0),"s",flush=True);t=time.time();ps=[]
for i in range(k):
    os.makedirs(f"q{i}",exist_ok=True)
    ps.append(subprocess.Popen(f"export OMP_NUM_THREADS={max(1,4//k)} MKL_NUM_THREADS={max(1,4//k)}; cd Applio && {P} core.py batch-infer --input-folder {H}/m{i} --output-folder {H}/q{i} --pth-path {H}/v.pth --index-path {H}/v.index --f0-method {f0} --pitch 0 --index-rate 0.30 --protect 0.4 --volume-envelope 0.2 --embedder-model contentvec --export-format WAV",shell=True,stdout=open(f"l{i}","w"),stderr=subprocess.STDOUT))
for p in ps:p.wait(900)
d=time.time()-t;o=[x for x in glob.glob("q*/*") if os.path.getsize(x)>1e6]
print("RESULT",json.dumps(dict(at_once=k,f0=f0,files=len(o),want=n,audio_s=n*40,took_s=round(d,1),x=round(n*40/d,3) if len(o)==n else "FAILED")),flush=True)
print(open("l0").read()[-900:])
if len(o)!=n:sys.exit(1)
