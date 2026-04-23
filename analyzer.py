"""Signal analysis and classification logic."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class SignalReading:
    """Represents one signal measurement."""

    timestamp: datetime
    ssid: str
    signal: int
    security: str
    quality: str


def classify_signal(signal_dbm: int) -> str:
    """Classify signal quality from RSSI value."""
    if signal_dbm >= -50:
        return "Excellent"
    if -60 <= signal_dbm < -50:
        return "Good"
    if -70 <= signal_dbm < -60:
        return "Weak"
    return "Very Weak"


def build_reading(timestamp: datetime, ssid: str, signal: int, security: str) -> SignalReading:
    """Create a structured signal reading with quality label."""
    quality = classify_signal(signal)
    return SignalReading(
        timestamp=timestamp,
        ssid=ssid,
        signal=signal,
        security=security,
        quality=quality,
    )
