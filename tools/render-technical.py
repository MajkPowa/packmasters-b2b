"""Blender metric reference necks with explicitly approximate bottle bodies.
Known dimensions are *only* the published ISBT voluntary standard dimensions.
No manufacturer drawing exists in supplied files. Do not use for tooling, pressure,
clearance, closure fit, certification or manufacturing.
"""
from pathlib import Path
import bpy,math,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'technical-data.json').read_text(encoding='utf-8'))
out=root/'assets'/'technical';out.mkdir(exist_ok=True)
models=root/'assets'/'models';renders=root/'assets'/'renders'
mm=.001
palette={'white':(.89,.91,.92,1),'clear':(.90,.96,.99,1),'natural':(.88,.91,.92,1),'black':(.035,.05,.055,1)}
def material(name,c,trans=0):
 m=bpy.data.materials.new(name);m.diffuse_color=c;m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=.26 if not trans else .14;b.inputs['Transmission Weight'].default_value=trans;b.inputs['IOR'].default_value=1.45
 return m
def mesh(name,v,f,m):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 return o
def lathe(name,profile,m,closed,origin=(0,0,0),n=144):
 # Each profile row radius,z,center-x,y-scale. Input in mm; exported in meters.
 v=[];f=[]
 for row in profile:
  r,z,xs,ys=row
  for i in range(n):
   a=i*math.tau/n;v.append(((origin[0]+xs+r*math.cos(a))*mm,(origin[1]+r*ys*math.sin(a))*mm,(origin[2]+z)*mm))
 nr=len(profile)
 for j in range(nr if closed else nr-1):
  jj=(j+1)%nr
  for i in range(n):
   f.append((j*n+i,j*n+(i+1)%n,jj*n+(i+1)%n,jj*n+i))
 return mesh(name,v,f,m)
def clean_scene():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1;s.unit_settings.length_unit='MILLIMETERS'
 s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.resolution_x=600;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.film_transparent=True
 s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.80,.87,.90,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.60
 return s
def neck(spec,m,origin=(0,0,0)):
 E=spec['E']/2; T=spec['T']/2; I=spec['Imin']/2; H=spec['H']; P=spec['P']; A=spec['a']; S=spec['S']; turns=spec['turns']
 # E and T are mean nominal dimensions; I is drawn at the *minimum* bore.
 # H is depicted as isolated reference height; actual bottle shoulder intersection not guaranteed.
 shell=lathe('ISBT reference neck root and bore minimum',[(E,0,0,1),(E,H,0,1),(I,H,0,1),(I,0,0,1)],m,True,origin)
 shell['reference_diameter_E_mm']=spec['E'];shell['reference_minimum_bore_I_mm']=spec['Imin'];shell['reference_height_H_mm']=H
 shell['source_drawing']=spec['drawing'];shell['manufacturer_conformance']='Not verified'
 # L-style reference sweep, flank contour approximated. The source specifies full-depth turns and pitch,
 # and optional bead/chamfer; no bead is added, actual KUMO L/M style unknown.
 # Max radius exactly T/2. Use softened trapezoidal cross-section as a visual surrogate.
 rootR=E-.05;depth=T-E
 outline=[(rootR,-A/2),(E+.20*depth,-A*.43),(E+.77*depth,-A*.26),(T,-A*.10),(T,A*.10),(E+.77*depth,A*.26),(E+.20*depth,A*.43),(rootR,A/2)]
 z0=H-S-A/2; n=round(turns*180);v=[];f=[];k=len(outline)
 for j in range(n+1):
  theta=-math.tau*turns*j/n
  z=z0-P*turns*j/n
  for r,dz in outline:v.append(((origin[0]+r*math.cos(theta))*mm,(origin[1]+r*math.sin(theta))*mm,(origin[2]+z+dz)*mm))
 for j in range(n):
  for i in range(k):f.append((j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i))
 f.extend([tuple(reversed(range(k))),tuple(n*k+i for i in range(k))])
 thread=mesh('ISBT reference helix – L-style visual flank',v,f,m)
 thread['source_drawing']=spec['drawing'];thread['nominal_T_mm']=spec['T'];thread['pitch_mm']=P;thread['full_turns']=turns;thread['thread_flank']='Illustrative, actual L/M style and radii unconfirmed';thread['manufacturer_conformance']='Not verified'
 # Verify metric geometry using mesh coordinates, not data labels.
 def radii(o):return [math.hypot(v.co.x-origin[0]*mm,v.co.y-origin[1]*mm)/mm for v in o.data.vertices]
 r=radii(shell);tr=radii(thread);zz=[v.co.z/mm for v in shell.data.vertices]
 # Pitch measured along corresponding points one revolution apart; 180 segments/turn.
 pitch_mesh=abs(thread.data.vertices[180*k].co.z-thread.data.vertices[0].co.z)/mm
 actual=dict(T=2*max(tr),E=2*max(r),Imin=2*min(r),H=max(zz)-min(zz),P=pitch_mesh)
 for key in actual:assert abs(actual[key]-spec[key]) < .01,(spec['id'],key,actual[key],spec[key])
 return [shell,thread],actual
def approximate_body(p,spec,m):
 # Aesthetic body profile in metric units; estimated from nominal volume alone, not a technical measurement.
 # Do not expose guessed sizes on the website. Shape inspired by catalogue photographs.
 kind=p['kind']; ml=p['volume'] or 500
 ratio=4.7 if ml<=300 else 5.2
 if kind in ('Larisa','Dávkovací'):ratio=4.3
 if kind=='A2C':ratio=3.5
 sy=.76 if kind in ('Larisa','Beata','Dávkovací') else 1.0
 r=(ml*1000/(math.pi*ratio*.82*sy))**(1/3);h=ratio*r
 neckrad=spec['E']/2
 r=max(r,neckrad*1.16)
 shift=-r*.13 if kind=='Larisa' else 0
 # shoulders are approximations; circular interface blends from broad body.
 prof=[(r*.84,0,0,sy),(r*.95,h*.015,0,sy),(r,h*.045,0,sy),(r,h*.15,0,sy),(r,h*.68,0,sy),(r*.99,h*.77,0,sy),(r*.96,h*.82,shift*.12,sy),(r*.85,h*.875,shift*.35,sy+(1-sy)*.35),(max(neckrad,r*.59),h*.925,shift*.65,sy+(1-sy)*.65),(neckrad,h,shift,1)]
 if kind=='Oxon':
  prof=[(r*.84,0,0,1),(r,h*.045,0,1),(r,h*.48,0,1),(r*.965,h*.58,0,1),(r*.98,h*.68,0,1)]+prof[6:]
 if kind=='A2C':
  prof=[(r*.84,0,0,1),(r*.98,h*.04,0,1),(r,h*.12,0,1),(r,h*.67,0,1),(r*.98,h*.80,0,1),(r*.9,h*.92,0,1),(neckrad,h,0,1)]
 # Decorative inner geometry is only a visualization, never a wall thickness/or actual capacity.
 wall=max(.5,r*.022)
 outer=[(0,0,0,1)]+prof
 inner=list(reversed([(max(.02,R-wall),max(wall,Z),X,Y) for R,Z,X,Y in prof[:-1]]))
 inner=[(spec['Imin']/2,h,shift,1)]+inner+[(0,wall,0,1)]
 body=lathe('Bottle body – illustrative, no dimensional verification',outer+inner,m,True)
 body['status']='Approximate illustrative body only';body['nominal_capacity_ml']=ml;body['capacity_note']='Input label capacity, not a mesh capacity measurement'
 return body,(shift,0,h)
def stage_and_export(s,name,objs,actual,source,reference=False):
 # Camera and environment are scaled to scene length, not the model itself.
 points=[o.matrix_world @ Vector(v) for o in objs for v in o.bound_box];mn=Vector([min(v[i] for v in points) for i in range(3)]);mx=Vector([max(v[i] for v in points) for i in range(3)]);center=(mn+mx)/2;size=max(mx-mn)
 def light(rel,size_rel,power):
  bpy.ops.object.light_add(type='AREA',location=center+Vector(rel)*size);o=bpy.context.object;o.data.energy=power*size**2;o.data.shape='DISK';o.data.size=size*size_rel;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
 light((1.3,-2.7,2.2),2.0,200);light((-2.0,-1.0,1.2),1.7,130);light((.5,2.1,2.3),1.4,290)
 bpy.ops.object.camera_add(location=center+Vector((2.5,-4.3,1.8))*size);c=bpy.context.object;c.rotation_euler=(center-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=size*1.35;c.data.clip_start=.00005;c.data.clip_end=100;s.camera=c
 s['verification_scope']='Published ISBT mean reference geometry only; actual supplier conformance and complete product geometry not verified';s['source_drawing']=source['drawing'];s['source_url']=source['source'];s['verification_T_E_I_H_P_mm']=json.dumps({k:round(v,5) for k,v in actual.items()})
 s.render.filepath=str(renders/(name+'.png'));bpy.ops.render.render(write_still=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 bpy.ops.export_scene.gltf(filepath=str(models/(name+'.glb')),export_format='GLB',use_selection=True,export_extras=True)
 s.render.filepath='//../renders/'+name+'.png'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),compress=True)
def main():
 checks=[]
 for _,spec in data['standards'].items():
  s=clean_scene();m=material('Mint reference (not a supplier material)',(.17,.75,.49,1));objs,actual=neck(spec,m)
  name='reference-'+spec['id'];stage_and_export(s,name,objs,actual,spec,True);checks.append(dict(name=name,standard=spec['id'],measured_mm={k:round(v,5) for k,v in actual.items()},source=spec['source'],scope='reference neck geometry only'))
  print('VERIFIED',name,actual,flush=True)
 for job in data['geometryJobs']:
  p=job['product'];spec=data['standards'][job['standard']];s=clean_scene();c=palette.get(p['color'],palette['white']);trans=.9 if p['color']=='clear' else .4 if p['color']=='natural' else 0
  m=material('Illustrative '+p['color'],c,trans);b,origin=approximate_body(p,spec,m);n,actual=neck(spec,m,origin)
  name=job['geometry'];stage_and_export(s,name,[b]+n,actual,spec);checks.append(dict(name=name,standard=spec['id'],measured_mm={k:round(v,5) for k,v in actual.items()},source=spec['source'],scope='reference neck geometry verified; illustrative body'))
  print('VERIFIED',name,actual,flush=True)
 (out/'metric-verification.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
 print('DONE',len(checks),flush=True)

if __name__=="__main__":main()
