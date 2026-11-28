from dataclasses import dataclass


@dataclass(frozen=True)
class PaymentReference:
    reservation_id: str
    provider_id: str
