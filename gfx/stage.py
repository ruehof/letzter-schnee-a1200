"""Drei Buehnen: B = hinterer Playfield (640 breit), F = vorderer Playfield (672 breit), je 16 Farben.
Der 'Copper-Quantisierer' verteilt je Rasterzeile 12 freie Copper-MOVEs auf die Farbregister, die am meisten bringen."""
import numpy as np, sys, os
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from multiprocessing import Pool
WB,WF,H=640,672,216; HUD,HOR,FEET,STRIP=28,150,190,197; S=3
FB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','NotoSansJP-Bold.otf')          # freie Schrift (SIL OFL)
def rng(s): return np.random.default_rng(s)
def noise1(n,step,seed,per=None):
    m=int(np.ceil(n/step))+3; k=rng(seed).random(m)
    if per: k=k[:max(2,int(round(per/step)))]; step=per/len(k)
    x=np.arange(n)/step; i=x.astype(int); f=x-i; f=f*f*(3-2*f); return k[i%len(k)]*(1-f)+k[(i+1)%len(k)]*f
def noise2(h,w,sy,sx,seed,per=None):
    ny=int(h/sy)+3; nx=int(round(per/sx)) if per else int(w/sx)+3; sx=per/nx if per else sx
    k=rng(seed).random((ny,nx)); y=np.arange(h)/sy; x=np.arange(w)/sx; iy=y.astype(int); ix=x.astype(int); fy=y-iy; fx=x-ix; fy=(fy*fy*(3-2*fy))[:,None]; fx=(fx*fx*(3-2*fx))[None]
    g=lambda a,b:k[(iy+a)[:,None]%ny,(ix+b)[None]%nx]; return (g(0,0)*(1-fx)+g(0,1)*fx)*(1-fy)+(g(1,0)*(1-fx)+g(1,1)*fx)*fy
def fbm(h,w,sy,sx,seed,per=None): return sum(noise2(h,w,sy/2**o,sx/2**o,seed+o,per)*a for o,a in enumerate((.55,.28,.17)))
def lerp(a,b,t): return np.array(a,float)*(1-t)+np.array(b,float)*t
def grad(stops,h):
    out=np.zeros((h,3)); ys=[s[0] for s in stops]
    for c in range(3): out[:,c]=np.interp(np.arange(h),ys,[s[1][c] for s in stops])
    return out
class Cv:                                       # Leinwand mit Ueberabtastung und Alpha
    def __init__(s,w): s.w=w; s.im=Image.new('RGBA',(w*S,H*S),(0,0,0,0)); s.d=ImageDraw.Draw(s.im)
    def poly(s,p,c): s.d.polygon([(x*S,y*S) for x,y in p],fill=tuple(int(v) for v in c))
    def rect(s,x,y,w,h,c): s.d.rectangle([x*S,y*S,max(x*S,(x+w)*S-1),max(y*S,(y+h)*S-1)],fill=tuple(int(v) for v in c))
    def line(s,p,c,w): s.d.line([(x*S,y*S) for x,y in p],fill=tuple(int(v) for v in c),width=max(1,int(w*S)),joint='curve')
    def ell(s,x,y,rx,ry,c): s.d.ellipse([(x-rx)*S,(y-ry)*S,(x+rx)*S,(y+ry)*S],fill=tuple(int(v) for v in c))
    def text(s,x,y,t,sz,c): s.d.text((x*S,y*S),t,font=ImageFont.truetype(FB,int(sz*S)),fill=tuple(int(v) for v in c),anchor='mm')
    def get(s): a=np.asarray(s.im.resize((s.w,H),Image.BOX)).astype(float); return a[:,:,:3],a[:,:,3]/255
def over(img,cv):
    p=cv.im; q=np.asarray(p).astype(float); a=q[:,:,3:]/255; n=lambda z:z.reshape(H,S,cv.w,S,-1).mean((1,3)); al=n(a); c=n(q[:,:,:3]*a)/np.maximum(al,1e-6); return img*(1-al)+c*al
def cut(cv):
    q=np.asarray(cv.im).astype(float); a=q[:,:,3:]/255; n=lambda z:z.reshape(H,S,cv.w,S,-1).mean((1,3)); al=n(a); return n(q[:,:,:3]*a)/np.maximum(al,1e-6),al[:,:,0]>.45
MID=.65                                         # Tempo der Haeuser/Baeume; die oberste Bodenzeile laeuft genauso, die Fuesse (1,0) schneller
def floorf(): y=np.arange(H); return np.where(y<HOR,0,MID+(y-HOR)/(FEET-HOR)*(1-MID))
def floor(img,fn):                              # perspektivischer Boden: fn(wx,tiefe,t)->RGB
    f=floorf()
    for y in range(HOR,H):
        x=np.arange(WB); cx=152+120*f[y]; wx=(x-cx)/f[y]; img[y]=fn(wx+400,60/f[y],(y-HOR)/(H-HOR))
def sn(x,s): n=noise1(4000,s,int(s*7)+3); return np.interp(x%3990,np.arange(4000),n)
def n2(wx,d,sx,sd,seed):                         # weiches 2D-Rauschen in Weltkoordinaten
    k=rng(seed).random((64,64)); u=wx/sx; v=np.full_like(u,d/sd); iu=np.floor(u).astype(int); iv=np.floor(v).astype(int); fu=u-iu; fv=v-iv; fu=fu*fu*(3-2*fu); fv=fv*fv*(3-2*fv)
    g=lambda a,b:k[(iv+a)%64,(iu+b)%64]; return (g(0,0)*(1-fu)+g(0,1)*fu)*(1-fv)+(g(1,0)*(1-fu)+g(1,1)*fu)*fv
def stalk(c,x,w,y0,y1,dark,mid,lit,r,lean=0):
    X=lambda y:x+lean*(y1-y)/100; seg=w*3.6+8; y=y1-r.uniform(0,seg)
    P=lambda a,b:[(X(y0)+a,y0),(X(y0)+b,y0),(X(y1)+b,y1),(X(y1)+a,y1)]
    c.poly(P(0,w),mid); c.poly(P(0,w*.22),dark); c.poly(P(w*.72,w),dark); c.poly(P(w*.34,w*.52),lit)
    while y>y0:
        c.rect(X(y)-.5,y,w+1,max(.8,w*.12),dark); c.rect(X(y)-.3,y+max(.8,w*.12),w+.6,max(.6,w*.09),lit); y-=seg*r.uniform(.85,1.1)
def leaf(c,x,y,l,a,w,col): dx,dy=np.cos(a),np.sin(a); c.poly([(x,y),(x+dx*l*.4-dy*w,y+dy*l*.4+dx*w),(x+dx*l,y+dy*l),(x+dx*l*.4+dy*w,y+dy*l*.4-dx*w)],col)
# ------------------------------------------------------------------ 1: Bambushain im Morgendunst
def bamboo():
    r=rng(1); sky=grad([(0,(70,84,78)),(30,(120,136,122)),(80,(196,204,184)),(118,(224,226,206)),(150,(190,194,172))],H); img=np.repeat(sky[:,None],WB,1)
    X=np.arange(WB); 
    for lv,(n,wl,wh,hz) in enumerate(((60,2,3,.80),(44,3,4.5,.60),(26,4.5,7,.36))):
        c=Cv(WB); 
        for i in range(n):
            x=(i+r.random())*WB/n; w=r.uniform(wl,wh); stalk(c,x,w,0,HOR+2,(34,52,42),(74,98,70),(128,146,104),r,r.uniform(-3,3))
        for i in range(90):
            x,y=r.uniform(0,WB),r.uniform(0,34+lv*6)*r.random()**.4; leaf(c,x,y,r.uniform(7,13),r.uniform(.3,2.8),1.3,(58,82,56) if i%3 else (110,130,86))
        q=over(img,c); 
        for y in range(HOR): img[y]=q[y]*(1-hz)+sky[y]*hz if False else img[y]+(q[y]-img[y])*(1-hz*np.clip(.35+y/110,0,1.15))
    for k,(x0,wd,a) in enumerate(((120,26,.20),(210,14,.15),(330,34,.22),(470,20,.16),(560,30,.18))):     # Lichtbahnen
        yy=np.arange(HOR)[:,None]; d=np.abs(X[None]-(x0-yy*.55)); m=np.clip(1-d/wd,0,1)*a*np.clip(yy/40,0,1); img[:HOR]+=m[...,None]*(np.array([255,250,214])-img[:HOR])
    def fl(wx,d,t):
        a=n2(wx,d,26,5,3)*.55+n2(wx,d,9,2.2,4)*.45; snow=np.clip((n2(wx,d,60,9,5)*.6+a*.5-.50)*5,0,1); c=lerp((150,140,104),(70,60,42),min(1,t*1.2))[None]*(.62+.72*a)[:,None]
        s=lerp((206,210,200),(196,206,214),t)[None]*(.86+.22*a)[:,None]; return c*(1-snow[:,None])+s*snow[:,None]
    floor(img,fl)
    c=Cv(WF); r=rng(8); xs=[]
    x=-4
    while x<WF: xs.append(x); x+=r.choice([16,24,52,64,84,40])*r.uniform(.8,1.2)
    for i,x in enumerate(xs):
        w=r.uniform(7,13); stalk(c,x,w,0,HOR+r.uniform(-2,0),(20,30,26),(54,78,56),(134,156,104),r,r.uniform(-2.5,2.5))
        if i%3==0: c.poly([(x-3,HOR),(x+w+3,HOR),(x+w,HOR-4),(x,HOR-5)],(206,214,214))
    for i in range(230):
        x,y=r.uniform(0,WF),HUD+38*r.random()**2.0; leaf(c,x,y,r.uniform(8,15),r.uniform(.4,2.7),1.6,[(26,42,32),(48,72,48),(92,116,66),(150,160,96)][r.choice(4,p=[.35,.35,.2,.1])])
    for i in range(900):                                                                                 # dichtes Blaetterdach verdeckt den Uebergang zur Anzeige
        x,y=r.uniform(-6,WF),HUD-3+19*r.random()**1.7; leaf(c,x,y,r.uniform(9,16),r.uniform(.5,2.6),2.0,[(20,34,28),(30,50,38),(48,72,48),(92,116,66)][r.choice(4,p=[.45,.3,.17,.08])])
    for i in range(1500):                                                                                # Blaetterdach bis ganz oben
        x,y=r.uniform(-6,WF),r.uniform(-8,HUD+2); leaf(c,x,y,r.uniform(9,17),r.uniform(.5,2.6),2.1,[(16,28,24),(24,42,32),(38,60,42),(70,94,56)][r.choice(4,p=[.45,.32,.17,.06])])
    for i in range(130):
        x=r.uniform(0,WF); leaf(c,x,HOR,r.uniform(6,14),r.uniform(-2.6,-.5),1.2,[(24,36,28),(60,80,52),(120,130,84)][i%3])
    for i in range(520):
        x=r.uniform(0,WF); leaf(c,x,H+2,r.uniform(9,21),r.uniform(-2.7,-.45),1.7,[(14,20,18),(30,46,34),(58,80,52),(214,222,226)][r.choice(4,p=[.4,.33,.19,.08])])
    f,m=cut(c); top=over(np.pad(img,((0,0),(0,WF-WB),(0,0)),mode='edge'),c)[:HUD,:WB]                    # Hinter der Anzeige gehoert das Dach zum hinteren Playfield,
    img[:HUD]=top*np.linspace(.72,1,HUD)[:,None,None]; sky[:HUD]=np.median(img[:HUD],1)                  # scrollt dort aber genauso schnell wie das vordere: kein Schnitt
    m[:HUD]=0; m[HOR:STRIP]=0
    y=np.arange(H); fac=np.where(y<HUD,MID,np.where(y<HOR,.32,0)); return img,sky,f,m,fac,np.zeros(H),(188,176,84)
# ------------------------------------------------------------------ 2: Fischerdorf am winterlichen Meer
def thatch(c,x,w,h,y,r,lit=False,wall=(74,60,52)):
    eave=y-h; rh=w*.52; c.rect(x+5,eave-2,w-10,h+2,wall)
    for k in np.arange(x+5,x+w-6,4.2): c.rect(k,eave,1,h,tuple(v*.62 for v in wall)); c.rect(k+1,eave,.7,h,tuple(v*1.28 for v in wall))
    sx=x+w*.30; c.rect(sx,eave+3,w*.36,h-3,(40,32,30))
    for i in range(3): c.rect(sx+1+i*w*.12,eave+4,w*.12-1.4,h-6,(232,180,96) if lit else (150,142,126)); 
    for i in range(4): c.rect(sx,eave+4+i*(h-6)/3.4,w*.36,.7,(52,40,34))
    c.poly([(x-5,eave+3),(x+w+5,eave+3),(x+w*.76,eave-rh),(x+w*.24,eave-rh)],(82,68,54))               # Strohdach
    for i in range(int(w*1.3)): 
        t=r.random(); u=r.random(); xx=x-5+(w+10)*u; yy=eave+3-t*rh; xc=x+w/2+(xx-x-w/2)*(1-t*.5); c.line([(xc,yy),(xc+(xc-x-w/2)*.05,yy+3.5)],(112,94,72) if i%2 else (54,44,38),.6)
    n=22; top=[]                                                                                         # Schneelast
    for i in range(n+1):
        u=i/n; xx=x-6+(w+12)*u; yb=eave-1+2.2*np.sin(i*2.1)-rh*.10; top.append((x+w/2+(xx-x-w/2)*.985,yb-3*np.sin(np.pi*u)))
    c.poly([(x-6,eave+1)]+top+[(x+w+6,eave+1),(x+w*.77,eave-rh-3),(x+w*.23,eave-rh-3)],(222,230,238)); c.poly([(x+w*.55,eave-rh-3),(x+w*.77,eave-rh-3),(x+w+6,eave+1),(x+w*.80,eave-3)],(168,182,202))
    c.poly([(x-6,eave+1),(x+w+6,eave+1),(x+w+4,eave+4),(x-4,eave+4)],(128,142,166)); c.rect(x+w*.22,eave-rh-6,w*.56,5,(240,244,248)); 
    for i in range(int(w/7)): xx=x+r.uniform(0,w); c.line([(xx,eave+3),(xx,eave+3+r.uniform(2,6))],(206,222,238),.7)
def boat(c,cx,y,L):                              # Holzkahn, zum Betrachter geneigt: man sieht hinein
    mixc=lambda a,b,t:lerp(a,b,min(1,max(0,t))); sheer=lambda u:10*abs(u)**2.6; w=lambda u:max(0,1-abs(u)**2.3)
    far=lambda u:y-31-sheer(u)-3.5*w(u); near=lambda u:y-31-sheer(u)+13*w(u)**.8; bot=lambda u:y-31-sheer(u)+32*w(u)**.55
    st=.34; us=np.arange(-1,1,st/L)
    for u in us:                                                                                         # Innenseite: hintere Bordwand hell, Boden dunkel
        x=cx+u*L; a,b=far(u),near(u); 
        for q in np.arange(a,b,st):
            t=(q-a)/max(.1,b-a); k=mixc((146,112,82),(44,32,30),t*1.9); k=k*(.62 if abs((t*4.2)%1-.5)<.07 and t<.6 else 1)*(.80+.28*(u+1)/2); c.rect(x,q,st*1.3,st*1.3,k)
    for u in np.arange(-.78,.8,.156):                                                                    # Spanten
        x=cx+u*L; a,b=far(u),near(u); c.line([(x,a+1),(x+1.2*u,a+(b-a)*.62)],(96,72,54),1.1); c.line([(x+1,a+1),(x+1+1.2*u,a+(b-a)*.62)],(40,28,26),.6)
    pts=[(cx+u*L,far(u)+(near(u)-far(u))*(.60+.05*np.sin(u*17))) for u in np.linspace(-.72,.66,40)]; c.poly(pts+[(cx+u*L,near(u)) for u in np.linspace(.66,-.72,40)],(206,216,230))   # Schnee im Boot
    c.poly(pts[:]+[(cx+u*L,far(u)+(near(u)-far(u))*.74) for u in np.linspace(.66,-.72,40)],(168,182,204))
    for u in (-.45,.42):                                                                                 # Ruderbaenke mit Schnee
        x=cx+u*L; a,b=far(u)+2.5,near(u)-1; c.poly([(x-3,a),(x+3,a),(x+4,b),(x-4,b)],(132,100,74)); c.poly([(x-3,a),(x-.6,a),(x-.8,b-1),(x-4,b-1)],(214,224,236)); c.line([(x+4,b),(x+3,a)],(48,34,30),.8)
    for u in us:                                                                                         # Aussenhaut: gewoelbt, Planken folgen der Form
        x=cx+u*L; a,b=near(u),bot(u)
        for q in np.arange(a,b,st):
            t=(q-a)/max(.1,b-a); lit=np.sin(min(1,.25+t*.95)*np.pi)*.75+.25; k=lerp((52,36,34),(150,108,76),lit*(.72-.34*u)); f=(t*4)%1
            if f<.13 and t>.05: k=k*.55
            elif f<.26 and t>.05: k=k*1.16
            if t>.86: k=k*.62
            c.rect(x,q,st*1.3,st*1.3,np.clip(k,0,255))
    rim=lambda g,d,e:[(cx+u*L,g(u)+d) for u in np.linspace(-1,1,60)]+[(cx+u*L,g(u)+e) for u in np.linspace(1,-1,60)]
    c.poly(rim(far,-1.4,.6),(120,92,70)); c.poly(rim(far,-2.6,-1),(234,240,246));
    c.line([(cx-3,far(0)+9),(cx-9,y-86)],(48,36,34),3.2); c.line([(cx-3.6,far(0)+9),(cx-9.6,y-86)],(112,86,66),1.3); c.rect(cx-11,y-88,4,2.4,(236,240,244))                       # Mast steht schraeg
    for u in (-.93,.93): c.line([(cx-9,y-84),(cx+u*L,far(u)+1)],(62,56,58),.6)
    c.poly(rim(near,-1.2,1.7),(176,136,98)); c.poly(rim(near,1.5,2.3),(44,30,28))
    c.poly([(cx+u*L,near(u)-1.0-2.0*max(0,np.sin(u*9+1))) for u in np.linspace(-.95,.95,60)]+[(cx+u*L,near(u)-.4) for u in np.linspace(.95,-.95,60)],(236,242,248))
    for s in (-1,1): c.poly([(cx+s*L-1.7,y-44),(cx+s*L+1.7,y-44),(cx+s*L*.955+1.5,y-28),(cx+s*L*.955-1.5,y-28)],(92,68,54)); c.rect(cx+s*L-2.1,y-45.6,4.2,2,(238,242,248))         # Steven
    c.poly([(cx-L*.86,y+1)]+[(cx+v*L,y-3.2-2.6*np.sin(v*5+1)*(1-v*v)) for v in np.linspace(-.8,.8,30)]+[(cx+L*.86,y+1)],(222,230,240)); c.poly([(cx-L*.7,y+1),(cx-L*.5,y-1.6),(cx+L*.5,y-1.4),(cx+L*.7,y+1)],(176,190,212))
def village():
    r=rng(2); sky=grad([(0,(96,106,122)),(40,(140,148,160)),(74,(186,190,194)),(97,(214,212,206)),(150,(160,176,190))],H); img=np.repeat(sky[:,None],WB,1)
    cl=fbm(74,WB,20,76,21,304); m=np.clip((cl-.40)*2.2,0,.85)*np.clip((74-np.arange(74))/22,0,1)[:,None]; sh=np.clip((np.roll(cl,-5,0)-cl)*9+.45,0,1); img[:74]+=m[...,None]*(np.stack([84+sh*110,94+sh*108,112+sh*98],2)-img[:74])
    ridge=lambda b,a,s:b-a*(noise1(WB,120,s)*.6+noise1(WB,38,s+1)*.28+noise1(WB,9,s+2)*.12)                 # Kap
    for b,a,s,cs,cd,hz in ((97,30,31,(208,214,222),(112,124,144),.45),(98,20,52,(222,228,234),(74,86,106),.18)):
        h=ridge(b,a,s); h=b-(b-h)*np.clip(1.2-np.abs(np.arange(WB)-(520 if s==31 else 60))/300,0,1); sl=np.gradient(np.convolve(h,np.ones(7)/7,'same')); nn=fbm(H,WB,5,9,s+5)
        for x in range(WB):
            y0=int(h[x]); 
            if y0<97: yy=np.arange(max(y0,60),97); k=np.clip(sl[x]*2.2+(nn[yy,(x+(yy-y0)*(1 if sl[x]<0 else -1)*2)%WB]-.5)*5+(yy-y0-9)*.035+.5,0,1)[:,None]; img[yy,x]=(np.array(cd)*k+np.array(cs)*(1-k))*(1-hz)+sky[96]*hz
    for y in range(97,128):                                                                              # Meer
        t=(y-97)/31; x=np.arange(WB); n=n2(x/(.35+t),60/(.35+t),16,3,7)*.6+n2(x/(.35+t),60/(.35+t),6,1.4,9)*.4; base=lerp((132,146,158),(44,64,82),min(1,t*1.5))
        img[y]=base[None]*(.72+.5*n)[:,None]; fo=np.clip((n-.66)*8,0,1)[:,None]*(.25+.6*t); img[y]=img[y]*(1-fo)+np.array([222,230,234])*fo
    b=127+2*np.sin(np.arange(WB)/31.)+1.5*np.sin(np.arange(WB)/11.)
    for x in range(WB):
        y0=int(b[x]); img[y0-1:y0+2,x]=(228,234,238); yy=np.arange(y0+2,HOR); img[yy,x]=[lerp((176,186,196),(208,216,224),(q-y0)/22)*(.93+.12*noise1(8,3,x//5)[q%8]) for q in yy]
    def fl(wx,d,t):
        a=n2(wx,d,44,5,13)*.6+n2(wx,d,13,2.2,14)*.4; c=lerp((206,216,226),(150,172,200),t)[None]*(.80+.32*a)[:,None]; w=np.clip((.40-n2(wx,d,70,8,15))*7,0,1)[:,None]*.75; return c*(1-w)+lerp((150,166,182),(66,88,116),t)[None]*(.8+.4*a)[:,None]*w
    floor(img,fl)
    c=Cv(WF); r=rng(18); y=HOR
    for x in np.arange(0,WF,3): h=3+3*np.sin(x/37)+2*np.sin(x/13); c.rect(x,y-h,3,h+1,(206,216,226)); c.rect(x,y-h*.45,3,h*.5,(172,186,206))
    thatch(c,14,92,34,y,r); thatch(c,226,74,29,y,r,True,(66,58,56)); thatch(c,452,104,36,y,r)
    for px in range(336,436,24):                                                                         # Fischgestell mit Netzen
        c.rect(px,y-42,2.4,42,(58,46,42)); c.rect(px,y-43.5,2.4,2,(232,238,242))
    c.rect(332,y-40,104,1.8,(70,56,48)); c.rect(332,y-41.2,104,1.3,(232,238,242))
    for px in np.arange(338,430,2.6): l=17+7*np.sin(px/9)+3*np.sin(px/3); c.line([(px,y-38),(px+3,y-38+l)],(72,88,92),.55); c.line([(px+3,y-38),(px,y-38+l)],(104,118,118),.5)
    for i in range(9): fx=342+i*10; c.poly([(fx,y-38),(fx+2.6,y-30),(fx+1.3,y-24),(fx,y-30)],(150,140,124)) if i%2 else None
    boat(c,163,y,57)
    for i in range(24): px=576+i*4.2; h=20+5*np.sin(i*1.7); c.rect(px,y-h,2.8,h,(78,64,56) if i%2 else (96,80,68)); c.rect(px,y-h-1.6,2.8,2,(234,240,244))
    for i in range(330):                                                                                 # Susuki-Gras im Schnee
        x=r.uniform(0,WF); 
        if np.sin(x/43)+.6*np.sin(x/19)>-.3: l=r.uniform(8,19); a=r.uniform(-1.95,-1.0); c.line([(x,H+1),(x+np.cos(a)*l*.6,H+1+np.sin(a)*l*.6),(x+np.cos(a)*l*1.15,H+1+np.sin(a)*l*.9)],[(70,58,46),(120,98,70),(176,150,110)][i%3],.8)
    for x in np.arange(0,WF,2): h=5+4*np.sin(x/29+1)+2.4*np.sin(x/11); c.rect(x,H-h,2,h,(236,242,248)); c.rect(x,H-h*.5,2,h*.5,(182,198,220))
    f,m=cut(c); m[:HUD]=0; m[HOR:STRIP]=0
    y=np.arange(H); fac=np.where(y<60,.10,np.where(y<97,.16,np.where(y<128,.22+(y-97)*.008,np.where(y<HOR,.50,0)))); mode=np.where(y<60,1,np.where((y>=99)&(y<126),2,0)); return img,sky,f,m,fac,mode,(250,252,255)
# ------------------------------------------------------------------ 3: Nacht vor dem Haus der Spieler
def night():
    r=rng(3); sky=grad([(0,(6,8,22)),(50,(14,20,46)),(100,(34,44,80)),(150,(58,66,102))],H); img=np.repeat(sky[:,None],WB,1); X=np.arange(WB)[None]; Y=np.arange(H)[:,None]
    mx,my,mr=196,52,21; d=np.hypot(X-mx,Y-my); g=np.exp(-np.maximum(d-mr,0)/16)*.50+np.exp(-np.maximum(d-mr,0)/60)*.18; img+=g[...,None]*np.array([120,132,170]); tx=fbm(H,WB,9,9,77); ms=np.clip(mr+.6-d,0,1)[...,None]; img=img*(1-ms)+ms*(np.array([236,234,220])*(.80+.34*tx)[...,None])
    cl=fbm(H,WB,9,90,78); m=np.clip((cl-.52)*4,0,.75)*np.clip((92-Y)/30,0,1)*(Y>0); img+=m[...,None]*(np.array([44,52,86])+g[...,None]*110-img)
    for _ in range(90): x,y=r.integers(0,WB),r.integers(0,80); img[y,x]=np.maximum(img[y,x],r.choice([110,150,210])) if d[y,x]>34 else img[y,x]
    c=Cv(WB)
    for k,(b,s,ca,cb) in enumerate(((112,40,(52,62,98),(26,32,60)),(126,30,(78,90,130),(18,22,44)))):    # verschneite Daecher
        x=-20+k*17
        while x<WB+20:
            w=r.uniform(44,86); h=r.uniform(12,20); c.rect(x+5,b,w-10,HOR-b+4,cb); c.poly([(x-3,b+1),(x+w+3,b+1),(x+w*.8,b-h),(x+w*.2,b-h)],ca); c.poly([(x+w*.55,b-h),(x+w*.8,b-h),(x+w+3,b+1),(x+w*.7,b+1)],tuple(v*.72 for v in ca))
            if r.random()<.62: wx=x+w*r.uniform(.25,.6); c.rect(wx,b+6,8,8,(214,140,58)); c.rect(wx+3.6,b+6,.8,8,(70,40,30))
            x+=w*r.uniform(.9,1.2)
    img=over(img,c)
    def fl(wx,d,t):
        a=n2(wx,d,40,5,23)*.6+n2(wx,d,12,2.2,24)*.4; c=lerp((84,98,142),(40,52,92),t)[None]*(.72+.5*a)[:,None]
        li=sum(np.exp(-((wx-q)/(30+34*t))**2) for q in (140,232,400,492,650)); k=np.clip(li*(1-t*.7)*(.45+.6*a),0,.85)[:,None]; return c*(1-k)+np.array([226,150,78])*k
    floor(img,fl)
    c=Cv(WF); y=HOR; W0=(46,30,30); r=rng(28)
    def wall(x,w,h):
        c.rect(x,y-h,w,h,W0)
        for k in np.arange(x,x+w,5): c.rect(k,y-h,.8,h,(28,18,22)); c.rect(k+.8,y-h,.6,h,(72,48,40))
    def shoji(x,w,h,fig=None):
        c.rect(x-2,y-h-2,w+4,h+2,(24,14,16)); n=3
        for i in range(12): c.rect(x,y-h+i*h/12,w,h/12+.2,lerp((250,206,122),(214,124,48),abs(i-3.5)/9))
        if fig is not None:                                                                              # Schatten der Spieler am Papier
            fx=x+fig; c.ell(fx,y-h*.62,3.6,4.4,(118,58,26)); c.poly([(fx-8,y),(fx-6,y-h*.42),(fx,y-h*.52),(fx+6,y-h*.42),(fx+8,y)],(118,58,26)); c.ell(fx-1,y-h*.62-5,2,1.8,(118,58,26))
        for i in range(n*2+1): c.rect(x+i*w/(n*2)-.4,y-h,1.0 if i%2 else 1.8,h,(66,34,24))
        for i in range(1,6): c.rect(x,y-h+i*h/6,w,.8,(66,34,24))
    def roof(x,w,yb,h):
        c.poly([(x-10,yb+4),(x+w+10,yb+4),(x+w-6,yb-h),(x+6,yb-h)],(30,32,48)); 
        for k in np.arange(x-8,x+w+8,5): t=(k-x-w/2)/(w/2+10); c.line([(k,yb+4),(x+w/2+t*(w/2-6),yb-h)],(18,18,30),1)
        c.poly([(x-11,yb+1)]+[(x-11+(w+22)*i/26,yb-1.5+1.6*np.sin(i*2.3)) for i in range(27)]+[(x+w+11,yb+1),(x+w-5,yb-h-3),(x+5,yb-h-3)],(150,166,206)); c.poly([(x+w*.6,yb-h-3),(x+w-5,yb-h-3),(x+w+11,yb+1),(x+w*.82,yb-2)],(98,112,160)); c.rect(x+4,yb-h-5,w-8,3.4,(196,208,232)); c.rect(x-9,yb+3,w+18,2.4,(20,12,16))
        for i in range(int(w/9)): xx=x+r.uniform(-6,w+6); c.line([(xx,yb+4),(xx,yb+4+r.uniform(2,6))],(150,170,210),.7)
    def lantern(x,yt,ch,red=True):
        c.line([(x,yt-9),(x,yt)],(20,14,16),.8); a,b=((214,40,26),(255,120,60)) if red else ((240,190,110),(255,232,170)); c.ell(x,yt+10,8.2,10.5,tuple(v*.7 for v in a)); c.ell(x,yt+10,7.2,9.8,a); c.ell(x-1,yt+10,4.6,8,b)
        for i in range(-3,4): c.rect(x-7,yt+10+i*2.8,14,.5,tuple(v*.62 for v in a))
        c.rect(x-4,yt-1.4,8,2,(20,14,16)); c.rect(x-4,yt+19.6,8,2,(20,14,16)); c.text(x,yt+10,ch,10.5,(36,8,10))
    wall(20,232,60); shoji(52,52,44,30); shoji(150,58,44,16); roof(14,244,y-60,30)
    c.rect(112,y-48,30,48,(20,12,16))                                                                     # Eingang mit Noren
    for i in range(3): c.rect(112+i*10,y-46,9.4,20,(34,44,92)); c.rect(112+i*10,y-46,9.4,2,(60,74,128))
    for i,t in enumerate('賭場丁'): c.text(116.8+i*10,y-35,t,7.5,(214,220,236))
    lantern(108,y-54,'丁'); lantern(147,y-54,'半'); lantern(36,y-54,'天',False); lantern(226,y-54,'天',False)
    for k,x in enumerate((276,346)): c.rect(x,y-94+10,9,84,(44,28,28)); c.rect(x+1.6,y-84,1.6,84,(84,54,44)); c.rect(x-1,y-6,11,6,(150,166,206))      # Tor
    c.poly([(258,y-84),(374,y-84),(368,y-92),(264,y-92)],(38,24,26)); c.poly([(252,y-91),(380,y-91),(372,y-100),(260,y-100)],(30,32,48)); c.poly([(251,y-93),(381,y-93),(372,y-104),(260,y-104)],(168,182,218)); c.rect(266,y-74,100,5,(44,28,28)); c.rect(300,y-90,32,15,(24,14,16)); c.text(316,y-82.5,'天道',12,(232,196,110)); lantern(316,y-68,'半')
    wall(392,250,56); shoji(420,58,42,40); shoji(500,40,42,None); shoji(566,54,42,20); roof(386,262,y-56,30); lantern(410,y-51,'丁'); lantern(490,y-51,'半'); lantern(552,y-51,'天',False)
    for x in np.arange(0,WF,3): h=3+2*np.sin(x/33)+1.6*np.sin(x/9); c.rect(x,y-h,3,h+1,(140,156,200)); c.rect(x,y-h*.4,3,h*.5,(92,106,156))
    for i in range(12):                                                                                  # Zaunpfaehle vorn
        x=20+i*58; c.rect(x,STRIP,5.5,H-STRIP,(22,16,22)); c.rect(x+1.2,STRIP,1.2,H-STRIP,(60,46,48)); c.rect(x-.6,STRIP,6.7,2.6,(176,190,224))
    c.rect(0,STRIP+6,WF,2.2,(26,18,24)); c.rect(0,STRIP+5,WF,1.2,(150,166,206))
    for x in np.arange(0,WF,2): h=4+3*np.sin(x/27+2)+1.8*np.sin(x/10); c.rect(x,H-h,2,h,(156,172,214)); c.rect(x,H-h*.5,2,h*.5,(96,112,162))
    f,m=cut(c); m[:HUD]=0; m[HOR:STRIP]=0; gl=np.zeros((H,WF)); 
    y=np.arange(H); fac=np.where(y<HOR,np.where(y<96,.12,.12+(y-96)*.006),0); return img,sky,f,m,fac,np.zeros(H),(236,242,255)
STAGES=[bamboo,village,night]
# ------------------------------------------------------------------ Copper-Quantisierer
WT=np.array([.55,.75,.45]); BAY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47)
FIX={1:(10,10,16),13:(244,238,220),14:(196,20,24)}        # feste Register im vorderen Playfield, 15 = Flocken
def km(px,c,it=3):
    for _ in range(it):
        d=((px[:,None]-c[None])**2).sum(2); a=d.argmin(1); n=np.bincount(a,minlength=len(c)); e=d[np.arange(len(px)),a]
        for j in range(3): s=np.bincount(a,px[:,j],len(c)); c[:,j]=np.where(n>0,s/np.maximum(n,1),c[:,j])
    for j in np.nonzero(n==0)[0]: k=(e*rng(j).random(len(e))).argmax(); c[j]=px[k]; e[k]=0
    return c
def quant(img,sky,f,m,flake,bits,K):
    """bits 12: 8 Farben je Zeile; bits 24: 4 Farben je Zeile (Hi+Lo). -> Indizes, Copper-MOVEs"""
    B=np.clip(img,0,255)*WT; Fm=np.clip(f,0,255)*WT; q=(lambda v:np.round(v/17)*17) if bits==12 else np.round
    c0=np.clip(np.where((np.arange(H)<HOR)[:,None],sky,np.median(img,1)),0,255).round(); free=[2,3,4,5,6,7,8,9,10,11,12]
    fix={**FIX,15:flake}; PF=np.zeros((16,3)); PB=np.zeros((16,3))
    for k,v in fix.items(): PF[k]=v
    cb=np.stack([B[0:12:3,::7].reshape(-1,3)[rng(0).integers(0,360,15)]],0)[0].copy(); cb=km(B[0:14].reshape(-1,3)[::3],cb,12); PB[1:]=q(cb/WT); cf=None
    iB=np.zeros((H,WB),np.uint8); iF=np.zeros((H,WF),np.uint8); rB=np.zeros_like(img); moves=[]; init=None
    for y in range(H):
        cand=[]
        rows=B[max(0,y-2):min(H,y+9)] if y<HOR-6 or y>=HOR else B[max(0,y-2):HOR+(3 if y>HOR-4 else 0)]
        px=rows[:,(y%3)::3].reshape(-1,3); cb=km(px,cb,2); tgt=q(np.clip(cb/WT,0,255))
        if y:                                               # Zuordnung Ziel->Register: Register bleiben stabil
            cur=B[y]; pal0=np.vstack([c0[y],PB[1:]])*WT; use=np.bincount(((cur[::2,None]-pal0[None])**2).sum(2).argmin(1),minlength=16)
            n=np.bincount(((px[:,None]-cb[None])**2).sum(2).argmin(1),minlength=15)/len(px)
            for j in range(15): d=(((PB[j+1]-tgt[j])*WT)**2).sum(); cand.append((n[j]*d,1,j+1,tgt[j]))
        if y>=HUD-4:                                        # vorderes Playfield, 4 Zeilen Vorlauf
            y1=max(y,HUD); a,b=(y1,min(y1+10,HOR)) if y1<HOR-4 else (max(STRIP,y1-1),min(max(STRIP,y1)+9,H))
            fp=Fm[a:b][m[a:b]]
            if len(fp)>30:
                fp=fp[::max(1,len(fp)//1500)]
                if cf is None or y==HOR-4: cf=km(fp,fp[rng(1).integers(0,len(fp),11)].copy(),12)
                cf=km(fp,cf,2); tf=q(np.clip(cf/WT,0,255)); al=np.vstack([cf]+[np.array(fix[k])*WT for k in fix]); n=np.bincount(((fp[:,None]-al[None])**2).sum(2).argmin(1),minlength=15)/len(fp); vis=m[a:b].mean()*1.4+(.5 if y1>=HOR-4 and y1<STRIP else 0)
                for j in range(11): cand.append(((n[j]+.004)*(((PF[free[j]]-tf[j])*WT)**2).sum()*vis,0,free[j],tf[j]))
        if y:
            cand.sort(key=lambda t:-t[0]); sel=[t for t in cand[:K] if t[0]>0]
            for _,l,j,v in sel: (PB if l else PF)[j]=v
            moves.append((c0[y],[(j+16*l,v) for _,l,j,v in sel]))
        else: init=np.vstack([c0[0],PF[1:],c0[0],PB[1:]]).copy(); moves.append((c0[0],[]))
        bay=BAY[y%4][np.arange(WF)%4][:,None]*(13 if bits==12 else 11)*WT
        pal=np.vstack([c0[y],PB[1:]])*WT; e=((B[y][:,None]+bay[:WB,None]-pal[None])**2).sum(2); iB[y]=e.argmin(1); rB[y]=(pal/WT)[iB[y]]
        ix=np.nonzero(m[y])[0]
        if len(ix): pl=PF.copy(); pl[0]=1e6; iF[y,ix]=((Fm[y,ix][:,None]+bay[ix,None]*.8-(pl*WT)[None])**2).sum(2).argmin(1)
        if y==0: init_f=None
        globals().setdefault('_pf',{})[y]=PF.copy()
    rF=np.zeros((H,WF,3))
    for y in range(H): rF[y]=globals()['_pf'][y][iF[y]]
    mse=((rB-np.clip(img,0,255))**2).mean(); mf=((rF-np.clip(f,0,255))[m]**2).mean(); return iB,iF,init,moves,rB,rF,10*np.log10(65025/mse),10*np.log10(65025/mf)
def job(a):
    i,bits=a; img,sky,f,m,fac,mode,fl=STAGES[i](); fac=np.where(np.arange(H)>=HOR,floorf(),fac); r=quant(img,sky,f,m,fl,bits,8 if bits==12 else 4); return i,bits,r,fac,mode,fl
if __name__=='__main__':
    best={}
    with Pool(6) as p:
        for i,bits,r,fac,mode,fl in p.imap_unordered(job,[(i,b) for i in range(3) for b in (12,24)]):
            sc=min(r[6],r[7]+3); print(f'Buehne {i} {bits} Bit: hinten {r[6]:.1f} dB, vorn {r[7]:.1f} dB, Farben {len(np.unique(np.vstack([r[4].reshape(-1,3),r[5].reshape(-1,3)]),axis=0))}')
            if i not in best or sc>best[i][0]: best[i]=(sc,bits,r,fac,mode,fl)
    out={}
    for i,(sc,bits,r,fac,mode,fl) in best.items():
        iB,iF,init,mv,rB,rF,_,_=r; out.update({f'B{i}':iB,f'F{i}':iF,f'init{i}':init,f'fac{i}':fac,f'mode{i}':mode,f'fl{i}':np.array(fl),f'bits{i}':bits,f'c0{i}':np.array([a for a,_ in mv]),f'mv{i}':np.array([[(-1,0,0,0)]*(8-len(l))+[(j,*v) for j,v in l] for _,l in mv],float)})
        v=np.zeros((H,304,3)); cam=120
        for y in range(H): s=int(cam*fac[y]); v[y]=rB[y,s:s+304]; s=0 if y<HUD or HOR<=y<STRIP else int(cam*(MID if y<HOR else 1.4)); k=iF[y,s:s+304]>0; v[y][k]=rF[y,s:s+304][k]
        Image.fromarray(np.clip(v,0,255).astype(np.uint8)).resize((912,648),0).save(f'build/stage{i}.png')
    np.savez_compressed('build/stage.npz',**out)
