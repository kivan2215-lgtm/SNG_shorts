"""A sculptor's rendering in folded, linen-fibre paper. Not a replica of the ceremony award."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from math import sin,cos,pi
P=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=14;s.cycles.max_bounces=3;s.cycles.use_denoising=False;s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=1
s.world.color=(.19,.19,.23)
def srgb(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in a)+(1,)
def mat(name,h,r=.45,m=0,grain=False):
 z=bpy.data.materials.new(name);z.use_nodes=True;b=z.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=srgb(h);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
 if grain:
  n=z.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=135;n.inputs['Detail'].default_value=1.6
  q=z.node_tree.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=.18;q.inputs['Distance'].default_value=.012;z.node_tree.links.new(n.outputs['Fac'],q.inputs['Height']);z.node_tree.links.new(q.outputs['Normal'],b.inputs['Normal'])
 return z
black=mat('Gunmetal','3e4047',.25,.45);velvet=mat('Indigo velvet','4d4156',.96);plum=mat('Curtain folds','473040',.91);brass=mat('Antiqued brass','bb9966',.30,.58);darkwood=mat('Walnut stained plinth','654737',.41);parch=mat('Archival cotton rag','ecdbb5',.89,0,True)
papers=[mat('Fold '+str(i),h,.66,0,True)for i,h in enumerate(['e9d39a','c5af74','e8b989','edddae','daa992','b88778','dfc9a7','d9b579','e2d4aa'])]
def box(n,p,dim,m,bevel):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n
 for v in o.data.vertices:v.co.x*=dim[0];v.co.y*=dim[1];v.co.z*=dim[2]
 o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('hand-finished edges','BEVEL');b.width=bevel;b.segments=3;o.modifiers.new('normals','WEIGHTED_NORMAL')
 return o
def cylinder(name,x,y,z,r,h,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=h,location=(x,y,z));o=bpy.context.object;o.name=name;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def light(n,p,t,energy,h,size):
 bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.name=n;o.data.energy=energy;o.data.color=h;o.data.size=size;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(2.7,-12,4.5));cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=7.45;cam.rotation_euler=(Vector((0,0,1.80))-cam.location).to_track_quat('-Z','Y').to_euler()
light('Window',(-3,-4,6),(0,0,1.4),550,(1,.84,.63),3.1);light('Rim',(1.5,2.0,5),(0,0,1.8),380,(1,.67,.46),2.2);light('Bounce',(3,-2,3),(0,0,2),230,(.64,.83,1),4)
box('Velvet table',(0,0,-.11),(15,13,.22),velvet,.01)
vs=[];fs=[]
for i in range(161):
 x=-9+i*.1125
 for j in range(2):
  vs.append((x,2.75+.27*cos(x*4.8+j*.18)+.028*cos(x*23),j*8))
for i in range(160):fs.append((2*i,2*i+1,2*i+3,2*i+2))
me=bpy.data.meshes.new('Theatre drape');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('Theatrical curtain',me);s.collection.objects.link(o);me.materials.append(plum)
for f in me.polygons:f.use_smooth=True
box('Walnut base',(0,0,.215),(3.42,1.29,.43),darkwood,.094);box('Brass inlay',(0,0,.41),(3.21,1.12,.042),brass,.022);box('Brass plaque bezel',(0,-.635,.225),(2.99,.074,.286),brass,.030)
box('Award inscription',(0,-.677,.225),(2.88,.035,.230),parch,.014)
cylinder('Lower bronze ferrule',0,0,.58,.35,.28,brass);cylinder('Black pedestal stalk',0,0,.96,.157,.52,black);cylinder('Top bronze ferrule',0,0,1.19,.222,.16,brass)
# Origami sculpture + angular triangular folds. Outer contour tapers and splits at the forked tail.
profile=[(-1.16,-.08),(-1.65,.49),(-1.66,.09),(-1.51,-.13),(-1.68,-.54),(-1.24,-.37),(-.98,-.19),(-.57,-.47),(-.19,-.54),(.09,-.76),(.22,-.47),(.66,-.33),(1.09,-.17),(1.48,.09),(1.28,.28),(.87,.36),(.40,.44),(.15,.48),(-.12,.85),(-.33,.86),(-.45,.48),(-.83,.37),(-1.14,.18)]
verts=[(x,0,2.02+z)for x,z in profile];n=len(verts);front=[];back=[]
for ii,(x,y,z) in enumerate([(-1.20,-.080,-.1),(-.50,-.255,.085),(.27,-.39,.09),(.92,-.21,.04)]):
 front.append(len(verts));verts.append((x,y,2.02+z));back.append(len(verts));verts.append((x,-y*.82,2.02+z))
faces=[];midx=[]
for sg,sp in [(1,front),(-1,back)]:
 sectors=[[0,1,2,3,4,5,6,22],[6,7,8,19,20,21,22],[8,9,10,11,16,17,18,19],[11,12,13,14,15,16]]
 for ii,idx in enumerate(sectors):
  for a,b in zip(idx,idx[1:]+idx[:1]):faces.append((sp[ii],a,b)if sg==1 else(sp[ii],b,a));midx.append((a*13+ii*3+(2 if sg<0 else 0))%len(papers))
 for ii,uv in enumerate([(6,22),(8,19),(11,16)]):
  for j in uv:faces.append((sp[ii],sp[ii+1],j));midx.append((ii*3+j)%len(papers))
me=bpy.data.meshes.new('Hand-folded fish');me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new('Paper fish',me);s.collection.objects.link(o)
for m in papers:me.materials.append(m)
for f,j in zip(me.polygons,midx):f.material_index=j
# Observably paper, including an edge flap and the small triangular score for the eye.
me=bpy.data.meshes.new('Inked eye');me.from_pydata([(1.03,-.192,2.14),(1.11,-.164,2.145),(1.075,-.182,2.065)],[],[(0,1,2)]);e=bpy.data.objects.new('Folded eye',me);s.collection.objects.link(e);me.materials.append(black)
# Asymmetric handmade card below the object with enough area for both localized lines.
box('Prize citation card',(.015,-.85,.061),(3.80,1.14,.075),parch,.035)
def screen(p):
 bpy.context.view_layer.update();v=world_to_camera_view(s,cam,Vector(p));return [v.x*720,(1-v.y)*1280]
(P/'award_coords.json').write_text(json.dumps({'inscr':screen((0,-.704,.23)), 'fish':screen((0,-.2,2.05)),'base':screen((0,-.6,.43))}))
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95;s.render.filepath=str(P/'award.jpg');bpy.ops.render.render(write_still=True)
