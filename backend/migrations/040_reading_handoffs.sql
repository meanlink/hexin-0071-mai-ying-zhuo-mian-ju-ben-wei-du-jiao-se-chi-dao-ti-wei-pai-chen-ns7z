CREATE TABLE continuation_receipts (
    watch_id bigint PRIMARY KEY REFERENCES casting_watches,
    from_line bigint NOT NULL REFERENCES lines_in_use,
    to_line bigint NOT NULL REFERENCES lines_in_use,
    cue_line integer NOT NULL CHECK (cue_line BETWEEN 1 AND 999),
    recorder bigint NOT NULL REFERENCES users,
    recorded_at timestamptz NOT NULL DEFAULT now(),
    CHECK (from_line <> to_line)
);
