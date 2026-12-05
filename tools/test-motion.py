from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
import json,sys
root=Path('.reanimate/highpack');root.mkdir(parents=True,exist_ok=True);out=root/'clone-scroll';out.mkdir(exist_ok=True)
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8751/'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 for w,h in [(1440,900),(390,844),(320,720)]:
  page=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
  errors=[];page.on('pageerror',lambda ex:errors.append(str(ex)))
  page.goto(url,wait_until='domcontentloaded');page.wait_for_timeout(3000)
  page.screenshot(path=str(out/f'hero-{w}.jpg'),type='jpeg',quality=85)
  assert page.locator('.hero h1').inner_text().startswith('Obaly')
  assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
  assert page.locator('.hero .motion-video').evaluate('(v)=>!v.paused&&v.readyState>=2')
  page.locator('.hero .video-toggle').click()
  assert page.locator('.hero .motion-video').evaluate('(v)=>v.paused')
  page.locator('.hero .video-toggle').click()
  assert page.locator('.hero .motion-video').evaluate('(v)=>!v.paused')
  if w==1440:
   for i,selector in enumerate(['.manifesto','.showreel','.motion-gallery','.featured','.flexible','.catalog-section','.industry','.method-film','.about-highpack','.service','.ways','.cta-section','.guides','footer']):
    page.locator(selector).scroll_into_view_if_needed();page.evaluate('(s)=>window.scrollTo({top:document.querySelector(s).getBoundingClientRect().top+window.scrollY-78,behavior:"instant"})',selector);page.wait_for_timeout(1200)
    page.screenshot(path=str(out/f'section-{i:02}.jpg'),type='jpeg',quality=80)
   page.locator('.motion-grid').scroll_into_view_if_needed();page.wait_for_timeout(1500)
   assert page.locator('.tile-motion').count()==6
   page.locator('#gallery-pause').click();assert page.locator('.tile-motion').evaluate_all('(vs)=>vs.every(v=>v.paused)')
   page.locator('#gallery-pause').click()
  assert not errors,errors
  page.close()
 # reduced motion: no autoplay and visible typography
 page=b.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
 page.goto(url,wait_until='domcontentloaded');page.wait_for_timeout(800)
 assert page.locator('.hero-word').first.evaluate('(x)=>getComputedStyle(x).opacity')=='1'
 assert page.locator('.motion-video').evaluate_all('(vs)=>vs.every(v=>v.paused)')
 page.close();b.close()
f=sorted(out.glob('section-*.jpg'))
sheet=Image.new('RGB',(1200,((len(f)+2)//3)*270),'white');d=ImageDraw.Draw(sheet)
for i,p in enumerate(f):
 x=(i%3)*400;y=(i//3)*270;sheet.paste(Image.open(p).resize((400,250)),(x,y));d.text((x+5,y+251),p.name,fill='black')
sheet.save(root/'clone-scroll-sheet.jpg')
print('PASS: hero autoplay pause/resume; 6 gallery videos; reduced motion; desktop and 2 mobile widths; 14 section screenshots')