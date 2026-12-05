import json,re,openpyxl,unicodedata,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
if len(sys.argv)!=2:raise SystemExit('Usage: python tools/catalog.py <private-catalogue.xlsx>')
w=openpyxl.load_workbook(sys.argv[1],data_only=True)
def slug(x):return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower()).strip('-')
families=['Styx','Oberon','Triton','Belinda','Miranda','Larisa','Telesto','Juliet','Proteus','Oxon','Efekt','Beata','A2C']
products=[]
for code,n,_ in list(w.active.values)[4:]:
 if not code or not n:continue
 n=' '.join(n.replace('▲','').split()).replace(' ,',',').replace('  ,',',')
 category='Lahve' if n.startswith('lahev') else 'Kanystry' if n.startswith('kanystr') else 'Dózy' if n.startswith('dóza') else 'Rozprašovače' if n.startswith('rozprašovač') else 'Pumpičky' if n.startswith('pumpička') else 'Příslušenství' if n.startswith('ručka') else 'Uzávěry'
 fam=next((a for a in families if a.lower() in n.lower()),None)
 col=n.split(',')[-1].strip()
 colors={'čirá':'clear','transparentní':'natural','bílá':'white','bílý':'white','černá':'black','černý':'black','modrá':'blue','modrý':'blue','žlutá':'yellow','žlutý':'yellow','červený':'red','červená':'red','zelený':'green','tyrkysový':'teal','fialová':'purple','bílo-modrý':'bluewhite','bílo-červený':'redwhite','žluto-bílý':'yellowwhite','černo-transparentní':'blacknatural'}
 color=next((colors[k] for k in colors if re.search(r'\b'+k+r'\b',n)), 'white')
 # prioritize compound colors
 for k in ['bílo-modrý','bílo-červený','žluto-bílý','černo-transparentní']:
  if k in n:color=colors[k]
 colorLabel=next((k for k,v in colors.items() if v==color), 'bílá')
 vol=re.search(r'(\d+(?:[.,]\d+)?)\s*(ml|L)\b',n,re.I)
 volume=round(float(vol.group(1).replace(',','.'))*(1000 if vol.group(2).lower()=='l' else 1)) if vol else None
 wt=re.search(r'(\d+(?:[.,]\d+)?)\s*g\b',n,re.I)
 thread=re.search(r'závit\s+(.*?)(?:,|$)',n,re.I)
 material=re.search(r'\b(PET|HDPE|PP)\b',n)
 if not material and fam=='Belinda':mat='HDPE'
 else:mat=material.group(1) if material else ''
 if category=='Lahve':kind=fam or ('PET' if 'PET' in n else 'Dávkovací' if 'dávkovací' in n else 'Lahev')
 elif category=='Kanystry':kind='Oberon stack' if 'stohovatelný' in n else 'Oberon'
 elif category=='Dózy':kind='Triton'
 elif category=='Pumpičky':kind='Pumpička'
 elif category=='Rozprašovače':kind='Mini trigger' if 'MINI' in n else 'Mist' if 'kosmetický' in n else 'Foam' if 'FOAM' in n else 'Trigger'
 elif category=='Příslušenství':kind='Ručka'
 else:kind='Flip top' if 'FLIP TOP' in n else 'Disc top' if 'DISC TOP' in n else 'Aplikátor' if 'Aplikátor' in n else 'Nálevka' if 'nálevkou' in n else 'Dávkovací' if 'odměrkou' in n else 'Bezpečnostní' if 'bezpečnost' in n else 'WC' if 'WC' in n else 'Tethered' if 'tethered' in n else 'Uzávěr'
 # one geometry per product family, approximate volume variants and colour
 model=slug(kind)+'-'+str(volume or 0)+'-'+color
 title=n[0].upper()+n[1:]
 name=('Lahev '+fam if category=='Lahve' and fam else ('Kanystr Oberon' if category=='Kanystry' else 'Dóza Triton' if category=='Dózy' else n.split(',')[0].capitalize()))
 if volume and fam:name+=' '+(str(volume)+' ml' if volume<1000 else str(volume/1000).rstrip('0').rstrip('.')+' l')
 products.append(dict(sku=code,title=title,name=name,category=category,family=fam or kind,kind=kind,volume=volume,weight=wt.group(1) if wt else '',thread=thread.group(1).strip() if thread else '',material=mat,color=color,colorLabel=colorLabel,model=model))
(root/'data.js').write_text('window.PRODUCTS='+json.dumps(products,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
(root/'public-data.json').write_text(json.dumps(products,ensure_ascii=False,indent=2),encoding='utf-8')
print(len(products),len(set(p['model'] for p in products)))
