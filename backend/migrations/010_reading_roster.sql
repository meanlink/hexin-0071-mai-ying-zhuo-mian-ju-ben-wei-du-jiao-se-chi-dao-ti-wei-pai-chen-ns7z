CREATE TABLE reading_tables (
    code text PRIMARY KEY,
    script_title text NOT NULL
);
CREATE TABLE script_roles (
    table_code text NOT NULL REFERENCES reading_tables,
    role_code text NOT NULL,
    scene text NOT NULL,
    cue_line integer NOT NULL CHECK (cue_line BETWEEN 1 AND 999),
    primary_reader text NOT NULL,
    PRIMARY KEY (table_code,role_code)
);
CREATE TABLE reader_roster (
    table_code text NOT NULL REFERENCES reading_tables,
    reader text NOT NULL,
    ack_minutes integer NOT NULL CHECK (ack_minutes BETWEEN 0 AND 30),
    remote boolean NOT NULL,
    rehearsals integer NOT NULL CHECK (rehearsals BETWEEN 0 AND 20),
    arrival_minute integer CHECK (arrival_minute BETWEEN 0 AND 90),
    PRIMARY KEY (table_code,reader)
);
ALTER TABLE script_roles ADD FOREIGN KEY (table_code,primary_reader) REFERENCES reader_roster;
CREATE TABLE understudies (
    table_code text NOT NULL,
    role_code text NOT NULL,
    reader text NOT NULL,
    PRIMARY KEY (table_code,role_code,reader),
    FOREIGN KEY (table_code,role_code) REFERENCES script_roles,
    FOREIGN KEY (table_code,reader) REFERENCES reader_roster
);
