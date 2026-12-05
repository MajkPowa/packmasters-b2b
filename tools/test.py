from pathlib import Path
import http.server, threading, json, re, sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=sys.argv[1] if len(sys.argv)>1 else f'http://127.0.0.1:{srv.server_port}/'
p=json.loads((root/'public-data.json').read_text(encoding='utf-8'));assert len(p)==len(set(x['sku'] for x in p))==136
assert not any('price' in k.lower() or 'cena' in k.lower() for x in p for k in x)
assert all((root/'assets'/'renders'/(x['model']+'.png')).is_file() and (root/'assets'/'models'/(x['model']+'.glb')).is_file() for x in p)
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for w,h in [(1440,900),(390,844)]:
  page=b.new_page(viewport={'width':w,'height':h},accept_downloads=True)
  err=[];fails=[]
  page.on('pageerror',lambda e:err.append(str(e)));page.on('response',lambda r:fails.append((r.status,r.url)) if r.status>=400 else None)
  page.goto(url,wait_until='networkidle');page.screenshot(path=str(root.parent/('packmasters-preview-'+str(w)+'.png')))
  assert page.locator('#result-count').inner_text().startswith('136'),page.locator('#result-count').inner_text()
  assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), 'overflow'
  page.locator('#category').select_option('Kanystry'); assert page.locator('#result-count').inner_text().startswith('6'),page.locator('#result-count').inner_text()
  page.locator('#clear-filters').click();page.locator('#search').fill('K004_A34_A00_02')
  assert page.locator('.product-card').count()==1
  page.locator('.product-title').click();assert page.locator('#product-dialog').evaluate('(e)=>e.open')
  page.locator('#detail-qty').fill('1000');page.locator('#detail-add').click();assert 'přidána' in page.locator('#detail-feedback').inner_text()
  if w==1440:
   page.wait_for_function("customElements.get('model-viewer')!==undefined")
   page.locator('#rotate-3d').click()
   page.wait_for_function("document.querySelector('model-viewer').loaded",timeout=30000)
   assert page.locator('model-viewer').get_attribute('src').endswith('belinda-500-white.glb')
  page.locator('#detail-close').click();page.locator('#cart-open').click();assert page.locator('[data-qty]').input_value()=='1000'
  page.locator('#company').fill('Test B2B CZ');page.locator('#location').fill('Praha');page.locator('#contact').fill('test@example.invalid')
  with page.expect_download() as d:page.locator('#download-rfq').click()
  assert d.value.suggested_filename=='PackMasters-poptavka.txt'
  content=Path(d.value.path()).read_text(encoding='utf-8-sig')
  assert 'K004_A34_A00_02' in content and 'Test B2B CZ' in content and '1000' in re.sub(r'\s','',content)
  page.locator('#cart-close').click();page.reload();page.locator('#cart-open').click();assert page.locator('[data-qty]').input_value()=='1000'
  assert not err,err;assert not fails,fails
  print('PASS',w,'catalog/search/filter/detail/RFQ download/persistence/3D (desktop)/no overflow')
  page.close()
 b.close()
