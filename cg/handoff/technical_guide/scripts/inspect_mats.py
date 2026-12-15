import bpy,json,sys
S=bpy.context.scene;use={}
for o in S.objects:
    if o.type in('MESH','CURVE') and not o.hide_render:
        for s in o.material_slots:
            if s.material:use.setdefault(s.material.name,set()).add(o.name.split('.')[0][:28])
rows=[]
for m,obs in sorted(use.items()):
    ma=bpy.data.materials[m];b=ma.node_tree.nodes.get('Principled BSDF') if ma.use_nodes else None
    r={'mat':m,'objs':sorted(obs)[:3],'n':len(obs)}
    if b:
        for k in ['Base Color','Metallic','Roughness','IOR','Transmission Weight','Coat Weight','Coat Roughness','Sheen Weight','Specular IOR Level','Alpha']:
            i=b.inputs.get(k)
            if i is None:continue
            v=i.default_value;v=[round(x,3) for x in v][:3] if hasattr(v,'__len__') else round(v,3)
            r[k]=('LINK' if i.is_linked else v)
    else:r['nodes']=[n.type for n in ma.node_tree.nodes][:6] if ma.use_nodes else 'no nodes'
    rows.append(r)
json.dump(rows,open(sys.argv[-1],'w'),ensure_ascii=False,indent=0);print('MATS',len(rows))
