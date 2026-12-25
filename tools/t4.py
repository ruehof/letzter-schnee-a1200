# Alle Buehnen in einem Emulatorlauf: Bilder, Rasterzeit, verpasste Bilder
import sys,time,struct; sys.path.insert(0,'tools'); import uae,uaeboot
S=uaeboot.boot(18)
if not S: sys.exit()
g=lambda n,o=0:struct.unpack('>h',uae.mem(S[n]+o,2))[0]
W=lambda n,v,o=0: uae.ipc('DBG W %x %04x.W'%(S[n]+o,v&0xffff))
for st in map(int,sys.argv[1] if len(sys.argv)>1 else '012'):
    W('StageV',st); W('Menu',2); time.sleep(.1); uae.tap('KEY_F'); time.sleep(1.2); t=time.time()
    while g('Phase')!=1 and time.time()-t<6: time.sleep(.1)
    for k in range(4): time.sleep(.9); uae.shot(f'k{st}_{k}')
    time.sleep(3); a=struct.unpack('>II',uae.mem(S['PerfSum'],8))
    print('Buehne',st,'Last/Max/verpasst',[g(n) for n in ('PerfLast','PerfMax','PerfDrops')],'Mittel',a[0]//max(1,a[1]),'Mode',g('Mode'),'Opp',g('Opp'),flush=True)
    uae.tap('KEY_ESC'); time.sleep(2.5); uae.shot(f'esc{st}')
