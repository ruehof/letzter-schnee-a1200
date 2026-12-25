# Leiter: 3 Gegner je 2 Runden per Hieb schlagen -> Abspann -> Titel
from lib import *
T=time.time(); start(0); k=0
for opp in range(1 if len(sys.argv)>1 else 3):
    for rnd in range(2):
        wait(lambda:g('Opp')==opp and g('Round')==rnd and g('Phase')==0); W('PTime',2); time.sleep(.1); W('PTime',2)
        wait(lambda:g('Phase')==1); FW(2,'ctl',1); time.sleep(.1); FW(1,'x',250); FW(2,'x',298); FW(2,'hp',1); time.sleep(.1)
        uae.evt('KEY_D',1); uae.tap('KEY_F'); uae.evt('KEY_D',0)
        if not wait(lambda:g('Phase')>=2,3): FW(2,'hp',0); wait(lambda:g('Phase')>=2)
        if rnd==0: time.sleep(.35); uae.shot(f'l{opp}_ko'); a=(g('KoFx'),g('Slow'))
        W('PTime',50); wait(lambda:g('Phase')==3); time.sleep(.2)
        if rnd==1 or opp==0: uae.shot(f'l{opp}_{rnd}')
        print(f'{time.time()-T:5.1f}s Gegner {opp} Runde {rnd} KoFx/Slow {a} Text {g("TextId")} Siege {F(1,"wins")}:{F(2,"wins")} verpasst {g("PerfDrops")} Max {g("PerfMax")}',flush=True)
        FW(2,'ctl',2); W('PTime',3)
wait(lambda:g('TextId')==10); time.sleep(.3); uae.shot('l_ende'); print('Abspann',g('TextId'),g('Phase')); W('PTime',3); print('Titel',wait(lambda:g('Mode')==0)); time.sleep(1); uae.shot('l_titel')
