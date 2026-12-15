#!/bin/bash
# Rebuild the Z7 p09 scene from the Codex release (out_Z) + repo scripts + re-fetched assets, then run the Z7 shot pipeline.
set -eu
B=/opt/blender/blender-4.5.9-linux-x64/blender
D=/work/hj/handoff_dataset
log(){ echo "$(date -u +%FT%TZ) $*" >> /work/doc/rebuild.log; }
chk(){ if grep -q Traceback "$1"; then log "FAIL $1"; exit 1; fi; }
log START
# 1 Hermes H Deco: FBX 6.1 parsed directly, then split into loose parts
$B -b --factory-startup --python $D/assets_Z5/import6.py > /work/doc/l_import6.log 2>&1; chk /work/doc/l_import6.log
$B -b /work/herm/hdeco_all.blend --python-expr "
import bpy
ob=bpy.data.objects['HDeco_all'];bpy.context.view_layer.objects.active=ob;ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.separate(type='LOOSE');bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath='/work/herm/hdeco_parts.blend')" > /work/doc/l_parts.log 2>&1; chk /work/doc/l_parts.log
log hdeco_ok
# 2 cutlery (user-supplied zip): FBX -> glb (assimp) -> Blender
cd /work/cut && assimp export a/FBX/FBX.fbx cut.glb -fglb2 > /work/doc/l_assimp.log 2>&1
$B -b --python-expr "
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/work/cut/cut.glb')
bpy.ops.wm.save_as_mainfile(filepath='/work/cut/cutlery_raw.blend')" > /work/doc/l_cut.log 2>&1; chk /work/doc/l_cut.log
$B -b --factory-startup --python $D/assets_Z5/build_tableware_lib.py > /work/doc/l_tw.log 2>&1; chk /work/doc/l_tw.log
log tableware_ok
# 3 user plant pack
$B -b --python $D/assets_Z5/build_lib.py > /work/doc/l_plants.log 2>&1; chk /work/doc/l_plants.log
log plants_ok
# 4 Poly Haven Pachira Aquatica 01 (CC0), 2k blend + textures
mkdir -p /work/pach/textures && cd /work/pach && curl -sS -m 30 https://api.polyhaven.com/files/pachira_aquatica_01 | python3 -c "
import json,sys;d=json.load(sys.stdin);b=d['blend']['2k']['blend'];print(b['url'])
for k,v in b['include'].items():print(k,v['url'])" > list.txt
while read a b; do if [ -z "$b" ]; then curl -sS -m 300 -o pachira.blend "$a"; else curl -sS -m 300 -o "$a" "$b"; fi; done < list.txt
log pachira_ok
# 5 scene chain Z -> Z2 -> Z4 -> Z5 -> Z7 for p09
cd $D
for st in Z2 Z4 Z5 Z7; do mkdir -p out_$st; $B -b --python-exit-code 1 --python prepare_$st.py -- p09 > out_$st/p09_prepare.log 2>&1; chk out_$st/p09_prepare.log; log prepared_$st; done
# 6 Z7 shot pipeline (same steps as run_shot_Z7.sh)
sed -e "s#/work/progress_Z7.log#/work/doc/progress_Z7.log#g" run_shot_Z7.sh > /work/doc/run_shot_Z7_here.sh
bash /work/doc/run_shot_Z7_here.sh p09
log ALLDONE
