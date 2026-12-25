"""ML01 v2 edit: bubble-wipe transitions, colour matching at the joins, seamless loop, English voice, ducked music. No on-screen text.
Free/local only: ffmpeg + numpy + Pillow. Run: python3 edit2.py"""
import subprocess as sp, numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); C=D+'/clips/'; W,H,FPS=1080,1920,24
OUT=D+'/ML01_v2_1080x1920.mp4'; TMP=os.environ.get('TMPDIR','/tmp')
N=[73,121,169,193,121]; T=14; LOOP=8            # frames: clip lengths, overlap per join, overlap for the loop
def reader(k):
    p=sp.Popen(['ffmpeg','-v','error','-i',f'{C}K{k}.mp4','-vf',f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.45:5:5:0','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE,bufsize=W*H*3)
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: return
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
# ---- bubbles
def sprite(d):
    s=d*2; y,x=np.mgrid[0:s,0:s]; r=np.hypot(x-s/2+.5,y-s/2+.5)/(s/2)
    inside=np.clip((1-r)*s/4,0,1); rim=np.clip(r,0,1)**7
    a=inside*(0.13+0.62*rim); th=np.arctan2(y-s/2,x-s/2)
    c=np.stack([205+50*np.sin(th*2+1)*rim,235+20*rim,np.full_like(r,250)],-1)
    hl=np.exp(-(((x/s-.32)/.10)**2+((y/s-.27)/.06)**2)); a=np.clip(a+.85*hl*inside,0,1); c=c*(1-hl[...,None])+255*hl[...,None]
    return Image.fromarray(np.dstack([np.clip(c,0,255),a*255]).astype(np.uint8),'RGBA').resize((d,d),Image.LANCZOS)
SPR={d:sprite(d) for d in (26,40,62,95,140,200,280)}
def swarm(seed):
    g=np.random.default_rng(seed); out=[]
    for _ in range(130):
        d=int(g.choice(list(SPR),p=[.2,.2,.2,.16,.12,.08,.04])); out.append((g.uniform(-60,W),g.normal(0,190),d,g.uniform(.85,1.15),g.uniform(0,6.28),g.uniform(6,26)))
    return sorted(out,key=lambda b:b[2])
YY=np.arange(H)[:,None].astype(np.float32); XX=np.arange(W)[None].astype(np.float32)
def wipe(a,b,u,sw,seed):
    """u 0..1: a wall of rising bubbles uncovers b from the bottom to the top"""
    e=u*u*(3-2*u); front=H*1.16-e*H*1.32
    edge=front+55*np.sin(XX/140+seed)+30*np.sin(XX/57+2*seed+u*5)
    m=np.clip((YY-edge)/230+.5,0,1); m=(m*m*(3-2*m))[...,None]
    f=a*(1-m)+b*m
    foam=np.exp(-((YY-edge)/150)**2)[...,None]*.30; f=f*(1-foam)+np.array([190,238,245],np.float32)*foam
    im=Image.fromarray(np.clip(f,0,255).astype(np.uint8))
    for x,dy,d,v,ph,am in sw:
        yy=front+dy-(u-.5)*(v-1)*900; xx=x+am*np.sin(u*7+ph)
        if -d<yy<H+d: im.paste(SPR[d],(int(xx),int(yy-d/2)),SPR[d])
    return np.asarray(im)
# ---- colour: each clip starts at the previous clip's mean colour and eases to its own
def mean(f): return f[::8,::8].astype(np.float32).mean((0,1))
def video():
    enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709',TMP+'/v2.mp4'],stdin=sp.PIPE)
    head=[]; tail=[]; last=None; n=0
    for k in range(1,6):
        first=(LOOP if k==1 else 0); ln=N[k-1]; cut=T if k<5 else LOOP; new=[]; gain=None; sw=swarm(k)
        for i,fr in enumerate(reader(k)):
            if k==1 and i<LOOP: head.append(fr.copy()); continue
            if k>1:
                if gain is None: gain=np.clip(last/mean(fr),.88,1.12)
                w=max(0,1-i/40); 
                if w>0: fr=np.clip(fr*(1+(gain-1)*w*.7),0,255).astype(np.uint8)
            if i>=ln-cut: new.append(fr.copy()); last=mean(fr); continue
            if k>1 and i<T: fr=wipe(tail[i].astype(np.float32),fr.astype(np.float32),(i+.5)/T,sw,k)
            enc.stdin.write(fr.tobytes()); n+=1
        tail=new
    sw=swarm(9)
    for i in range(LOOP): enc.stdin.write(wipe(tail[i].astype(np.float32),head[i].astype(np.float32),(i+.5)/LOOP,sw,9).tobytes()); n+=1
    enc.stdin.close(); assert enc.wait()==0; print('frames',n,'sec',n/FPS); return n
# ---- audio
SR=48000
def wav(p,ch=2):
    b=sp.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True,check=True).stdout; return np.frombuffer(b,np.float32).reshape(-1,ch).astype(np.float64)
def rms(a): 
    m=np.abs(a).max(1); return np.sqrt((a[m>m.max()*.05]**2).mean())
def whoosh(dur,seed):
    g=np.random.default_rng(seed); n=int(dur*SR); o=np.zeros((n,2)); 
    for _ in range(26):
        s=int(np.clip(g.normal(.5,.2),.02,.85)*n); L=int(g.uniform(.03,.09)*SR); L=min(L,n-s); t=np.arange(L)/SR; f0=g.uniform(380,1300)
        x=np.sin(2*np.pi*(f0*t+f0*5*t*t))*np.exp(-t*45)*g.uniform(.2,1); p=g.uniform(.2,.8); o[s:s+L,0]+=x*(1-p); o[s:s+L,1]+=x*p
    return o/np.abs(o).max()
def audio(n):
    tot=int(n/FPS*SR); fx=np.zeros((tot+SR,2)); t0=[]; f=-LOOP
    for k in range(5): t0.append(f); f+=N[k]-(T if k<4 else LOOP)
    for k in range(5):
        a=wav(f'{C}K{k+1}.mp4'); a=a*(.105/rms(a)); L=int(N[k]/FPS*SR); a=a[:L]
        fi=int((T if k else 1)/FPS*SR); fo=int((T if k<4 else LOOP)/FPS*SR)
        a[:fi]*=np.sin(np.linspace(0,np.pi/2,fi))[:,None]; a[-fo:]*=np.cos(np.linspace(0,np.pi/2,fo))[:,None]
        s=int(t0[k]/FPS*SR); 
        if s<0: a=a[-s:]; s=0
        fx[s:s+len(a)]+=a
        if k: w=whoosh(.75,k)*.10; q=int((t0[k]-2)/FPS*SR); fx[q:q+len(w)]+=w
    fx=fx[:tot]; vo=np.zeros((tot,2)); S=[x/FPS for x in t0]
    for name,at in (('n1',.75),('l2',S[1]+1.15),('m3',S[2]+1.0),('l4',S[3]+.55),('n4',S[3]+3.1),('l5',S[4]+2.3)):
        p=f'{D}/voice/{name}.wav'; v=wav(p,1); v=v*(.17/rms(v)); s=int(at*SR); e=min(tot,s+len(v)); 
        room=np.zeros_like(v); 
        for d,g in ((.023,.10),(.041,.07),(.067,.045)): q=int(d*SR); room[q:]+=v[:-q]*g      # light room so the voice sits in the scene
        vo[s:e]+=(v+room)[:e-s]; print(name,round(at,2),'-',round(at+len(v)/SR,2))
    env=np.abs(vo).max(1); win=int(.18*SR); env=np.convolve(env>.01,np.ones(win)/win,'same')
    m=wav(C+'music.mp3')[:tot]; m=np.vstack([m,np.zeros((tot-len(m),2))]) if len(m)<tot else m; m=m*(.05/rms(m)); fo=int(.9*SR); m[-fo:]*=np.linspace(1,.25,fo)[:,None]
    mix=vo+fx*(1-.55*env)[:,None]+m*(1-.5*env)[:,None]
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000',TMP+'/a.wav'],input=mix.astype(np.float32).tobytes(),check=True)
n=video(); audio(n)
sp.run(['ffmpeg','-v','error','-y','-i',TMP+'/v2.mp4','-i',TMP+'/a.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(n/FPS),'-movflags','+faststart',OUT],check=True)
