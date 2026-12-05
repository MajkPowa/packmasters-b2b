import http.server, threading, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H)
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=sys.argv[1] if len(sys.argv)>1 else f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for w in (1244,390):
  ctx=b.new_context(viewport={'width':w,'height':891},reduced_motion='reduce',accept_downloads=True,permissions=['clipboard-read','clipboard-write'])
  p=ctx.new_page()
  p.route('**/*',lambda r:r.abort() if r.request.resource_type in ('image','media') else r.continue_())
  errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(url+'#catalog',wait_until='domcontentloaded')
  def at_catalog():
   p.wait_for_function("Math.abs(document.querySelector('#catalog').getBoundingClientRect().top-100)<20")
   assert p.evaluate("location.hash")=='#catalog'
  def count():return int(p.locator('#result-count').inner_text().split()[0])
  buttons=p.locator('button[data-category],button[data-line],button[data-industry]')
  bn=buttons.count()
  for i in range(bn):
   el=buttons.nth(i);el.scroll_into_view_if_needed();el.click();at_catalog();assert count()>0,(i,el.inner_text())
   if el.get_attribute('data-category'):assert p.locator('#category').input_value()==el.get_attribute('data-category')
   if el.get_attribute('data-industry'):assert p.locator('#search').input_value()==el.get_attribute('data-industry')
  anchors=p.locator('a[href^="#"]:not(.skip)')
  an=anchors.count()
  for i in range(an):
   el=anchors.nth(i);h=el.get_attribute('href')
   if not el.is_visible():continue
   el.scroll_into_view_if_needed();el.click()
   if h=='#':p.wait_for_function('scrollY<5')
   else:p.wait_for_function("(id)=>Math.abs(document.getElementById(id).getBoundingClientRect().top-100)<20",arg=h[1:])
   if h=='#catalog':assert count()==148
  p.locator('#clear-filters').click();assert count()==148
  p.locator('#load-more').click();assert p.locator('.product-card').count()==36
  p.locator('.product-title').first.click();assert p.locator('#product-dialog').evaluate('(e)=>e.open')
  p.locator('#detail-qty').fill('123');p.locator('#detail-add').click()
  assert p.locator('#cart-count').inner_text()=='1'
  if w==1244:
   p.wait_for_function("customElements.get('model-viewer')!==undefined")
   p.locator('#rotate-3d').click();p.wait_for_function("document.querySelector('model-viewer').loaded",timeout=30000)
  p.locator('#detail-close').click()
  p.locator('#cart-open').click();assert p.locator('#cart-dialog').evaluate('(e)=>e.open')
  q=p.locator('[data-qty]').first;assert q.input_value()=='123';q.fill('125');q.press('Tab')
  p.locator('#company').fill('Test HighPack')
  with p.expect_download() as d:p.locator('#download-rfq').click()
  assert '125' in Path(d.value.path()).read_text(encoding='utf-8-sig')
  p.locator('#copy-rfq').click();assert 'Test HighPack' in p.evaluate('navigator.clipboard.readText()')
  # Validate mailto intent without contacting anyone or launching external app.
  assert 'mailto:' in p.locator('#mail-rfq').evaluate('(e)=>e.onclick.toString()')
  p.locator('[data-remove]').first.click();assert p.locator('#cart-count').inner_text()=='0'
  p.locator('#cart-close').click();p.locator('#cta-cart').click();assert p.locator('#cart-dialog').evaluate('(e)=>e.open')
  p.locator('#cart-close').click();assert not errors,errors
  print('PASS',w,bn,'category/family/industry CTAs,',an,'anchors, load-more, detail, RFQ')
  ctx.close()
 b.close()
