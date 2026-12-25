# Scrollwerte je Zeile bei Kamera links/rechts: Hintergrund, Horizont, Fuesse; dazu Bild am rechten Rand
from lib import *
A=lambda n:struct.unpack('>216h',uae.mem(S[n],432))
start(0,None); W('Request',0); 
for st in (0,1):
    if st: uae.tap('KEY_ESC'); wait(lambda:g('Mode')==0); time.sleep(.5); start(1,1)
    wait(lambda:g('Phase')==0); W('PTime',2); time.sleep(.1); W('PTime',2); wait(lambda:g('Phase')==1); FW(1,'ctl',1); FW(2,'ctl',1); r=[]
    for a,b in ((30,110),(430,500)):
        for k in range(12): FW(1,'x',a); FW(2,'x',b); time.sleep(.12)
        r.append((g('CamX'),A('SB'),A('SF'))); uae.shot(f'r{st}_{a}')
    (c0,b0,f0),(c1,b1,f1)=r; d=(c1-c0)*4; print('Buehne',st,'Kamera',c0,c1,'| Dach hinten Z20 %.3f vorn Z30 %.3f | Haeuser Z149 %.3f | Boden Z150 %.3f Z151 %.3f Z170 %.3f Fuesse Z190 %.3f Z196 %.3f'%tuple(q/d for q in (b1[20]-b0[20],f1[30]-f0[30],f1[149]-f0[149],b1[150]-b0[150],b1[151]-b0[151],b1[170]-b0[170],b1[190]-b0[190],b1[196]-b0[196])),flush=True)
