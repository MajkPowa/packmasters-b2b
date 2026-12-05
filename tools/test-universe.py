from playwright.sync_api import sync_playwright
from pathlib import Path
import threading,http.server,os,sys
root=Path.cwd()
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start()
url=sys.argv[1] if len(sys.argv)>1 else f'http://127.0.0.1:{srv.server_port}/'
out=Path(os.environ['TEMP'])/'highpack-universe';out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for w,h in [(1440,900),(390,844),(320,720)]:
  page=b.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda ex:errors.append(str(ex)))
  page.goto(url,wait_until='domcontentloaded')
  if w>=1024:page.wait_for_function("document.querySelector('.hero-universe').dataset.models==='6'",timeout=90000)
  page.wait_for_timeout(3000)
  page.screenshot(path=str(out/f'hero-{w}.jpg'),type='jpeg',quality=91,timeout=60000)
  print(w,'models',page.locator('.hero-universe').get_attribute('data-models'),'width',page.evaluate('document.documentElement.scrollWidth'),flush=True)
  assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth'),w
  assert not errors,errors
  page.locator('.hero .video-toggle').click()
  assert page.locator('.hero').evaluate("(x)=>x.classList.contains('motion-paused')")
  if w<1024:assert page.locator('.universe-fallback img').count()==6
  page.locator('.hero .video-toggle').click()
  page.locator('.hero .actions a').first.click()
  assert page.locator('#result-count').inner_text().startswith('148')
  page.close()
 page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');page.goto(url,wait_until='domcontentloaded');page.wait_for_timeout(700)
 assert not page.locator('.hero-universe').get_attribute('data-models')
 assert page.locator('.universe-fallback').evaluate('(e)=>getComputedStyle(e).opacity')=='1'
 page.close();b.close()
print('PASS 6 live models, mobile fallback, motion controls, navigation, reduced motion',flush=True)