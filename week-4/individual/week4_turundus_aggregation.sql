-- =====================================================================
-- DACA Nädal 4: SQL agregatsioon
-- Roll D: Turunduskampaaniate ROI (UrbanStyle G2)
-- Autor: Virko Kuusk
-- Tabelid: sales, web_logs
-- =====================================================================
-- Reegel: web_logs ja sales ei ole omavahel seotud (puudub session_id / sale_id).
-- Kui ühendada sales otse web_logs-iga, kasvaks käive umbes 12 korda.
-- Seetõttu koondan veebilogi enne ühendamist ÜHEKS reaks kliendi kohta:
--   * kanalinimed puhastan (LOWER + TRIM + CASE WHEN),
--   * kui klient puutus ühte kanalit, saab ta selle kanali,
--   * kui mitut, saab ta rühma 'mitu kanalit'.
-- Müügid, mille klienti veebilogis ei ole, saavad rühma 'veebilogis puudub'.
-- =====================================================================


-- ---------------------------------------------------------------------
-- PÄRING 1: Turunduskanalite koondandmed (GROUP BY + CTE)
-- Kontroll: kogukaive veeru summa = SELECT SUM(total_price) FROM sales; (2 909 177,98)
-- ---------------------------------------------------------------------
WITH kanal AS (
  SELECT
    customer_id,
    CASE
      WHEN LOWER(TRIM(source)) IN ('google', 'google_ads') THEN 'google_ads'
      WHEN LOWER(TRIM(source)) IN ('google organic', 'google_organic') THEN 'google_organic'
      WHEN LOWER(TRIM(source)) IN ('fb', 'facebook', 'facebook ads', 'facebook_ads', 'fb_ads') THEN 'facebook'
      WHEN LOWER(TRIM(source)) IN ('ig', 'instagram', 'instagram_ads', 'ig_ads') THEN 'instagram'
      WHEN LOWER(TRIM(source)) = 'email_campaign' THEN 'email'
      ELSE LOWER(TRIM(source))
    END AS kanal_puhas
  FROM web_logs
  WHERE customer_id IS NOT NULL AND source IS NOT NULL
),
kliendi_kanal AS (
  SELECT
    customer_id,
    CASE WHEN COUNT(DISTINCT kanal_puhas) = 1
         THEN MIN(kanal_puhas)
         ELSE 'mitu kanalit' END AS kanal
  FROM kanal
  GROUP BY customer_id
)
SELECT
  COALESCE(k.kanal, 'veebilogis puudub') AS turunduskanal,
  COUNT(DISTINCT o.customer_id) AS kliente,
  COUNT(*) AS tellimusi,
  SUM(o.total_price) AS kogukaive,
  ROUND(AVG(o.total_price), 2) AS keskmine_tellimus
FROM sales o
LEFT JOIN kliendi_kanal k ON o.customer_id = k.customer_id
GROUP BY COALESCE(k.kanal, 'veebilogis puudub')
ORDER BY kogukaive DESC;


-- ---------------------------------------------------------------------
-- PÄRING 2: Kanali efektiivsus (CTE + HAVING) - müük kliendi kohta
-- HAVING > 30 tellimust: väiksema arvu puhul on keskmine liiga juhuslik.
-- (Kontrolli enne esitamist, et päring töötab.)
-- ---------------------------------------------------------------------
WITH kanal AS (
  SELECT
    customer_id,
    CASE
      WHEN LOWER(TRIM(source)) IN ('google', 'google_ads') THEN 'google_ads'
      WHEN LOWER(TRIM(source)) IN ('google organic', 'google_organic') THEN 'google_organic'
      WHEN LOWER(TRIM(source)) IN ('fb', 'facebook', 'facebook ads', 'facebook_ads', 'fb_ads') THEN 'facebook'
      WHEN LOWER(TRIM(source)) IN ('ig', 'instagram', 'instagram_ads', 'ig_ads') THEN 'instagram'
      WHEN LOWER(TRIM(source)) = 'email_campaign' THEN 'email'
      ELSE LOWER(TRIM(source))
    END AS kanal_puhas
  FROM web_logs
  WHERE customer_id IS NOT NULL AND source IS NOT NULL
),
kliendi_kanal AS (
  SELECT
    customer_id,
    CASE WHEN COUNT(DISTINCT kanal_puhas) = 1
         THEN MIN(kanal_puhas)
         ELSE 'mitu kanalit' END AS kanal
  FROM kanal
  GROUP BY customer_id
),
kanali_muuk AS (
  -- CTE 1: kanali kogumüük ja tellimuste arv
  SELECT
    COALESCE(k.kanal, 'veebilogis puudub') AS turunduskanal,
    COUNT(*) AS tellimusi,
    SUM(o.total_price) AS kogukaive
  FROM sales o
  LEFT JOIN kliendi_kanal k ON o.customer_id = k.customer_id
  GROUP BY COALESCE(k.kanal, 'veebilogis puudub')
),
kanali_kliendid AS (
  -- CTE 2: kanali unikaalsete klientide arv
  SELECT
    COALESCE(k.kanal, 'veebilogis puudub') AS turunduskanal,
    COUNT(DISTINCT o.customer_id) AS kliente
  FROM sales o
  LEFT JOIN kliendi_kanal k ON o.customer_id = k.customer_id
  GROUP BY COALESCE(k.kanal, 'veebilogis puudub')
)
SELECT
  m.turunduskanal,
  m.tellimusi,
  m.kogukaive,
  c.kliente,
  ROUND(m.kogukaive / c.kliente, 2) AS muuk_kliendi_kohta
FROM kanali_muuk m
JOIN kanali_kliendid c ON m.turunduskanal = c.turunduskanal
GROUP BY m.turunduskanal, m.tellimusi, m.kogukaive, c.kliente
HAVING m.tellimusi > 30
ORDER BY muuk_kliendi_kohta DESC;


-- ---------------------------------------------------------------------
-- PÄRING 3: Kampaaniate kuised trendid 2024 (GROUP BY + HAVING)
-- HAVING > 5 tellimust kuus: jätab välja väga väikesed kanali-kuu rühmad.
-- ---------------------------------------------------------------------
WITH kanal AS (
  SELECT
    customer_id,
    CASE
      WHEN LOWER(TRIM(source)) IN ('google', 'google_ads') THEN 'google_ads'
      WHEN LOWER(TRIM(source)) IN ('google organic', 'google_organic') THEN 'google_organic'
      WHEN LOWER(TRIM(source)) IN ('fb', 'facebook', 'facebook ads', 'facebook_ads', 'fb_ads') THEN 'facebook'
      WHEN LOWER(TRIM(source)) IN ('ig', 'instagram', 'instagram_ads', 'ig_ads') THEN 'instagram'
      WHEN LOWER(TRIM(source)) = 'email_campaign' THEN 'email'
      ELSE LOWER(TRIM(source))
    END AS kanal_puhas
  FROM web_logs
  WHERE customer_id IS NOT NULL AND source IS NOT NULL
),
kliendi_kanal AS (
  SELECT
    customer_id,
    CASE WHEN COUNT(DISTINCT kanal_puhas) = 1
         THEN MIN(kanal_puhas)
         ELSE 'mitu kanalit' END AS kanal
  FROM kanal
  GROUP BY customer_id
)
SELECT
  COALESCE(k.kanal, 'veebilogis puudub') AS turunduskanal,
  TO_CHAR(o.sale_date, 'YYYY-MM') AS kuu,
  COUNT(*) AS tellimusi,
  SUM(o.total_price) AS kogukaive,
  COUNT(DISTINCT o.customer_id) AS kliente
FROM sales o
LEFT JOIN kliendi_kanal k ON o.customer_id = k.customer_id
WHERE o.sale_date >= '2024-01-01'
  AND o.sale_date < '2025-01-01'
GROUP BY COALESCE(k.kanal, 'veebilogis puudub'), TO_CHAR(o.sale_date, 'YYYY-MM')
HAVING COUNT(*) > 5
ORDER BY kuu, kogukaive DESC;
