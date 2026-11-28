# P03 — Hotel booking requirements

- R1 Search. A guest or receptionist can find free rooms. Check that an empty hotel returns R7 and R8 for 12–14 November.
- R2 Book. Either actor can book a free room for a guest. Check that Maya receives a confirmed R7 reservation with an ID.
- R3 Prevent clashes. Stays occupy nights from check-in up to check-out. Against a confirmed R7 stay on 12–14 November, 13–15 and 11–13 clash, 14–16 and 10–12 fit, and 15–15 is invalid.
- R4 Cancel. A confirmed booking can be cancelled. Check that its previous room becomes available again.
- R5 View. A booking ID resolves to the guest, room, stay and status. Check that booking and lookup return the same ID and details.

[Course brief](https://teaching.ultimerinc.com/#/P03/welcome)

## Observed results

- R1: R7 and R8 free
- R2: Maya confirmed with a reservation ID
- R3: clashes rejected, checkout boundaries free, empty stay rejected
- R5: lookup returned Maya's booking
- R4: cancelled room is free again
