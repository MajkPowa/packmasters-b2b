import bpy,math,json,sys,os,time
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
items=json.loads((root/'public-data.json').read_text(encoding='utf-8'))
palette={'white':(.89,.91,.92,1),'clear':(.71,.82,.88,1),'natural':(.80,.85,.86,1),'black':(.045,.06,.07,1),'blue':(.025,.21,.68,1),'yellow':(.99,.76,.035,1),'red':(.68,.045,.035,1),'green':(.10,.55,.24,1),'teal':(.025,.57,.61,1),'purple':(.35,.13,.56,1),'bluewhite':(.86,.88,.90,1),'redwhite':(.86,.88,.90,1),'yellowwhite':(.91,.86,.58,1),'blacknatural':(.29,.32,.34,1)}
def material(c):
 m=bpy.data.materials.new('Packaging');m.diffuse_color=c;m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=.20 if c[0]>.65 else .25;bs.inputs['IOR'].default_value=1.45
 # transparent, natural HDPE approximated in optical render; white is white
 if c==palette['clear']:bs.inputs['Transmission Weight'].default_value=.92;bs.inputs['Roughness'].default_value=.12;bs.inputs['Base Color'].default_value=(.94,.97,.99,1)
 elif c==palette['natural']:bs.inputs['Transmission Weight'].default_value=.45;bs.inputs['Roughness'].default_value=.27;bs.inputs['Base Color'].default_value=(.94,.96,.96,1)
 return m
def assign(o,m):
 o.data.materials.clear();o.data.materials.append(m);return o
def smooth(o):
 for p in o.data.polygons:p.use_smooth=True
 return o
def mesh(name,verts,faces,m):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return smooth(assign(o,m))
def lathe(profile,m,yscale=1,shift=0,powr=1,ridges=0):
 v=[];f=[];n=96
 for j,(r,z) in enumerate(profile):
  for i in range(n):
   a=i*2*math.pi/n; rr=r*(1+(0.017*math.cos(a*ridges) if ridges else 0));x=math.copysign(abs(math.cos(a))**powr,math.cos(a))*rr+shift*z*z;y=math.copysign(abs(math.sin(a))**powr,math.sin(a))*rr*yscale
   v.append((x,y,z))
 for j in range(len(profile)-1):
  for i in range(n):
   k=j*n+i;l=j*n+(i+1)%n;f.append((k,l,l+n,k+n))
 return mesh('profile',v,f,m)
def solid(profile,m,yscale=1,shift=0,powr=1,ridges=0):
 return lathe([(0,profile[0][1])]+profile+[(0,profile[-1][1])],m,yscale,shift,powr,ridges)
def hollow(profile,m,yscale=1,shift=0,powr=1):
 return lathe([(0,profile[0][1])]+profile+[(max(.001,r-.014),z) for r,z in reversed(profile)]+[(0,profile[0][1]+.014)],m,yscale,shift,powr)
def cyl(r,d,xyz,m,rot=(0,0,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=xyz,rotation=rot);o=bpy.context.object;assign(o,m);bev=o.modifiers.new('edge','BEVEL');bev.width=min(.025,d*.13);bev.segments=3;return smooth(o)
def cube(xyz,scale,m,bevel=.05):
 bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);assign(o,m);b=o.modifiers.new('rounded','BEVEL');b.width=bevel;b.segments=5; o.modifiers.new('normals','WEIGHTED_NORMAL');return o
def curve(pts,r,m,cyclic=False):
 c=bpy.data.curves.new('profile','CURVE');c.dimensions='3D';c.resolution_u=16;c.bevel_depth=r;c.bevel_resolution=4
 s=c.splines.new('POLY');s.points.add(len(pts)-1)
 for p,co in zip(s.points,pts):p.co=(*co,1)
 s.use_cyclic_u=cyclic;o=bpy.data.objects.new('details',c);bpy.context.collection.objects.link(o);return assign(o,m)
def ring(r,z,m,offset=0):
 pts=[(offset+r*math.cos(i*math.tau/96),r*math.sin(i*math.tau/96),z) for i in range(96)];curve(pts,.009,m,True)
def thread(r,z,m,offset=0):
 for i in range(3):ring(r,z+.029*i,m,offset)
def build(p):
 m=material(palette[p['color']]);accent=material(palette.get('blue' if p['color']=='bluewhite' else 'red' if p['color']=='redwhite' else 'yellow' if p['color']=='yellowwhite' else p['color']));kind=p['kind'];cat=p['category'];vol=p['volume'] or 500
 if cat=='Lahve':
  h=1.75; r=.36 if vol<300 else .39 if vol<1000 else .42;neck=.13; shift=0; y=1;powr=1
  if kind in ['Styx','PET'] and vol>=3000:
   r=.54;h=1.65;neck=.15
   base=[(.38,.03),(r,.09),(r,.15)]
   for i in range(12):z=.18+i*.085;base.extend([(r-.025,z),(r,z+.025),(r,z+.048),(r-.025,z+.07)])
   base += [(r,1.28),(.48,1.40),(.37,1.51),(.19,1.66),(neck,1.70),(neck,1.85)]
  elif kind=='Proteus':
   r=.53;h=1.65;neck=.15;y=.67;powr=.7
   base=[(.42,.03),(.53,.09),(.53,1.14),(.49,1.30),(.37,1.49),(.20,1.60),(neck,1.65),(neck,1.80)]
   curve([(.36,0,1.35),(.57,0,1.22),(.57,0,.70),(.43,0,.64)],.10,m)
  elif kind in ['Miranda','Efekt','Larisa']:
   shift=.085 if kind in ['Miranda','Efekt'] else -.065;y=.68;powr=.7;r=.38;neck=.12
   base=[(.29,.03),(r,.08),(r,.14),(r,.95),(.35,1.12),(.26,1.28),(.17,1.43),(.16,1.58),(neck,1.63),(neck,1.78)]
  elif kind=='Juliet':
   r=.35;neck=.1
   base=[(.26,.03),(.34,.10),(.34,.19)]
   for i in range(9):z=.20+i*.072;base.extend([(.32,z),(.35,z+.024),(.35,z+.048),(.32,z+.07)])
   base +=[(.35,.9),(.28,1.04),(.26,1.13),(.36,1.27),(.39,1.40),(.33,1.55),(.17,1.65),(neck,1.71),(neck,1.84)]
  elif kind=='Telesto':
   neck=.14;r=.34 if vol<500 else .37
   base=[(.26,.03),(r,.08),(r,.15),(r,.75),(r-.018,.78),(r,.81),(r,1.12),(.33,1.29),(.24,1.47),(neck,1.59),(neck,1.76)]
  elif kind=='Oxon':
   base=[(.32,.03),(.37,.075),(.37,.71),(.35,.78),(.30,.86),(.35,.96),(.39,1),(.39,1.32),(.28,1.45),(neck,1.54),(neck,1.76)]
  elif kind=='Dávkovací':
   y=.7;powr=.65
   base=[(.31,.03),(.42,.07),(.42,1.15),(.40,1.25),(.32,1.40),(neck,1.48),(neck,1.76)]
  else:
   if kind=='Beata':y=.85;powr=.62
   h=1.48 if vol<=100 else 1.68 if vol<=300 else 1.85
   base=[(r-.05,.025),(r,.08),(r,.15),(r,h-.43),(r-.025,h-.33),(r-.10,h-.23),(neck,h-.16),(neck,h)]
  hollow(base,m,y,shift,powr)
  top=base[-1][1];thread(neck+.004,top-.12,m,shift*(top-.06)**2)
 elif cat=='Kanystry':
  w=.56;d=.65
  hollow([(.43,.03),(.55,.09),(.55,1.07),(.51,1.18),(.37,1.36),(.20,1.43),(.14,1.51),(.14,1.67)],m,.76,-.12,.54)
  thread(.15,1.55,m,-.12*1.62**2)
  curve([(.07,0,1.30),(.10,0,1.63),(.46,0,1.63),(.56,0,1.40),(.48,0,1.23)],.09,m)
 elif cat=='Dózy':
  h=.92 if vol==500 else 1.19 if vol==750 else 1.43;r=.57
  hollow([(.48,.025),(r,.07),(r,h-.15),(.61,h-.11),(.59,h-.07),(.53,h),(.53,h+.12)],m)
  thread(.54,h+.01,m)
 elif cat=='Příslušenství':
  curve([(.48*math.cos(i*math.tau/96),.48*math.sin(i*math.tau/96),.18) for i in range(96)],.075,m,True)
  curve([(-.39,-.23,.17),(-.55,-.75,.15),(.55,-.75,.15),(.39,-.23,.17)],.065,m)
 elif cat=='Pumpičky':
  cyl(.28,.27,(0,0,.89),m);cyl(.033,.82,(0,0,.45),m);cyl(.10,.22,(0,0,1.11),m);cube((.18,0,1.27),(.64,.24,.16),accent,.06)
 elif cat=='Rozprašovače':
  cyl(.25,.27,(0,0,.58),m);cyl(.028,.48,(0,0,.24),m)
  if kind=='Mist':
   cyl(.25,.43,(0,0,.91),m);cube((.15,0,1.05),(.27,.20,.18),accent,.06);cube((0,0,1.22),(.43,.43,.22),m,.06)
  else:
   cube((0,0,.98),(1.1,.40,.32),m,.12);cube((-.58,0,.98),(.21,.26,.26),accent,.03);curve([(-.36,0,.86),(-.44,0,.72),(-.57,0,.52),(-.65,0,.43)],.062,accent)
 else:
  r=.53
  if kind=='WC':
   profile=[(.51,.015),(r,.06),(r,.18),(.39,.2),(.39,.38),(.23,.4),(.17,.7),(.10,.71)]
  elif kind in ['Aplikátor','Nálevka']:
   profile=[(.5,.025),(r,.07),(r,.3),(.36,.33),(.19,.66),(.13,.73)]
  elif kind=='Dávkovací':
   profile=[(.45,.025),(r,.08),(r,.65),(.50,.70),(.46,.70)]
  elif kind in ['Bezpečnostní','Flip top','Disc top']:
   profile=[(.46,.02),(r,.07),(r,.40),(.50,.46)]
  else:profile=[(.47,.02),(r,.065),(r,.29),(.49,.34)]
  solid(profile,m,ridges=64 if 'hladký' not in p['title'] else 0)
  if kind=='Flip top':curve([(-.33,-.39,.40),(0,-.51,.40),(.33,-.39,.40)],.016,accent)
  if kind=='Disc top':cyl(.30,.045,(0,0,.46),accent)
  if kind=='Tethered':ring(.53,.08,m)
def setup():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True;s.display.shading.light='STUDIO';s.display.shading.studiolight_rotate_z=0.4;s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH';s.display.shading.curvature_ridge_factor=1.3;s.display.shading.curvature_valley_factor=1.1;s.display.shading.show_specular_highlight=True;s.display.shading.background_type='WORLD';s.world.color=(.90,.92,.91)
 s.render.resolution_x=480;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.film_transparent=True
 s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.75,.82,.90,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
 def light(pos,size,power):
  bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,.9))-o.location).to_track_quat('-Z','Y').to_euler()
 light((2,-4,4),3.0,450);light((-3,-1,2),2.5,300);light((.5,3,3.8),2,650)
 return s
def allmesh():
 for o in list(bpy.context.scene.objects):
  if o.type=='CURVE':
   bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 return objs
def render(p):
 s=setup();build(p);objs=allmesh();deps=bpy.context.evaluated_depsgraph_get()
 points=[o.matrix_world @ Vector(v) for o in objs for v in o.bound_box];mn=Vector([min(v[i] for v in points) for i in range(3)]);mx=Vector([max(v[i] for v in points) for i in range(3)]);center=(mn+mx)/2
 bpy.ops.object.camera_add(location=center+Vector((4,-7,3.1)));c=bpy.context.object;c.rotation_euler=(center-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=max(mx-mn)*1.35;s.camera=c;s.render.filepath=str(root/'assets'/'renders'/(p['model']+'.png'));bpy.ops.render.render(write_still=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 # export actual mesh as GLB for interactive view
 bpy.ops.export_scene.gltf(filepath=str(root/'assets'/'models'/(p['model']+'.glb')),export_format='GLB',use_selection=True)
 print('DONE',p['model'],flush=True)
seen=set()
for p in items:
 if p['model'] not in seen:
  seen.add(p['model'])
  
  render(p)
  if '--one' in sys.argv:break
