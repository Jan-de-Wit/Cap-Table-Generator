from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Role(str, Enum):
    COMPANY_ADMIN = "company_admin"
    COUNSEL = "counsel"
    FINANCE_OPS = "finance_ops"
    INVESTOR_VIEW = "investor_view"


@dataclass(frozen=True)
class Principal:
    user_id: str
    role: Role


def can_write_events(role: Role) -> bool:
    return role in {Role.COMPANY_ADMIN, Role.COUNSEL, Role.FINANCE_OPS}


def can_read_events(role: Role) -> bool:
    return True


def can_get_snapshot(role: Role) -> bool:
    return True

