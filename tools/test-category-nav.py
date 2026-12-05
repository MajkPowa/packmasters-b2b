import http.server, threading, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=srv.serve_forever,daemon=True).start()
url=sys.argv[1] if len(sys.argv)>1 else f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for w in (1244,390):
  p=b.new_page(viewport={'width':w,'height':891},reduced_motion='reduce' if w==390 else 'no-preference')
  p.route('**/*',lambda r:r.abort() if r.request.resource_type in ('image','media') else r.continue_())
  errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(url+'#catalog',wait_until='domcontentloaded')
  tiles=p.locator('.motion-tile button')
  assert tiles.count()==6
  counts=[]
  for i in range(6):
   tile=tiles.nth(i)
   tile.scroll_into_view_if_needed()
   tile.click()
   p.wait_for_function("Math.abs(document.querySelector('#catalog').getBoundingClientRect().top-100)<20",timeout=10000)
   assert p.evaluate("location.hash")=='#catalog'
   assert p.locator('#category').input_value()==tile.get_attribute('data-category')
   n=int(p.locator('#result-count').inner_text().split()[0]);counts.append(n)
   assert n>0
   if i==0:assert p.locator('#material').input_value()=='PET'
   if i==4:assert n==2 and p.locator('#search').input_value()
   if i==5:assert n==4
  assert not errors,errors
  print('PASS',w,counts)
  p.close()
 b.close()
