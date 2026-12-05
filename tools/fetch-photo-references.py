import requests,json,gzip,xml.etree.ElementTree as ET,time
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
from io import BytesIO
import os,sys
root=Path(sys.argv[2]);root.mkdir(parents=True,exist_ok=True)
s=requests.Session();s.headers['User-Agent']='PackMasters-Product-Photo-Reference/1.0'
r=s.get('https://eshop.kumopack.cz/sitemaps/sitemap0.xml.gz',timeout=20);r.raise_for_status()
xml=ET.fromstring(gzip.decompress(r.content) if r.content[:2]==b'\x1f\x8b' else r.content)
scan=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
products={x['url'] for x in scan}
rows=[]
for u in xml:
 url=u.find('{*}loc').text
 if url not in products:continue
 imgs=[x.text for z in u if z.tag.endswith('}image') for x in z if x.tag.endswith('}loc')]
 slug=url.split('/')[-2]
 row={'url':url,'slug':slug,'images':imgs,'local':[]}
 for i,photo in enumerate(imgs[:3]):
  try:
   f=root/(str(len(rows)).zfill(2)+'-'+str(i)+'.png')
   if not f.exists():
    response=s.get(photo,timeout=15);response.raise_for_status();im=Image.open(BytesIO(response.content)).convert('RGBA');im.thumbnail((768,768));im.save(f);time.sleep(.45)
   row['local'].append(str(f.name))
  except Exception as exc:print('SKIP IMAGE',photo,str(exc),flush=True)
 rows.append(row);print('PHOTO',len(rows),slug,len(row['local']),flush=True)
(root/'photos.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
# Contact sheet of primary, source not reproduced in website.
width,cellw,cellh=1200,200,215
sheet=Image.new('RGB',(width,((len(rows)+5)//6)*cellh),'#f0f2ef');draw=ImageDraw.Draw(sheet)
for i,row in enumerate(rows):
 x=(i%6)*cellw;y=(i//6)*cellh
 if row['local']:
  im=Image.open(root/row['local'][0]).convert('RGBA');im.thumbnail((175,174));sheet.paste(im,(x+(cellw-im.width)//2,y+6),im)
 short=row['slug'].replace('lahev-','').replace('uzaver-','').replace('doza-','').replace('kanystr-','')
 draw.text((x+5,y+180),str(i).zfill(2)+' '+short[:22],fill='#111512')
 draw.text((x+5,y+194),short[22:44],fill='#444444')
sheet.save(root/'contact-sheet.png')
