"""Startet die ADF im Emulator und wartet, bis das Titelmenue laeuft (hoechstens maxt Sekunden)."""
import time,os,uae
def boot(maxt=20,quiet=False):
    uae.start('a1200.uae','-s','floppy_speed=0','-s','floppy0='+os.path.abspath('LETZTER_SCHNEE.adf')); uae.warp(True); S=uae.syms(); t=time.time(); same=0; last=None
    while time.time()-t<maxt:
        time.sleep(.3)
        if uae.mem(S['MusicOn'],2)==b'\0\1' and uae.mem(S['VbiCnt'],2)>b'\0\2': uae.warp(False); quiet or print('gebootet nach %.1f s'%(time.time()-t)); return S
    uae.warp(False); print('NICHT gebootet',uae.mem(S['LdCnt'],2)); print(uae.regs()[:800]); uae.shot('fehler'); return None
