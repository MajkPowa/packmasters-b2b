from urllib.parse import urljoin,urlparse
from urllib.robotparser import RobotFileParser
from pathlib import Path
import requests, gzip,xml.etree.ElementTree as ET,bs4,json,time,re,sys
base='https://eshop.kumopack.cz/'
s=requests.Session();s.headers.update({'User-Agent':'PackMasters-Technical-Catalog-Review/1.0'})
robots=s.get(base+'robots.txt',timeout=15);robots.raise_for_status();rp=RobotFileParser();rp.parse(robots.text.splitlines())
r=s.get(base+'sitemaps/sitemap0.xml.gz',timeout=15);r.raise_for_status();tree=ET.fromstring(gzip.decompress(r.content) if r.content[:2]==b'\x1f\x8b' else r.content)
urls=[u.find('{*}loc').text for u in tree if u.tag.endswith('url') and u.find('{*}loc') is not None]
pages=[]
for url in urls:
 path=urlparse(url).path
 if not path.startswith(('/lahev-','/doza-','/kanystr-','/uzaver-','/rozprasovac-','/pumpicka-','/rucka-','/dawk','/davkovac-','/odmerka-','/aplikator-','/nalevka-','/tesneni-')):continue
 if not rp.can_fetch(s.headers['User-Agent'],url):print('SKIP',url,flush=True);continue
 try:
  r=s.get(url,timeout=15);r.raise_for_status();body=bs4.BeautifulSoup(r.content,'html.parser')
  rows=[]
  for tr in body.select('table tr'):
   cells=[re.sub(r'\s+',' ',td.get_text(' ',strip=True)) for td in tr.find_all(['th','td'],recursive=False)]
   if len(cells)==2:rows.append(cells)
  links=[]
  for a in body.find_all('a',href=True):
   href=a['href']; label=re.sub(r'\s+',' ',a.get_text(' ',strip=True))
   if re.search(r'\.(pdf|step|stp|dwg|dxf|igs|iges)(?:[?#]|$)|technicky-list|vykres|dokumentac',href,re.I):
    links.append(dict(url=urljoin(url,href),label=label))
  js=[]
  for script in body.select('script[type="application/ld+json"]'):
   try:
    d=json.loads(script.get_text())
    if isinstance(d,dict) and d.get('@type')=='Product':js.append(dict(name=d.get('name'),sku=d.get('sku'),gtin=d.get('gtin')))
   except:pass
  # Exact public identifiers appearing in markup (catalogue variants), never rely on price.
  codes=sorted(set(re.findall(r'\b[A-Z]\d{3,4}_[A-Z0-9]+(?:_[A-Z0-9]+){1,3}\b|\bK0\d{2}_[A-Z]\d{2}[A-Z]\d{4}\b',r.text)))
  pages.append(dict(url=url,title=body.h1.get_text(' ',strip=True) if body.h1 else '',rows=rows,links=links,codes=codes,product=js))
  print('OK',url,'rows',len(rows),'documents',len(links),flush=True)
 except Exception as ex:pages.append(dict(url=url,error=str(ex)));print('ERROR',url,str(ex),flush=True)
 time.sleep(1.1)
Path(sys.argv[1] if len(sys.argv)>1 else 'kumo-tech-scan.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
print('Pages',len(pages),flush=True)
