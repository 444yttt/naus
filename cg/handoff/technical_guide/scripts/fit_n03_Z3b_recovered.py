"""n03 camera refit Z3b (recovered verbatim from the 2026-11-04 session log; it was run inline and never saved).
Inputs: out/photo_geometry_U/n03_camera.json (U controls), /work/new/n03_camera_Z3.json (previous Z3 fit, used for the stripe sample pixels).
Output: /work/new/n03_camera_Z3.json (copied to handoff_dataset/n03_camera_Z3.json)."""
import json,numpy as np,sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
c=json.load(open('/work/hj/handoff_dataset/out/photo_geometry_U/n03_camera.json'));s0=1086/960
cur=json.load(open('/work/new/n03_camera_Z3.json'));W,H=1086,1448
ctrl_w=np.array(c['fit_controls']['world']);ctrl_p=np.array(c['fit_controls']['pixels'])*s0
feet_px=np.array([[505,838],[660,852],[793,862],[900,885]],float);feet_w=np.array([[7.44,0,0],[5.43,0,0],[4.15,0,0],[3.25,0,0]])
Rc,Cc,fc=np.array(cur['R']),np.array(cur['C']),cur['f'];ppc=np.array(cur['principal_point_native_px'])
def P(R,C,f,pp,X):q=(X-C)@R.T;return q[:,:2]/q[:,2:]*f+pp
stripes=[]
for fd,ft in [(4.17,4.15),(5.36,5.43),(7.37,7.44),(3.33,3.25)]:
    ys=np.arange(1.4,4.3,0.25);Xw=np.c_[fd+0.19*ys,ys,np.zeros_like(ys)];px=P(Rc,Cc,fc,ppc,Xw)
    for p in px:
        if 0<p[0]<W and 0<p[1]<H:stripes.append((p,ft))
def unpack(x):return Rot.from_rotvec(x[:3]).as_matrix(),x[3:6],x[6],x[7:9],x[9]
def bpf(R,C,f,pp,px):
    d=(R.T@np.c_[(px-pp)/f,np.ones(len(px))].T).T;t=-C[2]/d[:,2];return C+t[:,None]*d
def res(x):
    R,C,f,pp,s=unpack(x);r1=(P(R,C,f,pp,ctrl_w)-ctrl_p).ravel();r2=(P(R,C,f,pp,feet_w)-feet_px).ravel()
    sp=np.array([a for a,_ in stripes]);ft=np.array([b for _,b in stripes]);g=bpf(R,C,f,pp,sp)
    r3=(P(R,C,f,pp,np.c_[ft+s*g[:,1],g[:,1],np.zeros(len(g))])-sp).ravel()*0.7
    return np.r_[r1,r2,r3]
x0=np.r_[Rot.from_matrix(Rc).as_rotvec(),Cc,fc,ppc,0.18]
lo=np.r_[-7,-7,-7,1.5,4.5,1.2,350,W/2-80,H/2-150,0.05];hi=np.r_[7,7,7,4.5,8.0,1.8,900,W/2+80,H/2+150,0.40]
sol=least_squares(res,np.clip(x0,lo+1e-6,hi-1e-6),bounds=(lo,hi),loss='soft_l1',f_scale=5)
R,C,f,pp,s=unpack(sol.x);e=np.sqrt((res(sol.x).reshape(-1,2)**2).sum(1));n1=len(ctrl_w);n2=len(feet_w)
print('ctrl',e[:n1].round(1),'feet',e[n1:n1+n2].round(1),'stripes rms',np.sqrt((e[n1+n2:]**2).mean()).round(2),'C',C.round(3),'f',round(f,1),'pp',pp.round(1),'slope',round(s,3))
json.dump({'W':W,'H':H,'C':C.tolist(),'R':R.tolist(),'f':float(f),'principal_point_native_px':pp.tolist(),'revision':'Z3b','sun_slope_dXdY':float(s),'status':'refit with U architectural controls, photographed mullion feet and mullion-shadow floor lines through the same feet; free principal point; approximate plan','residuals_px':{'controls':e[:n1].tolist(),'mullion_feet':e[n1:n1+n2].tolist(),'stripes_rms':float(np.sqrt((e[n1+n2:]**2).mean()))}},open('/work/new/n03_camera_Z3.json','w'),indent=2)
