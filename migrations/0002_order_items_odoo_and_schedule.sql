-- Cart items now come from Odoo (plain integer product ids), not the old
-- local product catalog (uuid ids) order_items.product_id was built for.
-- Converting an existing uuid column to text is lossless: every existing
-- value just becomes its text representation, so past orders are unaffected.
ALTER TABLE order_items ALTER COLUMN product_id TYPE TEXT USING product_id::text;

-- Per-item delivery scheduling: ProductsPage.jsx already lets a dealer pick
-- a delivery date / delivery mode / order type per cart line; these columns
-- let place-order actually persist that instead of silently dropping it.
ALTER TABLE order_items ADD COLUMN IF NOT EXISTS delivery_date DATE;
ALTER TABLE order_items ADD COLUMN IF NOT EXISTS delivery_mode TEXT;
ALTER TABLE order_items ADD COLUMN IF NOT EXISTS order_type TEXT;
