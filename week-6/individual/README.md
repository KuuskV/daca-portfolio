# Tartu kaupluse müügitulu | Roll B

2024. aastal kasvas Tartu müügitulu võrreldes 2023. aastaga **13,4%**, **229 316,99 eurolt 260 044,23 euroni**. Dashboard näitab kuutrendi, aastavõrdlust ja suurimaid muutusi toodete müügitulus.

![Tartu dashboard: juhtide kokkuvõte, kolm graafikut ja andmelugu](week6_tartu_dashboard_screenshot.png)

## Meetod ja disain

- **Periood:** 1. jaanuar 2023 kuni 31. detsember 2024. Hilisemad müügiread on võrdlusest väljas: 2025. aasta kevadest puudub kuude järjepidev katvus ning detsembris 2025 ja juunis 2026 on kummaski vaid kolm Tartu müügirida.
- **Müügitulu:** Supabase’i tabeli `sales` välja `total_price` summa, filtreeritud `store_location = 'Tartu'`. Tootepõhine muutus on 2024. aasta müügitulu miinus 2023. aasta müügitulu; kui tootel ühel aastal müügiridu ei olnud, käsitletakse võrdluses selle aasta summat nullina. Tooted rühmitatakse ID järgi ja nimed lisatakse tabelist `products`.
- **Visuaalid:** Kuujoonel on Tallinna sama perioodi keskmine kuutulu võrdluspunktina ja Tartu tipukuu märgistatud. Aastagraafik tõstab esile kasvuprotsendi. Horisontaalne tootegraafik näitab kolme suurimat kasvu ja kolme suurimat langust eurodes.

[SQL-i kontrollpäringud](queries.sql) · [Andmelugu](week6_tartu_narrative.md) · [Juhtide kokkuvõte](week6_executive_summary.md) · [Minu slaid ja tiimi koondvaade](../team/week6_team_combined_view.md)

## Käivita lokaalselt

Käivita järgmised käsud kaustas `week-6/individual`. Vajad enda UrbanStyle’i Supabase’i ligipääsu; portfoolios pole andmebaasi paroole ega tehingutaseme andmeid. Avalik Streamliti link pole veel lisatud.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run tartu.py
```

Enne viimast käsku lisa lokaalsesse `.env` faili või keskkonnamuutujatesse oma `SUPABASE_URL`, `SUPABASE_KEY`, `SUPABASE_EMAIL` ja `SUPABASE_PASSWORD`. Kasutajal peab olema lugemisõigus tabelitele `sales` ja `products`. Ära lisa `.env` faili GitHubi.
