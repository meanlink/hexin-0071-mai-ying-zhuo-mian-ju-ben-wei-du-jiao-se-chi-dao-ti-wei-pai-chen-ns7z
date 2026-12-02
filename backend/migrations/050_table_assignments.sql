ALTER TABLE reading_tables ADD COLUMN revision bigint NOT NULL DEFAULT 0;
ALTER TABLE casting_watches ADD COLUMN rank_revision bigint;
ALTER TABLE casting_watches ADD COLUMN claimable_reader text;
ALTER TABLE ranked_readers ADD COLUMN claimable boolean NOT NULL DEFAULT false;
-- Several not-yet-computed watches for one role may coexist; only the one
-- current offer or active substitute is exclusive per role.
DROP INDEX one_current_watch;
CREATE UNIQUE INDEX one_current_watch ON casting_watches(table_code,role_code)
    WHERE state IN ('offer','active');
