# P01 — Concert-ticket booking baseline

Claire needs an accurate attendee list. Alex and Emma need to know whether they have a ticket, including after a connection drops. The first version lists availability, accepts a request for one ticket, and lets a customer look up the stored result. Each concert offers 20 unnumbered tickets. Payments and seat selection are outside this version.

## Rules

- An accepted booking is unique per concert and customer.
- A concert may have at most 20 accepted bookings.
- The confirmation includes a booking reference. Customers may look it up again.
- A rejected or duplicate request leaves the stored count unchanged.

| Initial state | Action | Visible result | Stored change |
| --- | --- | --- | --- |
| 19 bookings, Alex has none | Alex requests a ticket | Confirmed with a reference | One new booking, count 20 |
| 19 bookings, Alex and Emma have none | Both request the last ticket concurrently | One confirmation and one sold-out result | One new booking, count 20 |
| Alex already has a ticket | Alex repeats the request | Existing confirmation and same reference | No new booking |
| Alex's booking was saved, response was lost | Alex looks up or retries | Existing confirmation and same reference | No new booking |
| 20 bookings, Emma has none | Emma requests a ticket | Sold out | No new booking |

## Review and reflection

Self-review found that “send a confirmation” left the lost-response case undefined. The requirement now gives customers a way to retrieve the stored result and gives retries a clear outcome. Partner feedback is pending.

Reflection prompt for the student: Which failure scenario changed your requirements, and how would you explain the expected result to Claire?

[Course brief](https://teaching.ultimerinc.com/#/P01/welcome)
