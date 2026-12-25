# Steuerung: jede Eingabe gegen einen stillstehenden Gegner
from lib import *
start(0); FW(2,'ctl',1); wait(lambda:g('Phase')==1)
D=lambda *k:[uae.evt('KEY_'+q,1) for q in k]; U=lambda *k:[uae.evt('KEY_'+q,0) for q in k]
def do(name,gap,f):
    FW(1,'x',250); FW(2,'x',250+gap); FW(2,'hp',96); FW(2,'hpshow',96); time.sleep(.25); st=set(); c=set(); f(); shot=0; e=time.time()+.9
    while time.time()<e:
        st.add(F(1,'state')); c.add(F(1,'cmd'))
        if not shot and F(2,'hp')<96: uae.shot('c_'+name); shot=1
        time.sleep(.01)
    print(f'{name:12} Treffer {96-F(2,"hp"):3}  Zustaende {sorted(st)}  Befehle {sorted(c)}',flush=True)
def held(keys,t=.08):
    def f(): D(*keys); D('F'); time.sleep(t); U('F'); U(*keys)
    return f
def seq(*s):
    def f():
        for k in s: D(*k); time.sleep(.06); U(*[q for q in k])
    return f
def air(): D('W'); time.sleep(.3); U('W'); D('F'); time.sleep(.1); U('F')
do('hieb',44,held('')); do('schwer',50,held('D')); do('tief',50,held('S')); do('stoss',46,held('SA')); do('auf',36,held('W')); do('luft',44,air)
do('welle',130,held('SD')); do('wirbel',40,held('A')); do('taste2',50,lambda:(D('G'),time.sleep(.1),U('G')))
FW(1,'x',200); FW(2,'x',330); a=F(1,'x'); D('D'); time.sleep(.5); U('D'); print('gehen vor',a,'->',F(1,'x')); D('A'); time.sleep(.5); U('A'); print('zurueck ->',F(1,'x'))
uae.tap('KEY_ESC'); print('ESC -> Titel',wait(lambda:g('Mode')==0,4))
