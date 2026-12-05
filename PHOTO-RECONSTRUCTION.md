# Fotografická 3D rekonstrukce KUMO Pack

## Výsledek
- 46 skutečných veřejných produktových referencí z oficiálního e-shopu; originální fotografie byly použity jako pracovní podklad, nikoli převzaty na web.
- 102 z 136 katalogových SKU má model odvozený z fotografie; 101 samostatných Blender scén, PNG a GLB. Přiřazení vychází z originálního SKU v názvu obrázku (29), fotografie vlastní produktové stránky (54) nebo výslovně označené příbuzné formy (19). Pokud je dohledaný ještě přesný snímek varianty, detail odkazuje i na něj.
- 34 SKU bez použitelné fotografie vlastní či blízké rodiny zůstává ilustrací. Nepoužíváme anonymní nebo nesouvisející produkty jako důkaz totožnosti. 12 flexibilních návrhů zůstává pouze návrhových, protože nemá potvrzeného výrobce a referenci konkrétního produktu.
- 29 SKU má částečně doložené referenční hrdlo; 26 nových fotografických scén zahrnuje toto metrické hrdlo, ostatní standardové reference zůstávají ve starších modelech. Všechny odkazy a metrické podklady z TECHNICAL-MODELS.md zůstávají dostupné.

## Metoda, ne marketingové sliby
1. Výběr skutečné reference z veřejné sitemap e-shopu https://eshop.kumopack.cz/sitemap.xml; primární a další fotografie pro každý produkt. Vizuální kontrola kontaktního archu.
2. Měření projekce: oddělení objektu od světlého pozadí, odstranění nesouvisejících symbolů, uzavření drobných mezer; u rukojeti Proteus zachován viditelný otvor. Z masky odvozeno 161 vertikálních průřezů, šířky/centra a poměr W/H.
3. Blender 5.3: pro rotační lahve přímý měřený profil, zvlášť pro Belinda 100/250/500/1000 ml, Styx, Telesto, Juliet a Oxon. U Miranda/Larisa asymetrický profil (viditelný sklon ramene a profilu, hloubka neznámá). Triton vychází z obrysu dózy a odlišného provedení bezpečnostní pojistky; není výrobním závitem.
4. Rukojeti / pumpičky / uzávěry: 3D vizuální model podle pozorovaného tvaru, nožek, prstence, gripu, žebrování, spouště či uzavření. Oberon ruční 3/4 rekonstrukce hranatého těla, šikmého ramene, odsazeného hrdla a otevřené rukojeti. Proteus a rozprašovač použily přímo doložený siluetový objem s odhadnutou hloubkou. Barva podle konkrétní katalogové varianty.
5. Známé metrické rozhraní hrdla: zachovány veřejné dobrovolné standardy ISBT. U fotografie s 28/410, 24/410 či 18/415 lze použít rozměr referenčního závitu pouze ke **kalibraci obrazových proporcí**; perspektiva a výrobní shoda nepotvrzená.
6. Vizualizace, nikoli sken/CAD: jediná fotografie nedokládá přesnou hloubku, vnitřní stěnu, toleranci, skryté strany, technologii nebo materiálové vlastnosti. Model neslouží pro výrobu, kompatibilitu závitu, etiketování nebo tlakové zkoušky. Žádná skutečná výška či šířka produktu není prohlašována za změřenou hodnotu.

## Auditní soubory a opakovatelnost
- photo-data.json: naměřené profily, souřadnice v relativních jednotkách, velikost výřezu v pixelech, odkaz na zdrojovou fotografii, metody, vazba SKU na model.
- photo-data.js: pouze data potřebná pro uživatelský detail a filtry.
- assets/technical/photo-verification.json: původ a metoda každého modelu.
- tools/fetch-photo-references.py <scan.json> <pracovní-složka> samostatně načítá veřejné fotky mimo repozitář. Vstupní scan.json se získá nástrojem tools/audit-kumo-technical.py.
- tools/photo-profiles.py a tools/render-photo-models.py: zdrojové skripty, aktuální nativní Blender soubory v assets/technical/photo-*.blend.
- tools/verify-photo-models.py: test všech souborů a zdrojů, nezávislé měření exportovaného GLB pro standardová hrdla a poměr šířky/výšky rekonstruovaných těles, kde lze přímo porovnat stejnou projekci. Není verifikací výrobního modelu.

KUMO nebylo kontaktováno a technické výkresy nebyly vyžádány.

## Studiové náhledy
Pro všech 148 variant je dostupných 138 unikátních studiových obrázků vyvedených z Blender renderů s bílým pozadím, bez změny tvaru. Ve čtyřech konkrétních SKU je na kartě navíc referenčně upravený packshot vytvořený pomocí ChatGPT Image: K004_A34_A00_02 (Belinda), Z0001_I000_01 (Styx), Z0003_H160_02 (Oberon), P008_Y55_A00_02 (Triton). Náhled je v detailu označený jako vizuální pomůcka; technická geometrie, Blender zdroj, odkaz na fotografii a GLB se nemění.

## Flexibilní obaly: realistické náhledy
Všech 12 návrhových SKU (8 doypacků, 4 flat-bottom / velkoobjemové pytle) má vlastní produktový packshot vytvořený pomocí ChatGPT Image podle skutečných fotografických předloh obdobných obalů z veřejných katalogů. Přehled jednotlivých doporučených podkladů a jejich vazby na SKU je v flex-packshots.json. Náhledy používají konceptové barvy PackMasters a neprezentují produkty cizích dodavatelů jako naše potvrzené zboží; skutečné výrobní parametry, kapacita, materiál a dostupnost jsou předmětem poptávky. Všechny samostatné 3D soubory a původní Blender náhledy zůstávají zachovány.
Katalog používá komprimované kopie WebP, které zachovávají kompozici původních PNG. Originální AI výstupy jsou uložené vedle nich.
