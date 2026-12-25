# Zeit um, Unentschieden, Niederlage, Zweispieler, Vorfuehrung
from lib import *
def go(): wait(lambda:g('Phase')==0); time.sleep(.1); W('PTime',2); time.sleep(.1); W('PTime',2); wait(lambda:g('Phase')==1)
start(0); go(); FW(2,'ctl',1); FW(1,'hp',50); FW(2,'hp',50); W('TimeSec',1); W('TimeSub',5); wait(lambda:g('Phase')==2); time.sleep(.3); uae.shot('z_um'); print('Zeit um: Text',g('TextId'))
W('PTime',2); wait(lambda:g('Phase')==3); time.sleep(.2); uae.shot('z_unent'); print('Unentschieden: Text',g('TextId'),F(1,'wins'),F(2,'wins')); W('PTime',2)
for r in (1,2):
    wait(lambda:g('Round')==r); go(); FW(1,'hp',0); wait(lambda:g('Phase')==2); W('PTime',2); wait(lambda:g('Phase')==3); time.sleep(.2); r==1 and uae.shot('z_nieder'); print('Niederlage: Text',g('TextId'),F(1,'wins'),F(2,'wins')); W('PTime',2)
print('Titel',wait(lambda:g('Mode')==0)); time.sleep(.5)
start(1,1); go(); print('Zweispieler ctl',F(1,'ctl'),F(2,'ctl'),'Buehne',g('Opp')); a=F(2,'x'); uae.evt('KEY_CURSOR_LEFT',1) ; r=uae.evt('KEY_LEFT',1); time.sleep(.4); uae.evt('KEY_CURSOR_LEFT',0); uae.evt('KEY_LEFT',0); b=F(2,'x'); FW(1,'x',b-46); time.sleep(.1); uae.tap('KEY_K'); time.sleep(.3); print('P2 geht',a,'->',b,'Treffer auf P1',96-F(1,'hp'),r)
uae.tap('KEY_ESC'); wait(lambda:g('Mode')==0); time.sleep(1)
print('IdleT',g('IdleT')); W('IdleT',1495); print('Vorfuehrung',wait(lambda:g('Mode')==1 and g('Attract')==1,6)); time.sleep(2); uae.tap('KEY_F'); print('Feuer beendet',wait(lambda:g('Mode')==0,4))
