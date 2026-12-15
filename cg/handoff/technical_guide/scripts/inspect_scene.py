import bpy,sys,json,math
from mathutils import Vector
S=bpy.context.scene;out={'file':bpy.data.filepath}
def r(v,n=4):
    try:return [round(x,n) for x in v]
    except TypeError:return round(v,n)
L=[]
for o in S.objects:
    if o.type!='LIGHT':continue
    d=o.data;dirv=(o.matrix_world.to_3x3()@Vector((0,0,-1))).normalized()
    e={'name':o.name,'type':d.type,'loc':r(o.matrix_world.translation),'dir_-Z':r(dirv),'energy':d.energy,'color':r(d.color),
       'specular_factor':d.specular_factor,'diffuse_factor':d.diffuse_factor,'volume_factor':d.volume_factor,
       'cast_shadow':d.use_shadow,'hide_render':o.hide_render,
       'ray_vis':{k:getattr(o,'visible_'+k) for k in ('camera','diffuse','glossy','transmission','volume_scatter','shadow')},
       'is_portal':getattr(d.cycles,'is_portal',False),'max_bounces':getattr(d.cycles,'max_bounces',None)}
    if d.type=='SUN':e['angle_deg']=round(math.degrees(d.angle),3);e['elev_deg']=round(math.degrees(math.asin(-dirv.z)),3);e['azimuth_toward_deg_from+Y_cw']=round(math.degrees(math.atan2(-dirv.x,-dirv.y)),2)
    if d.type=='AREA':e.update(shape=d.shape,size=d.size,size_y=d.size_y,spread_deg=round(math.degrees(d.spread),2))
    if d.type in('POINT','SPOT'):e['radius']=d.shadow_soft_size
    if d.type=='SPOT':e['spot_size_deg']=round(math.degrees(d.spot_size),2);e['blend']=d.spot_blend
    L.append(e)
out['lights']=L
W=S.world;wn=[]
if W and W.use_nodes:
    for n in W.node_tree.nodes:
        x={'name':n.name,'type':n.type}
        for i in n.inputs:
            if hasattr(i,'default_value') and not i.is_linked:
                try:x[i.name]=r(i.default_value)
                except Exception:pass
        if n.type=='TEX_ENVIRONMENT' and n.image:x['image']=n.image.filepath
        wn.append(x)
    out['world_links']=[(l.from_node.name+'.'+l.from_socket.name,l.to_node.name+'.'+l.to_socket.name) for l in W.node_tree.links]
out['world_nodes']=wn
vs=S.view_settings;ds=S.display_settings
out['color']={'display':ds.display_device,'view_transform':vs.view_transform,'look':vs.look,'exposure':vs.exposure,'gamma':vs.gamma,'use_curve':vs.use_curve_mapping,'sequencer':S.sequencer_colorspace_settings.name}
c=S.cycles;rd=S.render
out['render']={'engine':rd.engine,'res':[rd.resolution_x,rd.resolution_y,rd.resolution_percentage],'border':rd.use_border,'film_transparent':rd.film_transparent,'transparent_glass':c.film_transparent_glass,
 'samples':c.samples,'adaptive':c.use_adaptive_sampling,'adaptive_threshold':c.adaptive_threshold,'adaptive_min':c.adaptive_min_samples,'denoise':c.use_denoising,'denoiser':c.denoiser,'denoise_input':c.denoising_input_passes,'denoise_prefilter':c.denoising_prefilter,
 'bounces':{k:getattr(c,k) for k in ('max_bounces','diffuse_bounces','glossy_bounces','transmission_bounces','transparent_max_bounces','volume_bounces')},
 'clamp_direct':c.sample_clamp_direct,'clamp_indirect':c.sample_clamp_indirect,'caustics':[c.caustics_reflective,c.caustics_refractive],'blur_glossy':c.blur_glossy,'filter_width':c.filter_width,'seed':c.seed,'use_animated_seed':c.use_animated_seed,'light_tree':c.use_light_tree,
 'img_format':[rd.image_settings.file_format,rd.image_settings.color_depth,rd.image_settings.color_mode,rd.image_settings.color_management],'threads':[rd.threads_mode,rd.threads]}
cam=S.camera;cd=cam.data
out['camera']={'loc':r(cam.matrix_world.translation),'dir':r((cam.matrix_world.to_3x3()@Vector((0,0,-1))).normalized()),'lens':cd.lens,'sensor':[cd.sensor_fit,cd.sensor_width],'shift':[cd.shift_x,cd.shift_y],'clip':[cd.clip_start,cd.clip_end],'dof':cd.dof.use_dof}
vl=S.view_layers[0]
out['passes']={k:getattr(vl,k) for k in dir(vl) if k.startswith('use_pass_') and getattr(vl,k)}
out['passes'].update({k:getattr(vl.cycles,k) for k in dir(vl.cycles) if k.startswith(('use_pass_','denoising_store')) and getattr(vl.cycles,k)})
cn=[]
if S.node_tree:
    for n in S.node_tree.nodes:
        x={'name':n.name,'type':n.type}
        if n.type=='OUTPUT_FILE':x.update(base=n.base_path,fmt=[n.format.file_format,n.format.color_depth,getattr(n.format,'exr_codec',None),n.format.color_management],slots=[i.name for i in n.inputs])
        cn.append(x)
    out['compositor_links']=[(l.from_node.name+'.'+l.from_socket.name,l.to_node.name+'.'+l.to_socket.name) for l in S.node_tree.links]
out['compositor']=cn
ob=[]
for o in S.objects:
    if o.type not in('MESH','CURVE'):continue
    flags={k:getattr(o,'visible_'+k) for k in ('camera','diffuse','glossy','transmission','shadow')}
    special=o.is_shadow_catcher or o.is_holdout or not all(flags.values()) or o.hide_render
    if special:ob.append({'name':o.name,'catcher':o.is_shadow_catcher,'holdout':o.is_holdout,'hide_render':o.hide_render,'vis':flags,'mats':[s.material.name if s.material else None for s in o.material_slots][:4],'dims':r(o.dimensions,3)})
out['special_objects']=ob
out['n_objects']=len(S.objects)
json.dump(out,open(sys.argv[sys.argv.index('--')+1],'w'),indent=1,ensure_ascii=False)
print('INSPECTED',len(L),len(ob))
