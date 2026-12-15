import json,math,matplotlib
matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc');plt.rcParams['font.family']='Noto Sans CJK JP'
D='/work/doc/';H='/work/hj/handoff_dataset/'
sc=json.load(open(D+'scene_p09.json'));sc13=json.load(open(D+'scene_p13.json'));bb=json.load(open(D+'bbox_Z7_p09.json'))
fig,ax=plt.subplots(figsize=(12,15),dpi=130)
def rect(n,**k):
    (a,b)=bb[n];ax.add_patch(plt.Rectangle((a[0],a[1]),b[0]-a[0],b[1]-a[1],fill=False,**k))
# plan raster nodes of glazing (diagonal FIX window), plan px -> m
nodes=[((x-24)/35.2,(473-y)/35.2) for x,y in [(24,473),(43,427),(76,336),(109,245),(142,154),(175,63),(194,14)]]
ax.plot([p[0] for p in nodes],[p[1] for p in nodes],'c-',lw=4,label='斜めFIX窓（図面の線をなぞった座標）')
ax.plot([0,9.4],[0,0],'c-',lw=4);ax.text(6.5,-.4,'バルコニー窓（y=0、x 0〜9.4）',color='c')
for n in ['TV_back_wall','Kitchen_wall','Kitchen_top_wall','Hall_return']:rect(n,ec='k',lw=2)
for n in ['Existing_island_plan_proxy','Kitchen_wall_counter']:rect(n,ec='gray',lw=1.5,ls='--')
rect('Balcony_overhang_estimated',ec='orange',lw=1,ls=':');ax.text(.1,-.65,'庇（推定 奥行0.7m・高さ2.7m）',color='orange',fontsize=8)
for n in ['Shindo_Natural_4000x3500_Z','Ernest_DEALER_FBX_table_0','Ernest_DEALER_FBX_table_1','Linha_Warehouse_group_0.002','Plant_Z7_Monstera_planter','Plant_Z7_PachiraS_planter','Plant_Z7_PachiraL_planter','SEAT-FABRIC (C-Group#4)']:rect(n,ec='#7a5',lw=1)
L=sc['lights']+[l for l in sc13['lights'] if l['name'].startswith('Downlight') and l['name']!='Downlight_01']
low=[]
for l in L:
    x,y,z=l['loc'];d=l['dir_-Z']
    if l['type']=='SUN':
        ax.annotate('',xy=(6.0+2.2*d[0]/math.hypot(d[0],d[1]),6.5+2.2*d[1]/math.hypot(d[0],d[1])),xytext=(6.0,6.5),arrowprops=dict(arrowstyle='->',color='r',lw=3))
        ax.text(6.1,6.7,f"太陽（光の進む向き）\n仰角{l['elev_deg']}° 視直径{l['angle_deg']}°\n強さ{l['energy']} 色{l['color']}",color='r',fontsize=8);continue
    col='m' if l['type']=='AREA' else '#d80'
    if l['type']=='AREA':
        w=l['size'];ux,uy=-d[1],d[0];n=math.hypot(ux,uy) or 1;ux,uy=ux/n,uy/n
        ax.plot([x-ux*w/2,x+ux*w/2],[y-uy*w/2,y+uy*w/2],color=col,lw=3,alpha=.7)
        ax.annotate('',xy=(x+d[0]*.8,y+d[1]*.8),xytext=(x,y),arrowprops=dict(arrowstyle='->',color=col))
        if y<0.5:low.append(f"{l['name']}: {l['energy']:.0f}W {l['size']:.1f}×{l['size_y']:.2f}m 中心({x},{y},{z}) 向き{d}")
        else:ax.text(x+.1,y+.12,f"{l['name']}\n{l['energy']:.0f}W {l['size']:.1f}×{l['size_y']:.2f}m z={z}",color=col,fontsize=7)
    else:
        ax.plot(x,y,'o',color=col);ax.text(x+.08,y,f"{l['name']} 6W 60°",color=col,fontsize=6)
for s in ['u1','u2','p09','p01','p13']:
    c=json.load(open(H+f'out_Z/{s}_camera.json'));C=c['C'];f=c['R'][2]
    ax.plot(C[0],C[1],'b^',ms=9);ax.annotate('',xy=(C[0]+f[0]*1.2,C[1]+f[1]*1.2),xytext=(C[0],C[1]),arrowprops=dict(arrowstyle='->',color='b'));ax.text(C[0]+.1,C[1]-.3,s,color='b',fontsize=10,weight='bold')
for s in ['n03','n04']:
    c=json.load(open(H+f'{s}_camera_Z3.json'));C=c['C'];f=c['R'][2]
    ax.plot(C[0],C[1],'g^',ms=9);ax.annotate('',xy=(C[0]+f[0]*1.2,C[1]+f[1]*1.2),xytext=(C[0],C[1]),arrowprops=dict(arrowstyle='->',color='g'));ax.text(C[0]+.1,C[1]-.3,s,color='g',fontsize=10,weight='bold')
ax.text(.2,12.6,'ピンクの線：窓の拡散光（面光源、長辺方向を表示）、矢印が光の向き\n青▲：元5視点のカメラ　緑▲：追加2視点（Z3で再推定）\n緑の枠：家具の平面外形（Z7、p09シーンから取得）',fontsize=9)
ax.text(1.0,-2.1,'バルコニー窓沿いの面光源（重なるため一覧）：\n'+'\n'.join(low),color='m',fontsize=7,va='bottom')
ax.set_aspect('equal');ax.set_xlim(-1,10.5);ax.set_ylim(-2.2,13.6);ax.grid(alpha=.3);ax.set_xlabel('X [m]');ax.set_ylabel('Y [m]')
ax.set_title('原宿3LDK：光源・カメラ・反射カードの平面配置（Z系の全視点共通シーン）')
fig.tight_layout();fig.savefig(D+'fig/harajuku_plan_lights.png')
