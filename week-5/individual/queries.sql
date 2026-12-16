-- Nädal 5, roll C: Liisi operatsioonide vaade

-- 1. Müügitulu ja selle osakaal müügikoha järgi.
-- Puuduv müügikoht tähistab e-poodi.
WITH myygikohad AS (
    SELECT
        COALESCE(store_location, 'Online') AS myygikoht,
        SUM(total_price) AS tulu
    FROM public.sales
    GROUP BY 1
)
SELECT
    myygikoht,
    tulu,
    ROUND(100.0 * tulu / NULLIF(SUM(tulu) OVER (), 0), 1) AS osakaal_pct
FROM myygikohad
ORDER BY tulu DESC;

-- 2. Laoseis tootekategooriate lõikes.
-- Arvestame jaanuaris ja veebruaris 2025 uuendatud kirjeid.
-- Negatiivsed kogused jätame välja.
SELECT
    p.category AS kategooria,
    SUM(i.quantity_available) AS laokogus,
    COUNT(*) AS arvestatud_kirjeid
FROM public.inventory i
JOIN public.products p ON i.product_id = p.product_id
WHERE i.quantity_available >= 0
  AND i.last_updated >= DATE '2025-01-01'
  AND i.last_updated < DATE '2025-03-01'
GROUP BY p.category
ORDER BY laokogus DESC;

-- 3. Mitu laokirjet jäi alla tellimispiiri?
-- Sama toodet arvestame igas asukohas eraldi.
SELECT
    p.category AS kategooria,
    COUNT(*) AS arvestatud_kirjeid,
    COUNT(*) FILTER (
        WHERE i.quantity_available < i.reorder_point
    ) AS alla_tellimispiiri
FROM public.inventory i
JOIN public.products p ON i.product_id = p.product_id
WHERE i.quantity_available >= 0
  AND i.last_updated >= DATE '2025-01-01'
  AND i.last_updated < DATE '2025-03-01'
GROUP BY p.category
ORDER BY alla_tellimispiiri DESC;
