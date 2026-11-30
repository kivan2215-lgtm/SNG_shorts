"""Original cutaway and 3D Atlantic salmon for the fMRI explainer; Blender 4.x."""
import bpy, math, json, random, os
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from math import pi,sin,cos
D=Path(__file__).resolve().parent;random.seed(27)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=13;s.cycles.use_denoising=False;s.cycles.max_bounces=3;s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.51,.54,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.38
def col(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)/255>.04045 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4))+(1,)
def mat(n,h,r=.5,metal=0,em=0):
 m=bpy.data.materials.new(n);m.diffuse_color=col(h);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=col(h);n.inputs['Roughness'].default_value=r;n.inputs['Metallic'].default_value=metal
 if em:n.inputs['Emission Color'].default_value=col(h);n.inputs['Emission Strength'].default_value=em
 return m
case=mat('Warm clinical enamel','dfded1',.36,.15);side=mat('Scanner outer shell','b7c8c4',.39,.22);graphite=mat('Bore gasket','23373f',.45,.3);dark=mat('Hospital floor','254651',.64,.05);wall=mat('Painted wall','42636a',.55);seam=mat('Wall seam','354d54');copper=mat('Copper windings','b77949',.28,.63);brass=mat('Brushed pale aluminium','b2bbb4',.26,.63);foam=mat('Closed-cell foam support','588894',.84);glow=mat('Light guide','70d9cd',.2,.17,.9);ceiling=mat('Frosted fixture','d7f8ed',.40,.05,1.9);cream=mat('Specimen tray','e0e2d1',.39);eye=mat('Salmon eye','bdad73',.27,.25);pupil=mat('Pupil','11191b',.14);lip=mat('Jaw and gill line','526263',.42);fin=mat('Fine translucent fins','726f61',.49,.15);finray=mat('Fin rays','9c9880',.45,.15)
skin=bpy.data.materials.new('Atlantic salmon scale pattern');skin.use_nodes=True
nodes=skin.node_tree.nodes;links=skin.node_tree.links;b=nodes.get('Principled BSDF');b.inputs['Metallic'].default_value=.28;b.inputs['Roughness'].default_value=.31
attr=nodes.new('ShaderNodeVertexColor');attr.layer_name='Pigment'
tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=83;tex.inputs['Detail'].default_value=2
coord=nodes.new('ShaderNodeTexCoord');links.new(coord.outputs['Object'],tex.inputs['Vector'])
bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.009;links.new(tex.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],b.inputs['Normal'])
mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.29;links.new(attr.outputs['Color'],mix.inputs[1]);links.new(tex.outputs['Fac'],mix.inputs[2]);links.new(mix.outputs['Color'],b.inputs['Base Color'])
mode='base';groups={k:[]for k in ['base','fish','front']}
def register(o):groups[mode].append(o);return o
def mesh(n,vs,fs,m):
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);o.data.materials.append(m);return register(o)
def box(n,p,sc,m,r=0,rz=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n
 for v in o.data.vertices:v.co.x*=sc[0];v.co.y*=sc[1];v.co.z*=sc[2]
 o.rotation_euler.z=rz;o.data.materials.append(m)
 if r:
  z=o.modifiers.new('Formed edges','BEVEL');z.width=r;z.segments=4;o.modifiers.new('Face normals','WEIGHTED_NORMAL')
 return register(o)
def ball(n,p,sc,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=30,ring_count=14,location=p);o=bpy.context.object;o.name=n;o.scale=sc;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return register(o)
def tube(n,ps,r,m):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;q=c.splines.new('POLY');q.points.add(len(ps)-1)
 for v,p in zip(q.points,ps):v.co=(*p,1)
 o=bpy.data.objects.new(n,c);s.collection.objects.link(o);c.materials.append(m);return register(o)
def ring(n,x0,x1,inner,outer,a0,a1,m,cz=1.93):
 vs=[];fs=[];steps=max(5,round(abs(a1-a0)*14))
 for j in range(steps+1):
  a=a0+(a1-a0)*j/steps
  for xx,rr in [(x0,inner),(x0,outer),(x1,outer),(x1,inner)]:vs.append((xx,rr*cos(a),cz+rr*sin(a)))
 for j in range(steps):
  for k in range(4):fs.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
 fs.extend([(0,3,2,1),(steps*4,steps*4+1,steps*4+2,steps*4+3)])
 o=mesh(n,vs,fs,m)
 for f in o.data.polygons:f.use_smooth=True
 o.modifiers.new('Panel normals','WEIGHTED_NORMAL')
 return o
def light(n,pos,t,power,h,size):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.name=n;o.data.energy=power;o.data.size=size;o.data.color=h;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(-6.15,-12,5.22));cam=bpy.context.object;look=(-.18,.0,1.75);cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=8.75
light('Overhead softbox',(-3,-2,7),(0,0,1),640,(.85,.97,1),5.5);light('Soft amber door light',(2,3,5),(0,0,1.8),660,(1,.76,.54),4);light('Rim reflection',(-3,2,3),(-1,0,1.7),220,(.67,.97,.91),2.3)
box('Floor',(0,0,-.12),(22,24,.24),dark)
box('Background',(0,4.72,3),(20,.2,7),wall,.04)
for x in [-7,-4.7,-2.4,-.1,2.2,4.5,6.8]:box('Wall panels',(x,4.59,2.9),(.027,.029,6.4),seam)
for z in [.95,3.95]:box('Wall datum',(0,4.56,z),(19,.04,.021),seam)
for x in [-3,2]:
 box('Practical fixture',(x,4.48,4.42),(2.6,.16,.23),graphite,.055);box('Frosted lamp',(x,4.38,4.42),(2.46,.05,.14),ceiling,.040)
# Sturdy cantilevered table, motor rail and short foot supporting the patient tray.
box('Floor mount enclosure',(1.24,0,.42),(2.6,2.20,.83),side,.20)
box('Rail support',(-.84,0,.43),(2.65,.76,.66),side,.17)
box('Guidance track',(-.75,0,.88),(5.92,.78,.32),graphite,.11)
box('Brushed motor rail',(-.81,-.395,.86),(5.58,.035,.080),brass,.022)
box('Table',(-.74,0,1.085),(5.98,1.10,.21),case,.09)
box('Table pad',(-.73,0,1.209),(5.88,1.02,.075),foam,.035)
# Near/front high wall is removed from the housing to show the actual interior of the tunnel.
# Only the far side and the lower near side remain; the copper set is visible in the cut.
for a0,a1 in [(-pi/2,pi*.48),(pi*1.01,1.5*pi)]:
 ring('Main cut shell',.52,2.48,1.055,1.84,a0,a1,side)
 ring('Front trim',.44,.61,1.015,1.86,a0,a1,case)
 ring('Interior bore',.54,2.49,.995,1.075,a0,a1,cream)
ring('Rear intact cover',2.38,2.54,1.01,1.81,0,2*pi,case)
ring('Rear bore light',2.36,2.39,.993,1.025,0,2*pi,glow)
for X in [.70,.87,1.04,1.21,1.38,1.55,1.72,1.89,2.06,2.23]:
 ring('Windings in cutaway',X,X+.067,1.13,1.26,pi*.48,pi*1.02,copper)
# The upper cut-away front has clearly separated coil windings; foreground lower lip occludes the moving tray.
mode='front'
for a0,a1 in [(pi*.63,pi*.90)]:
 ring('Receive element A',.48,.55,1.036,1.081,a0,a1,glow)
ring('Gantry entrance seal',.414,.44,1.04,1.125,-pi/2,pi*.49,graphite)
ring('Entrance light',.40,.42,1.018,1.044,-pi*.48,pi*.49,glow)
# Brushed safety handle on the front cheek.
tube('Scanner grip',[(.385,-1.09,.69),(.385,-1.23,.79),(.385,-1.31,1.03)],.034,brass)
# A full salmon model, posed on its belly in a simple low foam restraint.
mode='fish';X0=-1.02;Z=1.65
box('Moving thin transfer tray',(X0+.03,0,1.268),(3.51,.88,.055),cream,.037)
for xp in [-.64,.03,.53]:
 for sg in [-1,1]:box('Cradle pad',(X0+xp,sg*.17,1.335),(.25,.15,.105),foam,.026)
profile=[(-1.30,.037,.105,.006),(-1.13,.080,.135,-.008),(-.93,.150,.210,-.002),(-.67,.205,.278,.002),(-.34,.245,.341,.008),(.02,.264,.364,.020),(.38,.252,.342,.02),(.70,.216,.297,.011),(.93,.169,.233,0),(1.10,.098,.137,-.021),(1.23,.020,.054,-.025)]
def section(u):
 import bisect
 j=max(0,min(len(profile)-2,bisect.bisect_right([p[0]for p in profile],u)-1));v=(u-profile[j][0])/(profile[j+1][0]-profile[j][0]);return [a+(b-a)*v for a,b in zip(profile[j][1:],profile[j+1][1:])]
def surface(u,theta,expand=0):
 ry,rz,zh=section(u);return(X0+u,(ry+expand)*cos(theta),Z+zh+(rz+expand)*sin(theta))
S=72;N=66;vs=[];fs=[];colors=[];stops=[(-1,'c6c9b7'),(-.65,'c9cfc4'),(-.29,'adbab2'),(.06,'9faba5'),(.34,'778e83'),(.65,'485e58'),(1,'354a46')]
for i in range(N+1):
 u=profile[0][0]+(profile[-1][0]-profile[0][0])*i/N
 for j in range(S):
  a=2*pi*j/S;f=sin(a);vs.append(surface(u,a))
  for (l,cl),(h,ch) in zip(stops,stops[1:]):
   if f<=h:break
  k=(f-l)/(h-l);c=tuple(v1+(v2-v1)*k for v1,v2 in zip(col(cl),col(ch)));colors.append(c)
for i in range(N):
 for j in range(S):fs.append((i*S+j,(i+1)*S+j,(i+1)*S+(j+1)%S,i*S+(j+1)%S))
body=mesh('Atlantic salmon',vs,fs,skin)
attr=body.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
for q,c in zip(attr.data,colors):q.color=c
for f in body.data.polygons:f.use_smooth=True
# Distinctive back and flank spots above the lateral line on the silver flanks.
spot=mat('Irregular dorsal spots','354540',.36,.1)
for sg in [1,-1]:
 for _ in range(106):
  u=random.uniform(-1.1,.78);aa=random.uniform(-.03,1.43);th=aa if sg==1 else pi-aa
  if random.random()<.35 and aa<.39:continue
  v=surface(u,th,.002);rad=random.uniform(.008,.020);ball('Pigment spot',v,(rad*1.6,.005,rad),spot)
 tube('Lateral line',[surface(v/100,(-.09-.05*cos(v*.08))if sg==1 else pi+.09+.05*cos(v*.08),.003)for v in range(-108,73,3)],.0055,lip)
 # operculum curves and the jaw subtlely define the salmon's head profile.
 tube('Gill cover',[surface(.66+.10*(1-copy**2),(.99-copy*1.65)if sg==1 else pi-(.99-copy*1.65),.006)for copy in [z/18 for z in range(19)]],.0085,lip)
 vv=[] 
 for k in range(14):
  u=.89+.325*k/13;a=-.23+.10*k/13;vv.append(surface(u,a if sg==1 else pi-a,.007))
 tube('Jaw line',vv,.008,lip)
 sy=section(.91)[0];ball('Eye gold rim',(X0+.91,sg*(sy+.004),Z+.086),(.065,.024,.062),eye)
 ball('Eye pupil',(X0+.918,sg*(sy+.022),Z+.090),(.045,.019,.044),pupil)
 ball('Wet glint',(X0+.93,sg*(sy+.039),Z+.105),(.010,.004,.010),cream)
def tf(t):return tuple((X0+t[0],t[1],Z+t[2]))
def make_fin(n,orig,edge):
 vs=[tf(orig)]+[tf(o)for o in edge];fs=[(0,j,j+1)for j in range(1,len(vs)-1)];o=mesh(n,vs,fs,fin)
 for p in edge[::2]:tube('Fin ray',[tf(orig),tf(p)],.0048,finray)
make_fin('Forked dorsal caudal fin',(-1.16,0,0),[(-1.27,0,.11),(-1.58,0,.31),(-1.68,0,.33),(-1.60,0,.19),(-1.48,0,.035),(-1.43,0,-.01),(-1.54,0,-.17),(-1.66,0,-.29),(-1.57,0,-.30),(-1.29,0,-.13)])
make_fin('Dorsal fin',(-.15,0,.30),[(.08,0,.36),(-.12,0,.60),(-.23,0,.64),(-.29,0,.55),(-.37,0,.48),(-.49,0,.36),(-.51,0,.30)])
make_fin('Adipose fin',(-.88,0,.20),[(-.78,0,.22),(-.86,0,.31),(-.93,0,.33),(-1.00,0,.24),(-1.04,0,.20)])
for sg in [-1,1]:
 make_fin('Pectoral fin',(.56,.165*sg,-.11),[(.51,.207*sg,-.11),(.38,.25*sg,-.14),(.18,.35*sg,-.22),(.15,.33*sg,-.27),(.36,.245*sg,-.24),(.51,.195*sg,-.21)])
 make_fin('Pelvic fin',(-.26,.125*sg,-.23),[(-.29,.14*sg,-.24),(-.45,.21*sg,-.27),(-.52,.22*sg,-.32),(-.36,.16*sg,-.31)])
def project(p):
 bpy.context.view_layer.update();v=world_to_camera_view(s,cam,Vector(p));return [round(v.x*720,2),round((1-v.y)*1280,2)]
A=project((0,0,0));B=project((1,0,0));data={'translation':[round(B[i]-A[i],3)for i in [0,1]],'scan_beam_center':project((.65,0,1.70)),'bore_top':project((.60,0,3.80)),'fish_head':project((X0+1.10,-.13,1.67)),'scanner_callout':project((1.52,-1.08,2.71))}
(D/'model.json').write_text(json.dumps(data))
for key,enabled,trans in [('base',['base'],False),('fish',['fish'],True),('front',['front'],True)]:
 if os.getenv('SALMON_RENDER_ONLY') and os.environ['SALMON_RENDER_ONLY']!=key:continue
 for g,obs in groups.items():
  for ob in obs:ob.hide_render=g not in enabled
 s.render.film_transparent=trans;s.render.image_settings.file_format='PNG' if trans else 'JPEG';s.render.image_settings.color_mode='RGBA' if trans else 'RGB'
 if not trans:s.render.image_settings.quality=94
 s.render.filepath=str(D/(key+('.png'if trans else '.jpg')));bpy.ops.render.render(write_still=True)
