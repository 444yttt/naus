"""White-ceiling colour probe used for the n03/n04 light colour gains (needs the camera JSONs; module bp is not required by the code shown).
(recovered verbatim from the 2026-11-04 session log, 09:55Z; it was run inline and never saved.
 Paths are those of that session: /work/new = scratch folder holding n03_src.jpg/n04_src.jpg and the fits.)"""
import numpy as np,cv2,sys,json
sys.path.insert(0,'/work/new');import bp
def lin(v):v=v/255.;return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def proj_cam(c,P):
    q=(np.array(P)-np.array(c['C']))@np.array(c['R']).T;pp=c.get('principal_point_native_px',[c['W']/2,c['H']/2]);return q[:,:2]/q[:,2:]*c['f']+pp
R='/work/hj/handoff_dataset/'
def sample(img,c,pts,r=6):
    out=[]
    for (u,v) in proj_cam(c,pts):
        u,v=int(u),int(v)
        if 0<=u<img.shape[1] and 0<=v<img.shape[0]:out.append(lin(img[max(0,v-r):v+r,max(0,u-r):u+r].reshape(-1,3).astype('float32')).mean(0))
        else:out.append(None)
    return out
# ceiling points (z=2.7) and walls common to views
pts=[[x,y,2.7] for x in [5,6,7,8] for y in [2,3,4]]
res={}
for shot,img,c in [('u1',cv2.imread(R+'images/photos_srgb/u1.png')[:,:,::-1],json.load(open(R+'out_Z2/u1_camera.json'))),('p09',cv2.imread(R+'images/photos_srgb/p09.png')[:,:,::-1],json.load(open(R+'out_Z2/p09_camera.json'))),
                   ('n03',cv2.imread('n03_src.jpg')[:,:,::-1],json.load(open('n03_camera_Z3.json'))),('n04',cv2.imread('n04_src.jpg')[:,:,::-1],json.load(open('n04_camera_Z3.json')))]:
    s=sample(img,c,pts);vals=[x for x in s if x is not None]
    res[shot]=np.array(vals);print(shot,len(vals),'ceiling linear mean RGB',np.array(vals).mean(0).round(4) if vals else None)
