PRAGMA foreign_keys = ON;

CREATE TABLE review_window (start_utc TEXT NOT NULL, end_utc TEXT NOT NULL);
CREATE TABLE areas (area_id TEXT PRIMARY KEY, active_lines INTEGER NOT NULL CHECK (active_lines > 0));
CREATE TABLE incidents (incident_id TEXT PRIMARY KEY, opened_at TEXT NOT NULL, symptom TEXT NOT NULL);
CREATE TABLE incident_scope (
    incident_id TEXT NOT NULL REFERENCES incidents,
    area_id TEXT NOT NULL REFERENCES areas,
    affected_lines INTEGER NOT NULL CHECK (affected_lines > 0),
    PRIMARY KEY (incident_id, area_id)
);
CREATE TABLE tickets (
    ticket_id TEXT PRIMARY KEY,
    incident_id TEXT,
    area_id TEXT NOT NULL REFERENCES areas,
    opened_at TEXT NOT NULL,
    FOREIGN KEY (incident_id, area_id) REFERENCES incident_scope (incident_id, area_id)
);
CREATE TABLE ticket_events (
    ticket_id TEXT NOT NULL REFERENCES tickets,
    kind TEXT NOT NULL CHECK (kind IN ('auto_ack', 'human_reply', 'close')),
    event_at TEXT NOT NULL,
    PRIMARY KEY (ticket_id, kind)
);
CREATE TABLE incident_events (
    incident_id TEXT NOT NULL REFERENCES incidents,
    event_at TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind = 'restore'),
    PRIMARY KEY (incident_id, kind)
);
CREATE TABLE update_promises (
    promise_id TEXT PRIMARY KEY,
    incident_id TEXT NOT NULL REFERENCES incidents,
    made_at TEXT NOT NULL,
    due_at TEXT NOT NULL CHECK (due_at >= made_at),
    sent_at TEXT CHECK (sent_at >= made_at)
);

CREATE VIEW ticket_timing AS
WITH ticket_history AS (
    SELECT ticket_id,
           MIN(CASE WHEN kind = 'human_reply' THEN event_at END) AS replied_at,
           MIN(CASE WHEN kind = 'close' THEN event_at END) AS closed_at
    FROM ticket_events, review_window
    WHERE event_at < end_utc
    GROUP BY ticket_id
)
SELECT t.ticket_id, t.incident_id, t.area_id,
       (strftime('%s', h.replied_at) - strftime('%s', t.opened_at)) / 60 AS reply_minutes,
       h.closed_at
FROM tickets AS t
CROSS JOIN review_window AS w
LEFT JOIN ticket_history AS h USING (ticket_id)
WHERE t.opened_at >= w.start_utc AND t.opened_at < w.end_utc;

-- Count promises by their own deadline, regardless of when the incident started.
-- A send at the deadline is on time. Late sends after the cutoff stay unseen.
CREATE VIEW promise_outcomes AS
SELECT p.promise_id, p.incident_id, p.due_at,
       CASE WHEN CAST(strftime('%H', p.due_at, '+3 hours') AS INTEGER) BETWEEN 8 AND 19
            THEN 'Daytime' ELSE 'Overnight' END AS due_band,
       CASE
           WHEN p.due_at >= w.end_utc THEN 'Pending'
           WHEN p.sent_at IS NULL OR p.sent_at >= w.end_utc THEN 'Unsent'
           WHEN p.sent_at > p.due_at THEN 'Late'
           ELSE 'On time'
       END AS outcome
FROM update_promises AS p
CROSS JOIN review_window AS w
WHERE p.made_at < w.end_utc AND p.due_at >= w.start_utc;

-- Aggregate impact and ticket records separately to avoid multiplying lines by tickets.
CREATE VIEW incident_timing AS
WITH exposure AS (
    SELECT s.incident_id, SUM(s.affected_lines) AS affected_lines, SUM(a.active_lines) AS area_lines
    FROM incident_scope AS s
    JOIN areas AS a USING (area_id)
    GROUP BY s.incident_id
), ticket_counts AS (
    SELECT incident_id, COUNT(*) AS tickets, COUNT(closed_at) AS closed_tickets
    FROM ticket_timing
    WHERE incident_id IS NOT NULL
    GROUP BY incident_id
)
SELECT i.incident_id, i.symptom, e.affected_lines, e.area_lines,
       COALESCE(t.tickets, 0) AS tickets, COALESCE(t.closed_tickets, 0) AS closed_tickets,
       r.event_at AS restored_at,
       (strftime('%s', r.event_at) - strftime('%s', i.opened_at)) / 60 AS restore_minutes
FROM incidents AS i
CROSS JOIN review_window AS w
JOIN exposure AS e USING (incident_id)
LEFT JOIN ticket_counts AS t USING (incident_id)
LEFT JOIN incident_events AS r ON i.incident_id = r.incident_id AND r.event_at < w.end_utc
WHERE i.opened_at >= w.start_utc AND i.opened_at < w.end_utc;
