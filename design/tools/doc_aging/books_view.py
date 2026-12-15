# blender -b -P books_view.py : две книги в объёме (карты books_letter.py), вид лица и оборота
import bpy,math,random,os
from mathutils import Vector
M='E:/Projects/bunker-media/probes/doc_aging/'; OUT=M+'46/final/book/view/'; os.makedirs(OUT,exist_ok=True)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=160; s.cycles.use_denoising=True
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX','CUDA'):
        try: p.compute_device_type=t; p.get_devices(); [setattr(d,'use',True) for d in p.devices]; s.cycles.device='GPU'; break
        except Exception: pass
    s.view_settings.view_transform='Standard'; s.render.resolution_x,s.render.resolution_y=1500,1900
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.98,.95,1); w.node_tree.nodes['Background'].inputs[1].default_value=.42
    return s
def mat(n,img=None,col=(.5,.5,.5,1),rough=.45,alpha=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Base Color'].default_value=col; b.inputs['Specular IOR Level'].default_value=.3
    if img:
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
        if alpha: m.node_tree.links.new(t.outputs[1],b.inputs['Alpha'])
    return m
def grid(n,nx,ny,P,UV,m):
    v=[P(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)]; f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); u=me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth=True
        for l in p.loop_indices: k=me.loops[l].vertex_index; u.data[l].uv=UV((k%(nx+1))/nx,(k//(nx+1))/ny)
    o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o
def book(d,w,h,t,back,mark,curl):
    I=lambda n:d+n+'.png'; r=t*.5
    lift=lambda x,y:curl*(x**3*.55+max(0,x+y-1.45)**2*9) ; low=lambda x,y:-curl*.12*x**3
    fr=mat('f',I('front'),rough=.5,alpha=True); bk=mat('b',I('back'),rough=.5,alpha=True); sp=mat('s',I('spine'),rough=.4); ed=mat('e',I('edge'),rough=.9)
    fl,bl=(low,lift) if back else (lift,low) # верхняя крышка чуть приподнята, нижняя лежит
    O=[grid('front',70,110,lambda x,y:(x*w,y*h,t+fl(x,y)),lambda x,y:(x,y),fr),
       grid('back',70,110,lambda x,y:((1-x)*w,y*h,-bl(1-x,y)),lambda x,y:(x,y),bk),
       grid('spine',16,30,lambda x,y:(-.7*math.sin(math.pi*x),y*h,t*x),lambda x,y:(x,y),sp),
       grid('fore',12,60,lambda x,y:(w-1.4-.5*math.sin(math.pi*x),1+y*(h-2),.3+(t-.6)*x),lambda x,y:(x,y),ed),
       grid('top',12,60,lambda x,y:(y*(w-1.4),h-1,.3+(t-.6)*x),lambda x,y:(x,.1+y*.5),ed),
       grid('bot',12,60,lambda x,y:(y*(w-1.4),1,.3+(t-.6)*x),lambda x,y:(x,.2+y*.5),ed)]
    if mark:
        c=mat('mk',col=(.60,.53,.40,1),rough=.8); z=t*.62
        O.append(grid('mark',2,8,lambda x,y:(w*.55+x*32,h-40+y*58,z+.15),lambda x,y:(x,y),c))
    e=bpy.data.objects.new('root',None); bpy.context.scene.collection.objects.link(e)
    for o in O: o.parent=e
    return e
def shot(name,d,w,h,t,back,mark,rot):
    s=reset(); e=book(d,w,h,t,back,mark,4.5)
    if back: e.rotation_euler=(0,math.pi,0); e.location=(w/2,-h/2,t)
    else: e.location=(-w/2,-h/2,0)
    piv=bpy.data.objects.new('p',None); s.collection.objects.link(piv); e.parent=piv; piv.rotation_euler=(0,0,math.radians(rot))
    g=grid('desk',1,1,lambda x,y:((x-.5)*3000,(y-.5)*3000,-.05),lambda x,y:(x,y),mat('d',col=(.115,.098,.085,1),rough=.75))
    L=bpy.data.lights.new('k','AREA'); L.energy=5.2e6*1e-0/1000*1.0; L.size=260; L.color=(1,.95,.87); lo=bpy.data.objects.new('k',L); s.collection.objects.link(lo); lo.location=(-260,260,430)
    lo.rotation_euler=(Vector((0,0,0))-lo.location).to_track_quat('-Z','Y').to_euler(); L.energy=2.6e6
    c=bpy.data.cameras.new('c'); c.lens=58 if 'spine' in name else 70; c.clip_end=5000; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co
    co.location=(0,-250,400) ; co.rotation_euler=(Vector((0,-2,4))-co.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=OUT+name+'.png'; bpy.ops.render.render(write_still=True)
shot('kate_front',M+'46/final/book/',107,175.5,28.5,False,True,-13)
shot('kate_back',M+'46/final/book/',107,175.5,28.5,True,True,11)
shot('kate_spine',M+'46/final/book/',107,175.5,28.5,False,True,48)
shot('mika_front',M+'41/final/book/',107,173.3,17.8,False,False,-13)
shot('mika_back',M+'41/final/book/',107,173.3,17.8,True,False,11)
