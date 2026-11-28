# P06 — Modular monolith

Four Python modules run in one process. Reservations consumes the public room catalogue and notification sender. Payments owns the payment reference and is ready for a later workflow. The top-level hotel module preserves the original imports.

Run the booking and dependency checks with python -m unittest discover -s tests -v. The static check fails if a module imports another booking module outside its allowed public dependency list.

[Course brief](https://teaching.ultimerinc.com/#/P06/welcome)
