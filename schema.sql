PRAGMA foreign_keys = ON;

CREATE TABLE tickets (
    ticket_id TEXT PRIMARY KEY,
    opened_at TEXT NOT NULL,
    category TEXT NOT NULL,
    scope TEXT NOT NULL CHECK (scope IN ('one-device', 'one-line', 'multi-line')),
    priority TEXT NOT NULL CHECK (priority IN ('P1', 'P2', 'P3')),
    symptom TEXT NOT NULL CHECK (length(symptom) > 0),
    next_check TEXT NOT NULL CHECK (length(next_check) > 0)
);

CREATE TABLE events (
    ticket_id TEXT NOT NULL REFERENCES tickets (ticket_id),
    event_at TEXT NOT NULL,
    event_kind TEXT NOT NULL CHECK (
        event_kind IN ('auto_ack', 'inbound', 'reply', 'update', 'escalate', 'resolve')
    ),
    team TEXT NOT NULL CHECK (
        (event_kind = 'escalate' AND length(team) > 0)
        OR (event_kind <> 'escalate' AND team = '')
    ),
    note TEXT NOT NULL CHECK (length(note) > 0),
    PRIMARY KEY (ticket_id, event_at, event_kind)
);

-- Practice targets in wall-clock minutes. These are invented for the example.
CREATE TABLE targets (
    priority TEXT PRIMARY KEY,
    first_reply_minutes INTEGER NOT NULL,
    next_update_minutes INTEGER NOT NULL
);

INSERT INTO targets VALUES ('P1', 15, 60), ('P2', 30, 120), ('P3', 60, 240);
