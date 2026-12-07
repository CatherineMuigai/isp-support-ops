-- A point-in-time report. Later tickets and events stay out of this snapshot.
WITH visible_events AS (
    SELECT *
    FROM events
    WHERE event_at <= :as_of
), ticket_history AS (
    SELECT ticket_id,
           MIN(CASE WHEN event_kind IN ('reply', 'update') THEN event_at END) AS first_reply,
           MAX(CASE WHEN event_kind IN ('reply', 'update') THEN event_at END) AS last_message,
           MIN(CASE WHEN event_kind = 'resolve' THEN event_at END) AS resolved_at
    FROM visible_events
    GROUP BY ticket_id
), assignments AS (
    SELECT ticket_id, team, note,
           ROW_NUMBER() OVER (PARTITION BY ticket_id ORDER BY event_at DESC) AS recency
    FROM visible_events
    WHERE event_kind = 'escalate'
), deadlines AS (
    SELECT t.*,
           h.first_reply, h.last_message,
           (strftime('%s', h.first_reply) - strftime('%s', t.opened_at)) / 60 AS reply_minutes,
           strftime('%Y-%m-%d %H:%M', t.opened_at,
                    '+' || g.first_reply_minutes || ' minutes') AS first_reply_due,
           CASE
               WHEN h.last_message IS NULL THEN strftime('%Y-%m-%d %H:%M', t.opened_at,
                    '+' || g.first_reply_minutes || ' minutes')
               ELSE strftime('%Y-%m-%d %H:%M', h.last_message,
                    '+' || g.next_update_minutes || ' minutes')
           END AS contact_due,
           CASE
               WHEN h.resolved_at IS NOT NULL THEN 'Closed'
               WHEN a.team IS NOT NULL THEN 'Escalated'
               ELSE 'Open'
           END AS status,
           COALESCE(a.team, 'Frontline Support') AS technical_owner,
           COALESCE(a.note, t.symptom) AS evidence
    FROM tickets AS t
    JOIN targets AS g USING (priority)
    LEFT JOIN ticket_history AS h USING (ticket_id)
    LEFT JOIN assignments AS a ON a.ticket_id = t.ticket_id AND a.recency = 1
    WHERE t.opened_at <= :as_of
)
SELECT *,
       CASE
           WHEN first_reply <= first_reply_due THEN 'Met'
           WHEN first_reply IS NOT NULL OR status = 'Closed' OR :as_of >= first_reply_due THEN 'Missed'
           ELSE 'Pending'
       END AS reply_result,
       CASE
           WHEN status = 'Closed' THEN NULL
           WHEN last_message IS NULL THEN 'First reply'
           ELSE 'Progress update'
       END AS next_contact,
       CASE
           WHEN status = 'Closed' THEN NULL
           WHEN :as_of > contact_due THEN 'Overdue'
           WHEN :as_of = contact_due THEN 'Due now'
           ELSE 'Upcoming'
       END AS contact_status
FROM deadlines
ORDER BY priority, contact_due, ticket_id;
