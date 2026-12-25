"""Baut LETZTER SCHNEE: Grafik (nur bei Bedarf) -> Assembler -> bootfaehige ADF."""
import subprocess, sys, os, struct, re, shutil
R=os.path.dirname(os.path.abspath(__file__)); os.chdir(R); os.makedirs('build',exist_ok=True); PY=sys.executable; V=os.environ.get('VASM') or next((p for p in (os.path.join(R,'tools','vasm','vasmm68k_mot'+e) for e in ('.exe','')) if os.path.exists(p)),None) or shutil.which('vasmm68k_mot') or sys.exit('vasmm68k_mot fehlt / not found: put it into tools/vasm, PATH or $VASM'); TR=5632
def run(*a):
    r=subprocess.run(a,capture_output=True,text=True,errors='replace')
    if r.returncode: print(r.stdout[-3000:],r.stderr[-6000:]); sys.exit('Fehler: '+' '.join(a[:3]))
    return r.stdout
def old(t,*s): return not os.path.exists(t) or any(os.path.getmtime(x)>os.path.getmtime(t) for x in s)
G=lambda n:f'gfx/{n}.py'
if old('build/fighters.npz',G('fighters')): print('Kaempfer rendern ...'); print(run(PY,G('fighters')))
if old('build/stage.npz',G('stage')): print('Buehnen malen ...'); print(run(PY,G('stage')))
if old('build/title.npz',G('title')): print('Titelbild malen ...'); print(run(PY,G('title')))
if old('build/disk.bin',G('assets'),G('sound'),G('font'),'build/fighters.npz','build/stage.npz','build/title.npz'): print(run(PY,G('assets')))
open('build/texts.i','wb').write(open('src/texts.i',encoding='utf8').read().encode('latin1'))
trk=lambda n:-(-n//TR); ct=6
while 1:
    run(V,'-Fbin','-m68020','-quiet','-maxerrors=40',f'-DCODETRACKS={ct}','-L','build/main.lst','-o','build/main.bin','src/main.s'); code=open('build/main.bin','rb').read()
    if trk(len(code))==ct: break
    ct=trk(len(code))
run(V,'-Fbin','-m68000','-quiet',f'-DMAINLEN={len(code)}','-o','build/boot.bin','src/boot.s')
boot=bytearray(open('build/boot.bin','rb').read()); assert len(boot)<=1024,len(boot); boot+=bytes(1024-len(boot)); s=0
for i in range(0,1024,4):
    if i!=4: s+=struct.unpack_from('>I',boot,i)[0]; s=(s&0xffffffff)+(s>>32)
struct.pack_into('>I',boot,4,~s&0xffffffff); pad=lambda d:bytes(d)+bytes(-len(d)%TR)
img=pad(boot)+pad(code)+open('build/disk.bin','rb').read(); assert len(img)<=901120,len(img)
open('LETZTER_SCHNEE.adf','wb').write(img+bytes(901120-len(img))); print(f'Programm {len(code)} Bytes, {ct} Spuren; LETZTER_SCHNEE.adf fertig, {len(img)//1024} KB belegt')
run(V,'-Ftest','-m68020','-quiet',f'-DCODETRACKS={ct}','-o','build/test.txt','src/main.s')
open('build/main.sym','w').write('\n'.join(f'{m[1]} {int(m[2],16):x}' for m in re.finditer(r'^(\w+) (?:EXPR|LAB)[^=\n]*=0x([0-9a-f]+)',open('build/test.txt',errors='replace').read(),re.M))+'\n')
