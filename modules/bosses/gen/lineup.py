"""All bosses at one scale and in one light: python gen/lineup.py <folder> writes line.png. Also rebuilds their files."""
import math, sys
from forms import *
S = sys.argv[1]
import beasts,robes,eaters,voldemort as V,knight,stag,troll,dragon
from PIL import Image
F=35; PX=34                                     # pixels to the block
def shot(m,a,w,h,yaw=25,extra=None): H=int(h*PX); return view(m,a,0,yaw=yaw,pitch=4,fov=F,size=(int(w*PX),H),at=(0,h/2-.3,0),dist=h/2/math.tan(math.radians(F)/2),extra=extra,bg=(.22,.25,.31),light=1.1)
c=V.anims(); m0=V.build(False); m1=V.build(True); k=V.cracked(m1); m1.img,m1.glow=k.img,k.glow; m2=V.build(False,True); k=V.man(m2); m2.img,m2.glow=k.img,k.glow; I=c.a['idle']
top=[shot(robes.dementor(),robes.dementor_anims().a['idle'],3.2,8)]+[shot(eaters.build(v).bake((4,3,1.2)),eaters.anims(v).a['idle'],2.8,8) for v in range(3)]+[shot(m0,I,3.4,8,extra=V.moved(m0,I,0)),shot(m1,I,8,8,extra=V.moved(m1,I,0)),shot(m2,I,3,8,extra=V.moved(m2,I,0)),shot(knight.build(),knight.anims().a['idle'],4,8),shot(stag.build(),stag.anims().a['idle'],5,8,60),shot(troll.build().bake((8,7,2)),troll.anims().a['idle'],7,8)]
dr=shot(dragon.build().bake((22,10,3)),dragon.anims().a['idle'],24,12,40)
sn=[]
for f,st,n,w,n_ in ((beasts.basilisk,16,26,14,9),(beasts.nagini,4.8,30,7,4.5),(beasts.firesnake,12.5,16,10,7)): m=f(); m.base=n_; q=beasts.lay(m,st,n,1.4*(n!=30)+.7*(n==30),1.2 if n!=30 else .6); sn.append(shot(q,q.extra_anim,w,12,40))
rows=[top,[dr,*sn]]; W=max(sum(i.width for i in r) for r in rows); im=Image.new('RGB',(W,sum(r[0].height for r in rows)),(40,46,56)); y=0
for r in rows:
    x=0
    for i in r: im.paste(i,(x,y)); x+=i.width
    y+=r[0].height
im.save(S+'/line.png'); print(im.size)
