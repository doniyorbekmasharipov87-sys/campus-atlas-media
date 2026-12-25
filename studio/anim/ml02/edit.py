"""ML02 edit: flying-leaf wipes, colour matching at the joins, dialogue-free mix with separate stems. No on-screen text. Exactly 28.000 s.
Free/local only: ffmpeg + numpy + Pillow. Run: python3 edit.py   (SNEEZE = sneeze time inside K5, seconds)"""
import subprocess as sp, numpy as np, os
from PIL import Image, ImageDraw
D=os.path.dirname(os.path.abspath(__file__)); C=D+'/clips/'; W,H,FPS=1080,1920,24
TMP=os.environ.get('TMPDIR','/tmp'); OUT=D+'/ML02_v1_1080x1920.mp4'
N=[97,121,145,145,121,121]; T=15; TOTAL=672; PUNCH=22.45; BUTTON=30.0; SNEEZE=float(os.environ.get('SNEEZE','2.8'))
START=[0]
for k in range(5): START.append(START[-1]+N[k]-T)
def reader(k):
    p=sp.Popen(['ffmpeg','-v','error','-i',f'{C}K{k}.mp4','-vf',f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.45:5:5:0','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE,bufsize=W*H*3)
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: return
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
def leaf(L,col):
    s=L*2; im=Image.new('RGBA',(s,s)); d=ImageDraw.Draw(im); t=np.linspace(0,1,60); w=.27*s*np.sin(np.pi*t**.8)**1.1; x=.06*s+t*.82*s
    up=list(zip(x,s/2-w)); dn=list(zip(x,s/2+w))[::-1]; c=np.array(col)
    d.polygon(up+dn,fill=tuple(c)+(255,)); d.polygon(list(zip(x,np.full(60,s/2)))+dn,fill=tuple((c*.78).astype(int))+(255,))
    v=tuple(np.minimum(c*1.35+20,255).astype(int))+(255,); d.line([(0,s/2),(.88*s,s/2)],fill=v,width=max(2,s//60))
    for q in (.25,.4,.55,.7):
        i=int(q*59); 
        for sg in (-1,1): d.line([(x[i],s/2),(x[i]+.10*s,s/2+sg*w[i]*.8)],fill=v,width=max(1,s//110))
    return im
G=[(74,132,52),(104,158,58),(142,176,66),(52,108,56),(188,176,70),(206,140,58)]
g0=np.random.default_rng(3); SPR=[[leaf(L,G[i%6]).rotate(a,Image.BICUBIC).resize((L,L),Image.LANCZOS) for a in range(0,360,24)] for i,L in enumerate((90,120,150,190,240,300,130,170,210,260,110,340))]
def swarm(seed):
    g=np.random.default_rng(seed); return [(g.normal(0,150),g.uniform(-120,H+60),int(g.integers(12)),g.uniform(0,15),g.choice([-1,1])*g.uniform(6,16),g.uniform(.8,1.25),g.uniform(0,6.28)) for _ in range(105)]
YY=np.arange(H)[:,None].astype(np.float32); XX=np.arange(W)[None].astype(np.float32)
def wipe(a,b,u,sw,seed):
    """u 0..1: a gust of leaves sweeps left to right and uncovers b"""
    e=u*u*(3-2*u); front=-420+e*(W+840); edge=front+70*np.sin(YY/210+seed)+35*np.sin(YY/83+seed*2+u*4)
    m=np.clip((edge-XX)/170+.5,0,1); m=(m*m*(3-2*m))[...,None]; im=Image.fromarray(np.clip(a*(1-m)+b*m,0,255).astype(np.uint8))
    for dx,y,s,r,sp_,v,ph in sw:
        sprs=SPR[s]; q=sprs[int(r+sp_*u)%15]; L=q.width; x=front+dx+(u-.5)*(v-1)*900-L/2; yy=y+60*np.sin(u*6+ph)-L/2
        if -L<x<W: im.paste(q,(int(x),int(yy)),q)
    return np.asarray(im)
def mean(f): return f[::8,::8].astype(np.float32).mean((0,1))
def video():
    enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',TMP+'/v.mp4'],stdin=sp.PIPE)
    tail=[]; last=None; n=0
    for k in range(1,7):
        ln=N[k-1]; cut=T if k<6 else 0; new=[]; gain=None; sw=swarm(k)
        for i,fr in enumerate(reader(k)):
            if n>=TOTAL: break
            if k>1:
                if gain is None: gain=np.clip(last/mean(fr),.9,1.1)
                w=max(0,1-i/36)
                if w>0: fr=np.clip(fr*(1+(gain-1)*w*.6),0,255).astype(np.uint8)
            if cut and i>=ln-cut: new.append(fr.copy()); last=mean(fr); continue
            if k>1 and i<T: fr=wipe(tail[i].astype(np.float32),fr.astype(np.float32),(i+.5)/T,sw,k)
            enc.stdin.write(fr.tobytes()); n+=1
        tail=new
    enc.stdin.close(); assert enc.wait()==0 and n==TOTAL,n
SR=48000; TS=TOTAL*SR//FPS
def wav(p):
    b=sp.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout; return np.frombuffer(b,np.float32).reshape(-1,2).astype(np.float64)
def rms(a): m=np.abs(a).max(1); return np.sqrt((a[m>m.max()*.05]**2).mean())
def gust(dur,seed):
    g=np.random.default_rng(seed); n=int(dur*SR); x=g.normal(size=(n,2)); F=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(n,1/SR); F*=(np.exp(-(np.log((f+1)/2600)/.75)**2))[:,None]
    x=np.fft.irfft(F,n,axis=0); t=np.linspace(0,1,n); e=np.sin(np.pi*t)**2*(.6+.4*np.abs(np.interp(t,np.linspace(0,1,40),g.uniform(-1,1,40)))); p=np.stack([1-t*.7,.3+t*.7],1); x=x*e[:,None]*p; return x/np.abs(x).max()
def save(n,a): sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','aac','-b:a','192k',f'{D}/stems/{n}.m4a'],input=a.astype(np.float32).tobytes(),check=True)
def score():
    """take 1 up to the silence before the sneeze; its orchestral punchline exactly after the sneeze; warm finale of take 2, last hit just before the end"""
    a=wav(C+'music.mp3'); b=wav(C+'music2.mp3'); a=a*(.075/rms(a[:22*SR])); b=b*(.075/rms(b[23*SR:30*SR])); m=np.zeros((TS,2)); sn=START[4]/FPS+SNEEZE
    def put(x,at,fi,fo):
        x=x.copy(); i=int(fi*SR); o=int(fo*SR); x[:i]*=np.sin(np.linspace(0,np.pi/2,i))[:,None]; x[-o:]*=np.cos(np.linspace(0,np.pi/2,o))[:,None]; q=int(at*SR); x=x[:TS-q]; m[q:q+len(x)]+=x
    put(a[:int((sn-.1)*SR)],0,.01,.3); put(a[int(PUNCH*SR):int((PUNCH+1.9)*SR)],sn+.45,.01,.9)
    f0=START[5]/FPS+.1; put(b[int((BUTTON-(27.35-f0))*SR):],f0,.5,.05); return m
def audio():
    os.makedirs(D+'/stems',exist_ok=True); fx=np.zeros((TS+2*SR,2)); tr=fx.copy()
    for k in range(6):
        a=wav(f'{C}K{k+1}.mp4'); a=a*(.12/rms(a)); a=a[:int(N[k]/FPS*SR)]; fi=int((T if k else 1)/FPS*SR); fo=int(T/FPS*SR)
        a[:fi]*=np.sin(np.linspace(0,np.pi/2,fi))[:,None]
        if k<5: a[-fo:]*=np.cos(np.linspace(0,np.pi/2,fo))[:,None]
        s=START[k]*SR//FPS; fx[s:s+len(a)]+=a
        if k: w=gust(.85,k)*.09; q=int((START[k]-3)/FPS*SR); tr[q:q+len(w)]+=w
    fx=fx[:TS]; tr=tr[:TS]; m=score()
    env=np.ones(TS); t=np.arange(TS)/SR
    def dip(a,b,lo,r=.12): 
        global_=np.interp(t,[a-r,a,b,b+.03],[1,lo,lo,1]); return global_
    sn=START[4]/FPS+SNEEZE; env*=dip(sn-.7,sn-.02,.0); env*=dip(START[3]/FPS-.55,START[3]/FPS-.05,.08)      # silence before the sneeze and before the rescue
    e=np.sqrt(np.convolve((fx**2).mean(1)[::480],np.ones(20)/20,'same')); e=np.interp(t,np.arange(len(e))*.01,e); env*=1-.45*np.clip(e/.16,0,1)     # effects always win over music
    m*=env[:,None]; f=int(.25*SR)
    for a in (fx,m): a[-f:]*=np.linspace(1,0,f)[:,None]
    save('music',m); save('effects',fx); save('transitions',tr); mix=fx+m+tr
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000',TMP+'/a.wav'],input=mix.astype(np.float32).tobytes(),check=True)
if __name__=='__main__':
    print('shot starts',[round(s/FPS,2) for s in START],'sneeze at',round(START[4]/FPS+SNEEZE,2))
    if not os.environ.get('AUDIO_ONLY'): video()
    audio(); sp.run(['ffmpeg','-v','error','-y','-i',TMP+'/v.mp4','-i',TMP+'/a.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-t','28','-movflags','+faststart',OUT],check=True)
