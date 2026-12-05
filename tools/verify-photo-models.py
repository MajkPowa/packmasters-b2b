from pathlib import Path
import json,struct,math
root=Path(__file__).resolve().parents[1]
photo=json.loads((root/'photo-data.json').read_text(encoding='utf-8'))
tech=json.loads((root/'technical-data.json').read_text(encoding='utf-8'))
audit=json.loads((root/'assets'/'technical'/'photo-verification.json').read_text(encoding='utf-8'))
assert len(photo['profiles'])==46 and len(photo['products'])==102 and len(photo['jobs'])==101
assert len(audit)==101 and len({x['name'] for x in audit})==101
assert sum(bool(x['standard']) for x in audit)==26
assert all(x['photo'].startswith('https://cdn.myshoptet.com/') and x['source'].startswith('https://eshop.kumopack.cz/') for x in audit)
assert all(x['geometry'] in {y['name'] for y in audit} for x in photo['products'].values())
standard={s['id']:s for s in tech['standards'].values()}
refs={r['id']:r for r in photo['profiles']}
metrics=[]
for c in audit:
 name=c['name'];r=refs[c['reference']]
 b=(root/'assets'/'models'/(name+'.glb')).read_bytes()
 assert b[:4]==b'glTF' and struct.unpack('<I',b[8:12])[0]==len(b)
 length=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+length])
 assert g.get('nodes') and g.get('meshes')
 assert (root/'assets'/'renders'/(name+'.png')).read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
 assert (root/'assets'/'technical'/(name+'.blend')).stat().st_size>1000
 def points_for(node):
  prim=g['meshes'][node['mesh']]['primitives'][0];a=g['accessors'][prim['attributes']['POSITION']];v=g['bufferViews'][a['bufferView']]
  assert a['componentType']==5126 and a['type']=='VEC3'
  off=20+length+8+v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',12)
  return [struct.unpack_from('<fff',b,off+i*stride) for i in range(a['count'])]
 if c['standard']:
  st=standard[c['standard']]
  shell=points_for(next(n for n in g['nodes'] if 'reference_diameter_E_mm' in n.get('extras',{})))
  helix=points_for(next(n for n in g['nodes'] if 'nominal_T_mm' in n.get('extras',{})))
  cx=(max(x for x,y,z in shell)+min(x for x,y,z in shell))/2;cz=(max(z for x,y,z in shell)+min(z for x,y,z in shell))/2
  radii=lambda p:[math.hypot(x-cx,z-cz)*1000 for x,y,z in p]
  rr=radii(shell);hr=radii(helix)
  meas={'E':2*max(rr),'Imin':2*min(rr),'T':2*max(hr),'H':1000*(max(y for x,y,z in shell)-min(y for x,y,z in shell))}
  assert all(abs(v-st[k])<.01 for k,v in meas.items()),(name,meas)
  heights=sorted(set(round(y*1000,4) for x,y,z in helix if abs(z-cz)<1e-7 and abs((x-cx)*1000-st['T']/2)<.01))
  assert any(abs(abs(a-b)-st['P'])<.02 for a in heights for b in heights),(name,'P')
 # Check image-derived silhouette dimensions in actual exported body, for body-only models.
 # Perspective/canisters/manual components and standard neck replacements are not comparable full silhouette.
 if not c['standard'] and r['method'] in ('lathe','jar loft','asymmetric loft'):
  node=next(n for n in g['nodes'] if n.get('name','').startswith('Photo traced body profile'))
  mesh=points_for(node);width=max(x for x,y,z in mesh)-min(x for x,y,z in mesh);height=max(y for x,y,z in mesh)-min(y for x,y,z in mesh)
  ratio=width/height;error=abs(ratio-r['projectedRatio'])/r['projectedRatio']
  assert error<.08,(name,ratio,r['projectedRatio'],error)
  metrics.append((name,error))
print('PASS',len(audit),'photo GLB/PNG/BLEND; 26 actual exported standard interfaces; ',len(metrics),'body profile ratio checks; worst relative silhouette ratio error',round(max(x[1] for x in metrics)*100,3),'%')
