# Technické 3D podklady PackMasters — 2026-12-05

## Stav
- 136 SKU KUMO a 12 nezávazných návrhových flexibilních formátů, původní katalogová data beze změny.
- Z veřejné sitemap e-shopu výrobce bylo přímo prověřeno všech 46 produktových stránek. Žádná neobsahovala přímý odkaz na rozměrový list, CAD, STEP, DXF či PDF konkrétního výrobku. Zveřejněné parametry jsou hlavně materiál, jmenovitý objem a označení zakončení, nikoli přesný rozměrový výkres. Tyto údaje samy nestačí k ověření výrobního modelu.
- 83 SKU má odkaz na odpovídající veřejnou stránku, 12 související veřejnou variantu, 41 pouze dodané katalogové podklady a obecný přehled výrobce. To není tvrzení o dostupnosti nebo technických certifikacích.
- 29 lahvových SKU má nový model s metrickým referenčním hrdlem (24 geometrických kombinací rodina/objem/provedení/standard). Tvar, celková výška, tělo a tloušťky zůstávají ilustrační. **0 kompletních výrobních CAD potvrzených KUMO.**
- 107 SKU má ilustrační model a stav chybějícího výkresu. 12 flexibilních formátů je návrh; není znám odpovídající konkrétní výrobek/dodavatel, proto bez metrické geometrie. Nelze použít dokumentaci jiného výrobce jako důkaz totožnosti.

## Skutečné zdroje
- [Veřejný produktový katalog KUMO](https://eshop.kumopack.cz/vse/)
- [Sitemap](https://eshop.kumopack.cz/sitemap.xml)
- [Belinda 500 ml, 34 g](https://eshop.kumopack.cz/lahev-belinda-500-ml-zavit-28-410-34g/) uvádí katalogové rozhraní 28/410, materiál a objem, ne rozměry.
- [Telesto 500 ml](https://eshop.kumopack.cz/lahev-pet-telesto-500-ml-zavit-38-mm-2start-22g/) uvádí 38 mm 2START, ale ne profil ani stoupání. Nebyl zaměňován s jiným typem 38 mm.
- [Triton 750 ml](https://eshop.kumopack.cz/doza-triton-750-ml-zavit-atyp-bez-zoubku-55g/) uvádí atypické rozhraní s katalogovým průměrem 100 mm. Nelze určit, zda jde o T, E nebo I, a vlastní závit z něj přesně rekonstruovat.
- [Technické informace KUMO](https://kumopack.cz/technicke-informace/) přímo potvrzují, že technické listy se připravují a výrobkové výkresy jsou na vyžádání.
- [KUMO technická podpora](https://eshop.kumopack.cz/kontakty/) výslovně uvádí technické specifikace a výkresovou dokumentaci. [FAQ výrobce](https://eshop.kumopack.cz/caste-otazky/) potvrzuje poskytování technických listů a prohlášení.
- [ISBT Threadspecs](https://www.isbt.com/resources/isbt-threadspecs): dobrovolné referenční standardy; u výrobku se musí potvrdit typ a shoda. Výkresy nejsou výkresy společnosti KUMO:
  - [SP-410, 1165380-1 (PDF)](https://cdn.prod.website-files.com/646b9f8f61d2f66e1f5d5e20/65131e402852d0e0ba3280f6_sp410.pdf), řádky 24 a 28.
  - [SP-415, 1165381-1 (PDF)](https://cdn.prod.website-files.com/646b9f8f61d2f66e1f5d5e20/65132a7e7c303af21bae8d84_sp415.pdf), řádek 18.
  - [SP-400, 1165379-1 (PDF)](https://cdn.prod.website-files.com/646b9f8f61d2f66e1f5d5e20/65131e04b8ae2b939ebb370d_sp400.pdf), řádek 45.
  - [PCO 1881 (PDF)](https://cdn.prod.website-files.com/646b9f8f61d2f66e1f5d5e20/65131b77ef381c1c6e2c0daa_3784253-21.pdf), 3784253-21. Zápis SPCO1881 v katalogu KUMO nelze automaticky považovat za potvrzení totožnosti s PCO 1881. Je uveden jen jako související referenční výkres, nikoli jako model KUMO.

## Blender — podložené části
Všechny nové GLB a BLEND mají metr jako základní jednotku. Vytvořeny Blender 5.3, Cycles, 600×600 PNG.
Měřené údaje jsou **pouze** referenční T, E, minimální I, H, P, nikoli globální rozměr lahve a kompatibilita. H standardu je vztažena k průsečíku s ramenem; v odděleném modelu představuje referenční výšku. I je minimální hodnota, ne změřený otvor skutečného výrobku. Pro model je zvolený schematický L profil a aproximované boky závitu bez ověření skutečného L/M, rádiusů, závitového náběhu a přechodu do ramene. Referenční výška a rozměry jsou kontrolovány přímo ze souřadnic Blender meshe i exportovaného GLB; nejedná se o měření vzorku.
| Označení | T mm | E mm | I min mm | H mm | P mm | Min. plných otáček |
|---|---:|---:|---:|---:|---:|---:|
| 28/410 | 27,38 ±0,25 | 24,99 ±0,25 | 15,60 | 17,98 ±0,38 | 4,24 | 1,5 |
| 24/410 | 23,67 ±0,20 | 21,54 ±0,20 | 13,11 | 16,41 ±0,38 | 3,18 | 1,5 |
| 18/415 | 17,68 ±0,20 | 15,54 ±0,20 | 8,26 | 15,67 ±0,38 | 3,18 | 2 |
| 45/400 | 43,82 ±0,38 | 41,43 ±0,38 | 31,78 | 10,24 ±0,38 | 4,24 | 1 |

Orientační těla lahví mají orientační proporce z referenčního vzhledu a jmenovitého katalogového objemu, nikoliv z rozměrových výkresů. Pro výrobu, formu, těsnost, tlak, etiketování, dávkování či technickou kompatibilitu je tento model nevhodný. Parametry z výkresu ISBT nejsou zárukou shody konkrétního SKU.

## Co vyžádat od výrobce
Přiložený technical-request.csv obsahuje všechny položky a chybějící podklady, bez cen; technical-request-kumo.csv je samostatný seznam 136 SKU k vyžádání od KUMO a technical-request-flexible.csv oddělený seznam 12 návrhových flexibilních formátů. Pro každou revizi a geometrii potřebujeme:
- výrobní výkres s revizí, SKU a jednotkami, CAD STEP/IGES/Parasolid, případně originální 3D soubor;
- výška, délka, šířka/max. Ø, přesný profil ramen, nejširší průřez, dno, opěrné plochy, rukojeti, dekorace a žebra, etiketa;
- rozměry hrdla, vnější/kořenový/vnitřní Ø, profil a stoupání závitu, počet startů, náběh, tolerance, těsnicí plochy, případná pojistka; u protikusů vnitřní závit, těsnění, víčko, dávkovací otvor, rozvinutá trubička;
- jmenovitý/po okraj objem, hmotnost, tloušťka, materiál, tolerance, případné technické deklarace konkrétní varianty;
- souhlas s publikováním geometrie a renderů.
U flexibilních obalů: potvrdit skutečného dodavatele a SKU; rozvin, šířka/výška, klín, švy, bariéra a laminát, tloušťka, uzávěr, tolerance, zkoušky a cílová náplň podle skutečných rozměrů a použití.
Kontaktní osoba ani dodavatel nebyli osloveni.

## Navazující fotogrametrická rekonstrukce
Na výslovné přání uživatele nebyl výrobce oslovován. Další iterace využívá 46 veřejných produktových fotografií a 101 vlastních Blender modelů pro 102 SKU; podrobnosti a rozdíl mezi měřenou projekcí a výrobními rozměry viz [PHOTO-RECONSTRUCTION.md](PHOTO-RECONSTRUCTION.md). Referenční metrické části zůstávají zachovány.
