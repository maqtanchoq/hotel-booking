# P03 — Design notes

## Why design before code

Decide on half-open dates in the model so search, booking and cancellation agree about the same nights. Store the reservation's status with its details. The booking service checks availability and the reservation controls the status. A receptionist is the actor when a guest books by phone.

## Where the methods live

The course model places date overlap on DateRange and cancellation on Reservation. The original Python implementation puts cancellation in Hotel. The P04 class page marks the interfaces the later implementation actually uses.

## Activity traces

Omar has valid dates, but his proposed stay overlaps the confirmed R7 stay. He gets Unavailable and the database is unchanged. Nora checks in on the previous guest's checkout date. The room is available for her dates, so the service saves and confirms her booking.

## Prediction

Nora gets Accepted for 14–16 November after Maya's 12–14 November stay because the checkout day is outside the earlier interval.

## The race

The first version has a check-and-save race. If two requests check before either writes, both can see R7 as free. The P09 lab reproduces the two accepted rows and verifies the remedies against PostgreSQL.
