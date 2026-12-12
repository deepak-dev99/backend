-- Adds self-registration support to the existing customers table.
-- Both columns are additive and defaulted, so every existing row is
-- unaffected: existing admin-created customers get approval_status =
-- 'approved' automatically and keep logging in exactly as before.

ALTER TABLE customers ADD COLUMN IF NOT EXISTS business_type TEXT;
ALTER TABLE customers ADD COLUMN IF NOT EXISTS approval_status TEXT NOT NULL DEFAULT 'approved';
