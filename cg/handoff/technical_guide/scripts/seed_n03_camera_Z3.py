"""Seed camera for the n03 Z3b refit (reconstructed from the 2026-11-04 session log).
The U-revision n03 camera (fitted on the 960x1280 copy) scaled to the 1086x1448 user photo,
principal point at the image centre. fit_n03_Z3b_recovered.py reads this as its starting pose
and stripe-sampling camera; with it the refit reproduces handoff_dataset/n03_camera_Z3.json exactly.
usage: python3 seed_n03_camera_Z3.py <handoff_dataset> <out.json>"""
import json,sys
D,out=sys.argv[1:3]
c=json.load(open(D+'/out/photo_geometry_U/n03_camera.json'));s=1086/960
json.dump({'W':1086,'H':1448,'C':c['C'],'R':c['R'],'f':c['f']*s,'principal_point_native_px':[543,724],'revision':'Z3','status':'U architectural fit scaled to 1086x1448'},open(out,'w'),indent=2)
