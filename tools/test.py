from pathlib import Path
import http.server, threading, json, re, sys, struct, math
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=sys.argv[1] if len(sys.argv)>1 else f'http://127.0.0.1:{srv.server_port}/'
p=json.loads((root/'public-data.json').read_text(encoding='utf-8'));flex=json.loads((root/'pouches.json').read_text(encoding='utf-8'))
assert len(p)==136 and len(flex)==12 and len(set(x['sku'] for x in p+flex))==148
assert all(x.get('concept') and not x['volume'] and not x['material'] and x['targetFill'] for x in flex)
assert not any('price' in k.lower() or 'cena' in k.lower() for x in p+flex for k in x)
assert all((root/'assets'/'renders'/(x['model']+'.png')).is_file() and (root/'assets'/'models'/(x['model']+'.glb')).is_file() for x in p+flex)
assert all((root/'assets'/'models'/(x['model']+'.glb')).read_bytes()[:4]==b'glTF' for x in flex)
tech=json.loads((root/'technical-data.json').read_text(encoding='utf-8'))
photo=json.loads((root/'photo-data.json').read_text(encoding='utf8'))['products']
preview_names={photo.get(x['sku'],{}).get('geometry') or tech['products'][x['sku']].get('geometry') or x['model'] for x in p+flex}
assert len(preview_names)==138 and all((root/'assets'/'previews'/(x+'.jpg')).read_bytes()[:2]==b'\xff\xd8' for x in preview_names)
assert len(list((root/'assets'/'previews'/'ai').glob('AI-*.png')))==4 and all(x.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n' for x in (root/'assets'/'previews'/'ai').glob('AI-*.png'))
flexshots=json.loads((root/'flex-packshots.json').read_text(encoding='utf8'))
assert set(flexshots)=={x['sku'] for x in flex} and len(flexshots)==12
assert all((root/'assets'/'previews'/'ai'/x['masterFile']).read_bytes()[:8]==b'\x89PNG\r\n\x1a\n' and (root/'assets'/'previews'/'ai'/x['file']).read_bytes()[8:12]==b'WEBP' and x['referenceUrls'] and x['concept'] for x in flexshots.values())
assert len(tech['products'])==148 and tech['pagesReviewed']==46 and tech['drawingsFound']==0
assert sum(t['status']=='partial' for t in tech['products'].values())==29
assert sum(t['status']=='illustrative' for t in tech['products'].values())==107
assert sum(t['sourceType']=='product' for t in tech['products'].values())==83
checks=json.loads((root/'assets'/'technical'/'metric-verification.json').read_text(encoding='utf-8'))
assert len(checks)==28 and len(set(c['name'] for c in checks))==28
for c in checks:
 st=next(v for v in tech['standards'].values() if v['id']==c['standard'])
 assert all(abs(x-st[k])<.01 for k,x in c['measured_mm'].items())
 path=root/'assets'/'models'/(c['name']+'.glb');b=path.read_bytes()
 assert b[:4]==b'glTF' and struct.unpack('<I',b[8:12])[0]==len(b)
 length=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+length])
 assert any(n.get('extras',{}).get('source_drawing')==st['drawing'] for n in g['nodes'])
 # Independently inspect the exported binary vertex coordinates, not only Blender's audit.
 def points_for(key):
  node=next(n for n in g['nodes'] if key in n.get('extras',{}))
  prim=g['meshes'][node['mesh']]['primitives'][0]
  ac=g['accessors'][prim['attributes']['POSITION']];view=g['bufferViews'][ac['bufferView']]
  assert ac['componentType']==5126 and ac['type']=='VEC3'
  off=20+length+8+view.get('byteOffset',0)+ac.get('byteOffset',0)
  stride=view.get('byteStride',12)
  return [struct.unpack_from('<fff',b,off+i*stride) for i in range(ac['count'])]
 shell=points_for('reference_diameter_E_mm');helix=points_for('nominal_T_mm')
 # glTF is Y-up, the Blender z-axis was transformed to Y.
 cx=(max(x for x,y,z in shell)+min(x for x,y,z in shell))/2
 cz=(max(z for x,y,z in shell)+min(z for x,y,z in shell))/2
 radii=lambda poly:[math.hypot(x-cx,z-cz)*1000 for x,y,z in poly]
 r=radii(shell);hr=radii(helix)
 meas={'E':2*max(r),'Imin':2*min(r),'T':2*max(hr),'H':1000*(max(y for x,y,z in shell)-min(y for x,y,z in shell))}
 assert all(abs(v-st[k])<.01 for k,v in meas.items()),(c['name'],meas)
 h=sorted(set(round(y*1000,4) for x,y,z in helix if abs(z-cz)<1e-7 and abs((x-cx)*1000-st['T']/2)<.01))
 assert any(abs(abs(a-b)-st['P'])<.02 for a in h for b in h),(c['name'],'GLB pitch',h)
 assert (root/'assets'/'renders'/(c['name']+'.png')).is_file()
 assert (root/'assets'/'technical'/(c['name']+'.blend')).is_file()
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for w,h in [(1440,900),(390,844),(320,720)]:
  page=b.new_page(viewport={'width':w,'height':h},accept_downloads=True)
  err=[];fails=[]
  page.on('pageerror',lambda e:err.append(str(e)));page.on('response',lambda r:fails.append((r.status,r.url)) if r.status>=400 else None)
  page.goto(url,wait_until='networkidle');page.screenshot(path=str(root.parent/('packmasters-redesign-'+str(w)+'.png')))
  assert page.locator('#result-count').inner_text().startswith('148'),page.locator('#result-count').inner_text()
  page.locator('#verification').select_option('photo');assert page.locator('#result-count').inner_text().startswith('102')
  page.locator('#verification').select_option('without-photo');assert page.locator('#result-count').inner_text().startswith('34')
  page.locator('#clear-filters').click()
  assert page.locator('#technika').count()==0 and page.locator('a[href="#technika"]').count()==0
  page.locator('#verification').select_option('partial');assert page.locator('#result-count').inner_text().startswith('29')
  page.locator('#clear-filters').click()
  assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), 'overflow'
  assert page.locator('meta[name=robots]').get_attribute('content')=='noindex,follow'
  if w==1440: assert page.locator('.hero').bounding_box()['height']>=h-110
  page.locator('.catalog-tabs [data-line=kumo]').click(); assert page.locator('#result-count').inner_text().startswith('136')
  page.locator('#category').select_option('Kanystry'); assert page.locator('#result-count').inner_text().startswith('6')
  page.locator('#clear-filters').click()
  for sku,filename in {'Z0001_I000_01':'AI-styx.png','Z0003_H160_02':'AI-oberon.png','P008_Y55_A00_02':'AI-triton.png'}.items():
   page.locator('#search').fill(sku);assert page.locator('.product-card').count()==1
   assert page.locator('.product-visual img').get_attribute('src').endswith(filename)
   page.locator('.product-title').click();assert 'pomocí AI' in page.locator('.ai-caption').inner_text()
   assert page.locator('#viewer-wrap img').get_attribute('src').endswith(filename)
   page.locator('#detail-close').click()
  page.locator('#search').fill('K004_A34_A00_02')
  assert page.locator('.product-card').count()==1
  assert page.locator('.product-visual img').get_attribute('src').endswith('AI-belinda.png')
  page.locator('.product-title').click();assert page.locator('#product-dialog').evaluate('(e)=>e.open')
  assert 'pomocí AI' in page.locator('.ai-caption').inner_text()
  assert page.locator('#viewer-wrap img').get_attribute('src').endswith('AI-belinda.png')
  page.locator('.model-provenance summary').click()
  assert 'Referenční geometrie hrdla' in page.locator('.tech-panel').inner_text()
  assert 'Podle původní fotografie KUMO' in page.locator('.photo-panel').inner_text()
  assert page.locator('.photo-panel a[href^="https://cdn.myshoptet.com/"]').count()>=1
  assert '27,38 mm' in page.locator('.tech-panel').inner_text();assert '1165380-1' in page.locator('.tech-panel').inner_text()
  assert page.locator('.detail-image a[href$=".blend"]').count()==1
  page.locator('#detail-qty').fill('1000');page.locator('#detail-add').click();assert 'přidána' in page.locator('#detail-feedback').inner_text()
  if w==1440:
   page.wait_for_function("customElements.get('model-viewer')!==undefined")
   page.locator('#rotate-3d').click()
   page.wait_for_function("document.querySelector('model-viewer').loaded",timeout=30000)
   assert page.locator('model-viewer').get_attribute('src').endswith('photo-03-belinda-500-white-sp28-410.glb')
  page.locator('#detail-close').click()
  page.locator('.catalog-tabs [data-line=flex]').click()
  assert page.locator('#result-count').inner_text().startswith('12')
  assert page.locator('.concept-card').count()==12
  assert page.locator('.concept-card .product-visual img').count()==12
  for sku,shot in flexshots.items():
   card=page.locator('.product-visual[data-detail="'+sku+'"]')
   assert card.locator('img').get_attribute('src').endswith(shot['file'])
   card.click()
   assert page.locator('#viewer-wrap img').get_attribute('src').endswith(shot['file'])
   assert 'Nejde o potvrzený výrobek' in page.locator('.ai-caption').inner_text()
   assert page.locator('.detail-image a[download][href$=".glb"]').get_attribute('href').endswith(shot['3dGeometry']+'.glb')
   page.locator('.model-provenance summary').click()
   assert page.locator('.photo-panel a').count()==len(shot['referenceUrls'])
   page.locator('#detail-close').click()

  page.locator('#category').select_option('Doypacky');assert page.locator('#result-count').inner_text().startswith('8')
  page.locator('#category').select_option('Velkoobjemové pytle');assert page.locator('#result-count').inner_text().startswith('4')
  page.locator('#targetFill').select_option('10–20 kg');assert page.locator('.product-card').count()==1
  page.locator('.product-title').click();assert 'nikoli potvrzený produkt KUMO' in page.locator('.detail-info .note').first.inner_text();page.locator('.model-provenance summary').click();assert 'Dodavatel ani výkres' in page.locator('.tech-panel').inner_text()
  page.locator('#detail-qty').fill('2500');page.locator('#detail-add').click()
  if w==1440:
   page.locator('#rotate-3d').click();page.wait_for_function("document.querySelector('model-viewer').loaded",timeout=30000)
   assert page.locator('model-viewer').get_attribute('src').endswith('flex-bag-gusset-xl.glb')
   page.screenshot(path=str(root.parent/'packmasters-redesign-flex-detail.png'))
  page.locator('#detail-close').click();page.locator('#cart-open').click()
  assert page.locator('[data-qty="K004_A34_A00_02"]').input_value()=='1000'
  assert page.locator('[data-qty="PM-BAG-GUSSET-XL"]').input_value()=='2500'
  page.locator('#company').fill('Test B2B CZ');page.locator('#location').fill('Praha');page.locator('#contact').fill('test@example.invalid');assert page.locator('#flex-rfq').is_visible();page.locator('#flex-fill').fill('Granule test');page.locator('#flex-material').fill('Bariéra k ověření')
  with page.expect_download() as d:page.locator('#download-rfq').click()
  assert d.value.suggested_filename=='PackMasters-poptavka.txt'
  content=Path(d.value.path()).read_text(encoding='utf-8-sig')
  assert 'K004_A34_A00_02' in content and 'PM-BAG-GUSSET-XL' in content and 'návrhový formát, nikoli katalog KUMO' in content
  assert 'Granule test' in content and 'Bariéra k ověření' in content
  assert 'Test B2B CZ' in content and '1000' in re.sub(r'\s','',content) and '2500' in re.sub(r'\s','',content)
  page.locator('#cart-close').click();page.reload();page.locator('#cart-open').click();assert page.locator('[data-qty="PM-BAG-GUSSET-XL"]').input_value()=='2500'
  page.locator('#cart-close').click();page.locator('.flexible [data-line=flex]').click();assert page.locator('.concept-card').count()==12
  assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), 'overflow'
  assert not err,err;assert not fails,fails
  print('PASS',w,'148 variants / 29 partial / 4 source-backed references / standard-aware 3D detail / concept category+fill / RFQ / no overflow')
  page.close()
 b.close()
