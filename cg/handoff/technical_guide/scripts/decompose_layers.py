"""Layer breakdown of photo_composite_Z7.py (identical arithmetic), for verification.
usage: python3 decompose_layers.py <out_dir> <shot> <dest_dir>
Re-runs the production composite maths step by step on the saved passes, writes each layer,
then rebuilds the final image from the layers and compares it with <out_dir>/<shot>_full_composite.png."""
from pathlib import Path
import sys,json,zlib
import cv2,numpy as np,OpenEXR
from photo_common_Z3 import floor_mask,shadow_receiver_mask
R=Path(__file__).resolve().parent;O=R/sys.argv[1];shot=sys.argv[2];D=Path(sys.argv[3]);D.mkdir(parents=True,exist_ok=True);mode='full'
def lin(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def srgb(v):return np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,0)**(1/2.4)-.055)
def save8(name,lin_rgb):cv2.imwrite(str(D/name),np.clip(np.rint(srgb(np.clip(lin_rgb,0,1))*255),0,255).astype('uint8'))
def savef(name,v):  # factor/mask map, 16-bit, 0..1 -> 0..65535
    v=v if v.ndim==2 else v.mean(2);cv2.imwrite(str(D/name),np.uint16(np.rint(np.clip(v,0,1)*65535)))
st={}
fg=cv2.imread(str(O/f'{shot}_{mode}_foreground.png'),cv2.IMREAD_UNCHANGED).astype(np.float32)/65535
photo=cv2.imread(str(R/f'images/photos_srgb/{shot}.png')).astype(np.float32)/255
H,W=fg.shape[:2];photo=cv2.resize(photo,(W,H),interpolation=cv2.INTER_AREA)
# --- edge softening of the CG layer (premultiplied, stronger toward the frame edge)
yy,xx=np.mgrid[:H,:W].astype('float32');rad=np.clip(((xx-W/2)/(W*.65))**2+((yy-H/2)/(H*.65))**2,0,1)[:,:,None]
a=fg[:,:,3:4];prem=fg[:,:,:3]*a;softness=.35+.45*rad
ap=cv2.GaussianBlur(a,(0,0),.65)[:,:,None];pp=cv2.GaussianBlur(prem,(0,0),.65)
a=a*(1-softness)+ap*softness;prem=prem*(1-softness)+pp*softness
fg[:,:,:3]=np.divide(prem,a,out=np.zeros_like(prem),where=a>1e-6);fg[:,:,3]=a[:,:,0];alpha=np.clip(a,0,1)
del yy,xx,rad,prem,softness,ap,pp,a
# --- cast shadow (shadow catcher ratio furniture/empty, limited to receivers)
sc=OpenEXR.File(str(O/f'{shot}_{mode}_passes0001.exr')).channels()['Shadow Catcher'].pixels[:,:,:3].astype('float32')[:,:,::-1]
catcher=np.clip(np.nan_to_num(sc,nan=1,posinf=4,neginf=0),0,4);raw_fg_catcher=catcher.copy()
base=OpenEXR.File(str(O/f'{shot}_background_passes0001.exr')).channels()['Shadow Catcher'].pixels[:,:,:3].astype('float32')[:,:,::-1]
base=cv2.resize(base,(W,H),interpolation=cv2.INTER_LINEAR);st['base_lt_0.05_px']=int((base.mean(2)<.05).sum())
catcher=np.divide(catcher,base,out=np.ones_like(catcher),where=base>=.05)
recv=shadow_receiver_mask(shot,W,H)
catcher=1+(np.clip(catcher,0,4)-1)*recv[:,:,None];cast=catcher.copy()
mask=((alpha[:,:,0]>0)|(np.max(np.abs(catcher-1),axis=2)>.015)).astype('uint8')*255
def load_reflection(kind):
    v=OpenEXR.File(str(O/f'{shot}_{mode}_floor_reflection_{kind}_passes0001.exr')).channels()['Image'].pixels[:,:,:3].astype('float32')[:,:,::-1]
    v=np.maximum(np.nan_to_num(v,nan=0,posinf=0,neginf=0),0)
    return cv2.resize(v,(W,H),interpolation=cv2.INTER_LINEAR) if v.shape[:2]!=(H,W) else v
refl=load_reflection('furniture');opacity=load_reflection('opacity').mean(2,keepdims=True)
white=load_reflection('white_reference').mean(2,keepdims=True);env=load_reflection('environment')*2**(-1.5)
opacity=np.clip(np.nan_to_num(opacity,nan=0),0,1)
coverage=np.clip(np.divide(opacity,white,out=np.zeros_like(opacity),where=white>1e-5),0,1)
display=cv2.imread(str(O/f'{shot}_{mode}_reflection_unprem_agx.png'),cv2.IMREAD_UNCHANGED)[:,:,:3].astype('float32')/65535
if display.shape[:2]!=(H,W):display=cv2.resize(display,(W,H),interpolation=cv2.INTER_LINEAR)
refl=lin(display)*opacity
fm=floor_mask(shot,W,H)[:,:,None]
ww=min(900,W);hh=max(1,round(H*ww/W));ps=cv2.resize(lin(photo),(ww,hh),interpolation=cv2.INTER_AREA)
es=cv2.resize(np.maximum(env,0),(ww,hh),interpolation=cv2.INTER_AREA);ms=cv2.resize(fm[:,:,0],(ww,hh),interpolation=cv2.INTER_AREA)>.95
lum=np.array([.0722,.7152,.2126],dtype='float32')
pl=(cv2.GaussianBlur(ps,(0,0),1.0)@lum);el=(cv2.GaussianBlur(es,(0,0),1.0)@lum)
ph=pl-cv2.GaussianBlur(pl,(0,0),16);eh=el-cv2.GaussianBlur(el,(0,0),16)
valid=ms&(pl>.008)&(pl<.65)&(np.abs(eh)>1e-5);xx=eh[valid].astype('float64');yy=ph[valid].astype('float64')
corr=float(np.corrcoef(xx,yy)[0,1]) if len(xx)>200 and xx.std()>1e-8 and yy.std()>1e-8 else 0.
gain=float(np.dot(xx,yy)/max(np.dot(xx,xx),1e-12)) if len(xx) else 0.
if corr>.12 and gain>0:
    for it in range(4):
        rr=yy-gain*xx;sig=max(float(np.median(np.abs(rr)))*1.4826,1e-5);weights=np.minimum(1,1.5*sig/np.maximum(np.abs(rr),1e-8));gain=float(np.sum(weights*xx*yy)/max(np.sum(weights*xx*xx),1e-12))
    gain=float(np.clip(gain,.1,120));existing_reflection=np.minimum(np.maximum(env*gain,0),lin(photo)*.90);branch='calibrated'
else:
    frac=np.clip(white*3.0,.18,.72);existing_reflection=lin(photo)*frac;branch='prior'
existing_reflection=np.maximum(existing_reflection,lin(photo)*np.clip(white*3.0,.18,.72))
existing_reflection=np.minimum(existing_reflection,lin(photo)*.90)*fm
block=coverage
if corr>.12 and gain>0:
    env_occluded=load_reflection('environment_occluded')*2**(-1.5)
    env_lum=env@lum;loss_lum=np.maximum(env-env_occluded,0)@lum
    block=np.clip(np.divide(loss_lum,env_lum,out=np.zeros_like(env_lum),where=env_lum>1e-5),0,1)[:,:,None]
    block*=np.minimum(coverage*8,1)*np.clip(env_lum[:,:,None]/.003,0,1)
    block=np.maximum(block,coverage)
st.update(branch=branch,environment_gain=gain,contrast_correlation=corr,fit_pixels=int(valid.sum()))
# --- contact AO (ratio furniture/empty, 70% strength, receivers only)
ao=OpenEXR.File(str(O/f'{shot}_{mode}_contact_AO_passes0001.exr')).channels()['Image'].pixels[:,:,:3].astype('float32')[:,:,::-1]
empty=OpenEXR.File(str(O/f'{shot}_{mode}_contact_AO_empty_passes0001.exr')).channels()['Image'].pixels[:,:,:3].astype('float32')[:,:,::-1]
ao=np.divide(ao,empty,out=np.ones_like(ao),where=empty>.05);ao=cv2.resize(ao,(W,H),interpolation=cv2.INTER_LINEAR)
aofac=1-(1-np.clip(ao,0,1))*.70*recv[:,:,None]
catcher=np.minimum(catcher,aofac)
mask=np.maximum(mask,np.uint8((np.max(1-ao,axis=2)*recv)>.001)*255)
diffuse=np.maximum(lin(photo)-existing_reflection,0)
removed=existing_reflection*(block*fm)
background=diffuse*catcher+existing_reflection*(1-block*fm)+refl*fm
rgb=lin(fg[:,:,:3])*alpha+background*(1-alpha)
mask=np.maximum(mask,np.uint8((np.maximum(np.max(block,axis=2),coverage[:,:,0])*fm[:,:,0])>.001)*255)
out=srgb(np.maximum(rgb,0))
y0,y1=round(H*.08),round(H*.25);x0,x1=round(W*.15),round(W*.85)
patch=photo[y0:y1,x0:x1]@np.array([.0722,.7152,.2126],dtype='float32')
hp=.5*(patch[:-1,:-1]-patch[:-1,1:]-patch[1:,:-1]+patch[1:,1:])
sigma=float(np.clip(np.median(np.abs(hp-np.median(hp)))/.67448975,.65/255,1.25/255))
grain=np.random.default_rng(zlib.crc32(shot.encode())).standard_normal((H,W),dtype=np.float32)[:,:,None]*(sigma*alpha)
out=np.clip(np.rint((out+grain)*255),0,255).astype('uint8')
st['grain_sigma_8bit']=sigma*255
# --- write layers
P=lin(photo)
cv2.imwrite(str(D/'01_original_background.png'),np.uint8(np.rint(photo*255)))
grey=np.full_like(P,lin(np.float32(.5)));save8('02_furniture_only_on_grey.png',lin(fg[:,:,:3])*alpha+grey*(1-alpha))
cv2.imwrite(str(D/'02b_furniture_rgba_straight.png'),np.dstack([np.uint8(np.rint(np.clip(fg[:,:,:3],0,1)*255)),np.uint8(np.rint(alpha[:,:,0]*255))]))
save8('03_contact_shadow_only.png',P*aofac);savef('03b_contact_factor.png',aofac)
save8('04_cast_shadow_only.png',P*np.minimum(cast,1));savef('04b_cast_factor.png',np.minimum(cast,1))
savef('04c_cast_raw_foreground_catcher.png',np.minimum(raw_fg_catcher,1));savef('04d_cast_empty_room_catcher.png',np.minimum(base,1))
save8('05_reflection_added_only.png',refl*fm);save8('05b_existing_reflection_removed.png',removed)
save8('05c_existing_reflection_estimate.png',existing_reflection);save8('05d_diffuse_floor_estimate.png',diffuse)
save8('05e_reflection_only_on_photo.png',P-removed+refl*fm)
savef('06a_mask_furniture_alpha.png',alpha[:,:,0]);savef('06b_mask_floor.png',fm[:,:,0]);savef('06c_mask_shadow_receiver.png',recv)
savef('06d_mask_reflection_coverage.png',coverage[:,:,0]*fm[:,:,0]);savef('06e_mask_reflection_block.png',block[:,:,0]*fm[:,:,0])
cv2.imwrite(str(D/'06f_effect_mask.png'),mask)
save8('07_shadows_and_reflection_no_furniture.png',background)
cv2.imwrite(str(D/'08_final_rebuilt.png'),out)
# --- compare with the production composite
ref=cv2.imread(str(O/f'{shot}_full_composite.png'))
d=np.abs(ref.astype(int)-out.astype(int));st['compare_to_production']={'file':str(O/f'{shot}_full_composite.png'),'max_abs_diff':int(d.max()),'pixels_differing':int((d.max(2)>0).sum()),'pixels_total':int(H*W)}
untouched=mask==0;du=np.abs(out.astype(int)-np.uint8(np.rint(photo*255)).astype(int))[untouched]
st['outside_effect_mask_vs_photo']={'pixels':int(untouched.sum()),'max_abs_diff':int(du.max()),'mean':float(du.mean())}
st['cast_factor_min']=float(np.minimum(cast,1).min());st['contact_factor_min']=float(aofac.min())
st['block_pixels_gt_0.01']=int(((block[:,:,0]*fm[:,:,0])>.01).sum());st['size']=[W,H]
(D/'layers.json').write_text(json.dumps(st,indent=2));print(json.dumps(st,indent=1))
