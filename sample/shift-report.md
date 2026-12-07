# ISP support shift report

Synthetic practice tickets as of **2026-12-03 12:00 UTC**

**7 open** · **4 with specialist teams** · **4 overdue customer contacts**

## First human reply

| Priority | Tickets | Met | Missed | Pending | Within target | Median reply (min) |
| --- | --- | --- | --- | --- | --- | --- |
| All priorities | 11 | 5 | 5 | 1 | 50% | 20 |
| P1 | 2 | 1 | 1 | 0 | 50% | 7 |
| P2 | 3 | 2 | 1 | 0 | 67% | 19 |
| P3 | 6 | 2 | 3 | 1 | 40% | 31 |

Within target uses met ÷ (met + missed). Median time uses tickets with a human reply.

## Active queue

Sorted by priority and then deadline. All times below are UTC.
Frontline Support owns customer contact while the technical owner investigates.

| Ticket | Priority | Technical owner | Next contact | Deadline | Contact status |
| --- | --- | --- | --- | --- | --- |
| ISP-001 | P1 | Network Operations | Progress update | 2026-12-03 11:20 | Overdue |
| ISP-011 | P1 | Network Operations | First reply | 2026-12-03 11:30 | Overdue |
| ISP-004 | P2 | Portal Engineering | Progress update | 2026-12-03 11:40 | Overdue |
| ISP-003 | P2 | Network Operations | Progress update | 2026-12-03 13:30 | Upcoming |
| ISP-005 | P3 | Frontline Support | First reply | 2026-12-03 11:00 | Overdue |
| ISP-007 | P3 | Frontline Support | First reply | 2026-12-03 12:40 | Upcoming |
| ISP-009 | P3 | Frontline Support | Progress update | 2026-12-03 15:00 | Upcoming |

## Specialist handoffs

### ISP-001 · Network Operations

- **Evidence** — Three independent reports in one area and a shared incident is suspected.
- **Next technical step** — Network Operations checks the incident and confirms the next update time.
- **Frontline contact** — Progress update due 2026-12-03 11:20 UTC.

### ISP-011 · Network Operations

- **Evidence** — Reports span three lines. A shared incident is suspected.
- **Next technical step** — Network Operations checks for a shared incident and assigns an incident owner.
- **Frontline contact** — First reply due 2026-12-03 11:30 UTC.

### ISP-004 · Portal Engineering

- **Evidence** — HTTP 503 reproduced in the test portal from two approved connections. General browsing worked.
- **Next technical step** — Portal Engineering reviews the error timestamp and checks its service logs.
- **Frontline contact** — Progress update due 2026-12-03 11:40 UTC.

### ISP-003 · Network Operations

- **Evidence** — The assigned resolver timed out on two lines. An approved comparison resolver returned an answer.
- **Next technical step** — Network Operations compares resolver logs at the reported times.
- **Frontline contact** — Progress update due 2026-12-03 13:30 UTC.
