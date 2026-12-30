# speed test only: public VCTK reference audio, no project data
import os,subprocess,time,glob,urllib.request,json,sys
R={};T0=time.time();H=os.getcwd();P=sys.executable
def sh(c,t=3000):
    print(f">> [{time.time()-T0:.0f}s]",c[:200],flush=True);r=subprocess.run(c,shell=True,capture_output=True,text=True,timeout=t);print(r.stdout[-500:],r.stderr[-500:],flush=True);return r.returncode
B="https://huggingface.co/Nekochu/RVC-VCTK_Voice-sample/resolve/main/M/p226/"
for u,n in(("rmvpe/Mp226rmvpe.pth","v.pth"),("rmvpe/added_IVF1161_Flat_nprobe_1_Mp226rmvpe_v2.index","v.index"),("p226.flac","ref.flac")):urllib.request.urlretrieve(B+u,n)
sh("nproc; free -g; lscpu | grep 'Model name'");R["cores"]=os.cpu_count()
sh("ffmpeg -v error -y -ss 5 -t 60 -i ref.flac -ac 1 a.wav; mkdir -p parts m0 m1 m2 m3; ffmpeg -v error -y -ss 5 -t 122.4 -i ref.flac -ac 1 -f segment -segment_time 3.4 parts/p%03d.wav")
F=sorted(glob.glob("parts/*.wav"))
for i,f in enumerate(F):os.link(f,f"m{i%4}/{os.path.basename(f)}")
sh("cd Applio && "+P+" core.py prerequisites --no-exe",1500)
def cmd(kind,src,out,f0="rmvpe",ix="0.30"):
    a=f"infer --input-path {H}/{src} --output-path {H}/{out}" if kind==1 else f"batch-infer --input-folder {H}/{src} --output-folder {H}/{out}"
    return f"cd {H}/Applio && {P} core.py {a} --pth-path {H}/v.pth --index-path {H}/v.index --f0-method {f0} --pitch 0 --index-rate {ix} --protect 0.4 --volume-envelope 0.2 --embedder-model contentvec --export-format WAV"
def tm(name,sec,f):
    t=time.time();n=f();d=time.time()-t;R[name]=dict(audio_s=sec,took_s=round(d,1),x=round(sec/d,3) if n>=len(F) else "FAILED",files=n);print("RESULT",name,R[name],flush=True)
def one():sh(cmd(1,"a.wav","a_out.wav"));return int(os.path.exists("a_out.wav"))
def batch(out,**k):
    os.makedirs(out,exist_ok=True);sh(cmd(2,"parts",out,**k));return len(glob.glob(out+"/*"))
def par():
    ps=[]
    for i in range(4):
        os.makedirs(f"q{i}",exist_ok=True);ps.append(subprocess.Popen("export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1; "+cmd(2,f"m{i}",f"q{i}"),shell=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
    for p in ps:p.wait(2400)
    return len(glob.glob("q*/*"))
print("parts",len(F))
tm("sentences_one_by_one",122.4,lambda:batch("o1"));tm("sentences_4_at_once",122.4,par);tm("sentences_fcpe",122.4,lambda:batch("o2",f0="fcpe"))
print("ALLRESULT",json.dumps(R))
