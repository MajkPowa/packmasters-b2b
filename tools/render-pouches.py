import bpy, math, json
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
rows=json.loads((root/'pouches.json').read_text(encoding='utf-8'))
colors={'white':(.87,.88,.87,1),'mint':(.15,.76,.52,1),'black':(.025,.031,.029,1)}
def mat(name,c,rough=.42):
 m=bpy.data.materials.new(name);m.diffuse_color=c;m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=rough;bs.inputs['IOR'].default_value=1.46
 return m
def mesh(n,v,f,m,smooth=True):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 for p in me.polygons:p.use_smooth=smooth
 return o
def curve(n,points,rad,m):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=rad;c.bevel_resolution=2;s=c.splines.new('POLY');s.points.add(len(points)-1)
 for p,co in zip(s.points,points):p.co=(*co,1)
 o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.data.materials.append(m);return o
def cube(n,loc,dim,m,bevel=.012):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);b=o.modifiers.new('Soft seal corners','BEVEL');b.width=bevel;b.segments=4;o.modifiers.new('Normals','WEIGHTED_NORMAL');return o
def cyl(n,loc,r,h,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=h,location=loc);o=bpy.context.object;o.name=n;o.data.materials.append(m);b=o.modifiers.new('Soft cap edge','BEVEL');b.width=.013;b.segments=3
 for p in o.data.polygons:p.use_smooth=True
 return o
def setup():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.resolution_x=600;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.film_transparent=True;s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.88,.90,.89,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
 def light(pos,size,power):
  bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
 light((2,-4,4),4,450);light((-3,-1,2),3,260);light((.5,3,3.8),3,650)
 return s
def build(p):
 w,h,d,c=[p['visual'][k] for k in ('w','h','d','color')];kind=p['kind'];body=mat('Illustrative flexible laminate',colors[c]);seal=mat('Sealed edges',tuple(x*.86 for x in colors[c][:3])+(1,),.52);cap=mat('Illustrative closure',(.052,.064,.061,1),.33)
 nx=42;nz=50
 # The pouch has closed front/back skins, tapered shoulders, bottom gusset and sealed perimeter.
 def point(i,j,sign):
  u=-1+2*i/nx;t=j/nz; side=abs(u); zw=t*h
  width=w*(.94+.06*math.sin(math.pi*t))
  if kind in ('bag','box'):width=w*(.96+.04*math.sin(math.pi*t))
  x=u*width/2
  end=max(0, math.sin(math.pi*t))**.42
  edge=max(0,1-side**4)**.52
  gus=.56+.44*math.sin(math.pi*t)
  if kind in ('bag','box'):edge=.27+.73*edge;gus=.90+.10*math.sin(math.pi*t)
  # subtle material tension and creases away from the seams
  wrinkle=.014*d*math.sin(17*u+7*t)*math.sin(math.pi*t)**3*(1-side)
  y=sign*(.012+d/2*end*edge*gus+wrinkle)
  if kind in ('box','bag') and t<.12:y=sign*(.012+d/2*edge*(.7+.3*t/.12))
  return (x,y,zw)
 v=[];f=[];stride=nx+1;layer=(nx+1)*(nz+1)
 for sign in (-1,1):v += [point(i,j,sign) for j in range(nz+1) for i in range(nx+1)]
 for l in range(2):
  off=l*layer
  for j in range(nz):
   for i in range(nx):
    k=off+j*stride+i;quad=(k,k+1,k+stride+1,k+stride);f.append(quad if l else tuple(reversed(quad)))
 for i in range(nx):
  f.append((i,i+layer,i+layer+1,i+1));k=nz*stride+i;f.append((k,k+1,k+layer+1,k+layer))
 for j in range(nz):
  k=j*stride;f.append((k,k+stride,k+stride+layer,k+layer))
  k=j*stride+nx;f.append((k,k+layer,k+stride+layer,k+stride))
 o=mesh('Pouch film / conceptual shell',v,f,body)
 # Weld fins; zipper line, and bottom fold lines.
 for sign in (-1,1):
  for i in (0,nx):
   curve('Side seal',[(point(i,j,sign)[0],point(i,j,sign)[1],point(i,j,sign)[2]) for j in range(nz+1)],.010*w,seal)
  for t in (.945,.96,.90):
   j=round(t*nz);pts=[point(i,j,sign) for i in range(2,nx-1)];curve('Seal / closure detail',[(x,y+sign*.004,z) for x,y,z in pts],.006*w,seal)
  j=5 if kind in ('stand','spout') else 4;curve('Gusset fold',[(x,y+sign*.004,z) for x,y,z in [point(i,j,sign) for i in range(1,nx)]],.004*w,seal)
 cube('Top weld',(0,0,h-.019),(w*.94,.045,.035),seal,.009)
 if kind in ('box','bag'):
  cube('Bottom footprint',(0,0,.02),(w*.90,d*.78,.04),seal,.02)
  for x in (-w*.36,w*.36):
   curve('Gusset construction fold',[(x,-d*.32,.08),(x,-d*.44,h*.28),(x,-d*.43,h*.74),(x,0,h*.96)],.006*w,seal)
 if kind=='spout':
  x=w*.23;cyl('Spout flange',(x,0,h+.015),.095,.065,cap);cyl('Closure cap',(x,0,h+.095),.082,.13,cap)
  for k in range(24):
   a=k*math.tau/24;curve('Ribbed cap',[(x+.083*math.cos(a),.083*math.sin(a),h+.052),(x+.083*math.cos(a),.083*math.sin(a),h+.14)],.003,seal)
 return [o for o in bpy.context.scene.objects if o.type in ('MESH','CURVE')]
for p in rows:
 s=setup();objs=build(p)
 for o in list(objs):
  if o.type=='CURVE':
   bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH')
 objs=[o for o in s.objects if o.type=='MESH']
 h=p['visual']['h'];center=Vector((0,0,h*.51));bpy.ops.object.camera_add(location=center+Vector((3.3,-7,2.1)));c=bpy.context.object;c.rotation_euler=(center-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=h*1.27;s.camera=c
 s.render.filepath=str(root/'assets'/'renders'/(p['model']+'.png'));bpy.ops.render.render(write_still=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(root/'assets'/'models'/(p['model']+'.glb')),export_format='GLB',use_selection=True)
 print('DONE',p['model'],flush=True)
