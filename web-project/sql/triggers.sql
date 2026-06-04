CREATE OR REPLACE FUNCTION trg_recalculate_order_total()
RETURNS TRIGGER AS $$
DECLARE
    v_order_id  BIGINT;
    v_new_total NUMERIC;
BEGIN
    IF TG_OP = 'DELETE' THEN
        v_order_id := OLD.order_id;
    ELSE
        v_order_id := NEW.order_id;
    END IF;

    SELECT COALESCE(SUM(dish_price * quantity), 0)
    INTO v_new_total
    FROM main_orderitems
    WHERE order_id = v_order_id;

    UPDATE main_orders
    SET total_price = v_new_total
    WHERE id = v_order_id;

    RAISE NOTICE 'Заказ id=% — итоговая сумма пересчитана: %', v_order_id, v_new_total;

    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER trg_orderitem_update_total
AFTER INSERT OR UPDATE OR DELETE ON main_orderitems
FOR EACH ROW
EXECUTE FUNCTION trg_recalculate_order_total();


CREATE OR REPLACE FUNCTION trg_check_dish_price_weight()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.price <= 0 THEN
        RAISE EXCEPTION
            'Цена блюда "%" должна быть больше 0, получено: %',
            NEW.name, NEW.price;
    END IF;

    IF NEW.weight <= 0 THEN
        RAISE EXCEPTION
            'Вес блюда "%" должен быть больше 0, получено: %',
            NEW.name, NEW.weight;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER trg_dish_price_weight_check
BEFORE INSERT OR UPDATE ON main_dishes
FOR EACH ROW
EXECUTE FUNCTION trg_check_dish_price_weight();


CREATE OR REPLACE FUNCTION trg_lock_final_order_status()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.status IN ('completed', 'cancelled') AND NEW.status <> OLD.status THEN
        RAISE EXCEPTION
            'Нельзя изменить статус заказа №% — он уже "%". Изменение на "%" запрещено.',
            OLD.id, OLD.status, NEW.status;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER trg_order_status_lock
BEFORE UPDATE ON main_orders
FOR EACH ROW
EXECUTE FUNCTION trg_lock_final_order_status();
