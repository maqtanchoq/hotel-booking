# P05 — Bounded contexts

Guests need reliable confirmation and are affected by duplicate bookings. Receptionists need availability and cancellation. Operations need to manage the room catalogue. Finance tracks settlements. Support needs visibility into delivery failures.

| Context | Language and owned rules | Contract |
| --- | --- | --- |
| Rooms | Room, room number, capacity, inventory. Owns which rooms exist. | ListBookableRooms returns room identifiers. |
| Reservations | Guest, stay, confirmed booking, cancellation. Owns overlap and date rules. | Booking API accepts a room identifier and emits BookingConfirmed after persistence. |
| Payments | Authorization, capture, refund. Owns the amount and the payment lifecycle. | Gets a booking reference and amount when the course introduces payments. |
| Notifications | Confirmation message, delivery attempt, recipient. Owns transport and delivery status. | Receives a reservation ID and recipient information from the workflow. |

“Confirmed” means an accepted stay to Reservations and a provider acknowledgement to Notifications. Keep those state fields separate. A payment reference is a Payments identifier even when Reservations uses it for correlation.

Reservations consumes Rooms through its catalogue. Payments and Notifications link back using a reservation ID. Notifications may retry delivery without creating a second booking. Rooms may update the catalogue without reading reservation or payment storage. A request to free occupied nights goes through Reservations.

Scenario checks: a declined payment stays a Payments outcome. An overlapping stay is rejected by Reservations. A delivery failure is tracked by Notifications and preserves the confirmed reservation. An unknown room is detected using Rooms' catalogue.

[Course brief](https://teaching.ultimerinc.com/#/P05/welcome)
