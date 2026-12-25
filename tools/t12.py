# Wann entstehen Zeitspitzen? Protokolliert jede Aenderung von PerfMax/PerfDrops rund um KO und Rundenende
from lib import *
start(0); wait(lambda:g('Phase')==0); W('PTime',2); time.sleep(.1); W('PTime',2); wait(lambda:g('Phase')==1); FW(2,'ctl',1); time.sleep(.3)
last=None; t0=time.time(); W('PerfMax',0)
def watch(sec):
    global last
    e=time.time()+sec
    while time.time()<e:
        a=(g('PerfMax'),g('PerfDrops'))
        if a!=last: print(f'{time.time()-t0:5.2f}s Max/verpasst {a} jetzt {g("PerfLast")} Phase {g("Phase")} PTime {g("PTime")} KoFx {g("KoFx")} Text {g("TextId")}',flush=True); last=a
watch(.5); FW(1,'x',250); FW(2,'x',298); FW(2,'hp',1); watch(.2); uae.evt('KEY_D',1); uae.evt('KEY_F',1); watch(.1); uae.evt('KEY_F',0); uae.evt('KEY_D',0); watch(8)
