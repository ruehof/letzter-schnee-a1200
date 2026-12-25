"""Packt alles in Amiga-Formate, legt den Speicherplan fest und schreibt Copper-Vorlage + Assembler-Tabellen."""
import numpy as np, sys, os, struct, hashlib
from multiprocessing import Pool
sys.path.insert(0,'gfx')
import fighters as F, stage as T, title as TT, sound, font
W=304; H=216; TOP=48; BIG='>u2'
eq={}; tb=[]                                      # Gleichungen, Tabellenzeilen
# ------------------------------------------------------------------ LZ (LZ4-Blockformat, 64-KB-Fenster)
def lz(d):
    d=bytes(d); n=len(d); out=bytearray(); head={}; prev=[0]*n; i=a=0
    def ln(v):
        while v>=255: out.append(255); v-=255
        out.append(v)
    def ins(p):
        k=d[p:p+4]; prev[p]=head.get(k,-1); head[k]=p
    def find(p):
        best=0; bo=0; c=head.get(d[p:p+4],-1); t=0
        while c>=0 and p-c<65536 and t<40:
            if best==0 or d[c+best:c+best+1]==d[p+best:p+best+1]:
                l=4; m=n-p
                while l+16<=m and d[c+l:c+l+16]==d[p+l:p+l+16]: l+=16
                while l<m and d[c+l]==d[p+l]: l+=1
                if l>best: best=l; bo=p-c
                if l>400: break
            c=prev[c]; t+=1
        return best,bo
    while i<n-4:
        l,o=find(i); ins(i)
        if l>=4 and i+1<n-4:
            l2,o2=find(i+1)
            if l2>l+1: i+=1; continue
        if l<4: i+=1; continue
        L=i-a; m=l-4; out.append((min(L,15)<<4)|min(m,15)); 
        if L>=15: ln(L-15)
        out+=d[a:i]; out+=struct.pack('>H',o&0xffff) if o<65536 else b''
        if m>=15: ln(m-15)
        for p in range(i+1,min(i+l,n-4)): ins(p)
        i+=l; a=i
    L=n-a; out.append(min(L,15)<<4); 
    if L>=15: ln(L-15)
    out+=d[a:]; return bytes(out)                 # Ende: Decoder stoppt bei Ziel-Ende
def pack(a):
    name,d=a; h=hashlib.md5(bytes(d)+b'v1').hexdigest(); p=f'build/lz_{name}.bin'
    if os.path.exists(p) and open(p,'rb').read(32).decode()==h: return name,open(p,'rb').read()[32:]
    z=lz(d); open(p,'wb').write(h.encode()+z); return name,z
# ------------------------------------------------------------------ Bitplanes
def il(a,n): return np.stack([np.packbits((a>>p)&1,axis=1) for p in range(n)],1).tobytes()      # zeilenweise verschachtelt
def rgbw(c): r,g,b=(int(v) for v in np.clip(np.round(c),0,255)); return ((r>>4)<<8)|((g>>4)<<4)|(b>>4),((r&15)<<8)|((g&15)<<4)|(b&15)
CON3,CON3L=0x1060,0x1260
def pal32(p): h=[]; l=[]; [(h.append((0x180+2*i,rgbw(c)[0])),l.append((0x180+2*i,rgbw(c)[1]))) for i,c in enumerate(p)]; return [(0x106,CON3)]+h+[(0x106,CON3L)]+l+[(0x106,CON3)]
def mvb(l): return b''.join(struct.pack('>HH',r,v) for r,v in l)
HUDC={2:(240,212,132),3:(206,156,70),4:(134,88,40),5:(52,14,20),6:(150,158,172)}
GEN=12
def generic(c0,mv):
    out=[]
    for y in range(H):
        l=[(int(j),v) for j,*v in mv[y] if j>=0]; h=[(0x180+2*j,rgbw(v)) for j,v in [(0,c0[y])]+l]; m=[(r,a) for r,(a,b) in h]+[(0x106,CON3L)]+[(r,b) for r,(a,b) in h]+[(0x106,CON3)]
        assert len(m)<=GEN; out+=m+[(0x1fe,0)]*(GEN-len(m))
    return out
def kocol(c,front):                                # "Todesschnitt": alles Rot in Rot, Vordergrund schwarz
    l=(c@np.array([.3,.59,.11]))/255
    return np.array([30*l+6,4,8]) if front else np.array([90+165*l**.8,20*l+120*l**3,14*l+70*l**3])
def stagebin(z,i):
    B,FF=z[f'B{i}'].astype(np.uint8),z[f'F{i}'].astype(np.uint8); init=z[f'init{i}'].astype(float).copy(); c0=z[f'c0{i}'].astype(float); mv=z[f'mv{i}']; fl=z[f'fl{i}'].astype(float)
    for k,c in HUDC.items(): init[k]=c
    init[15]=fl; ko=init.copy(); m2=mv.copy()
    for k in range(32): ko[k]=kocol(init[k],k<16) if k not in(0,16) else kocol(init[k],False)
    for k in (13,14,15): ko[k]=(255,255,255) if k!=14 else (255,236,200)
    for k in HUDC: ko[k]=init[k]
    for y in range(H):
        for q in range(m2.shape[1]):
            j=int(m2[y,q,0]); 
            if j>=0: m2[y,q,1:]=kocol(m2[y,q,1:],j<16)
    fB=np.round(z[f'fac{i}']*256).astype(int); fF=np.where(np.arange(H)<HUD_,0,np.where(np.arange(H)<T.HOR,round(T.MID*256),np.where(np.arange(H)<T.STRIP,0,358)))
    fc=c0[196:216].mean(0); s=(.62,.45,.42)[i]; refl=[]; b=F.pal('sugi'); e=F.pal('ron0')
    for k in range(16): m=(np.array(b[k],float)+np.array(e[k]))/2; refl.append(m*.62*(1-s)+fc*s)
    refl[1]=np.array(refl[1])*.6+fc*.2
    kof=[(0,0,0)]+[(255,255,255) if k in(4,6,7,12,15) else (14,2,6) for k in range(1,16)]
    raw=bytes(4)+il(B,4)+il(FF,4)+mvb(generic(c0,mv))+mvb(generic(np.array([kocol(c,False) for c in c0]),m2))+mvb(pal32(init))+mvb(pal32(ko))+fB.astype(BIG).tobytes()+fF.astype(BIG).tobytes()+z[f'mode{i}'].astype(BIG).tobytes()+mvb(cols(80,refl))+mvb(cols(96,kof))
    return raw
HUD_=T.HUD
def cols(base,p):                                  # 16 Farben in beliebiger Bank als Registerfolge fuer die CPU: Bank, dann hi/lo
    b=(base>>5)<<13; o=(base&31)*2; return [(0x106,CON3|b)]+[(0x180+o+2*i,rgbw(c)[0]) for i,c in enumerate(p)]+[(0x106,CON3L|b)]+[(0x180+o+2*i,rgbw(c)[1]) for i,c in enumerate(p)]+[(0x106,CON3)]
# ------------------------------------------------------------------ Sprites
def sprcols(a):                                    # Indexbild -> je 64-Pixel-Spalte zwei gekoppelte Sprites + Nullzeile
    h,w=a.shape; c=1 if w<=64 else 2; b=np.zeros((h+1,c*64),np.uint8); b[:h,:w]=a; o=b''
    for k in range(c):
        s=b[:,k*64:k*64+64]
        for p in (0,2): o+=np.concatenate([np.packbits((s>>p)&1,axis=1),np.packbits((s>>(p+1))&1,axis=1)],1).tobytes()
    return c,o
def portrait(ch):
    sv=(F.SC,F.W,F.H,F.OX,F.OY); P=F.build(ch,F.posed(ch,0)); hd=[q for q in P if q[0]=='h'][0][2]; F.SC,F.W,F.H=1.62,24,23; F.OX=11.5-hd[0]*F.SC; F.OY=9.0-hd[1]*F.SC
    p=dict(F.posed(ch,0)); p.update(hy=42); a=F.render(ch,p).astype(np.uint8); F.SC,F.W,F.H,F.OX,F.OY=sv
    a[a==0]=9; a[0]=a[-1]=6; a[:,0]=a[:,-1]=6; return a
def win(a):                                        # hoechstens 128 Pixel breites Fenster mit den meisten Pixeln
    c=(a>0).sum(0).cumsum(); x=np.nonzero(a.any(0))[0]; l,r=x[0],x[-1]+1
    if r-l>128: g=lambda q:c[q+127]-(c[q-1] if q else 0); body=[q for q in range(l,r-127)]; l=max(body,key=g); r=l+128
    return l,r
def main():
    rep=[]; put=lambda d,l,al=4:(d.extend(bytes(-len(d)%al)),l.append(len(d)))[1]
    z=np.load('build/stage.npz'); fz=np.load('build/fighters.npz'); chunks={}
    # Titel
    t=np.load('build/title.npz'); chunks['title']=il(t['idx'],8)+mvb(TTpal(t['pal']))
    for i in range(3): chunks[f'st{i}']=stagebin(z,i)
    eq.update(TABOFS=4+320*216+336*216); rep.append(f"Buehne entpackt {len(chunks['st0'])}")
    # Kaempfer
    fr={}; blob={}; ext=bytearray(); mpos={}
    for ch in ('sugi','ronin'):
        d=bytearray(); fr[ch]=[]
        for i in range(len(F.A)+1):
            a=portrait(ch) if i==len(F.A) else fz[f'{ch}_{i}']; 
            if i<len(F.A):
                l,r=win(a); a2=a[:,l:r]; ys=np.nonzero(a2.any(1))[0]; y0,y1=ys[0],ys[-1]+1; a2=a2[y0:y1]; xo=l-F.OX; yo=F.H-F.OY-y0
            else: a2=a; xo=0; yo=0
            c,b=sprcols(a2); 
            if (len(d)>>16)!=((len(d)+len(b)-1)>>16): d+=bytes(-len(d)%65536)
            e=len(ext); 
            for row in a2: xs=np.nonzero(row>=9)[0]; ext+=struct.pack('bb',*(int(np.clip(v+xo,-127,127)) for v in (xs[0],xs[-1]))) if len(xs) else b'\x80\x80'   # nur Kleidungsfarben
            fr[ch].append((c,len(a2),xo,yo,len(d),e)); d+=b
        blob[ch]=bytes(d)
    chunks['ch0'],chunks['ch1']=blob['sugi'],blob['ronin']; rep.append(f"Kampfbilder {len(blob['sugi'])} + {len(blob['ronin'])}")
    # Datenblock: Extents, Texte, Geschosse, Samples
    D=bytearray(); D+=ext; D+=bytes(-len(D)%8); eq['O_EXT']=0
    eq['O_TXT']=len(D)
    from PIL import Image
    TX=[('一本目','ERSTE RUNDE'),('二本目','ZWEITE RUNDE'),('三本目','LETZTE RUNDE'),('始め','KAMPF!'),('一刀両断','K.O.'),('時間切れ','ZEIT UM'),('勝負あり','SIEG'),('無念','NIEDERLAGE'),('相打ち','UNENTSCHIEDEN'),('雪の果て','DU HAST FRIEDEN GEFUNDEN')]
    for k,(j,g) in enumerate(TX):
        im=np.zeros((40,256))
        for b,y in ((TT.brush(j,27,20+k,rough=.8),-4),(TT.brush(g,11,50+k,T.FB,rough=.0),25)):
            if y==25: b=np.clip(b*1.5,0,1)
            h,w=b.shape; x=128-w//2; yy=max(0,y); b=b[yy-y:][:40-yy]; im[yy:yy+b.shape[0],x:x+w]=np.maximum(im[yy:yy+b.shape[0],x:x+w],b)
        f=im>.5; m=f.copy()
        for dy in (-1,0,1):
            for dx in (-1,0,1): m|=np.roll(f,(dy,dx),(0,1))
        m|=np.roll(m,(1,1),(0,1)); m[0]=m[-1]=0
        for q in (f&m,m): D+=np.packbits(np.pad(q,((0,0),(0,16))),axis=1).tobytes()       # 34 Bytes je Zeile
    eq['O_WAVE']=len(D); yy,xx=np.mgrid[0:32,0:32]
    for kind in (0,1):
        for face in (0,1):
            for an in (0,1):
                d1=np.hypot(xx-6,(yy-15.5)*.92); d2=np.hypot(xx+1.5-an,(yy-15.5)*.86); a=(d1<16.5+an)&(d2>14.5); core=(np.hypot(xx-6,(yy-15.5)*.92)<14.8+an)&(d2>16.6); tr=((xx+yy*2+an*3)%5==0)&(d2<=14.5)&(d2>8)&(np.abs(yy-15.5)<9)&(xx>2)
                g=np.zeros((32,48),np.uint8); g[:,:32]=np.where(core,13 if kind==0 else 1,np.where(a,15 if kind==0 else 14,np.where(tr,13 if kind==0 else 14,0)))
                if face: g[:,:32]=g[:,:32][:,::-1]
                D+=il(g,4)+il(np.where(g>0,15,0).astype(np.uint8),4)
    smp=[]
    for n in sound.NAMES:
        s,loop=sound.S[n]; D+=bytes(-len(D)%4); smp.append((n,len(D),len(s)//2,loop//2)); D+=s.tobytes()
    chunks['data']=bytes(D)
    with Pool(len(chunks)) as p: pk=dict(p.map(pack,list(chunks.items()),chunksize=1))
    # ---------------------------------------------------------------- Speicherplan (alles Chip-RAM)
    TR=5632; al=lambda v,a:(v+a-1)//a*a; trk=lambda n:-(-n//TR); a=0x14000; eq['COPA']=a; eq['COPB']=a+0x5000; a+=0xa000; eq['WORK']=a; a=al(a+len(chunks['st0'])+16,8); eq['DATA']=a; a=al(a+len(chunks['data']),16)
    for n in ('title','st0','st1','st2'): eq['P_'+n.upper()]=a; a+=trk(len(pk[n]))*TR
    for ch,n in (('sugi','ch0'),('ronin','ch1')): a=al(a,65536) if (a&65535)+0>0 and len(blob[ch])>65536 else a; eq['R_'+n.upper()]=a; a+=al(len(blob[ch]),8)
    # Spiegelbilder: Reihenfolge nach Groesse, 64-KB-Grenzen meiden
    mir={}
    for c,ch in enumerate(('sugi','ronin')):
        for i,f in enumerate(fr[ch]):
            n=f[0]*2*(f[1]+1)*16; 
            if (a>>16)!=((a+n-1)>>16): a=al(a,65536)
            mir[(c,i)]=a; a+=n
    a=al(a,8); eq['COPC']=a; eq['COPD']=a+0x5000; a+=0xa000; eq['MEMEND']=a; free=0x200000-a; rep.append(f'Chip-RAM belegt bis ${a:x}, frei {free//1024} KB'); assert free>8192,rep
    LOADTMP=0x200000-0x800-al(max(len(pk[n]) for n in ('data','ch0','ch1')),TR)-TR; eq['LOADTMP']=LOADTMP&~15; assert LOADTMP>eq['R_CH1']+len(blob['ronin']),'Ladepuffer kollidiert'
    disk=b''; dt=[]
    for n in ('title','data','st0','st1','st2','ch0','ch1'): d=pk[n]; dt.append((n,len(disk)//TR,len(d),len(chunks[n]))); disk+=d+bytes(-len(d)%TR); rep.append(f'{n}: {len(chunks[n])} -> {len(d)}')
    open('build/disk.bin','wb').write(disk); eq['DISKTRACKS']=len(disk)//TR
    for n,k,p,u in dt: eq[f'T_{n.upper()}']=k; eq[f'L_{n.upper()}']=p; eq[f'U_{n.upper()}']=u
    # ---------------------------------------------------------------- Copper-Vorlage
    c=[]; P={}
    def mark(n): P.setdefault(n,len(c)*4)
    def mv(r,v=0): c.append((r,v))
    for r,v in ((0x100,0x0611),(0x104,0x0024),(0x106,CON3),(0x10c,0x22),(0x1fc,0x000d),(0x8e,0x30a1),(0x90,0x08c1),(0x1e4,0x2100),(0x92,0x38),(0x94,0xc8)): mv(r,v)
    mark('CO_SPR0'); [mv(0x120+2*i) for i in range(16)]
    mark('CO_BPL'); [mv(0xe0+2*i) for i in range(16)]
    mark('CO_CON1'); mv(0x102)
    mark('CO_INIT'); [mv(0x1fe) for _ in range(67)]
    c.append((0x2801,0xfffe)); mark('CO_PORT')
    for s in range(8): mv(0x120+4*s); mv(0x122+4*s); mv(0x140+8*s); mv(0x142+8*s)
    ofs=[]
    for y in range(H):
        ofs.append(len(c)*4); c.append(((((TOP-1+y)&255)<<8)|0xdf,0xfffe)); mv(0x108); mv(0x10a); mv(0x102)
        mv(0x104,0x0020) if y==T.STRIP else mv(0x10c,0x55 if y>=193 else 0x22); [mv(0x1fe) for _ in range(GEN)]
        if y<193: c.append((((TOP+y)&255)<<8|(0x49 if y in (25,192) else 0x91),0xfffe)); mv(0x10c,0x33)
        else: [mv(0x122+4*s) for s in range(8)]
        if y==25:
            mark('CO_SPR1')
            for s in range(8): mv(0x120+4*s); mv(0x122+4*s); mv(0x140+8*s); mv(0x142+8*s)
        if y==192:
            mark('CO_SPR2')
            for s in range(8): mv(0x140+8*s); mv(0x142+8*s)
    c.append((((TOP-1+H)&255)<<8|0xdf,0xfffe)); mv(0x180,0); c.append((0xffff,0xfffe)); assert len(c)*4<0x5000,len(c)*4
    eq['MIDFAC']=round(T.MID*256); eq.update(P); eq['COPLEN']=len(c)*4; open('build/cop.bin','wb').write(mvb(c)); rep.append(f'Copperliste {len(c)*4} Bytes, {len(c)} Befehle')
    # Titel-Copperliste: HAM8 320x256, Menue aus Sprites
    c=[]; 
    for r,v in ((0x100,0x0a11),(0x104,0x0024),(0x106,0x0040),(0x10c,0x44),(0x1fc,0x000f),(0x8e,0x2c81),(0x90,0x2cc1),(0x1e4,0x2100),(0x92,0x38),(0x94,0xb8),(0x102,0),(0x108,280),(0x10a,280)): mv(r,v)
    for p in range(8): ad=eq['WORK']+p*40; mv(0xe0+4*p,ad>>16); mv(0xe2+4*p,ad&65535)
    eq['TC_SPR']=len(c)*4; [mv(0x120+2*i) for i in range(16)]
    mv(0x106,0x4040); eq['TC_COL']=len(c)*4
    for y in range(6):                               # Menuezeilen: Farbe der Schrift je Zeile
        c.append(((0xd2+y*12&255)<<8|1,0xfffe)) if 0xd2+y*12<256 else (c.append((0xffdf,0xfffe)) if y==4 else None, c.append(((0xd2+y*12-256)<<8|1,0xfffe)))
        for b in range(2): mv(0x180+2*(1+4*b+0),0xffc)
    eq['TC_COLS']=0; mv(0x106,0x0040); eq['TC_BAR']=len(c)*4; c.append((0x2d01,0xfffe)); mv(0x180,0); c.append((0x2d3d,0xfffe)); mv(0x180,0); c.append((0x2f01,0xfffe)); mv(0x180,0); c.append((0xffff,0xfffe))
    eq['TCLEN']=len(c)*4; open('build/tcop.bin','wb').write(mvb(c))
    # ---------------------------------------------------------------- Tabellen
    for i,n in enumerate(F.NAMES+['port']): eq['FR_'+n.upper()]=i
    eq['NFR']=len(F.NAMES)+1
    tb.append('Frames:')
    for c_,ch in enumerate(('sugi','ronin')):
        for side in (0,1):                            # 0 Blick nach rechts, 1 Spiegelbild
            for i,(co,h,xo,yo,o,e) in enumerate(fr[ch]):
                wpx=co*64; ad=eq['R_CH%d'%c_]+o; ad2=mir[(c_,i)]; tb.append(f'\tdc.w\t{co},{h},{xo if side==0 else -(xo+wpx-1)},{yo}\n\tdc.l\t{ad2 if side else ad},{eq["DATA"]+e}')
    tb.append('LineOfs:\n\tdc.w\t'+','.join(map(str,ofs)))
    tb.append('smp_tab:'); [tb.append(f"\tdc.l\t{eq['DATA']+o}\n\tdc.w\t{l},{lp}\t; {n}") for n,o,l,lp in smp]
    for i,n in enumerate(sound.NAMES): eq['SM_'+n.upper()]=i+1
    for n,p in [('PalSugi','sugi')]+[(f'PalRon{k}',f'ron{k}') for k in range(3)]: tb.append(n+':\n\tdc.w\t'+','.join(str(rgbw(q)[0])+','+str(rgbw(q)[1]) for q in F.pal(p)))
    rows,loop=sound.song(); sg=b''
    for r in rows:
        for e in r: sg+=bytes(4) if e is None else struct.pack('>BBH',255,0,0) if e[0]=='off' else struct.pack('>BBH',eq['SM_'+e[0].upper()],e[2],e[1])
    open('build/song.bin','wb').write(sg); eq['SONGLEN']=len(sg); eq['SONGLOOP']=loop*16
    f8=font.font8(); open('build/font8.bin','wb').write(b''.join(np.packbits(g[:8],axis=1).tobytes() for g in f8)); m=[0]*256
    for i,ch in enumerate(font.CH): m[ord(ch.encode('latin1'))]=i
    for x,yv in zip('abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ'): m[ord(x)]=m[ord(yv)]
    tb.append('FontMap:\n'+'\n'.join('\tdc.b\t'+','.join(map(str,m[k:k+32])) for k in range(0,256,32)))
    dg=["3c666e7e76666666663c".ljust(24,'0')]        # 8x12-Ziffern
    from PIL import Image,ImageDraw,ImageFont
    ft=ImageFont.truetype(T.FB,56); dd=b''
    for k in range(10): im=Image.new('L',(48,64)); ImageDraw.Draw(im).text((24,32),str(k),255,font=ft,anchor='mm'); bb=im.getbbox(); q=np.asarray(im.crop(bb).resize((7,12),Image.BOX))>110; dd+=np.packbits(np.pad(q,((0,0),(0,1))),axis=1).tobytes()
    open('build/digits.bin','wb').write(dd)
    s=[int(round(127*np.sin(2*np.pi*k/256))) for k in range(320)]; tb.append('sintab:\n'+'\n'.join('\tdc.w\t'+','.join(map(str,s[k:k+16])) for k in range(0,320,16)))
    q=[((d>>6)<<10)|((d&3)<<8)|((d>>2)&15) for d in (127-t for t in range(128))]; tb.append('Con1Tab:\n'+'\n'.join('\tdc.w\t'+','.join(map(str,q[k:k+16])) for k in range(0,128,16)))
    open('build/tables.i','w').write('\n'.join(tb)+'\n'); eq.update(FEET=T.FEET,HOR=T.HOR,STRIP=T.STRIP,TOP=TOP,LINES=H,HUDL=T.HUD,GENB=GEN*4*H)
    open('build/equ.i','w').write('\n'.join(f'{k}\tequ\t{v}' for k,v in eq.items())+'\n'); print('\n'.join(rep)); print('Spuren Daten',eq['DISKTRACKS'])
def TTpal(p): 
    o=[]
    for lo in (0,0x200):
        for b in (0,1): o+=[(0x106,0x0040|lo|(b<<13))]+[(0x180+2*i,rgbw(p[b*32+i])[1 if lo else 0]) for i in range(32)]
    return o+[(0x106,0x0040)]
if __name__=='__main__': main()
