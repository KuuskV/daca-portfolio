# Nädal 5: Liisi operatsioonide vaade

Minu roll oli C. Tegin UrbanStyle’i operatsioonide vaate, mis näitab müügitulu müügikoha järgi ja laoseisu tootekategooriate lõikes.

![Liisi operatsioonide vaade](operations-dashboard.png)

## Peamised leiud

- **Müük:** Tallinn tõi 1,09 mln eurot ehk 37,5% kogu müügitulust. E-pood jäi Tallinnast maha vaid umbes 85 000 euroga.
- **Laoseis:** Meesteriideid oli laos kõige rohkem (77 701 ühikut), kuid 49 laokirjet 267-st (18,4%) jäi alla tellimispiiri. Sama toodet arvestasin igas asukohas eraldi. Soovitasin Liisil üle vaadata, milliseid meesteriideid ja kuhu on vaja juurde tellida.

## Tööriistad ja disain

Kasutasin Supabase’i SQL Editorit, Pythonit, pandas’t, Plotlyt ja Streamliti. Valisin tulpdiagrammid, et müügikohti ja kategooriaid oleks lihtne võrrelda. Paigutasin graafikud kõrvuti ja kasutasin UrbanStyle’i türkiisrohelist põhivärvi (`#009B8D`).

Laoseisu puhul arvestasin 2025. aasta jaanuaris ja veebruaris uuendatud kirjeid ning jätsin negatiivsed kogused välja. Müügitulu laetakse Supabase’ist; laoseisu graafik kasutab SQL-päringu salvestatud koondtulemusi. Päringud on failis [queries.sql](queries.sql).

## AI kasutamine

Kasutasin AI-d Supabase’i ühenduse veaotsinguks, Plotly paigutuse kohandamiseks ja järelduste sõnastuse lihtsustamiseks. Kontrollisin tulemusi Supabase’i päringutega.

## Tiimi koondvaade

[UrbanStyle G2: investori koondvaade (slaid 5)](https://docs.google.com/presentation/d/1GAFoW5V17czYVwWCB2A78J3brojfkoeCm3aXFH7U_Yk/edit#slide=id.h5831a9d20893cde3_16_17)

Tiimi soovitus Kristile oli arendada e-poodi edasi ja parandada meesteriiete laoplaneerimist.
