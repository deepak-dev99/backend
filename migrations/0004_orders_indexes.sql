-- The order-list query joins on these columns but none of them were
-- indexed (only the *_pkey / uuid-unique indexes existed). Harmless at
-- today's data size (the query already runs in ~0.2ms), but these keep
-- it fast as order volume grows instead of degrading to a sequential
-- scan over every order/item.
CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON order_items (order_id);
CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders (customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_subcustomer_id ON orders (subcustomer_id);
