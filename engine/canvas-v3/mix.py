import numpy as np,json,sys,os,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=44100;rs=np.random.RandomState(5)
v=sys.argv[1];J=json.load(open('segs.json'))[v];D=J['dur'];N=int(D*SR);T=np.arange(N)/SR
out=np.zeros((N,2))
def flt(x,k,f):return sosfilt(butter(2,f,k,fs=SR,output='sos'),x,axis=0)
def add(x,t,g=1,pan=0):
    i=int(t*SR)
    if i>=N or i<0:return
    x=x[:N-i];out[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.4;out[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.4
hz=lambda m:440*2**((m-69)/12)
def env(a,d,n):t=np.arange(n)/SR;return np.minimum(1,t/a)*np.exp(-t/d)
def pluck(m,d=.35,h=(1,.0,.25,0,.08)):
    n=int(d*6*SR);t=np.arange(n)/SR;return sum(a*np.sin(2*np.pi*hz(m)*(i+1)*t)*np.exp(-t*i/d) for i,a in enumerate(h) if a)*env(.004,d,n)
def piano(m,d=1.5):
    n=int(min(6,d*3.5)*SR);t=np.arange(n)/SR;x=sum(np.sin(2*np.pi*hz(m)*k*(1+.0004*k*k)*t)*(.6**k)*np.exp(-t*k*.8) for k in range(1,7));return flt(x*env(.012,d,n),'low',1900)
def pad(ms,a,b,g):
    n=int((b-a)*SR);t=np.arange(n)/SR;e=np.clip(t/2.2,0,1)*np.clip((b-a-t)/2.2,0,1)
    for m in ms:
        for dt in(-.06,.05):add(sum(np.sin(2*np.pi*hz(m+dt)*k*t+rs.rand()*6)/k**2 for k in(1,2,3))*e,a,g,dt*9)
def noise(n):return rs.randn(n)
def sm(x):return x*x*(3-2*x)
ss=lambda a,b,x:sm(np.clip((x-a)/(b-a),0,1))
def reverb(x,s=2.2,w=.3):
    n=int(s*SR);ir=rs.randn(n,2)*np.exp(-np.arange(n)/SR*(5/s))[:,None];ir=flt(ir,'low',3800);ir/=np.sqrt((ir**2).sum(0));return x+w*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
if v=='v1':
    for i,ch in enumerate([(45,57,64,67,71),(41,53,60,64,69),(48,55,64,67,74),(43,55,62,66,71),(48,60,64,67,71)]):pad(ch,i*10.2-.8 if i else 0,min(D,i*10.2+12),.021)
    for a,b,c,d,e,f in[[6.6,9.2,9.7,10.9,11.7,17.6],[19.8,22.2,23.0,24.2,25.0,31.0],[33.9,36.4,37.2,38.3,39.4,45.4]]:
        for p,q,lo,hi,g in((a,b,700,2600,.05),(c,d,1000,3400,.05),(e,f,300,1300,.075)):
            n=int((q-p)*SR);t=np.linspace(0,1,n);w=np.sin(np.pi*t**(.8 if g<.07 else .45))**1.3;add(flt(noise(n),'band',[lo,hi])*w,p,g)
        add(pluck(84,.9),e,.05,.3);add(pluck(88,.9),a,.035,-.3)
    for k in range(40):
        n=int(.09*SR);t=np.arange(n)/SR;f0=350+rs.rand()*700;add(np.sin(2*np.pi*(f0*t+f0*3*t*t))*np.exp(-t*40),rs.rand()*D,.022,rs.rand()*1.6-.8)
    out=reverb(out,3.2,.5)
if v=='v2':
    K=[[0,.30],[4.6,.34],[6.5,.62],[10,.86],[12.5,1],[15,.92],[17.5,.56],[20,.3],[22.5,.03],[40,.0]]
    l=np.interp(T,*zip(*K));sea=flt(np.stack([noise(N),noise(N)],1),'low',900);sea2=flt(np.stack([noise(N),noise(N)],1),'band',[900,3500])
    sw=.6+.4*np.sin(2*np.pi*T/3.7);out+=sea*((.10+.32*l)*sw)[:,None]*.55+sea2*((.03+.10*l)*sw)[:,None]*.45
    bt=60/100;ch=[(48,60,64,67),(43,59,62,67),(45,60,64,69),(41,57,60,65)]
    for i in range(int(D/bt*2)):
        t=i*bt/2;c=ch[int(t/(bt*4))%4];pat=[0,2,3,2,1,3,2,3][i%8];up=12
        if t<D-1.5:add(pluck(c[pat]+(up if pat else 0),.28),t,.12 if i%2==0 else .085,.35*(-1)**i)
        if i%2==1 and t>5:add(flt(noise(int(.05*SR)),'high',5000)*env(.002,.015,int(.05*SR)),t,.05,.4)
    for t in(5.4,10.4,15.6,20.2):
        for k in range(3):add(pluck(79+k*4,.2),t+k*.06,.08)
    out=reverb(out,1.4,.22)
if v=='v3':
    r=np.stack([noise(N),noise(N)],1);out+=flt(r,'band',[500,5200])*.013*(1-.65*ss(28,30,T))[:,None]+flt(r,'low',240)*.025
    for k in range(260):add(flt(noise(900),'band',[1500,6000])*env(.0005,.004,900),rs.rand()*29,.10*rs.rand(),rs.rand()*1.8-.9)
    for t,ms in[(0,(50,57)),(1.2,(65,)),(2.4,(46,58)),(3.6,(62,65)),(4.8,(53,)),(5.6,(60,69)),(7.2,(48,55)),(8.6,(50,57,65)),(10.2,(64,)),(11.4,(46,62)),(12.6,(65,70)),(13.9,(45,57)),(15.1,(61,)),(16.5,(50,62)),(17.9,(57,65)),(19.2,(69,)),(20.3,(46,58)),(21.8,(62,)),(22.9,(53,60)),(24.2,(48,55,64)),(25.4,(67,)),(27.2,(50,57)),(28.2,(53,60,65,69)),(29.1,(72,)),(29.9,(58,62,65)),(31.2,(48,60,64,67)),(32.6,(72,)),(33.4,(53,60,65,69,77))]:
        for i,m in enumerate(ms):add(piano(m),t+i*.035,.15,(m-60)/40)
    n=int(1.7*SR);w=np.abs(np.sin(np.linspace(0,9*np.pi/1.0,n)))**.6;add(flt(noise(n),'band',[700,1900])*w,28.0,.06)
    for a,b in[(2.6,7.9),(8.6,10.8),(11,12.8),(13.85,15.4),(16.45,19.1),(20.25,23.6),(24.15,26.1),(27.2,27.8)]:
        n=int((b-a)*SR);t=np.arange(n)/SR;add(flt(noise(n),'band',[1800,3600])*np.clip(np.sin(2*np.pi*3.1*t),0,1)**.7,a,.011)
    out=reverb(out,2.6,.35)
if v=='v4':
    bt=.5
    def kick(g=1):n=int(.28*SR);t=np.arange(n)/SR;return g*np.sin(2*np.pi*(48*t+26*(1-np.exp(-t*32))/3.2))*np.exp(-t*13)
    def tick(f=3200):n=int(.03*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*f*t)*np.exp(-t*190)
    for i in range(int(D/ .25)):
        t=i*.25
        if t<2.4 or 12.75<t<14.5:
            if t>12.7 and i%4==0:add(tick(2300),t,.12)
            continue
        if t<4.8:add(tick(3000 if i%2 else 2300),t,.15)
        elif not(4.8<t<8.4):add(tick(5200 if i%2 else 4200),t,.05,.3)
        if t>8.4 and i%2==0 and t<D-2:add(kick(),t,.42 if i%4==0 else .0)
        if t>8.4 and i%4==2 and t<D-2:add(flt(noise(int(.12*SR)),'band',[1200,7000])*env(.001,.03,int(.12*SR)),t,.13)
    ph=0;s=0
    while s<3.4: # latido que se calma
        add(kick(),4.95+s,.6);add(kick(.6),4.95+s+.16,.5);s+=1/np.interp(s,[.6,3],[2.6,1.2])
    rt=[(4.87,36),(8.5,39),(14.6,41),(17.8,43),(20.9,39),(25.4,36),(27.4,43)]
    for k,(t0,m) in enumerate(rt):
        t1=12.7 if k==1 else(rt[k+1][0] if k+1<len(rt) else D-1.2);t=t0
        while t<t1-.1:
            for o in(0,12):
                n=int(.22*SR);x=np.arange(n)/SR;add(flt(np.sign(np.sin(2*np.pi*hz(m+o)*x))*env(.004,.09,n),'low',900),t,.10)
            t+=.375 if int((t-t0)/.375)%3!=2 else .25
        n=int(.5*SR);add(flt(noise(n),'band',[300,5000])*env(.001,.1,n),t0-.02,.22);
        for q in(0,7,12,16):add(pluck(m+24+q,.5),t0,.05,q/30-.2)
    add(kick(),1.78,.8);n=int(.7*SR);add(flt(noise(n),'high',3000)*env(.01,.2,n),1.78,.07)
    for q in(0,7,12,16,24):add(pluck(60+q,.9),D-1.2,.06)
    out=reverb(out,.8,.10)
out*=(np.clip(T/.05,0,1)*np.clip((D-T)/1.0,0,1))[:,None]
mus=out/np.abs(out).max()*.5
src=f'audio/{v}.mp3'
if os.path.exists(src):
    raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32)
    vo=np.zeros(N)
    for a,b,t in J['segs']:
        x=raw[int(a*SR):int(b*SR)].copy();f=int(.012*SR);f2=int(.05*SR);x[:f]*=np.linspace(0,1,f);x[-f2:]*=np.linspace(1,0,f2);i=int(t*SR);x=x[:N-i];vo[i:i+len(x)]+=x
    vo=flt(vo,'high',75);ac=vo[np.abs(vo)>.02];vo*=.13/np.sqrt((ac**2).mean())
    e=np.convolve(np.abs(vo),np.ones(int(.25*SR))/int(.25*SR),'same');duck=1-.62*np.clip(e/.035,0,1)
    if v=='v1':vo=reverb(np.stack([vo,vo],1),1.4,.10)
    else:vo=np.stack([vo,vo],1)
    mus=mus*duck[:,None]*.75+vo
m=np.tanh(mus*1.05);wavfile.write(f'{v}.wav',SR,(m/max(1,np.abs(m).max())*.95*32767).astype(np.int16))
print(v,'voz' if os.path.exists(src) else 'sin voz',round(np.abs(m).max(),2))
