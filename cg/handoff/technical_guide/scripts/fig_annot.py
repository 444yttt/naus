import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
L='/work/doc/layers_Z_p09/';s=0.5
def ld(n,f=1):
    im=cv2.imread(L+n,cv2.IMREAD_UNCHANGED);im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);return im
base=ld('08_final_rebuilt.png').astype('float32')
H,W=base.shape[:2]
def m(n):v=ld(n).astype('float32');return v/65535 if v.max()>255 else v/255
fm=m('06b_mask_floor.png');blk=m('06e_mask_reflection_block.png');a=m('06a_mask_furniture_alpha.png');cast=m('04b_cast_factor.png');ao=m('03b_contact_factor.png');recv=m('06c_mask_shadow_receiver.png')
out=base.copy()
bv=(blk*(1-a))[...,None];out=out*(1-.55*bv)+np.array([255,0,255])*.55*bv
def contour(mask,col,th=2):
    cs,_=cv2.findContours(mask.astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);cv2.drawContours(out,cs,-1,col,th)
contour(fm>.5,(255,255,0),3)
contour(a>.5,(0,220,0),2)
contour((cast<.97)&(a<.5)&(recv>.5),(0,0,255),2)
contour((ao<.97)&(a<.5)&(recv>.5),(0,140,255),2)
img=Image.fromarray(cv2.cvtColor(np.clip(out,0,255).astype('uint8'),cv2.COLOR_BGR2RGB));d=ImageDraw.Draw(img)
f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',26)
leg=[((0,255,255),'水色線：床マスク（手でなぞった多角形、反射と影の対象範囲）'),((255,0,255),'マゼンタ：写真の既存の床反射を家具が遮る範囲（block、家具に隠れない部分のみ表示）'),((0,220,0),'緑線：家具のアルファ境界'),((255,0,0),'赤線：落ち影（Shadow Catcher比<0.97、家具の外）'),((255,140,0),'橙線：接地影（AO比<0.97、家具の外）')]
y=10
for c,t in leg:d.rectangle([10,y,40,y+26],fill=c);d.text((50,y-4),t,fill='white',font=f,stroke_width=3,stroke_fill='black');y+=36
img.save('/work/doc/fig/harajuku_p09_regions.jpg',quality=90)
