"""Rendert die beiden Schwertkaempfer als vorgerenderte 3D-SDF-Figuren (15 Sprite-Farben).
Skelett + Zwei-Knochen-IK -> Raymarching -> Farbrampen. Index 0 = leer."""
import numpy as np, sys, os
from multiprocessing import Pool
W,H,OX,OY = 224,136,84,6            # Leinwand, Fusspunkt von links/unten
SC = 1.17; SS = 3                   # Pixel je Einheit, Ueberabtastung
COMMON=[(0,0,0),(13,12,18),(104,60,46),(170,112,82),(226,176,138),(82,92,110),(158,172,190),(240,245,250),(172,26,30)]
UNIQ={'sugi':[(42,34,36),(80,65,60),(124,103,90),(170,150,130),(26,32,50),(50,62,88),(88,104,132)],
      'ron0':[(24,30,56),(42,56,96),(68,92,142),(116,146,190),(44,42,50),(80,78,88),(126,124,134)],      # Indigo
      'ron1':[(22,42,34),(38,74,56),(70,114,82),(126,160,116),(52,42,34),(94,78,58),(146,126,94)],       # Moosgruen
      'ron2':[(40,10,18),(84,16,28),(134,32,38),(188,74,62),(22,20,26),(48,44,54),(84,80,92)]}          # Blutrot/Schwarz
def pal(u): return COMMON+UNIQ[u]
def shift(q,s):                      # wie np.roll, aber ohne Umlauf am Bildrand
    o=np.roll(q,s,(0,1)); y,x=s; f=False if q.dtype==bool else 0
    if y>0: o[:y]=f
    if y<0: o[y:]=f
    if x>0: o[:,:x]=f
    if x<0: o[:,x:]=f
    return o
def V(*a): return np.array(a,dtype=float)
def norm(v): return v/(np.linalg.norm(v)+1e-9)
def ik(a,t,l1,l2,pole):
    d=t-a; D=np.linalg.norm(d); D2=min(max(D,abs(l1-l2)+.5),l1+l2-.05); u=d/(D+1e-9); t=a+u*D2
    x=(l1*l1-l2*l2+D2*D2)/(2*D2); h=np.sqrt(max(l1*l1-x*x,0)); p=pole-u*np.dot(pole,u)
    return a+u*x+norm(p)*h,t
MATS='ABSKTWRCHD'   # Kimono, Hose, Haut, Schwarz, Stahl, Weiss, Rot, Stroh, Holz(Lack), Haar
def build(ch,p):
    S=ch=='sugi'; P=[]
    def cap(g,m,a,b,ra,rb=None): P.append((g,m,np.array(a,float),np.array(b,float),ra,ra if rb is None else rb))
    pel=V(p['pel'][0],p['pel'][1],0); lean=np.radians(p.get('lean',6)); ty=np.radians(p.get('ty',42)); py=np.radians(p.get('py',30))
    def rot(v): c,s=np.cos(lean),np.sin(lean); return V(v[0]*c+v[1]*s,-v[0]*s+v[1]*c,v[2])
    up=rot(V(0,1,0)); f=rot(V(np.cos(ty),0,np.sin(ty))); r=rot(V(-np.sin(ty),0,np.cos(ty))); pr=V(-np.sin(py),0,np.cos(py))
    lying=abs(np.degrees(lean))>50
    if lying: pr=rot(pr)
    chest=pel+up*19; belly=pel+up*9; sw=10.2 if S else 11
    sR=chest+r*sw+up*4; sL=chest-r*sw+up*4; hR=pel+pr*5.4; hL=pel-pr*5.4
    # --- Schwert: Hand R (nah) fuehrt; Winkel in der Bildebene
    def d2(a,z=0): a=np.radians(a); return norm(V(np.cos(a),np.sin(a),z))
    def tgt(k,side): h=p[k]; return V(*h) if len(h)==3 else V(h[0],h[1],side*6)
    HR=tgt('hR',1); HL=tgt('hL',-1); L=p.get('len',37 if S else 41)
    two=p.get('two',0); sd=d2(p['sw'],p.get('sz',.12)) if 'sw' in p else None
    if two and sd is not None: HL=HR-sd*5.5
    eR,wR=ik(sR,HR,14.5,14,V(*p.get('eR',(-.5,-1,.5)))); eL,wL=ik(sL,HL,14.5,14,V(*p.get('eL',(-.2,-1,-.4))))
    def leg(hp,k,pole,side): t=p[k]; t=V(*t) if len(t)==3 else V(t[0],t[1],side*6); return ik(hp,t+V(0,3.6,0),20.5,21,pole)
    kR,aR=leg(hR,'fR',V(*p.get('kR',(1,.3,.35))),1); kL,aL=leg(hL,'fL',V(*p.get('kL',(1,.3,-.1))),-1)
    tR=np.radians(p.get('tR',0)); tL=np.radians(p.get('tL',0)); hy=np.radians(p.get('hy',26))
    hl=(lean if lying else lean*.35)+np.radians(p.get('ht',12 if S else 0)); fl=p.get('fl',0)       # fl: Stoff weht nach hinten
    def hrot(v):
        v=V(v[0]*np.cos(hy)-v[2]*np.sin(hy),v[1],v[0]*np.sin(hy)+v[2]*np.cos(hy)); c,s=np.cos(hl),np.sin(hl); return V(v[0]*c+v[1]*s,-v[0]*s+v[1]*c,v[2])
    hc=chest+up*15+f*(3 if S else 1.6); hd=lambda x,y,z: hc+hrot(V(x,y,z))
    # Rumpf: Kimono mit Kragen und Obi
    cap('t','A',chest+r*4.5+up*1,chest-r*4.5+up*1,8.6); cap('t','A',chest,belly,9.0,8.0); cap('t','A',belly,pel,8.0,8.4)
    cap('v','S',chest+up*6+f*4.6,chest+f*7.6-up*1,2.6,1.2)
    for k in (-1,1): cap('kr%d'%k,'W' if S else 'K',chest+up*7.5+r*4.2*k+f*2.5,chest-up*4+f*9.0-r*1.0*k,1.5,1.2)
    for k in (-1,1): cap('obi','B' if S else 'R',pel+up*5+r*5*k,pel+up*5+f*2.0,7.9)
    if not S: cap('knot','R',pel+up*5-f*8+r*2,pel+up*3-f*11-r*2,2.6)
    # Kopf
    cap('n','S',chest+up*7,hc,4.0); cap('h','S',hd(0,1.2,0),hd(1.4,-2.0,0),6.4,5.4); cap('h','S',hd(6.0,-.2,0),hd(7.2,-1.2,0),1.4); cap('h','S',hd(-.5,-.5,5.8),hd(-1,.8,6.0),1.4)
    cap('hair','D',hd(-1.4,3.2,0),hd(-2.4,1.0,0),6.7,6.3)
    if S:
        cap('hair','D',hd(1.5,5.2,0),hd(-1,5,0),4.4)
        for k in (-1,1): cap('eye','K',hd(5.6,.9,3.2*k),hd(6.3,.6,1.6*k),.62)
        for k in (-1,1): cap('brow','K',hd(5.2,3.2,3.8*k),hd(6.4,2.6,1.4*k),.7)
        cap('schal','W',chest+up*8+r*4+f*1,chest+up*8-r*4+f*2,3.4); cap('schal2','W',chest+up*7-f*5,chest+up*5-f*(9+fl*.5)+V(-fl*.6,-3,0),2.4,1.6)
    else:
        cap('bun','D',hd(-3,8.5,0),hd(-6.5,10.2,0),2.4,1.8); cap('tail','D',hd(-6.5,10,0),hd(-10-fl*.5,6.5,0),1.9,.9)
        cap('hair','D',hd(-4,-1,0),hd(-5.2,-5,0),4.4,3.0); cap('band','R',hd(2.8,3.8,-4.6),hd(4.8,4.0,0),1.5); cap('band','R',hd(4.8,4.0,0),hd(1.5,3.8,5.6),1.5)
        for k in (-1,1): cap('eye','K',hd(5.5,1.0,3.0*k),hd(6.2,.7,1.9*k),.85)
        cap('bart','D',hd(4.4,-5.2,0),hd(5.2,-6.8,0),2.1,1.4)
    # Arme: weite Aermel, nackte Unterarme
    for s,e,w,n in ((sR,eR,wR,'aR'),(sL,eL,wL,'aL')):
        q=norm(w-e); cap(n,'A',s,e,5.4,5.0); cap(n,'A',e,e+q*(5 if S else 6.5),5.0,5.6)
        cap(n,'A',e+q*3-V(0,3,0),e+q*(4 if S else 6)-V(2+fl*.3,8 if S else 10,0),3.6,2.4)
        cap(n+'s','S',e+q*4,w,3.5,2.7); cap(n+'h','S',w+q*1.4,w+q*3.2,3.3,3.1)
    # Beine
    for hp,k,a,t,n in ((hR,kR,aR,tR,'lR'),(hL,kL,aL,tL,'lL')):
        toe=V(np.cos(t)*.95,np.sin(t),.3)
        if S:   # hochgesteckter Kimono, darunter enge Hose
            cap('sk','A',hp,hp+(k-hp)*.82,7.6,7.0); cap(n,'B',hp+(k-hp)*.6,k,5.6,5.0); cap(n,'B',k,a,5.0,3.3)
        else:   # weiter Hakama
            w=k+(a-k)*.86; cap(n,'B',hp,k,7.8,7.4); cap(n,'B',k,w-V(fl*.35,0,0),7.4,8.2); cap(n,'B',k-V(3,2,0),w-V(4+fl*.5,0,0),5,5.4)
        cap(n+'f','W',a,a+toe*5.5-V(0,1.2,0),3.0,2.5); cap(n+'z','C',a-toe*2-V(0,3.0,0),a+toe*7.5-V(0,3.0,0),1.5)
    if S: cap('zip','A',pel-f*5,pel-f*6-V(4+fl*.8,11-fl*.2,0),5.5,3.0)
    else: cap('zip','A',pel-f*4+up*4,pel-f*7-V(5+fl,12-fl*.3,0),6.4,3.6)
    # Waffen
    q=norm(wR-eR); g=wR+q*2.3
    if S and p.get('sheath'):                              # Schwertstock, geschlossen
        d=d2(p['sheath'],p.get('sz',.1)); cap('st','H',g-d*p.get('back',14),g+d*(44-p.get('back',14)),1.7); cap('ring','C',g+d*5.2,g+d*6.4,2.0)
    elif sd is not None:
        cap('griff','H' if S else 'K',g-sd*(7 if S else 9),g+sd*4,1.8)
        if not S: side=norm(np.cross(sd,V(0,0,1))); cap('tsuba','C',g+sd*4.5-side*2.2,g+sd*4.5+side*2.2,1.6)
        cap('kl','T',g+sd*5,g+sd*L,1.35,.8)
    if S and 'sc' in p:                                    # leere Scheide in der Linken
        ql=norm(wL-eL); gl=wL+ql*2.3; d=d2(p['sc'],-.1); cap('sch','H',gl-d*6,gl+d*24,1.6)
    if not S:                                              # Scheide am Guertel
        b=pel+up*5+pr*-6; cap('sch','H',b+V(6,2,-2),b+V(-25-fl*.3,-9,-3),1.7)
    return P
SM={'t':3.,'h':1.4,'aR':2.6,'aL':2.6,'lR':2.6,'lL':2.6,'sk':4.0,'hair':1.6,'zip':2.}
def field(P,groups,pts):
    best=np.full(len(pts),1e9); mat=np.zeros(len(pts),int); gi=np.zeros(len(pts),int)
    for g,(name,idx) in enumerate(groups):
        d=None
        for i in idx:
            _,m,a,b,ra,rb=P[i]; ba=b-a; L=ba@ba; pa=pts-a; h=np.clip((pa@ba)/L,0,1) if L>1e-6 else np.zeros(len(pts)); q=pa-h[:,None]*ba
            di=np.sqrt(np.einsum('ij,ij->i',q,q))-(ra+(rb-ra)*h); k=SM.get(name,0)
            if d is None: d=di
            elif k: e=np.maximum(k-np.abs(d-di),0)/k; d=np.minimum(d,di)-e*e*k*.25
            else: d=np.minimum(d,di)
        s=d<best; best=np.where(s,d,best); mat[s]=MATS.index(P[idx[0]][1]); gi[s]=g
    return best,mat,gi
def trace(P,X,Y):
    """-> idx der Treffer, Punkte, Material, Gruppe, Normale, Verdeckung"""
    names=[]; [names.append(q[0]) for q in P if q[0] not in names]
    groups=[(n,[i for i,q in enumerate(P) if q[0]==n]) for n in names]; near=np.zeros(len(X),bool)
    for _,_,a,b,ra,rb in P:
        R=max(ra,rb)+1.5; ba=(b-a)[:2]; L=ba@ba; dx=X-a[0]; dy=Y-a[1]; t=np.clip((dx*ba[0]+dy*ba[1])/L,0,1) if L>1e-6 else 0
        near|=(dx-t*ba[0])**2+(dy-t*ba[1])**2<R*R
    idx=np.nonzero(near)[0]; pts=np.stack([X[idx],Y[idx],np.full(len(idx),55.)],1); act=np.arange(len(idx)); hit=np.zeros(len(idx),bool); mat=np.zeros(len(idx),int); gid=np.zeros(len(idx),int)
    for _ in range(50):
        d,m,g=field(P,groups,pts[act]); hh=d<.05; a=act[hh]; hit[a]=True; mat[a]=m[hh]; gid[a]=g[hh]
        pts[act[~hh],2]-=np.maximum(d[~hh]*.92,.05); act=act[~hh]; act=act[pts[act,2]>-55]
        if not len(act): break
    hi=np.nonzero(hit)[0]; hp=pts[hi]; F=lambda q: field(P,groups,q)[0]
    N=np.stack([F(hp+o)-F(hp-o) for o in np.eye(3)*.3],1); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    return idx[hi],hp,mat[hi],gid[hi],N,np.clip(F(hp+N*3.5)/3.5,.12,1)
def folds(hp,mm,N):
    """Stofffalten ueber gestoerte Normale"""
    c=(mm<2); n1=np.sin(hp[:,0]*.75+hp[:,1]*.22+1.5*np.sin(hp[:,1]*.16)); N=N.copy(); N[:,0]+=c*.42*n1; N[:,1]+=c*.12*np.sin(hp[:,1]*.5+hp[:,0]*.3); return N/np.linalg.norm(N,axis=1)[:,None]
def render(ch,pose):
    P=build(ch,pose); w,h=W*SS,H*SS; X,Y=np.meshgrid(((np.arange(w)+.5)/SS-OX)/SC,(H-OY-(np.arange(h)+.5)/SS)/SC)
    idx,hp,mm,gg,N,ao=trace(P,X.ravel(),Y.ravel()); N=folds(hp,mm,N)
    dif=np.clip(N@norm(V(.5,.78,.55)),0,1); rim=np.clip(N@norm(V(-.9,.35,-.1)),0,1)**2*.38; lum=(.14+.86*dif)*(.4+.6*ao)+rim
    def blk(v,fill): A=np.full(w*h,fill,float); A[idx]=v; return A.reshape(H,SS,W,SS).transpose(0,2,1,3).reshape(H,W,SS*SS)
    Lm,M,G,Z=blk(lum,0),blk(mm,-1),blk(gg,-1),blk(hp[:,2],-99); cov=(M>=0).sum(2); solid=(cov>=5)|((M==4).sum(2)>=2)
    wt=[1,1,1,1.6,3,1.3,1.1,1.2,1.4,1]; cnt=np.stack([(M==k).sum(2)*wt[k] for k in range(10)],2); dom=cnt.argmax(2)
    w8=M==dom[:,:,None]; L=(Lm*w8).sum(2)/np.maximum(w8.sum(2),1); z=np.where(M>=0,Z,0).sum(2)/np.maximum(cov,1); z[~solid]=-99
    gd=np.sort(G,axis=2)[:,:,-3].astype(int); gd[~solid]=-1
    bay=(np.array([[0,2],[3,1]])[np.arange(H)[:,None]%2,np.arange(W)[None]%2]-1.5)*.05; T=L+bay; out=np.zeros((H,W),int)
    R={0:((9,10,11,12),(.20,.42,.74)),1:((13,14,15),(.27,.62)),2:((2,3,4),(.27,.62)),3:((1,),()),4:((6,7),(.42,)),5:((5,6,7),(.24,.55)),
       6:((9 if ch=='x' else 1,8),(.10,)),7:((2,3,4),(.3,.85)),8:((1,8,3),(.16,.90)),9:((1,5),(.66,))}
    for k,(c,th) in R.items():
        r=np.full((H,W),c[0]); 
        for cc,t in zip(c[1:],th): r[T>t]=cc
        s=solid&(dom==k); out[s]=r[s]
    big=np.zeros((H,W),bool); edge=big.copy(); o2=big.copy()
    for s in ((0,1),(1,0),(0,-1),(-1,0)):
        zz,g2,ss=(shift(q,s) for q in (z,gd,solid)); big|=solid&ss&(g2!=gd)&(zz-z>4.0); edge|=~ss; o2|=ss
    out[big&(dom!=4)]=1; out[solid&edge&(L<.34)&(dom!=4)]=1
    steel=(dom==4)&solid; ns=np.zeros((H,W),bool)
    for s in ((0,1),(1,0),(0,-1),(-1,0)): ns|=shift(solid&~steel,s)
    out[ns&~solid]=1
    if 'arc' in pose:                                      # Klingenspur
        arcs=pose['arc'] if isinstance(pose['arc'],list) else [pose['arc']]; X2=X[SS//2::SS,SS//2::SS]; Y2=Y[SS//2::SS,SS//2::SS]
        for cx,cy,ro,th,a0,a1,*ky in arcs:
            yy=(Y2-cy)/(ky[0] if ky else 1); d=np.hypot(X2-cx,yy); a=np.degrees(np.arctan2(yy,X2-cx)); sg=np.sign(a1-a0); t=((a-a0)*sg)%360/abs(a1-a0); ok=t<=1; tk=th*np.sqrt(np.clip(t,0,1))*(1-np.clip((t-.93)/.07,0,1)*.6)
            u=(ro-d)/np.maximum(tk,.3); m=ok&(u>=0)&(u<=1); ch_=(np.arange(H)[:,None]+np.arange(W)[None])%2==0
            v=t*1.15-u*.75+bay; c=np.where(v>.42,7,np.where(v>.05,6,5)); m&=(v>-.22)|ch_; free=(out==0)|(t>.55); out[m&free]=c[m&free]
    return out
# ---------------------------------------------------------------- Posen (Einheiten; Blick nach rechts)
def mk(base,**k): d=dict(base); d.update(k); return d
GS=dict(pel=(-3,40),lean=16,hR=(12,46,13),hL=(17,46,2),fR=(-17,0,8),fL=(14,0,-6),sheath=188,back=8,ty=50)             # geduckt lauernd, Hand am Stock
GR=dict(pel=(-2,43),lean=4,hR=(18,55,10),hL=(14,50,4),two=1,sw=52,fR=(-18,0,8),fL=(15,0,-6),ty=36)                    # Chudan-Stellung
def both(**k): return k
A=[ # Name, gemeinsame Werte, nur Sugi, nur Ronin
 ('idle0',{},{},{}),
 ('idle1',dict(pel=(-2.6,39.3)),dict(hR=(12,45,13),fl=2),dict(hR=(18,54,10),sw=50,fl=2)),
 ('idle2',dict(pel=(-2.2,38.6)),dict(hR=(12.5,44,13),fl=4),dict(hR=(18.5,52.5,10),sw=48,fl=4)),
 ('walk0',dict(pel=(0,41),fR=(-18,1,8),fL=(17,0,-6),tR=-20,fl=2),{},{}),
 ('walk1',dict(pel=(0,42),fR=(-9,5,8),fL=(10,0,-6),tR=-25,fl=4),{},dict(sw=50)),
 ('walk2',dict(pel=(0,43),fR=(3,4,8),fL=(1,0,-6),fl=5),{},dict(sw=49)),
 ('walk3',dict(pel=(0,41),fR=(15,1,8),fL=(-13,0,-6),tR=12,fl=3),{},{}),
 ('walk4',dict(pel=(0,42),fR=(8,0,8),fL=(-8,5,-6),tL=-25,fl=4),{},dict(sw=50)),
 ('walk5',dict(pel=(0,43),fR=(-4,0,8),fL=(4,4,-6),fl=5),{},dict(sw=49)),
 ('crouch',dict(pel=(-6,20),lean=24,fR=(-15,0,8),fL=(12,0,-6)),dict(hR=(10,28,13),hL=(15,28,2)),dict(hR=(15,34,10),sw=40)),
 ('rise',dict(pel=(0,46),lean=6,fR=(-9,6,8),fL=(6,13,-6),tR=-40,tL=-35,fl=-4),dict(hR=(10,56,13),sheath=200),dict(hR=(14,66,10),sw=70)),
 ('tuck',dict(pel=(0,42),lean=26,fR=(-6,15,8),fL=(9,19,-6),tR=-25,tL=-15,kR=(1,.8,.3),kL=(1,.8,-.1),fl=6),dict(hR=(11,46,13)),dict(hR=(14,52,10),sw=40)),
 # schneller Hieb
 ('cut0',dict(pel=(-1,39),lean=14,ty=66,fL=(16,0,-6)),dict(hR=(8,46,14)),dict(hR=(-2,66,14),sw=128,two=1)),
 ('cut1',dict(pel=(6,39),lean=20,ty=-18,fR=(-18,0,8),fL=(20,0,-6),hy=10,fl=10,tR=-15),dict(hR=(36,57,6),sw=8,hL=(2,42,-12),sc=200,arc=(14,46,58,17,-62,16)),dict(hR=(34,56,8),sw=-4,arc=(12,52,63,18,112,-6))),
 ('cut2',dict(pel=(5,39),lean=18,ty=-30,fR=(-18,0,8),fL=(20,0,-6),hy=10,fl=5),dict(hR=(28,66,6),sw=52,hL=(2,42,-12),sc=200),dict(hR=(31,46,8),sw=-28)),
 # schwerer Hieb, Umkehrgriff bzw. Stoss
 ('heavy0',dict(pel=(-5,38),lean=-2,ty=78,fR=(-20,0,8),fL=(12,2,-6),tL=20),dict(hR=(-8,64,16),sw=160,hL=(12,48,-4),sc=10,eR=(-1,-.2,.5)),dict(hR=(-8,54,14),sw=4,eR=(-1,-.3,.4))),
 ('heavy1',dict(pel=(9,35),lean=27,ty=-34,fR=(-20,0,8),fL=(25,0,-6),hy=6,fl=14,tR=-20),dict(hR=(41,48,4),sw=-22,hL=(-2,40,-12),sc=190,arc=(16,46,64,24,118,-28)),dict(hR=(45,54,8),sw=2,arc=(-150,56,240,5,-2,1.5))),
 ('heavy2',dict(pel=(8,35),lean=24,ty=-34,fR=(-20,0,8),fL=(25,0,-6),hy=6,fl=6),dict(hR=(33,32,4),sw=-58,hL=(-2,40,-12),sc=190),dict(hR=(38,53,8),sw=6)),
 # tiefer Hieb
 ('low0',dict(pel=(-8,20),lean=22,ty=66,fR=(-17,0,8),fL=(10,0,-6)),dict(hR=(4,26,15)),dict(hR=(-4,34,14),sw=170)),
 ('low1',dict(pel=(-4,19),lean=30,ty=-16,fR=(-22,0,8),fL=(17,0,-6),hy=8,fl=8),dict(hR=(34,17,6),sw=-8,hL=(0,22,-12),sc=170,arc=(8,14,60,20,-172,-4,.24)),dict(hR=(31,18,8),sw=-10,arc=(6,15,62,20,-172,-4,.24))),
 ('low2',dict(pel=(-5,19),lean=26,ty=-24,fR=(-20,0,8),fL=(15,0,-6),hy=8),dict(hR=(27,30,6),sw=30,hL=(0,22,-12),sc=170),dict(hR=(26,28,8),sw=22)),
 # Stoss geduckt
 ('stab',dict(pel=(-1,21),lean=26,ty=-20,fR=(-17,0,8),fL=(15,0,-6),hy=8,fl=6),dict(hR=(35,36,4),sw=6,hL=(4,28,-12),sc=195,arc=(-150,34,225,4,-.6,2)),dict(hR=(33,37,8),sw=6,arc=(-150,35,228,4,-.6,2))),
 # aufsteigender Schnitt
 ('up0',dict(pel=(-2,25),lean=30,ty=58,fR=(-15,0,8),fL=(13,0,-6)),dict(hR=(2,22,16)),dict(hR=(-2,26,14),sw=215)),
 ('up1',dict(pel=(4,48),lean=-4,ty=-20,fR=(-9,2,8),fL=(13,9,-6),tR=-45,ht=-16,fl=-10),dict(hR=(18,86,6),sw=82,hL=(4,50,-12),sc=230,arc=(8,58,60,20,-58,80)),dict(hR=(15,84,8),sw=84,arc=(6,56,62,20,-58,82))),
 # Luftschnitt
 ('air1',dict(pel=(0,43),lean=24,ty=-10,fR=(-8,16,8),fL=(12,22,-6),tR=-40,tL=-20,kR=(1,.8,.3),fl=9),dict(hR=(30,40,6),sw=-40,hL=(0,48,-12),sc=170,arc=(10,46,57,20,104,-44)),dict(hR=(28,42,8),sw=-38,arc=(8,46,60,20,108,-42))),
 # Klingenwelle
 ('wave0',dict(pel=(-7,36),lean=4,ty=82,fR=(-21,0,8),fL=(12,0,-6),fl=-3),dict(hR=(-12,38,16),sw=205,hL=(10,42,2),sc=20,eR=(-1,-.4,.4)),dict(hR=(-10,40,14),sw=205,eR=(-1,-.3,.4))),
 ('wave1',dict(pel=(7,36),lean=20,ty=-24,fR=(-21,0,8),fL=(22,0,-6),hy=6,fl=14),dict(hR=(34,66,5),sw=48,hL=(-2,42,-12),sc=195,arc=(12,46,58,20,-88,52)),dict(hR=(32,64,8),sw=46,arc=(10,46,61,20,-88,50))),
 # Wirbelschnitt
 ('spin0',dict(pel=(0,43),lean=8,ty=70,py=60,fR=(-10,3,8),fL=(10,8,-6),fl=8),dict(hR=(-24,52,10),sw=184,hL=(12,50,8),arc=(0,50,58,18,20,184,.3)),dict(hR=(-22,52,10),sw=184,two=0,hL=(12,50,8),arc=(0,50,60,18,20,184,.3))),
 ('spin1',dict(pel=(0,44),lean=8,ty=0,py=0,hy=0,fR=(4,4,14),fL=(-4,7,-14),fl=8),dict(hR=(12,50,18),sw=-40,sz=1.2,hL=(-6,50,-14),arc=(0,49,58,18,184,330,.3)),dict(hR=(12,50,18),sw=-40,sz=1.2,two=0,hL=(-6,50,-14),arc=(0,49,60,18,184,330,.3))),
 ('spin2',dict(pel=(0,43),lean=10,ty=-60,py=-50,hy=-20,fR=(10,3,8),fL=(-10,8,-6),fl=-8),dict(hR=(32,52,-4),sw=-4,hL=(-14,50,-10),arc=(0,49,58,18,200,356,.3)),dict(hR=(30,52,-4),sw=-4,two=0,hL=(-14,50,-10),arc=(0,49,60,18,200,356,.3))),
 # Treffer, Deckung, Sturz
 ('hit0',dict(pel=(-6,41),lean=-15,ty=58,ht=-24,fR=(-18,0,8),fL=(12,0,-6),fl=-9),dict(hR=(-6,44,16),hL=(10,54,-4),sheath=230),dict(hR=(-4,48,16),sw=130,two=0,hL=(12,54,-4))),
 ('hit1',dict(pel=(-6,38),lean=38,ty=40,ht=24,fR=(-19,0,8),fL=(10,0,-6),fl=4),dict(hR=(9,30,12),hL=(14,32,-4),sheath=210),dict(hR=(10,30,12),sw=-30,two=0,hL=(12,36,-4))),
 ('block',dict(pel=(-6,39),lean=2,ty=36,fR=(-19,0,8),fL=(11,0,-6)),dict(hR=(15,54,8),sw=94,hL=(10,46,-2),sc=200),dict(hR=(15,53,8),sw=98)),
 ('cblock',dict(pel=(-8,20),lean=14,ty=36,fR=(-16,0,8),fL=(9,0,-6)),dict(hR=(14,33,8),sw=94,hL=(8,26,-2),sc=195),dict(hR=(14,33,8),sw=98)),
 ('fall0',dict(pel=(-4,42),lean=-48,ty=55,fR=(18,22,8),fL=(24,32,-6),tR=40,tL=50,ht=-18,fl=-6),dict(hR=(-16,74,14),hL=(2,76,-8),sheath=140),dict(hR=(-14,76,14),hL=(2,78,-8),sw=100,two=0)),
 ('fall1',dict(pel=(0,30),lean=-88,ty=62,fR=(32,30,8),fL=(34,44,-6),tR=80,tL=85,fl=-3),dict(hR=(-14,50,14),hL=(-30,50,-6),sheath=170),dict(hR=(-14,52,14),hL=(-30,50,-6),sw=120,two=0)),
 ('lie',dict(pel=(2,8),lean=-90,ty=72,fR=(42,1,10),fL=(36,2,-8),kR=(0,1,.2),kL=(0,1,-.1),tR=75,tL=70),dict(hR=(-12,4,24),hL=(-36,4,-8),sheath=184),dict(hR=(-12,4,24),hL=(-36,4,-8),sw=2,sz=.5,two=0)),
 ('getup',dict(pel=(-6,20),lean=44,ty=40,fR=(-20,0,8),fL=(9,0,-6),ht=-8),dict(hR=(14,22,12),hL=(18,8,-6),sheath=262,back=22),dict(hR=(17,8,12),hL=(18,22,-6),sw=80,two=0)),
 # Sieg: Klinge abschuetteln, langsam einstecken (Noto)
 ('win0',dict(pel=(0,43),lean=2,ty=54,fR=(-10,0,8),fL=(9,0,-6),hy=34,fl=3),dict(hR=(18,34,14),sw=-48,hL=(12,44,0),sc=196),dict(hR=(20,34,12),sw=-46,two=0,hL=(10,44,0))),
 ('win1',dict(pel=(0,43),lean=6,ty=54,fR=(-10,0,8),fL=(9,0,-6),hy=34,ht=16,fl=5),dict(hR=(12,42,13),hL=(9,43,2),sheath=192,back=6),dict(hR=(14,48,12),sw=80,two=0,hL=(10,44,0))),
]
NAMES=[a[0] for a in A]
def posed(ch,i): n,c,s,r=A[i]; return mk(GS if ch=='sugi' else GR,**{**c,**(s if ch=='sugi' else r)}) if ch=='sugi' or n not in('idle1','idle2') else mk(GR,**{**c,**r,'pel':(c['pel'][0],c['pel'][1]+3)})
def fix(ch,d,n):
    if ch=='sugi' and 'sw' in d and 'sheath' in d: d.pop('sheath')
    return d
def job(a): ch,i=a; return ch,i,render(ch,fix(ch,posed(ch,i),NAMES[i]))
def sheet(res,ch,path):
    from PIL import Image,ImageDraw
    n=len(A); C=8; R=-(-n//C); im=Image.new('RGB',(C*180,R*132),(112,120,132)); pl=np.array(pal('sugi' if ch=='sugi' else 'ron0'),np.uint8); dr=ImageDraw.Draw(im)
    for i in range(n):
        a=res[(ch,i)][:,24:204]; im.paste(Image.fromarray(pl[a]),((i%C)*180,(i//C)*132),Image.fromarray(((a>0)*255).astype(np.uint8))); dr.text(((i%C)*180+2,(i//C)*132+2),f'{i} {NAMES[i]}',fill=(255,255,0))
    im.save(path)
if __name__=='__main__':
    only=sys.argv[1:]; jobs=[(c,i) for c in ('sugi','ronin') for i in range(len(A)) if not only or NAMES[i] in only]
    with Pool(max(2,os.cpu_count()-3)) as p: res={(c,i):o for c,i,o in p.imap_unordered(job,jobs)}
    for (c,i),o in sorted(res.items()):
        xs=np.nonzero(o.any(0))[0]; ys=np.nonzero(o.any(1))[0]; w=xs[-1]-xs[0]+1
        if w>128: print('ZU BREIT',c,NAMES[i],w,xs[0]-OX,xs[-1]-OX)
        if ys[0]==0 or xs[0]==0 or xs[-1]==W-1: print('RAND',c,NAMES[i])
    if only and os.path.exists('build/fighters.npz'):   # nur einzelne Bilder erneuern
        with np.load('build/fighters.npz') as z: res={**{(k.rsplit('_',1)[0],int(k.rsplit('_',1)[1])):z[k] for k in z.files},**res}
    np.savez_compressed('build/fighters.npz',**{f'{c}_{i}':o.astype(np.uint8) for (c,i),o in res.items()})
    for c in ('sugi','ronin'): sheet({(c,i):res.get((c,i),np.zeros((H,W),int)) for i in range(len(A))},c,f'build/sheet_{c}.png')
