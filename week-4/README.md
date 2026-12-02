# Nädal 4: SQL agregatsioon (Roll D, turunduskampaaniate ROI)

## Kontekst
UrbanStyle G2 tiimitöö: Kristi Tamm vajab juhatuse koosolekuks koondnumbreid. Iga tiimiliige katab ühe domeeni (müük, kliendid, inventuur, turundus). Minu roll oli D, turunduskampaaniate ROI.

Tiimi ühine esitlus: [UrbanStyle G2 Nädal 4 esitlus](https://docs.google.com/presentation/d/17S_SlFMHLkdP9WDCvp0PpUBJwO9S7kaaCtvrri3pVv4/edit)

## Minu osa
Fail: [individual/week4_turundus_aggregation.sql](individual/week4_turundus_aggregation.sql)

Tabelid: `sales`, `web_logs`

1. Kanalite koondandmed: puhastasin `source` veeru kanalinimed (LOWER, TRIM, CASE WHEN) ja koondasin veebilogi CTE-ga üheks reaks kliendi kohta.
2. Kanali efektiivsus: kaks CTE-d (kanali käive ja kliendid), müük kliendi kohta, HAVING.
3. Kuised trendid 2024: GROUP BY kanal ja kuu, HAVING > 5 tellimust kuus.

## Peamised leiud
- Umbes 75% käibest (2,18 mln €) tuleb klientidelt, kes puutusid mitut kanalit, seega ühele kanalile ei saa käivet ausalt omistada.
- Umbes 13% käibest (383 tuhat €) ei ole veebilogis seotud.
- Üksikutest kanalitest on suurim google_organic (91 336 €, 100 klienti).
- Kontroll: kanalite käibe summa on 2 909 177,98 €, mis ühtib `SUM(total_price)` tulemusega `sales` tabelist.

## Piirangud
`web_logs` ja `sales` ei ole omavahel seotud (puudub session_id), seega kanali ROI-d ei saa täpselt mõõta. Kampaaniate kulud puuduvad.

## AI kasutamine
Kasutasin AI-d SQL päringute samm-sammulise kirjutamise abimehena ja veateadete selgitamiseks ning esitluse koostamiseks. Päringud käivitasin ise Supabase'is ja kontrollisin kogukäibe summa.
