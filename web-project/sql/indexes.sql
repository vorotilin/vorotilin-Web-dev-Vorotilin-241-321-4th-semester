CREATE INDEX IF NOT EXISTS idx_dishes_name
    ON main_dishes (name);

CREATE INDEX IF NOT EXISTS idx_dishes_name_lower
    ON main_dishes (lower(name));

CREATE INDEX IF NOT EXISTS idx_dishes_available_feature
    ON main_dishes (is_available, feature);

CREATE INDEX IF NOT EXISTS idx_dishes_available
    ON main_dishes (is_available)
    WHERE is_available = TRUE;

CREATE INDEX IF NOT EXISTS idx_dishes_created_at
    ON main_dishes (created_at DESC);

CREATE INDEX IF NOT EXISTS idx_dishes_category
    ON main_dishes (category_id);

CREATE INDEX IF NOT EXISTS idx_dishes_promotion
    ON main_dishes (promotion_id);

CREATE INDEX IF NOT EXISTS idx_orders_status
    ON main_orders (status);

CREATE INDEX IF NOT EXISTS idx_orders_status_paid
    ON main_orders (status, is_paid);

CREATE INDEX IF NOT EXISTS idx_orders_created_at
    ON main_orders (created_at DESC);

CREATE INDEX IF NOT EXISTS idx_promotions_dates
    ON main_promotions (started_at, finished_at);

CREATE INDEX IF NOT EXISTS idx_ingredients_expiration
    ON main_ingredients (expiration_date);

CREATE INDEX IF NOT EXISTS idx_dishingredients_dish
    ON main_dishingredients (dish_id);

CREATE INDEX IF NOT EXISTS idx_dishingredients_ingredient
    ON main_dishingredients (ingredient_id);

CREATE INDEX IF NOT EXISTS idx_dishes_tags_dish
    ON main_dishes_tags (dishes_id);
