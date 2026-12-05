import json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
products=json.loads((root/'public-data.json').read_text(encoding='utf-8'))
pouches=json.loads((root/'pouches.json').read_text(encoding='utf-8'))
scan=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
pages={x['url'].split('/')[-2]:x for x in scan if not x.get('error')}
# Voluntary ISBT finish drawings, read from the downloaded original PDF.
# Published standard nominal features, NOT KUMO-specific manufacturing data.
standard={
 '28/410':dict(id='sp28-410',drawing='1165380-1',label='ISBT SP-410 / 28 mm',source='https://cdn.prod.website-files.com/646b9f8f61d2f66e1f5d5e20/65131e402852d0e0ba3280f6_sp410.pdf',T=27.38,Ttol=.25,E=24.99,Etol=.25,Imin=15.60,H=17.98,Htol=.38,P=4.24,S=1.17,Stol=.38,turns=1.5,a=2.39,b=1.19),
 '24/410':dict(id='sp24-410',drawing='1165380-1',label='ISBT SP-410 / 24 mm',source='https://cdn.prod.website-files.com/646b9f8f61d2f66e1f5d5e20/65131e402852d0e0ba3280f6_sp410.pdf',T=23.67,Ttol=.20,E=21.54,Etol=.20,Imin=13.11,H=16.41,Htol=.38,P=3.18,S=1.17,Stol=.38,turns=1.5,a=2.13,b=1.07),
 '18/415':dict(id='sp18-415',drawing='1165381-1',label='ISBT SP-415 / 18 mm',source='https://cdn.prod.website-files.com/646b9f8f61d2f66e1f5d5e20/65132a7e7c303af21bae8d84_sp415.pdf',T=17.68,Ttol=.20,E=15.54,Etol=.20,Imin=8.26,H=15.67,Htol=.38,P=3.18,S=.94,Stol=.38,turns=2,a=2.13,b=1.07),
 '45/400':dict(id='sp45-400',drawing='1165379-1',label='ISBT SP-400 / 45 mm',source='https://cdn.prod.website-files.com/646b9f8f61d2f66e1f5d5e20/65131e04b8ae2b939ebb370d_sp400.pdf',T=43.82,Ttol=.38,E=41.43,Etol=.38,Imin=31.78,H=10.24,Htol=.38,P=4.24,S=1.17,Stol=.38,turns=1,a=2.39,b=1.19)
}
P={
 'Z0001_I000':'lahev-pet-styx-10-l-zavit-ber48-142g-cira','Z0002_H130':'kanystr-oberon-3-l-zavit-ber38-130g-transparentni','Z0003_H160':'kanystr-oberon-5-l-zavit-ber38-160g','Z0003_H170':'kanystr-oberon-5-l-zavit-ber38-170g-transparentni',
 'K001_A14':'lahev-belinda-100-ml-zavit-28-410-14g','K002_A21':'lahev-belinda-250-ml-zavit-28-410-21g','K002_B21':'lahev-belinda-250-ml-zavit-28-410-21g','K004_A34':'lahev-belinda-500-ml-zavit-28-410-34g','K004_A40':'lahev-belinda-500-ml-zavit-28-410-40g','K004_D34':'lahev-belinda-500-ml-zavit-28-410-34g','K005_A50':'lahev-belinda-1-l-zavit-28-410-50g','K005_A60':'lahev-belinda-1-l-zavit-28-410-60g','K006_L44':'lahev-wc-miranda-750-ml-zavit-fm595-44g','K006_M44':'lahev-wc-miranda-750-ml-zavit-light-44g','K007_A32':'lahev-pet-larisa-500-ml-zavit-28-410-32g','K009_E21':'lahev-pet-telesto-250-ml--zavit-38-mm-2start--21g','K010_E22':'lahev-pet-telesto-500-ml-zavit-38-mm-2start-22g','K011_E27':'lahev-pet-telesto-1-l-zavit-38-mm-2start-27g','K012_J28':'lahev-pet-juliet-1-l-zavit-spco1881-28g-cira','K012_J35':'lahev-pet-juliet-1-l-zavit-spco1881-28g-cira','K013_J31':'lahev-pet-juliet-1-5-l-zavit-spco1881-31g-cira','K014_J34':'lahev-pet-juliet-2-l-zavit-spco1881-34g-cira','K015_K200':'lahev-proteus-5-5-l-zavit-fm634-200g','K016_A47':'lahev-oxon-1-l-zavit-28-410-47g-bila','K018_C14':'lahev-belinda-100-ml-zavit-28-410-14g','K019_A42':'lahev-beata-500-ml-zavit-28-410-42g-transparentni',
 'P008_X44':'doza-triton-500-ml-zavit-atyp-se-zoubkem-44g','P008_Y44':'doza-triton-500-ml-zavit-atyp-bez-zoubku-44g','P008_X55':'doza-triton-750-ml-zavit-atyp-se-zoubkem-55g','P008_Y55':'doza-triton-750-ml-zavit-atyp-bez-zoubku-55g','P008_X60':'doza-triton-1-l-zavit-atyp-se-zoubkem-60g-2','P008_Y60':'doza-triton-1-l-zavit-atyp-bez-zoubku-60g',
 'Z0004':'uzaver-na-kanystr-zavit-38-mm','Z0005':'uzaver-bezpecnostni-zavit-38-mm','Z0006':'uzaver-bezpecnostni-zavit-28-410','Z0007':'uzaver-na-mleko-zavit-38-mm-2start','Z0008':'uzaver-wc-fm-595','Z0009':'uzaver-wc-light','Z0010':'uzaver-napojovy-nizky-spco1881-tethered-bily','Z0011':'uzaver-38-mm-3start-tethered-transparentni','Z0012':'uzaver-28-410-s-tesnenim-hladky','Z0013':'uzaver-28-410-s-tesnenim-vroubkovany','Z0014':'uzaver-flip-top-28-410-3-5-mm-bily','Z0015':'uzaver-bezpecnostni-zavit-28-410-bily','Z0016':'uzaver-s-nalevkou-fm-634-bily','Z0018':'rozprasovac-28-410','Z0019':'pumpicka-mk1-28-410-bila','Z0020':'rucka-ber-48','Z0021':'uzaver-ber-48','Z0023':'uzaver-28-410-s-op-tesnenim-vroubkovany'
}
data={}; jobs={}
for p in products:
 code=p['sku'];th=p.get('thread') or (re.search(r'\b(?:28/410|24/410|18/415|45/400|SPCO1881)\b',p['title']).group() if re.search(r'\b(?:28/410|24/410|18/415|45/400|SPCO1881)\b',p['title']) else '')
 page=None
 for prefix,slug in sorted(P.items(),key=lambda x:-len(x[0])):
  if code.startswith(prefix):
   page=pages[slug];break
 matched=bool(page and code in page['codes'])
 item=dict(status='illustrative',publicSource=page['url'] if page else 'https://kumopack.cz/produkty/',sourceType=('product' if matched else 'family' if page else 'catalogue'),sourceTitle=page['title'] if page else 'KUMO Pack – přehled produktů',threadLabel=th)
 if page:
  item['manufacturerParams']=[[k.removesuffix(' :'),v] for k,v in page['rows'] if k.strip().startswith(('Hrdlo /','Materiál','Objem'))] if matched else []
 if p['category']=='Dózy' and matched:
  item['documentedInterface']='Katalogové označení atyp, průměr 100 mm; není doloženo, zda jde o T, E nebo I.'
 if th in standard:
  item['standard']=standard[th]['id']
  # Only actual bottle geometry receives the new metrical hrdlo. Cap dimensions too ambiguous.
  if p['category']=='Lahve':
   item['status']='partial'
   item['geometry']='tech-'+p['model']+'-'+standard[th]['id']
   jobs[item['geometry']]=dict(product=p,standard=th,geometry=item['geometry'])
 elif 'SPCO1881' in (th+' '+p['title']):
  item['relatedStandard']='https://cdn.prod.website-files.com/646b9f8f61d2f66e1f5d5e20/65131b77ef381c1c6e2c0daa_3784253-21.pdf'
  item['relatedStandardNote']='ISBT PCO 1881 (3784253-21) je referenční výkres jinak zapsaného rozhraní. Shodu SPCO1881 musí potvrdit KUMO.'
 data[code]=item
for p in pouches:
 data[p['sku']]=dict(status='concept',sourceType='concept',sourceTitle='Návrhová řada PackMasters')
result=dict(reviewedAt='2026-12-05',pagesReviewed=len(pages),drawingsFound=0,standards=standard,products=data,geometryJobs=list(jobs.values()))
(root/'technical-data.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
(root/'technical-data.js').write_text('window.TECHNICAL_DATA='+json.dumps(result,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
print('products',len(data),'jobs',len(jobs),'partial',sum(x['status']=='partial' for x in data.values()),'direct',sum(x['sourceType']=='product' for x in data.values()),'family',sum(x['sourceType']=='family' for x in data.values()))
print('standards', {k:sum(d.get('standard')==s['id'] for d in data.values()) for k,s in standard.items()})
