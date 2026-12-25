# Ton: Paula-Register im laufenden Spiel mit der Partitur vergleichen
import sys,time,struct,re; sys.path[:0]=['tools','gfx']; import uae, sound
import uaeboot; S=uaeboot.boot(18)
def au():
    r=uae.ipc('DBG e'); d=dict((n,int(v,16)) for n,v in re.findall(r'([A-Z][A-Z0-9]+)\s+([0-9A-F]{4})\b',r)); return d
d=au(); print({k:hex(v) for k,v in d.items() if k.startswith('AUD')}, hex(d.get('DMACONR',0)), len(d))
sm=uae.mem(S['smp_tab'],8*len(sound.NAMES)); A={}
for i,n in enumerate(sound.NAMES):
    p,l,r=struct.unpack('>IHH',sm[i*8:i*8+8]); A[p]=n; print(n,hex(p),l*2,r*2,end='; ')
    x=struct.unpack('%db'%min(64,l*2),uae.mem(p,min(64,l*2))); assert list(x)==list(sound.S[n][0][:len(x)]),'Sample falsch: '+n
print('\nalle Samples korrekt im Chip-RAM')
rows,loop=sound.song(); song=S['Song']; ok=bad=0; log=[]; t0=time.time()
while time.time()-t0<20:
    p0=struct.unpack('>I',uae.mem(S['MusPos'],4))[0]; d=au(); p1=struct.unpack('>I',uae.mem(S['MusPos'],4))[0]
    cnt=globals().get('cnt',0)+1
    if cnt<4: print(hex(p0),hex(p1),hex(song),round(time.time()-t0,2))
    n=(p0-song)//16-1; n1=(p1-song)//16-1
    if n<0 or n>=len(rows): continue
    for ch in (1,2):
        def ev(k):
            while k>=0 and not rows[k][ch]: k-=1
            return rows[k][ch] if k>=0 else None
        es=[e for e in map(ev,range(n,max(n,n1)+1)) if e]
        if not es: continue
        e=es[-1]; got=(d.get('AUD%dPER'%ch),d.get('AUD%dVOL'%ch)); want=[(e[1],e[2]) for e in es if e[0]!="off"] or [got]; good=got in want
        ok+=good; bad+=not good
        if not good and len(log)<8: log.append((n,ch,e,want,got,n1,hex(d['DMACONR'])))
print('Vergleiche richtig',ok,'falsch',bad,'bis Zeile',(p0-song)//16); print(log)
