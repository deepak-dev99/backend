-- Soft-delete support for orders, matching the existing convention on
-- customers (is_deleted / deleted_at). Both columns are additive and
-- defaulted, so every existing order is unaffected and still visible.
ALTER TABLE orders ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE orders ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP;
