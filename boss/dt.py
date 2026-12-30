# voice test: private audio comes from and goes back to our private Drive; only counts and times are printed
import os,sys,json,io,time,zipfile,subprocess,collections,threading,numpy as np,parselmouth as pm
from concurrent.futures import ThreadPoolExecutor,ProcessPoolExecutor
from parselmouth.praat import call
from scipy.signal import butter,sosfiltfilt,fftconvolve
SR=44100;FF=os.environ.get('FF','ffmpeg')
#      pitch throat speed range | bass cut, low, high colour
V={'deep_man':(115,.84,.96,1,.35,0,0),'soft_woman':(180,.98,1,1,0,0,0),'man':(131,.88,1,1,.3,0,0),'older_woman':(158,.92,.93,1,.1,.1,-.1),'young_man':(150,.92,1.05,1.1,.2,0,.15),'teacher_woman':(188,.94,1.04,1.1,0,-.15,.35),'old_man':(122,.91,.87,.85,.25,.25,-.25),'calm_low_woman':(165,1.0,.95,.9,.1,.25,-.3)}
B=lambda y,a,b,o=1:sosfiltfilt(butter(o,[a/(SR/2),b/(SR/2)],'band',output='sos'),y)
def lev(y):
    e=np.sqrt((y[:len(y)//2205*2205].reshape(-1,2205)**2).mean(1));return 20*np.log10(np.sqrt((e[e>e.max()*.1]**2).mean()))
def rd(b):return np.frombuffer(subprocess.run([FF,'-v','error','-i','-','-ac','1','-ar',str(SR),'-f','f32le','-'],input=b,capture_output=True,check=True).stdout,np.float32).astype(np.float64)
def wr(y):return subprocess.run([FF,'-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','96k','-f','mp3','-'],input=y.astype(np.float32).tobytes(),capture_output=True,check=True).stdout
def f0(y):p=pm.Sound(y,SR).to_pitch(.01,90,480).selected_array['frequency'];p=p[p>0];return float(np.median(p)) if len(p) else 0.
def low(x,bs):
    if not bs:return x
    n=len(x);S=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/SR);return np.fft.irfft(S*(1-bs/(1+(f/175)**6)),n)
def warm(y,bs):return low(y+.12*B(y,150,380)+.10*B(y,2200,4800),bs)
def body(y,bs,lo,hi,g,k,t):
    y=warm(y,bs);z=(y+g*B(y,1500,5000))*k;z=np.where(abs(z)>.7,np.sign(z)*(.7+.27*np.tanh((abs(z)-.7)/.27)),z)
    if t is None:return z
    h=sosfiltfilt(butter(2,4500/(SR/2),'high',output='sos'),z);w=np.hanning(int(SR*.012));e=np.sqrt(fftconvolve(h**2,w/w.sum(),'same').clip(1e-10));z=z-h*(1-np.minimum(1,(t/e)**.6))
    return z+lo*B(z,200,600)+hi*B(z,2500,6000)
def settings(m,bs,lo,hi):
    # measured once on up to 3 minutes of the script, then used for every sentence (little memory needed)
    m=m[:SR*180];w=warm(m,bs)
    for g in np.arange(0,.85,.05):
        z=w+g*B(w,1500,5000)
        if lev(B(z,1500,5000,2))-lev(z)>=-18.5:break
    k=10**((-29-lev(B(z,450,7000,2)))/20);k=min(k,10**((-17.5-lev(z))/20));t=10**((lev(body(m,bs,lo,hi,g,k,None))-9)/20)
    z=body(m,bs,lo,hi,g,k,t);return g,k,t,.085/np.sqrt((z[abs(z)>.01]**2).mean())
def script(a):
    # one script in one language: every sentence stays its own file
    name,voice,X=a;hz,fr,rate,rng,bs,lo,hi=V[voice];t0=time.time();R=[];Y=[];F=[]
    for k,b in X:
        y=rd(b);v=np.flatnonzero(abs(y)>.01)
        if len(v)<SR*.05:R.append((k,'no sound'));continue
        y=y[max(0,v[0]-2000):v[-1]+3000];Y.append((k,y));F.append(f0(y))
    med=np.median([f for f in F if f] or [200.]);P=[];C=[];gap=np.zeros(int(.12*SR))
    for (k,y),f in zip(Y,F):
        try:
            z=call(pm.Sound(y,SR),'Change gender',90,480,fr,hz*((f or med)/med)**.5,rng,1/rate).values[0].copy();z*=.085/np.sqrt((z[abs(z)>.01]**2).mean())
            if abs(len(z)/len(y)*rate-1)>.03 or not np.isfinite(z).all():raise ValueError('length')
            n=int(.01*SR);z[:n]*=np.linspace(0,1,n);z[-n:]*=np.linspace(1,0,n);C.append((k,sum(map(len,P)) if 0 else None,len(z)));P+=[z,gap]
        except Exception as e:R.append((k,repr(e)[:60]))
    Q=[];n=0
    for p in P:
        Q.append(p);n+=len(p)
        if n>SR*180:break
    g,k0,t,v=settings(np.concatenate(Q),bs,lo,hi);O=[];cl=0;tot=0;pad=np.zeros(SR//4)
    for i,(k,_,n) in enumerate(C):
        z=np.clip(body(np.concatenate([pad,P[2*i],pad]),bs,lo,hi,g,k0,t)[len(pad):len(pad)+n]*v,-.98,.98);P[2*i]=None;cl+=int((abs(z)>=.979).sum());tot+=n
        if float(np.sqrt((z**2).mean()))<.01:R.append((k,'too quiet'))
        O.append((k,wr(z),round(n/SR,2)))
    clip=100*cl/max(1,tot)
    return name,voice,O,R,round(clip,4),round(sum(map(len,(y for _,y in Y)))/SR),round(time.time()-t0,1)
if __name__=='__main__':
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    if os.environ.get('DRIVE_LANE'):X=json.loads(os.environ['DRIVE_LANE']);CR=Credentials(None,refresh_token=X['refresh_token'],token_uri='https://oauth2.googleapis.com/token',client_id=X['client_id'],client_secret=X['client_secret'])
    TL=threading.local()
    def D():
        if not hasattr(TL,'d'):TL.d=build('drive','v3',credentials=CR,cache_discovery=False)
        return TL.d
    q=lambda s:D().files().list(q=s+' and trashed=false',fields='files(id,name)').execute(num_retries=5)['files'];T0=time.time()
    R0=q("name='EDUORBEX_BOSS_WORK' and mimeType='application/vnd.google-apps.folder'")[0]['id'];J=json.loads(D().files().get_media(fileId=q(f"name='dt_in.json' and '{R0}' in parents")[0]['id']).execute(num_retries=5))
    need=collections.defaultdict(list)
    for n,(v,K) in J.items():
        for k,i in K.items():need[i].append(k)
    G={}
    def get(i):
        z=zipfile.ZipFile(io.BytesIO(D().files().get_media(fileId=i).execute(num_retries=6)));return {k:z.read(k+'.mp3') for k in need[i]}
    with ThreadPoolExecutor(8) as ex:
        for r in ex.map(get,need):G.update(r)
    print('bundles',len(need),'sentences',len(G),'download',round(time.time()-T0),'s',flush=True);t1=time.time();sec=0;bad=[];rep={};os.makedirs('out',exist_ok=True)
    jobs=sorted(((n,v,[(k,G[k]) for k in K]) for n,(v,K) in J.items()),key=lambda a:-len(a[2]))
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for name,voice,O,R,clip,s,t in ex.map(script,jobs):
            with zipfile.ZipFile(f'out/{name}.zip','w') as z:
                for k,b,_ in O:z.writestr(k+'.mp3',b)
                z.writestr('info.json',json.dumps(dict(voice=voice,sec={k:c for k,_,c in O},bad=R)))
            sec+=s;bad+=R;rep[name]=dict(voice=voice,n=len(O),bad=R,clip=clip,sec=s,took=t)
    t2=time.time();json.dump(rep,open('out/report.json','w'));print('converted',round(sec/3600,2),'h in',round(t2-t1),'s =',round(sec/(t2-t1),1),'x real time, cores',os.cpu_count(),'problems',len(bad),flush=True)
    subprocess.run(['zip','-q','-0','-r','out.zip','out'],check=True);D().files().create(body={'name':'dt_out.zip','parents':[R0]},media_body=MediaFileUpload('out.zip',resumable=True,chunksize=50*2**20)).execute(num_retries=6);print('upload',round(time.time()-t2),'s, all',round(time.time()-T0),'s DONE')
