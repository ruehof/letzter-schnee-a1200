"""HAM8-Titelbild 320x256 (berechnet) -> build/title.npz"""
import numpy as np, sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'gfx'); import fighters as F, stage as T
W,H=320,256
MC={'sugi':{'A':(120,100,88),'B':(54,66,94),'S':(214,160,122),'K':(18,16,22),'T':(210,222,236),'W':(236,238,240),'R':(176,28,30),'C':(176,140,92),'H':(150,30,28),'D':(26,24,30)},
    'ronin':{'A':(30,28,40),'B':(44,42,54),'S':(150,110,92),'K':(12,12,18),'T':(150,164,186),'W':(170,176,190),'R':(120,18,24),'C':(110,90,70),'H':(90,20,24),'D':(16,16,24)}}
def fig(img,ch,pose,cx,cy,sc,ss=2,dim=1.,key=(.55,.62,.5),fog=0,fc=(0,0,0),flip=False,rimd=(-.75,.25,-.45),rs=.75):
    P=F.build(ch,pose); w,h=W*ss,H*ss; X,Y=np.meshgrid(((np.arange(w)+.5)/ss-cx)/sc,(cy-(np.arange(h)+.5)/ss)/sc)
    ix,hp,mm,gg,N,ao=F.trace(P,X.ravel(),Y.ravel()); N=F.folds(hp,mm,N); c=np.array([MC[ch][k] for k in F.MATS],float)[mm]
    fine=T.fbm(400,400,5,5,4)[(hp[:,1]*3).astype(int)%400,(hp[:,0]*3).astype(int)%400]
    L=.20+.95*np.clip(N@F.norm(F.V(*key)),0,1); rim=np.clip(N@F.norm(F.V(*rimd)),0,1)**1.3
    col=c*(L*(.35+.65*ao)*(.60+.80*fine))[:,None]*dim+rim[:,None]*np.array([255,120,80])*rs; sp=(mm==4); col[sp]+=np.clip(N[sp]@F.norm(F.V(.2,.9,.4)),0,1)[:,None]**4*120
    col=col*(1-fog)+np.array(fc)*fog; big=np.zeros((h*w,3)); a=np.zeros(h*w); big[ix]=np.clip(col,0,255); a[ix]=1
    big=big.reshape(H,ss,W,ss,3).mean((1,3)); a=a.reshape(H,ss,W,ss).mean((1,3))[...,None]
    if flip: big=big[:,::-1]; a=a[:,::-1]
    return img*(1-a)+big
def brush(txt,sz,seed,font=T.FB,vert=False,rough=1.):
    """Pinselschrift: Umriss verrauschen, trockene Striche"""
    f=ImageFont.truetype(font,sz*4); n=len(txt) if vert else 1; w=int(sz*4*(1.25 if vert else f.getlength(txt)/(sz*4)+.3)); h=int(sz*4*(1.02*n+.3)); im=Image.new('L',(w,h)); d=ImageDraw.Draw(im)
    if vert:
        for i,c in enumerate(txt): d.text((w/2,(i*1.02+.62)*sz*4),c,255,font=f,anchor='mm')
    else: d.text((w/2,h/2),txt,255,font=f,anchor='mm')
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(sz*.10*rough))).astype(float)/255; n1=T.fbm(h,w,sz*.5,sz*.5,seed); n2=T.fbm(h,w,sz*.05+1,sz*1.1,seed+9); yy,xx=np.mgrid[0:h,0:w]
    yy=np.clip(yy+(n1-.5)*sz*.6*rough,0,h-1).astype(int); xx=np.clip(xx+(np.roll(n1,37)-.5)*sz*.6*rough,0,w-1).astype(int); a=a[yy,xx]; a=np.clip((a-.42-(n2-.35)*.34*rough)*9,0,1)
    return np.asarray(Image.fromarray((a*255).astype(np.uint8)).resize((w//4,h//4),Image.BOX)).astype(float)/255
def paint():
    Y,X=np.mgrid[0:H,0:W].astype(float); sky=T.grad([(0,(38,34,46)),(70,(112,84,84)),(130,(206,150,118)),(168,(232,196,160)),(256,(200,196,204))],H); img=np.repeat(sky[:,None],W,1)
    cl=T.fbm(H,W,16,90,41); m=np.clip((cl-.45)*3,0,.8)*np.clip((150-Y)/90,0,1); img=img*(1-m[...,None])+np.array([70,54,64])*m[...,None]
    d=np.hypot(X-206,Y-92); g=np.exp(-np.maximum(d-58,0)/30)*.5; img+=g[...,None]*(np.array([255,120,70])-img)*.8; s=np.clip(58.6-d,0,1)*(1-np.clip((T.fbm(H,W,5,120,43)-.60)*5,0,.7)*(Y>90)); img=img*(1-s[...,None])+s[...,None]*np.stack([222-Y*.10,44+Y*.32,34+Y*.22],2)
    for b,a,sd,c in ((160,26,51,(150,112,112)),(168,20,54,(112,90,104)),(176,12,57,(78,72,92))):           # Berge im Dunst
        h=b-a*(T.noise1(W,60,sd)*.6+T.noise1(W,19,sd+1)*.28+T.noise1(W,5,sd+2)*.12); k=np.clip(Y-h[None]+.5,0,1)[...,None]; sn=np.clip((T.fbm(H,W,4,8,sd+4)-.5)*5-(Y-h[None])/9+1,0,1)[...,None]; cc=np.array(c)*(1-sn*.5)+np.array([226,208,204])*sn*.5; img=img*(1-k)+cc*k
    k=np.clip(Y-178-2*np.sin(X/40),0,1)[...,None]; n=T.fbm(H,W,4,40,61)[...,None]; sn=np.array([214,212,224])*(.72+.42*n)-np.clip((Y-190)/70,0,1)[...,None]*np.array([96,84,60]); refl=np.exp(-((X-206)/(26+(Y-178)*.6))**2)[...,None]*np.clip((236-Y)/60,0,1)[...,None]*(n>.45); img=img*(1-k)+(sn+refl*np.array([60,-30,-46]))*k
    def sh(cx,cy,rx,ry,img): e=np.clip(1.15-np.hypot((X-cx)/rx,(Y-cy)/ry),0,1)[...,None]; return img*(1-e*.75)+np.array([40,36,60])*e*.75
    img=sh(250,194,30,4,img); i=F.NAMES.index; img=fig(img,'ronin',F.posed('ronin',i('win1')),W-262,195,.92,dim=.45,fog=.22,fc=(150,80,70),flip=True)      # Gegner fern vor der Sonne
    img=sh(84,250,88,8,img); p=dict(F.fix('sugi',F.posed('sugi',i('idle0')),'idle0')); p.update(hy=40,ty=58,fl=5); img=fig(img,'sugi',p,84,250,2.0,key=(.1,.75,.35),dim=.42,rimd=(.80,.30,-.38),rs=.95)
    b=brush('最後の雪',34,5,vert=True)                                                                   # Schriftzug senkrecht
    def put(img,b,x,y,c,al=1.): h,w=b.shape; y0,x0=max(0,-y),0; b=b[y0:min(h,H-y),:min(w,W-x)]; y=max(0,y); a=b[...,None]*al; img[y:y+b.shape[0],x:x+b.shape[1]]=img[y:y+b.shape[0],x:x+b.shape[1]]*(1-a)+np.array(c)*a; return img
    img=put(img,b,4,8,(12,8,14),.6); img=put(img,b,2,6,(246,240,228)); t=brush('LETZTER SCHNEE',20,8,T.FB,rough=.35); img=put(img,t,132,5,(14,10,16),.8); img=put(img,t,131,3,(250,244,232))
    r=np.random.default_rng(6)
    for _ in range(330):
        x,y=r.uniform(0,W),r.uniform(0,H); z=r.random()**3*2.1+.45; a=np.clip(z+.5-np.hypot((X-x)*.9+(Y-y)*.35,Y-y),0,1)[...,None]*r.uniform(.45,.95); img=img*(1-a)+np.array([252,250,250])*a
    return np.clip(img,0,255)
def ham8(img):
    px=img.reshape(-1,3); r=np.random.default_rng(1); c=px[r.integers(0,len(px),64)].copy(); smp=px[::7]
    for it in range(14): c=T.km(smp,c,1)
    c=np.clip(np.round(c),0,255); c[0]=0; o=np.zeros((H,W),np.uint8); rec=np.zeros_like(img); cur=np.repeat(c[:1]*0,H,0); w=np.array([.3,.59,.11]); err=np.zeros((H,3))
    for x in range(W):                                       # alle Zeilen gleichzeitig
        t=img[:,x]+err*.45; d=((t[:,None]-c[None])**2@w); k=d.argmin(1); best=d[np.arange(H),k]; val=(k<<2).astype(int); new=c[k].copy()
        for ch,ctl in ((2,1),(0,2),(1,3)):
            v=np.clip(np.round(t[:,ch]/255*63),0,63).astype(int); n=cur.copy(); lo=cur[:,ch].astype(int)&3; n[:,ch]=(v<<2)|lo; e=((t-n)**2)@w; s=e<best; best=np.where(s,e,best); val=np.where(s,(v<<2)|ctl,val); new[s]=n[s]
        o[:,x]=val; cur=new; rec[:,x]=cur; err=np.clip(t-cur,-24,24)
    return o,c,rec
if __name__=='__main__':
    img=paint(); o,c,rec=ham8(img); print('HAM8: %.1f dB, %d Farben'%(10*np.log10(65025/((img-rec)**2).mean()),len(np.unique(rec.reshape(-1,3),axis=0))))
    np.savez_compressed('build/title.npz',idx=o,pal=c); Image.fromarray(rec.astype(np.uint8)).resize((960,768),0).save('build/title.png')
