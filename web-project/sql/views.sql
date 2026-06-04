CREATE OR REPLACE VIEW v_hit_dishes AS
SELECT
    d.id,
    d.name,
    d.price,
    d.weight,
    d.image,
    d.feature,
    d.created_at,
    c.name   AS category_name,
    c.slug   AS category_slug
FROM main_dishes d
JOIN main_categories c ON c.id = d.category_id
WHERE d.is_available = TRUE
  AND d.feature = 'hit'
ORDER BY d.created_at DESC;


CREATE OR REPLACE VIEW v_active_promotions AS
SELECT
    p.id,
    p.name,
    p.description,
    p.url,
    p.discount_percent,
    p.started_at,
    p.finished_at
FROM main_promotions p
WHERE p.started_at <= NOW()
  AND (p.finished_at IS NULL OR p.finished_at >= NOW())
ORDER BY p.started_at DESC;


CREATE OR REPLACE VIEW v_new_dishes AS
SELECT
    d.id,
    d.name,
    d.price,
    d.weight,
    d.image,
    d.created_at,
    c.name AS category_name
FROM main_dishes d
JOIN main_categories c ON c.id = d.category_id
WHERE d.is_available = TRUE
  AND d.created_at >= NOW() - INTERVAL '30 days'
ORDER BY d.created_at DESC;


CREATE OR REPLACE VIEW v_dishes_no_promo AS
SELECT
    d.id,
    d.name,
    d.price,
    d.weight,
    d.feature,
    c.name AS category_name
FROM main_dishes d
JOIN main_categories c ON c.id = d.category_id
WHERE d.is_available = TRUE
  AND d.promotion_id IS NULL
ORDER BY d.name;


CREATE MATERIALIZED VIEW IF NOT EXISTS mv_category_stats AS
SELECT
    c.id,
    c.name,
    c.slug,
    COUNT(d.id)                                        AS total_dishes,
    ROUND(AVG(d.price), 2)                             AS avg_price,
    MIN(d.price)                                       AS min_price,
    MAX(d.price)                                       AS max_price,
    COUNT(d.id) FILTER (WHERE d.feature = 'hit')       AS hits_count,
    COUNT(d.id) FILTER (WHERE d.feature = 'new')       AS new_count,
    COUNT(d.id) FILTER (WHERE d.feature = 'promo')     AS promo_count
FROM main_categories c
LEFT JOIN main_dishes d ON d.category_id = c.id AND d.is_available = TRUE
GROUP BY c.id, c.name, c.slug
ORDER BY c.name;

CREATE UNIQUE INDEX IF NOT EXISTS idx_mv_category_stats_id
    ON mv_category_stats (id);

CREATE INDEX IF NOT EXISTS idx_mv_category_stats_slug
    ON mv_category_stats (slug);


CREATE MATERIALIZED VIEW IF NOT EXISTS mv_revenue_stats AS
SELECT
    COUNT(*)                                                                    AS total_orders,
    COUNT(*) FILTER (WHERE is_paid)                                             AS paid_orders,
    COALESCE(SUM(total_price) FILTER (WHERE status = 'completed' AND is_paid), 0) AS total_revenue,
    COALESCE(AVG(total_price) FILTER (WHERE status = 'completed' AND is_paid), 0) AS avg_check,
    COALESCE(MAX(total_price), 0)                                               AS max_check,
    COALESCE(MIN(total_price) FILTER (WHERE total_price > 0), 0)                AS min_check
FROM main_orders;
