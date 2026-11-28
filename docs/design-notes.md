# P03 — Design notes

Decide on half-open dates in the model so search, booking and cancellation agree about the same nights. Store the reservation's status with its details. The booking service checks availability and the reservation controls the status. A receptionist is the actor when a guest books by phone.

Omar's trace is: valid dates → existing confirmed R7 stay overlaps → Unavailable → data stays unchanged. Nora's trace after checkout is: valid dates → no overlap → save and return the confirmation.

The first version has a check-and-save race. If two requests check before either writes, both can see R7 as free. The sequence diagram's fifth page records the interleaving as a paper simulation.
