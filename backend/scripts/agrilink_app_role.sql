-- AgriLink SL — Phase 8.3a least-privilege application role (ARTIFACT ONLY).
-- DO NOT RUN against production until a full backup has been restored and verified
-- on a disposable database (Phase 8.2 R9). Roles are cluster-wide on Supabase.
-- Runtime must connect as agrilink_app, never postgres.

-- 1. Create the role (NOLOGIN; login is provided by the Supabase pooler mapping).
CREATE ROLE agrilink_app NOLOGIN;

-- 2. Schema usage.
GRANT USAGE ON SCHEMA agrilink TO agrilink_app;

-- 3. Application table access (no TRUNCATE / REFERENCES / TRIGGER).
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA agrilink TO agrilink_app;

-- 4. Read-only views.
GRANT SELECT ON agrilink.v_active_listings_market TO agrilink_app;
GRANT SELECT ON agrilink.v_order_fulfilment_summary TO agrilink_app;

-- 5. Execute the stored procedures Django must call.
GRANT EXECUTE ON FUNCTION agrilink.sp_create_order_atomic() TO agrilink_app;
GRANT EXECUTE ON FUNCTION agrilink.sp_cancel_order_and_restock() TO agrilink_app;
GRANT EXECUTE ON FUNCTION agrilink.sp_release_fulfilment_escrow() TO agrilink_app;

-- 6. One-time only: allow framework/system tables to be created in agrilink,
--    then REVOKE. Do NOT leave CREATE granted at runtime.
-- GRANT CREATE ON SCHEMA agrilink TO agrilink_app;
-- (run the one-time migrate as a separately authorized step, then:)
-- REVOKE CREATE ON SCHEMA agrilink FROM agrilink_app;

-- 7. Default privileges so future objects are reachable (optional, if new tables
--    are ever added by an authorized migration):
-- ALTER DEFAULT PRIVILEGES IN SCHEMA agrilink
--   GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO agrilink_app;