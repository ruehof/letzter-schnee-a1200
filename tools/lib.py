import sys,time,struct; sys.path.insert(0,'tools'); import uae,uaeboot
S=uaeboot.boot(18)
O=dict(x=0,h=4,vx=8,frame=22,state=24,face=26,hp=28,hpshow=30,cmd=36,stun=40,wins=46,ctl=48)
g=lambda n,o=0:struct.unpack('>h',uae.mem(S[n]+o,2))[0]
W=lambda n,v,o=0: uae.ipc('DBG W %x %04x.W'%(S[n]+o,v&0xffff))
F=lambda i,k:g(f'Fighter{i}',O[k])
FW=lambda i,k,v:W(f'Fighter{i}',v,O[k])
def wait(f,t=8):
    e=time.time()+t
    while time.time()<e:
        if f(): return True
        time.sleep(.04)
    print('  ZEITUEBERSCHREITUNG'); return False
def start(menu,stage=None):
    if stage is not None: W('StageV',stage)
    W('Menu',menu); time.sleep(.1); uae.tap('KEY_F'); wait(lambda:g('Mode')==1)
