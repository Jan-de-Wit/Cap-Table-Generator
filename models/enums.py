from __future__ import annotations

from enum import Enum


class SecurityType(str, Enum):
    # Common Stock Variants
    COMMON = "COMMON"
    COMMON_CLASS_B = "COMMON_CLASS_B"
    COMMON_NON_VOTING = "COMMON_NON_VOTING"
    COMMON_TRACKING = "COMMON_TRACKING"
    
    # Preferred Stock Variants
    PREFERRED = "PREFERRED"
    PARTICIPATING_PREF = "PARTICIPATING_PREF"
    CAPPED_PARTICIPATING_PREF = "CAPPED_PARTICIPATING_PREF"
    REDEEMABLE_PREF = "REDEEMABLE_PREF"
    CONVERTIBLE_PREF = "CONVERTIBLE_PREF"
    NON_PARTICIPATING_PREF = "NON_PARTICIPATING_PREF"
    
    # Convertible Instruments
    SAFE_PRE = "SAFE_PRE"
    SAFE_POST = "SAFE_POST"
    NOTE = "NOTE"
    CONVERTIBLE_EQUITY = "CONVERTIBLE_EQUITY"
    SAFT = "SAFT"
    
    # Options and Awards
    OPTION_ISO = "OPTION_ISO"
    OPTION_NSO = "OPTION_NSO"
    RSA = "RSA"
    RSU = "RSU"
    PSU = "PSU"
    SAR = "SAR"
    PHANTOM = "PHANTOM"
    
    # Warrants and Debt
    WARRANT = "WARRANT"
    TOKEN_WARRANT = "TOKEN_WARRANT"
    DEBT_SENIOR = "DEBT_SENIOR"
    DEBT_SUBORDINATED = "DEBT_SUBORDINATED"
    DEBT_MEZZANINE = "DEBT_MEZZANINE"
    
    # Specialized Instruments
    PIU = "PIU"
    TRACKING_SHARE = "TRACKING_SHARE"
    REVENUE_SHARE = "REVENUE_SHARE"
    ESOP = "ESOP"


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
    TOKEN_GENERATION_EVENT = "TokenGenerationEvent"
    FORFEITURE = "Forfeiture"
    REBASE = "Rebase"
    MERGE = "Merge"

