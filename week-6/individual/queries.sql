-- 1. Võrreldavate täisaastate müügitulu ja kaetus.
SELECT
    DATE_TRUNC('year', sale_date)::date AS aasta,
    COUNT(DISTINCT DATE_TRUNC('month', sale_date)) AS kaetud_kuud,
    SUM(total_price) AS muugitulu
FROM sales
WHERE store_location = 'Tartu'
  AND sale_date >= DATE '2023-01-01'
  AND sale_date < DATE '2025-01-01'
GROUP BY 1
ORDER BY 1;

-- 2. Kuutulud ning üksikute hilisemate kirjete kontroll.
SELECT
    DATE_TRUNC('month', sale_date)::date AS kuu,
    COUNT(*) AS muugiridu,
    MIN(sale_date)::date AS esimene_muugipaev,
    MAX(sale_date)::date AS viimane_muugipaev,
    SUM(total_price) AS muugitulu
FROM sales
WHERE store_location = 'Tartu'
  AND sale_date IS NOT NULL
GROUP BY 1
ORDER BY 1;

-- 3. Toodete panus muutusse: 2024 miinus 2023.
WITH product_totals AS (
    SELECT
        product_id,
        COALESCE(SUM(total_price) FILTER (WHERE sale_date < DATE '2024-01-01'), 0) AS tulu_2023,
        COALESCE(SUM(total_price) FILTER (WHERE sale_date >= DATE '2024-01-01'), 0) AS tulu_2024
    FROM sales
    WHERE store_location = 'Tartu'
      AND product_id IS NOT NULL
      AND sale_date >= DATE '2023-01-01'
      AND sale_date < DATE '2025-01-01'
    GROUP BY product_id
)
SELECT
    t.product_id,
    COALESCE(p.product_name, 'Toode ' || t.product_id::text) AS toode,
    t.tulu_2023,
    t.tulu_2024,
    t.tulu_2024 - t.tulu_2023 AS muutus_eurodes
FROM product_totals AS t
LEFT JOIN products AS p ON p.product_id = t.product_id
ORDER BY ABS(t.tulu_2024 - t.tulu_2023) DESC, t.product_id;
