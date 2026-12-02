CREATE TABLE arrival_examples (
    reference text PRIMARY KEY,
    ack_minutes integer NOT NULL CHECK (ack_minutes BETWEEN 0 AND 30),
    remote boolean NOT NULL,
    rehearsals integer NOT NULL CHECK (rehearsals BETWEEN 0 AND 20),
    waited integer NOT NULL CHECK (waited BETWEEN 1 AND 60),
    arrived boolean NOT NULL
);
