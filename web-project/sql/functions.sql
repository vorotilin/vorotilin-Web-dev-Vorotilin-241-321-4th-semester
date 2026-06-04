CREATE OR REPLACE FUNCTION get_final_price(p_dish_id BIGINT)
RETURNS NUMERIC AS $$
DECLARE
    v_price        NUMERIC;
    v_discount     SMALLINT := 0;
    v_promo_active BOOLEAN  := FALSE;
BEGIN
    SELECT
        d.price,
        COALESCE(p.discount_percent, 0),
        (p.id IS NOT NULL
         AND p.started_at <= NOW()
         AND (p.finished_at IS NULL OR p.finished_at >= NOW()))
    INTO v_price, v_discount, v_promo_active
    FROM main_dishes d
    LEFT JOIN main_promotions p ON p.id = d.promotion_id
    WHERE d.id = p_dish_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Блюдо с id=% не найдено', p_dish_id;
    END IF;

    IF v_promo_active AND v_discount > 0 THEN
        RETURN ROUND(v_price * (1 - v_discount::NUMERIC / 100), 2);
    END IF;

    RETURN v_price;
END;
$$ LANGUAGE plpgsql STABLE;


CREATE OR REPLACE FUNCTION get_category_dish_count()
RETURNS TABLE(category_name TEXT, total INT, available INT) AS $$
BEGIN
    RETURN QUERY
    SELECT
        c.name::TEXT,
        COUNT(d.id)::INT,
        COUNT(d.id) FILTER (WHERE d.is_available = TRUE)::INT
    FROM main_categories c
    LEFT JOIN main_dishes d ON d.category_id = c.id
    GROUP BY c.id, c.name
    ORDER BY c.name;
END;
$$ LANGUAGE plpgsql STABLE;

CREATE OR REPLACE FUNCTION get_category_dish_count(p_category_id BIGINT)
RETURNS TABLE(category_name TEXT, total INT, available INT) AS $$
BEGIN
    RETURN QUERY
    SELECT
        c.name::TEXT,
        COUNT(d.id)::INT,
        COUNT(d.id) FILTER (WHERE d.is_available = TRUE)::INT
    FROM main_categories c
    LEFT JOIN main_dishes d ON d.category_id = c.id
    WHERE c.id = p_category_id
    GROUP BY c.id, c.name;
END;
$$ LANGUAGE plpgsql STABLE;


CREATE OR REPLACE FUNCTION get_expired_ingredients()
RETURNS TABLE(ingredient_name TEXT, ingredient_unit TEXT, expired_days INT) AS $$
DECLARE
    curs CURSOR FOR
        SELECT name AS ing_name, unit AS ing_unit, expiration_date
        FROM main_ingredients
        WHERE expiration_date < CURRENT_DATE
        ORDER BY expiration_date;
    rec RECORD;
BEGIN
    OPEN curs;
    LOOP
        FETCH curs INTO rec;
        EXIT WHEN NOT FOUND;
        ingredient_name := rec.ing_name;
        ingredient_unit := rec.ing_unit;
        expired_days    := (CURRENT_DATE - rec.expiration_date)::INT;
        RETURN NEXT;
    END LOOP;
    CLOSE curs;
END;
$$ LANGUAGE plpgsql STABLE;


CREATE OR REPLACE FUNCTION get_top_hits(p_limit BIGINT DEFAULT 5)
RETURNS TABLE(
    dish_id     BIGINT,
    dish_name   TEXT,
    category    TEXT,
    price       NUMERIC,
    final_price NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        d.id,
        d.name::TEXT,
        c.name::TEXT,
        d.price,
        get_final_price(d.id)
    FROM main_dishes d
    JOIN main_categories c ON c.id = d.category_id
    WHERE d.is_available = TRUE AND d.feature = 'hit'
    ORDER BY d.created_at DESC
    LIMIT p_limit;
END;
$$ LANGUAGE plpgsql STABLE;


CREATE OR REPLACE FUNCTION get_order_stats()
RETURNS TABLE(
    status_code  TEXT,
    status_label TEXT,
    order_count  INT,
    total_sum    NUMERIC
) AS $$
DECLARE
    status_labels TEXT[][] := ARRAY[
        ['new',        'Новый'],
        ['preparing',  'Готовится'],
        ['delivering', 'Доставляется'],
        ['completed',  'Выполнен'],
        ['cancelled',  'Отменён']
    ];
    i       INT;
    v_label TEXT;
    v_count INT;
    v_sum   NUMERIC;
BEGIN
    FOR i IN 1..array_length(status_labels, 1) LOOP
        v_label := status_labels[i][1];

        SELECT COUNT(*), COALESCE(SUM(total_price), 0)
        INTO v_count, v_sum
        FROM main_orders
        WHERE status = v_label;

        status_code  := v_label;
        status_label := status_labels[i][2];
        order_count  := v_count;
        total_sum    := v_sum;
        RETURN NEXT;
    END LOOP;
END;
$$ LANGUAGE plpgsql STABLE;


CREATE OR REPLACE PROCEDURE apply_promo_discount(
    OUT affected  INT,
    p_percent     NUMERIC DEFAULT 10
) AS $$
DECLARE
    v_dish  RECORD;
    v_count INT := 0;
BEGIN
    IF p_percent <= 0 OR p_percent >= 100 THEN
        RAISE EXCEPTION 'Процент скидки должен быть от 1 до 99, получено: %', p_percent;
    END IF;

    FOR v_dish IN
        SELECT id, price FROM main_dishes
        WHERE feature = 'promo' AND is_available = TRUE
    LOOP
        UPDATE main_dishes
        SET price = ROUND(price * (1 - p_percent / 100), 2)
        WHERE id = v_dish.id;
        v_count := v_count + 1;
    END LOOP;

    affected := v_count;
    RAISE NOTICE 'Скидка % процентов применена к % блюдам', p_percent, v_count;
END;
$$ LANGUAGE plpgsql;


CREATE OR REPLACE PROCEDURE cancel_old_orders(
    OUT updated INT,
    p_days      INT DEFAULT 7
) AS $$
DECLARE
    v_count INT;
BEGIN
    IF p_days <= 0 THEN
        RAISE EXCEPTION 'Количество дней должно быть > 0';
    END IF;

    UPDATE main_orders
    SET status = 'cancelled'
    WHERE status = 'new'
      AND created_at < NOW() - (p_days || ' days')::INTERVAL;

    GET DIAGNOSTICS v_count = ROW_COUNT;
    updated := v_count;

    RAISE NOTICE 'Отменено % заказов старше % дней', v_count, p_days;
END;
$$ LANGUAGE plpgsql;


CREATE OR REPLACE PROCEDURE refresh_materialized_views()
LANGUAGE plpgsql AS $$
BEGIN
    REFRESH MATERIALIZED VIEW mv_category_stats;
    REFRESH MATERIALIZED VIEW mv_revenue_stats;
    RAISE NOTICE 'Материализованные представления обновлены';
END;
$$;
