import sys,os; from PIL import Image
I=[Image.open(p).convert('RGB') for k in sys.argv[2:] if os.path.exists(p:=f'tools/winuae/shots/{k}.png')]
def norm(i):                                  # schwarzen Rand weg, einheitliche Breite
    b=i.getbbox(); i=i.crop(b); return i.resize((640,round(640*i.size[1]/i.size[0])),0 if i.size[0]<640 else 1)
I=[norm(i) for i in I]; w=640; h=max(i.size[1] for i in I); r=-(-len(I)//2); o=Image.new('RGB',(w*2+8,(h+8)*r))
for k,i in enumerate(I): o.paste(i,((k%2)*(w+8),(k//2)*(h+8)))
o.save(sys.argv[1])
