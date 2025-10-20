from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from decimal import Decimal

from models.enums import SecurityType


@dataclass(frozen=True)
class Company:
    company_id: str
    name: str


@dataclass(frozen=True)
class Holder:
    holder_id: str
    name: str


@dataclass(frozen=True)
class SecurityClass:
    class_id: str
    label: str
    security_type: SecurityType
    seniority: int = 0


@dataclass(frozen=True)
class Instrument:
    instrument_id: str
    holder_id: str
    class_id: str
    quantity: Decimal
    price: Decimal | None = None
    notes: str = ""


@dataclass(frozen=True)
class Rights:
    # Extend in later phases (e.g., participation, caps, anti-dilution)
    instrument_id: str
    metadata: dict[str, str] = field(default_factory=dict)

