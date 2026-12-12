-- The existing /api/customer/customer/{id} DELETE route already assumed
-- these columns existed, but they never did (and it filtered on the wrong
-- column too - see routes/customer.py). Both fixed together.
ALTER TABLE customers ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE customers ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP;
