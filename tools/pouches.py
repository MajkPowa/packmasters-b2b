from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
specs=[
("DP-XS","Doypack mini","Doypacky","Mini plochý spodní klín","30–50 g","Drobné vzorky, čaj, koření","Matná bílá","white",.72,1.14,.14,"stand"),
("DP-S","Doypack malý","Doypacky","Stojací sáček","50–100 g","Koření, sušené ovoce, doplňky","Mintová","mint",.82,1.30,.19,"stand"),
("DP-M","Doypack střední","Doypacky","Stojací sáček","100–250 g","Ořechy, káva, sušené směsi","Matná černá","black",.94,1.50,.25,"stand"),
("DP-L","Doypack velký","Doypacky","Stojací sáček","250–500 g","Káva, superpotraviny, snacky","Matná bílá","white",1.12,1.64,.31,"stand"),
("DP-XL","Doypack XL","Doypacky","Stojací sáček","500 g–1 kg","Sypké směsi, snacky, výživa","Mintová","mint",1.27,1.85,.38,"stand"),
("DP-XXL","Doypack XXL","Doypacky","Stojací sáček","1–2 kg","Sypké výrobky, menší balení krmiv","Matná černá","black",1.47,2.03,.48,"stand"),
("DP-SP-S","Doypack s výpustí S","Doypacky","Stojací sáček s výpustí","100–250 ml","Poptávka na tekuté či viskózní směsi","Matná bílá","white",.82,1.35,.23,"spout"),
("DP-SP-L","Doypack s výpustí L","Doypacky","Stojací sáček s výpustí","500 ml–1 l","Poptávka na tekuté či viskózní směsi","Mintová","mint",1.15,1.66,.35,"spout"),
("BAG-BOX","Pytel s plochým dnem","Velkoobjemové pytle","Flat-bottom / box pouch","1–3 kg","Káva, sypké produkty, granule","Matná bílá","white",1.30,1.88,.44,"box"),
("BAG-GUSSET-M","Pytel s bočním klínem M","Velkoobjemové pytle","Boční klín","3–5 kg","Krmiva, granule, sypké výrobky","Mintová","mint",1.48,2.12,.55,"bag"),
("BAG-GUSSET-L","Pytel s bočním klínem L","Velkoobjemové pytle","Boční klín","5–10 kg","Větší balení granulí a krmiv","Matná černá","black",1.70,2.38,.66,"bag"),
("BAG-GUSSET-XL","Pytel s bočním klínem XL","Velkoobjemové pytle","Boční klín","10–20 kg","Velkoobjemová balení krmiv a granulí","Matná bílá","white",1.96,2.65,.78,"bag"),
]
rows=[]
for sku,title,cat,typ,fill,use,colorLabel,color,w,h,d,geometry in specs:
 rows.append(dict(sku='PM-'+sku,title=title+' · '+fill,name=title,category=cat,family=title,kind=geometry,volume=None,weight=None,thread='',material='',color='concept-'+color,colorLabel=colorLabel,model='flex-'+sku.lower(),concept=True,targetFill=fill,format=typ,use=use,visual=dict(w=w,h=h,d=d,color=color)))
(root/'pouches.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(root/'pouches.js').write_text('window.POUCH_CONCEPTS='+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
