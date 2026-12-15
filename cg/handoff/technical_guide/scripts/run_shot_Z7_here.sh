#!/bin/bash
# Resume native Z pipeline for one shot; stop on any failure/Traceback.
set -u
cd /work/hj/handoff_dataset
B=/opt/blender/blender-4.5.9-linux-x64/blender
s=$1
step(){ name=$1; shift; log=out_Z7/${s}_native_${name}.log; echo "$(date -u +%FT%TZ) START $s $name" >> /work/doc/progress_Z7.log
  "$@" > $log 2>&1; rc=$?
  if [ $rc -ne 0 ] || grep -q Traceback $log; then echo "$(date -u +%FT%TZ) FAIL $s $name rc=$rc" >> /work/doc/progress_Z7.log; exit 1; fi
  echo "$(date -u +%FT%TZ) OK $s $name" >> /work/doc/progress_Z7.log; }
step foreground $B -b --python-exit-code 1 --python render_Z7.py -- $s
step background $B -b --python-exit-code 1 --python render_Z7.py -- $s --background
step reflection $B -b --python-exit-code 1 --python photo_floor_reflection_Z7.py -- $s
step contact $B -b --python-exit-code 1 --python photo_contact_Z7.py -- $s
step transform python3 transform_reflection_Z7.py $s full
step composite python3 photo_composite_Z7.py $s full
echo "$(date -u +%FT%TZ) DONE $s" >> /work/doc/progress_Z7.log
