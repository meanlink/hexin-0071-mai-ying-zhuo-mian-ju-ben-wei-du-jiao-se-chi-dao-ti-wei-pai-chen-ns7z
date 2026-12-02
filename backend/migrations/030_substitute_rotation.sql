CREATE TABLE casting_watches (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    reference text NOT NULL UNIQUE,
    table_code text NOT NULL,
    role_code text NOT NULL,
    elapsed integer NOT NULL CHECK (elapsed BETWEEN 4 AND 40),
    grace integer NOT NULL CHECK (grace BETWEEN 1 AND 10),
    requested_by bigint NOT NULL REFERENCES users,
    job_id bigint UNIQUE REFERENCES jobs,
    state text NOT NULL DEFAULT 'queued' CHECK (state IN ('queued','waiting','offer','active','ended','unsupported')),
    primary_probability double precision CHECK (primary_probability BETWEEN 0 AND 1),
    model_digest text,
    FOREIGN KEY (table_code,role_code) REFERENCES script_roles,
    UNIQUE (id,table_code,role_code)
);
CREATE UNIQUE INDEX one_current_watch ON casting_watches(table_code,role_code) WHERE state IN ('queued','offer','active');
CREATE TABLE ranked_readers (
    watch_id bigint NOT NULL REFERENCES casting_watches,
    reader text NOT NULL,
    arrival_risk double precision NOT NULL CHECK (arrival_risk > 0),
    eligible boolean NOT NULL,
    PRIMARY KEY (watch_id,reader)
);
CREATE TABLE lines_in_use (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    table_code text NOT NULL,
    role_code text NOT NULL,
    reader text NOT NULL,
    watch_id bigint,
    active boolean NOT NULL DEFAULT true,
    FOREIGN KEY (table_code,role_code) REFERENCES script_roles,
    FOREIGN KEY (table_code,reader) REFERENCES reader_roster,
    FOREIGN KEY (watch_id,table_code,role_code) REFERENCES casting_watches(id,table_code,role_code)
);
CREATE UNIQUE INDEX one_reader_per_role ON lines_in_use(table_code,role_code) WHERE active;
CREATE UNIQUE INDEX one_role_per_reader ON lines_in_use(table_code,reader) WHERE active;
