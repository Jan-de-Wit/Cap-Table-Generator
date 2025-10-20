from __future__ import annotations

from enum import Enum


class SecurityType(str, Enum):
    COMMON = "COMMON"
    PREFERRED = "PREFERRED"
    OPTION = "OPTION"
    WARRANT = "WARRANT"
    NOTE = "NOTE"
    SAFE = "SAFE"


class EventType(str, Enum):
    ROUND_CLOSE = "RoundClose"
    SECURITY_ISSUE = "SecurityIssue"
    EXERCISE = "Exercise"
    CONVERSION = "Conversion"
    TRANSFER = "Transfer"
    REPURCHASE = "Repurchase"
    POOL_INCREASE = "PoolIncrease"
    SPLIT = "Split"
    REDEMPTION = "Redemption"
    TENDER_OFFER = "TenderOffer"
    CHANGE_OF_CONTROL = "ChangeOfControl"
    TGE = "TokenGenerationEvent"

