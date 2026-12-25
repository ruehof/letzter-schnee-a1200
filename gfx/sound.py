"""Klaenge (8 Bit signed) und Musik: Taiko, Shamisen, Shakuhachi in der japanischen In-Skala. Alles berechnet, eigene Komposition."""
import numpy as np
PAL=3546895; R=PAL/212.; rng=np.random.default_rng(12)
def q(x,peak=.95): x=x/np.abs(x).max()*peak; x=np.clip(np.round(x*127),-127,127).astype(np.int8); return x[:len(x)//2*2]
def lp(x,a):
    y=np.zeros_like(x); s=0.
    for i,v in enumerate(x): s+=a*(v-s); y[i]=s
    return y
def t(n): return np.arange(n)/R
def env(n,tau): return np.exp(-t(n)/tau)
def ramp(n): e=np.ones(n); k=min(300,n//4); e[-k:]=np.linspace(1,0,k); return e
N=lambda n:rng.normal(0,1,n)
S={}; BASE=R/64                                            # Grundton bei 64 Samples je Periode (~261 Hz, C4)
def pluck(n,per,bright,decay,buzz):                          # Karplus-Strong mit "Sawari"-Schnarren
    b=lp(N(per),bright); b-=b.mean(); out=np.zeros(n); buf=list(b); 
    for i in range(n): v=buf[i%per]; w=buf[(i+1)%per]; out[i]=v; buf[i%per]=decay*(.5*v+.5*w)
    return out+buzz*np.tanh(6*out/np.abs(out).max())*env(n,.05)*np.abs(out).max()
n=7000; x=pluck(n,64,.75,.996,.35); x[:500]+=lp(N(500),.5)*np.exp(-np.arange(500)/70)*1.2*np.abs(x).max()*.5; S['shami']=(q(x*env(n,.17)*ramp(n)),0)
n=9000; x=pluck(n,64,.55,.9985,.0); S['koto']=(q((x+.3*np.sin(2*np.pi*BASE*2*t(n))*env(n,.1)*np.abs(x).max())*env(n,.22)*ramp(n)),0)
n=64*96; ph=2*np.pi*np.arange(n)/64; vib=.10*np.sin(2*np.pi*np.arange(n)*3/n); br=lp(N(n),.4)-lp(N(n),.08); br=br*np.sin(np.linspace(0,np.pi,n))**.1
S['shaku']=(q(np.sin(ph+vib*6)+.28*np.sin(2*ph+vib*12)+.10*np.sin(3*ph)+.16*br,.85),n)
# Erhu: gestrichene Saite. Anstrich mit Hineinrutschen, Vibrato setzt spaet ein; die letzten 2 Vibratoperioden sind die Schleife
def erhu():
    V=2880; a=3*V; n=a+2*V; i=np.arange(n); f=lambda k:k*BASE; vd=np.clip((i-3000)/4500,0,1); vb=np.sin(2*np.pi*i/V)
    ph=2*np.pi*i/64-2*np.pi*.045*900/64*(1-np.exp(-i/900))+.62*vd*vb                       # Rutschen von unten, dann +-25 Cent
    body=lambda q:.35+1.0*np.exp(-((q-520)/230)**2)+.95*np.exp(-((q-1250)/330)**2)+.55*np.exp(-((q-2700)/600)**2)   # Resonanzen des Schlangenhaut-Korpus
    x=np.zeros(n)
    for k in range(1,15): x+=np.sin(k*ph+k*k*.7)*k**-.95*body(f(k)*1.3)*(1+vd*.10*np.sin(2*np.pi*i/V+k*.8))
    x/=np.abs(x).max(); z=N(n); br=lp(z,.55)-lp(z,.12); br/=np.abs(br).max(); c=512; w=np.linspace(0,1,c); br[-c:]=br[-c:]*(1-w)+br[a-c:a]*w   # Bogengeraeusch ohne Schleifenknack
    e=np.minimum(1,.12+.88*(1-np.exp(-i/650)))*np.minimum(1,i/60); return q((x+br*(.05+.16*np.exp(-i/500)))*e,.9),2*V
S['erhu']=erhu()
n=6200; p=np.cumsum(62+110*env(n,.028))/R; S['odaiko']=(q((np.tanh(1.8*np.sin(2*np.pi*p)*env(n,.13))+lp(N(n),.25)*env(n,.012)*1.2)*ramp(n)),0)
n=2600; p=np.cumsum(180+120*env(n,.015))/R; S['shime']=(q((np.sin(2*np.pi*p)*env(n,.035)+.6*lp(N(n),.7)*env(n,.012))*ramp(n)),0)
n=1300; S['ka']=(q((np.sin(2*np.pi*1150*t(n))+.7*np.sin(2*np.pi*1730*t(n))+.8*N(n)*env(n,.004))*env(n,.012)*ramp(n)),0)
n=9000; S['rin']=(q(sum(np.sin(2*np.pi*f*t(n))*env(n,tau)*a for f,tau,a in ((1046,.26,1),(2830,.12,.5),(5450,.06,.3),(1052,.26,.7)))*ramp(n)),0)
# --- Effekte
n=2300; z=N(n); sw=np.sin(np.pi*np.linspace(0,1,n)**.7)**2; S['swish']=(q((lp(z,.55)-lp(z,.15))*sw),0)
n=3600; z=N(n); S['cut']=(q((np.concatenate([(z-lp(z,.4))[:700]*np.linspace(.2,1,700),lp(z,.35)[700:]*1.8*np.exp(-np.arange(n-700)/500)])+1.2*np.sin(2*np.pi*np.cumsum(60+90*env(n,.03))/R)*env(n,.05))*ramp(n)),0)
n=6000; z=N(n); S['heavy']=(q(np.tanh(2.4*(lp(z,.5)*env(n,.035)*1.5+1.7*np.sin(2*np.pi*np.cumsum(42+140*env(n,.03))/R)*env(n,.1)))*ramp(n)),0)
n=6500; S['clang']=(q((sum(np.sin(2*np.pi*f*t(n)+i)*env(n,tau) for i,(f,tau) in enumerate(((1870,.10),(2790,.14),(3920,.09),(5210,.06),(6480,.05),(2835,.13))))+1.5*N(n)*env(n,.006))*ramp(n)),0)
n=7000; z=N(n); f=np.cumsum(900-700*np.linspace(0,1,n)**.5)/R; S['wave']=(q(((lp(z,.6)-lp(z,.1))*1.4+np.sin(2*np.pi*f)*.5+np.sin(2*np.pi*2600*t(n))*env(n,.1)*.4)*np.sin(np.pi*np.linspace(0,1,n)**.45)),0)
n=14000; S['gong']=(q((sum(np.sin(2*np.pi*f*t(n)+i)*env(n,tau)*a for i,(f,tau,a) in enumerate(((82,.5,1),(123,.45,.7),(187,.35,.6),(262,.25,.5),(391,.2,.4),(613,.12,.35),(941,.08,.25))))+lp(N(n),.5)*env(n,.03))*ramp(n)),0)
def voice(sy,f0,rate,growl,form):
    out=[]
    for d,g,bend in sy:
        n=int(d*rate); tt=np.arange(n)/rate; f=f0*(1+bend*(1-tt/tt[-1])); ph=np.cumsum(f)/rate; src=(1-2*(ph%1))+growl*rng.normal(0,.6,n); y=np.zeros(n)
        for fc,bw,a in form:
            r=np.exp(-np.pi*bw/rate); c1=2*r*np.cos(2*np.pi*fc/rate); c2=-r*r; o=np.zeros(n); y1=y2=0.
            for i in range(n): v=src[i]+c1*y1+c2*y2; y2=y1; y1=v; o[i]=v
            y+=a*o/np.abs(o).max()
        out.append(y*g*np.minimum(1,(tt[-1]-tt)/.06)*np.minimum(1,tt/.012))
    return np.concatenate(out)
S['kiai']=(q(np.tanh(1.8*voice(((.07,.6,.1),(.27,1,.35)),175,8363,.45,((720,90,1),(1180,110,.7),(2500,200,.2))))),0)      # Periode 424
S['hurt']=(q(np.tanh(1.6*voice(((.26,1,.5),),140,8363,.6,((560,90,1),(980,110,.6),(2400,200,.15))))),0)
for k in ('shami','koto','shaku','erhu'):                           # Oktavfassungen: Paula-DMA schafft keine Perioden unter ~124
    for o in (2,4):
        a,l=S[k]; a=a[:len(a)//(2*o)*2*o].astype(float).reshape(-1,o).mean(1); a=a*min(1.25,120/np.abs(a).max()); S[f'{k}{o}']=(np.round(a).astype(np.int8),l//o)
NAMES=list(S)
N0={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def nt(s): return N0[s[0]]+(1 if '#' in s else -1 if 'b' in s else 0)+12*int(s[-1])
def period(note): return int(round(PAL/(64*BASE*2**((note-48)/12.))))      # C4 = 48
D={'O':('odaiko',62),'o':('odaiko',38),'S':('shime',50),'s':('shime',28),'K':('ka',44),'k':('ka',24)}
def dr(p): return [None if c=='.' else (D[c][0],212 if c!='o' else 226,D[c][1]) for c in p]
def tone(inst,n):                                            # passende Oktavfassung waehlen, Periode immer >= 124
    p=period(n); o=1
    while p*o<124: o*=2
    return inst+(str(o) if o>1 else ''),int(round(PAL/(64*BASE*2**((n-48)/12.))*o))
def ln(inst,p,vol,tr=0):                                     # "D3 . . Eb3" ; '=' Ton aus
    out=[]
    for i,c in enumerate(p.split()):
        out.append(None if c=='.' else ('off',0,0) if c=='=' else (*tone(inst,nt(c.rstrip("'"))+tr),vol-(10 if c.endswith("'") else 0)))
    return out
E=[None]*16
# Ruhige Fassung: Erhu singt, Koto zupft Akkordtoene, Shakuhachi antwortet in den Pausen, Taiko nur als ferner Puls. Tonvorrat: In-Skala auf D
sing=["D4 . . . . . Eb4 . G4 . . . . . . .","A4 . . . . . Bb4 . A4 . . . G4 . . .","A4 . . . D5 . . . Bb4 . . . A4 . G4 .","A4 . . . . . . . . . . . = . . .",
      "Bb4 . . . . . A4 . G4 . . . Eb4 . . .","G4 . . . . . A4 . G4 . Eb4 . D4 . . .","Eb4 . . . G4 . . . A4 . . Bb4 A4 . G4 .","D4 . . . . . . . . . . . = . . ."]
high=["D5 . . . . . Eb5 . D5 . . . Bb4 . . .","A4 . . . . . . . Bb4 . D5 . Eb5 . . .","G5 . . . Eb5 . . . D5 . . Eb5 D5 . Bb4 .","A4 . . . . . . . . . . . = . . .",
      "Bb4 . . . D5 . . . A4 . . . G4 . . .","Eb4 . . . G4 . . . A4 . . . . . . .","Bb4 . A4 . G4 . Eb4 . D4 . . . Eb4 . . .","D4 . . . . . . . . . . . = . . ."]
ko={'d':"D3 . . . A3 . . . D4 . . . A3' . . .",'D':"D3 . . . A3 . D4 . Eb4 . D4 . A3' . . .",'g':"G3 . . . D4 . . . G4 . . . D4' . . .",'e':"Eb3 . . . Bb3 . . . Eb4 . . . Bb3' . . .",'a':"A3 . . . D4 . . . Eb4 . . . D4' . . .",'z':"D3 . . . . . . . A3 . . . . . . ."}
ans={0:"D5' . . . . . . . . . . . = . . .",1:". . . . A4 . Bb4 . A4 . G4 . A4 . = .",2:". . . . D5 . . . Eb5 . D5 . = . . ."}
t0="o..............."; t1="o.......k......."; t2="o.......o...k..."; t3="O.......o.....k."
def pat(d,b,m,f): return [list(z) for z in zip(d,b,m,f)]
def k(c,v): return ln('koto',ko[c],v)
SEC=[]
for i in range(4): SEC+=pat(dr(t0) if i%2==0 else E,k('zzdD'[i],40),E,ln('shaku',ans[(1,0,2,1)[i]],26) if i else E)      # Vorspiel
LOOP=len(SEC)
for i in range(8): SEC+=pat(dr(t0 if i%2 else t1),k('dagDedeD'[i],38),ln('erhu',sing[i],54),ln('shaku',ans[1],24) if i in(3,7) else E)
for i in range(8): SEC+=pat(dr(t1 if i%4!=3 else t2),k('gdeDgeed'[i],38),ln('erhu',high[i],52),ln('shaku',ans[2 if i==3 else 1],24) if i in(3,7) else E)
for i in range(4): SEC+=pat(dr(t2 if i%2 else t0),k('DgeD'[i],42),ln('koto',("D5 . . . . . Bb4 . A4 . . . . . . .","G4 . . . . . A4 . Bb4 . . . . . . .","Eb5 . . . D5 . . . Bb4 . . . . . . .","A4 . . . . . . . . . . . = . . .")[i],34),ln('shaku',ans[(0,1,2,1)[i]],28))   # Atempause
for i in range(8): SEC+=pat(dr(t3 if i%2==0 else t2),k('DagDedeD'[i],42),ln('erhu',sing[i],56),ln('koto',ko['d' if i in(0,3,7) else 'e' if i in(4,6) else 'g'],20,12) if i not in(3,7) else ln('shaku',ans[2],26))
def song(): return SEC,LOOP
