"""Measure silhouettes from fetched public KUMO product photographs.
Input is a local reference directory; photos themselves are not published.
Outputs ratios/contours, image URL references, and model jobs only.
"""
import json,re,sys,math,hashlib
from pathlib import Path
from urllib.parse import unquote,urlparse
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
root=Path(__file__).resolve().parents[1];photo_root=Path(sys.argv[1])
rows=json.loads((photo_root/'photos.json').read_text(encoding='utf-8'))
tech=json.loads((root/'technical-data.json').read_text(encoding='utf-8'))
products=json.loads((root/'public-data.json').read_text(encoding='utf-8'))
byurl={x['url']:x for x in rows}
# Explicitly curated from the contact sheet, not inferred from a generic image.
axis=set(range(0,7))|{9,10,11,12,13,14,15,17,18,19,20,21,22,23,45}
# Front/near-front profiles; WC is asymmetric and projected, jar is oblique.
loft={7,8,9,16,27,28}
manual={24,25,26,29,*range(30,45)}
def mask_for(path):
 im=np.asarray(Image.open(path).convert('RGBA'))
 rgb=im[:,:,:3].astype(float);a=im[:,:,3]
 if np.count_nonzero(a<240)>im.shape[0]*im.shape[1]*.02:
  mask=a>18
 else:
  edges=np.concatenate([rgb[:8,:,:].reshape(-1,3),rgb[-8:,:,:].reshape(-1,3),rgb[:,:8,:].reshape(-1,3),rgb[:,-8:,:].reshape(-1,3)])
  bg=np.median(edges,axis=0);ed=np.max(np.abs(edges-bg),axis=1)
  delta=np.max(np.abs(rgb-bg),axis=2);thresh=max(7,min(18,np.quantile(ed,.9)+5))
  mask=nd.gaussian_filter(delta,.6)>thresh
 # preserve boundary pixels if image fills frame; connect narrow bright edges.
 mask=nd.binary_closing(np.pad(mask,6),iterations=2)[6:-6,6:-6]
 lab,n=nd.label(mask);sizes=np.bincount(lab.ravel());sizes[0]=0
 if not sizes.max():raise ValueError('empty mask')
 comp=lab==sizes.argmax()
 comp=nd.binary_closing(np.pad(comp,6),iterations=3)[6:-6,6:-6]
 full=nd.binary_fill_holes(comp)
 ys,xs=np.where(full)
 if len(xs)<100:raise ValueError('small object')
 x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
 crop=full[y0:y1,x0:x1];raw=comp[y0:y1,x0:x1]
 return crop,raw,(int(x0),int(y0),int(x1),int(y1)),float(thresh if np.count_nonzero(a<240)<=im.shape[0]*im.shape[1]*.02 else 0)
def contour(crop):
 h,w=crop.shape
 l=[];r=[]
 for row in crop[::-1]:
  x=np.where(row)[0]
  l.append(x.min() if len(x) else w*.5);r.append(x.max()+1 if len(x) else w*.5)
 l=nd.gaussian_filter1d(np.array(l,float),.75);r=nd.gaussian_filter1d(np.array(r,float),.75)
 zz=np.linspace(0,h-1,161);xs=np.arange(h)
 vals=[[round(float(z/(h-1)),5),round(float(np.interp(z,xs,l)/w),5),round(float(np.interp(z,xs,r)/w),5)] for z in zz]
 return vals
profiles=[];sheets=[]
for idx,row in enumerate(rows):
 # Use an actual visible front/near-front primary, otherwise choose strongest same-product variant.
 # For white bottle backgrounds a dark-color variant can be used as an equivalent silhouette reference.
 best=None
 for j,name in enumerate(row['local']):
  try:
   cropped,raw,bbox,thr=mask_for(photo_root/name);h,w=cropped.shape;full=float(cropped.mean())
   if h<20 or w<10:continue
   # prefer primary; reject isolated shadows or annotation. Round bottles / jars should be vertical.
   quality=full + (.08 if j==0 else 0)
   if idx in axis and not (.14<=w/h<=1.45):quality-=1.5
   if idx in axis and full<.40:quality-=1
   if idx==28:quality=(.3 if j==0 else 0)+full
   if best is None or quality>best[0]:best=(quality,j,cropped,raw,bbox,thr)
  except ValueError:continue
 if best is None:continue
 _,j,cropped,raw,bbox,thr=best;h,w=cropped.shape
 prof=contour(cropped)
 # Keep actual visible grip holes where the product photograph clearly depicts one.
 smallmask=None
 if idx in (16,27):
  # preserve only large holes at right/centre in Proteus, both trigger gaps in sprayer.
  holes=cropped & ~raw;lab,n=nd.label(holes)
  for k in range(1,n+1):
   y,x=np.where(lab==k)
   if idx==16 and len(x)>.012*h*w and x.mean()>.52*w:
    cropped=cropped & ~(lab==k)
  im=Image.fromarray((cropped*255).astype('uint8'));im.thumbnail((112,112),Image.Resampling.LANCZOS);smallmask=(np.asarray(im)>128).astype('uint8').tolist()
 # Explicit view class; perspective means ratios are silhouette/projection only.
 view='side/front silhouette' if idx in axis and idx not in {18,19,20,21,22,23} else 'oblique silhouette / source visual details'
 if idx in (7,8,9,16,27,28):view='front/side projection; depth estimated'
 width=[x[2]-x[1] for x in prof]
 top=[v for z,v in zip([x[0] for x in prof],width) if .91<z<.97]
 neck_peak=float(np.median(top)) if top else 0
 threshold=neck_peak*1.30; neck_base=.86
 for z,l,r in reversed(prof):
  if z<.97 and (r-l)>threshold and (r-l)>.19:
   neck_base=z;break
 neck_width=max((r-l for z,l,r in prof if z>neck_base+.018),default=neck_peak)
 # Source neck scale anchors only when same visible bottle photo is marked SP-410 28.
 photo_thread='28/410' if idx in {1,2,3,4,5,6,9,17,45} else ''
 method='lathe' if idx in axis and idx!=9 else 'asymmetric loft' if idx in {7,8,9} else 'silhouette hull' if idx in {16,27} else 'manual details'
 if idx in (18,19,20,21,22,23):method='jar loft'
 source_photo=row['images'][j]
 imagecode=re.sub(r'[^a-z0-9]','',unquote(urlparse(source_photo).path).lower())
 matching=next((p for p in products if re.sub(r'[^a-z0-9]','',p['sku'].lower()) in imagecode),None)
 if photo_thread and matching and matching.get('thread') in ('24/410','18/415','28/410'):
  photo_thread=matching['thread']
 profiles.append(dict(id=idx,url=row['url'],photo=source_photo,view=view,method=method,bboxPixels=[w,h],projectedRatio=round(w/h,5),foregroundFraction=round(float(cropped.mean()),4),segThreshold=round(thr,2),profile=prof,neckBase=round(neck_base,5),neckWidthFraction=round(neck_width,5),photoThread=photo_thread,mask=smallmask))
 sheets.append((idx,Image.fromarray((cropped*255).astype('uint8')),round(w/h,2)))
# Mask contact sheet only for internal review.
sheet=Image.new('RGB',(1200,((len(sheets)+5)//6)*180),'#e1e5e2');d=ImageDraw.Draw(sheet)
for i,(idx,mask,ratio) in enumerate(sheets):
 x=(i%6)*200;y=(i//6)*180;mask.thumbnail((170,152));sheet.paste(mask.convert('RGB'),(x+(200-mask.width)//2,y+4));d.text((x+8,y+159),f'{idx:02} ratio:{ratio}',fill='#111512')
sheet.save(photo_root/'mask-sheet.png')
byprofile={p['url']:p for p in profiles}
# Map own supplied nonpublic variant to nearest *same family* photo only (not a generic substitute).
# This extends Belinda 300 ml, Styx 5L, Oberon stack/10L, not unrelated bottle forms.
fallback={}
for p in products:
 sku=p['sku']
 if sku.startswith('K003_'):fallback[sku]='lahev-belinda-250-ml-zavit-28-410-21g'
 if sku.startswith('Z0029_'):fallback[sku]='lahev-pet-styx-10-l-zavit-ber48-142g-cira'
 if sku.startswith('Z0003_H200_') or sku.startswith('Z0046_'):fallback[sku]='kanystr-oberon-5-l-zavit-ber38-160g'
 if sku.startswith('Z0033_'):fallback[sku]='uzaver-bezpecnostni-zavit-28-410'
 if sku.startswith('Z0036_'):fallback[sku]='uzaver-flip-top-28-410-3-5-mm-bily'
# Distinct stock model/color/functional family & source image: changing thread must not alias.
jobs={};out={}
for p in products:
 sku=p['sku'];t=tech['products'][sku];ref=byprofile.get(t['publicSource']);match=t['sourceType']
 if sku in fallback and not ref:
  ref=next((r for r in profiles if r['url'].endswith('/'+fallback[sku]+'/')),None);match='related'
 if not ref:continue
 # On a different functional interface the silhouette is only family comparison, never exact drawing.
 if match=='family' or sku in fallback:match='related'
 elif match=='product':match='same-page'
 else:match='related'
 # Actual photo SKU string in URL gives stronger exact visual provenance; do not infer from recommendation codes.
 code=''.join(ch for ch in sku.lower() if ch.isalnum())
 imgcode=re.sub(r'[^a-z0-9]','',unquote(urlparse(ref['photo']).path).lower())
 if match=='same-page' and code in imgcode:match='sku-photo'
 standard=t.get('standard') if t['status']=='partial' else None
 tag=(standard or re.sub(r'[^a-z0-9]+','-', (t.get('threadLabel') or p['thread'] or '').lower()).strip('-') or 'visual')
 shape='photo-'+str(ref['id']).zfill(2)+'-'+p['model']+'-'+tag
 # Same display geometry can be shared only for identical source/form/color/thread. Weight-specific page distinct.
 jobs[shape]=dict(product=p,reference=ref['id'],geometry=shape,standard=standard,match=match)
 variant_photo=next((u for u in byurl[ref['url']]['images'] if code in re.sub(r'[^a-z0-9]','',unquote(urlparse(u).path).lower())),None)
 out[sku]=dict(variantPhoto=variant_photo,geometry=shape,reference=ref['id'],match=match,photo=ref['photo'],source=ref['url'],projectedRatio=ref['projectedRatio'],method=ref['method'],view=ref['view'],standard=standard)
result=dict(reviewedAt='2026-12-05',profiles=profiles,products=out,jobs=list(jobs.values()))
(root/'photo-data.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
# Only public provenance and display fields in website data; full contours retained in auditable JSON.
(root/'photo-data.js').write_text('window.PHOTO_DATA='+json.dumps(dict(products=out,profiles=[{k:v for k,v in x.items() if k not in ('profile','mask')} for x in profiles]),ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
print('profiles',len(profiles),'SKU',len(out),'distinct jobs',len(jobs),'standard jobs',sum(bool(j['standard']) for j in jobs.values()),'direct photo SKU',sum(x['match']=='sku-photo' for x in out.values()),'same page',sum(x['match']=='same-page' for x in out.values()),'related',sum(x['match']=='related' for x in out.values()))
