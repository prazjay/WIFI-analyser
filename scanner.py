"""Wi-Fi scanning module using pywifi."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import List

import pywifi
from pywifi import const

LOGGER = logging.getLogger(__name__)


@dataclass
class WiFiNetwork:
    """Represents a scanned Wi-Fi network."""

    ssid: str
    signal: int
    security: str


def _decode_security(akm: List[int] | None) -> str:
    """Convert pywifi AKM values into a readable security label."""
    if not akm:
        return "Open"

    mapping = {
        const.AKM_TYPE_NONE: "Open",
        const.AKM_TYPE_WPA: "WPA",
        const.AKM_TYPE_WPAPSK: "WPA-PSK",
        const.AKM_TYPE_WPA2: "WPA2",
        const.AKM_TYPE_WPA2PSK: "WPA2-PSK",
    }
    labels = []
    for item in akm:
        labels.append(mapping.get(item, "Unknown"))
    # Remove duplicates while preserving order.
    unique_labels = list(dict.fromkeys(labels))
    return "/".join(unique_labels)


def scan_networks(scan_wait_seconds: float = 2.0) -> List[WiFiNetwork]:
    """
    Scan and return nearby Wi-Fi networks.

    Raises:
        RuntimeError: If no adapter is available or scan fails.
        PermissionError: If scan cannot run due to permission limitations.
    """
    wifi = pywifi.PyWiFi()
    interfaces = wifi.interfaces()
    if not interfaces:
        raise RuntimeError("No Wi-Fi adapter found. Please ensure Wi-Fi is enabled.")

    iface = interfaces[0]
    LOGGER.debug("Using adapter: %s", iface.name())

    try:
        iface.scan()
        time.sleep(scan_wait_seconds)
        raw_results = iface.scan_results()
    except PermissionError as exc:
        LOGGER.exception("Permission denied while scanning networks.")
        raise PermissionError(
            "Permission denied while scanning Wi-Fi networks."
        ) from exc
    except Exception as exc:  # pylint: disable=broad-except
        LOGGER.exception("Unexpected scanning error.")
        raise RuntimeError(f"Failed to scan Wi-Fi networks: {exc}") from exc

    networks: List[WiFiNetwork] = []
    seen = set()
    for profile in raw_results:
        ssid = (profile.ssid or "").strip()
        if not ssid:
            # Ignore hidden/empty SSID networks.
            continue
        # Keep strongest record when same SSID appears multiple times.
        key = ssid.lower()
        signal = int(profile.signal)
        security = _decode_security(getattr(profile, "akm", None))

        if key in seen:
            for idx, existing in enumerate(networks):
                if existing.ssid.lower() == key and signal > existing.signal:
                    networks[idx] = WiFiNetwork(ssid=ssid, signal=signal, security=security)
            continue

        seen.add(key)
        networks.append(WiFiNetwork(ssid=ssid, signal=signal, security=security))

    networks.sort(key=lambda item: item.signal, reverse=True)
    LOGGER.info("Scan completed. %d visible networks found.", len(networks))
    return networks
