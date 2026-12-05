# PackMasters — UI/UX a design systém 2027

## Vizuální směr
**Industrial editorial**: čistota skutečného velkoobchodního katalogu, černobílý základ, mintový signál. Výrazné titulky a úsporné produktové informace. Bez fiktivních skladových zásob, ceníků, certifikátů nebo tvrzení o pozici dodavatele.

### Paleta a použití
| Token | HEX | Role |
|---|---|---|
| Ink | #111512 | logotyp, titulky, primární CTA na světlém hero, tmavé sekce |
| Paper | #FFFFFF | obsah, katalog, formuláře |
| Surface | #F5F6F3 | světlé plochy, produktové pozadí |
| Mint | #9FF1C8 | akcent, výzvy na tmavém pozadí, návrhové štítky |
| Mint dark | #236348 | kontrastní aktivní text a odkazy |
| Muted | #565D59 | doplňkový text |
| Line | #DADDD8 | hranice, optické oddělení |
Mint je akcent, ne dominantní pozadí. Světlý mint nese černý text; na bílém podkladu se používá tmavé mintové písmo. Barevná odlišnost sortimentu je doplněna textovými označeními.

### Typografie
- Inter variable, 100–900, lokálně uložený WOFF2. OFL licence v assets/Inter-OFL.txt, zdroj: https://github.com/google/fonts/tree/main/ofl/inter
- Nadpis H1 64–130 px desktop, 45–78 px mobil, 800, optické prostrkání −0,065 em (mobil −0,055 em), řádkování 0,94.
- H2 43–84 px, 800, řádkování 0,98. Krátký editorial text ve dvou řádcích.
- H3 21 px / 700–800, běžný text 15–18 px / 1,55–1,7.
- Microtext 10–12 px, SKU monospace (Consolas/fallback), neslouží jako jediný nosič významu.

### Ikonografie
Jeden 24×24 SVG grid, stroke 1,65, kulaté konce a spoje. 11 symbolů: šipka, diagonální odkaz, krabice, vrstvy, specifikace, potvrzení, pytel, menu, kapka, šálek, stopa. Žádné směšování ikonových knihoven. Dekorativní SVG neobsahují samostatný tab stop; tlačítka mají text či popisek.

### Layout
- Desktop: 5vw okraj (20–88 px); full-bleed hero přes celou výšku viewportu po odečtení topbaru a headeru; pod hero čtyři měřitelné informace. 16px karta, 20px dialog, pilulkové CTA, 8px pole.
- Produktové kategorie: mřížka 5/3/2 podle šířky, 9 na velkých obrazovkách. Mintová plocha odlišuje poptávkové flexibilní formáty.
- Katalog: 240px sticky filtr, 3/2 produktové sloupce. Mobil překlápí filtry do dvou sloupců; dostupná navigace i RFQ badge.
- Tmavý blok flexibilních obalů: fyzicky renderované sáčky a pytle; 12 návrhových typů od malého sáčku po velký klínový pytel. Nejde o přesný CAD ani dodavatelské specifikace.
- Motion: drobný posun karet a CTA, žádné vynucené animace. Respektuje prefers-reduced-motion.

## Informační architektura
1. Hero — jasná nabídka a dvě cesty: katalog a flexibilní řada.
2. Kategorie — okamžitá navigace do typu.
3. Flexibilní řada — jasné typy, poptávkové parametry, oddělený status.
4. Katalog — 148 položek (136 SKU KUMO + 12 návrhových), produktové linie, kategorie, hledání, materiál, objem, cílová náplň, barva, závit/typ, řazení.
5. Odvětví — potraviny/nápoje, kosmetika, chemie, výživa, káva, krmiva, pivovary/vinařství, zemědělství.
6. Spolupráce — výběr, specifikace, ověření dodavatele, individuální nabídka.
7. RFQ — výběr kusů, firma, IČO, místo, kontakt, četnost a poznámka; pro návrhové formáty také volitelné údaje o náplni, rozměrech, materiálu/bariéře, uzávěru a potisku; stáhnout, kopírovat, otevřít e-mail bez příjemce.

## Poptávkový UX a data
- Dvě odlišné linie: existující KUMO SKU v public-data.json (beze změn) a nezávazné návrhové položky PM-* v pouches.json.
- Poptávková linie má 8 stojacích Doypack formátů (včetně dvou s výpustí) a 4 velkoobjemové formáty (flat-bottom a boční klín). Uváděné gramáže nebo objemy jsou **cílové zadání**, nikoli deklarovaná nosnost, rozměr nebo garantovaný objem.
- Poptávka na flexibilní obal musí vyjasnit materiál/vrstvy, bariérové vlastnosti, rozměry, kompatibilitu s náplní, potisk, uzávěr a testování. Dokumentace výrobce a potvrzení vhodnosti, zejména pro potraviny, krmiva a tlakové plnění, jsou povinným krokem před závaznou nabídkou.
- Detail zobrazuje skutečný vlastní 3D mesh (GLB), render a status formátu; GLB lze otočit/stáhnout.
- Poptávkový košík v lokálním prohlížeči; žádné automatické odeslání ani platby. Export odliší koncepty od katalogu KUMO.
- Přístupnost: focus-visible, textové názvy, aria-live počty, nativní dialog se zavřením, reduced motion. Před běžným obchodním launch potvrdit provozovatele a kontaktní adresu. Náhled zůstává noindex.

## Reprodukovatelnost
- Generování dat: python tools/pouches.py
- Blender: -b -t 4 --python tools/render-pouches.py
- Regresní test: python tools/test.py [url]

Technické zdroje jsou na přání uživatele skryty z hlavní stránky a dostupné jen v rozbalovacím detailu konkrétního produktu; žádné souhrnné technické karty.
