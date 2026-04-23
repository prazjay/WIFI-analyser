"""Streamlit dashboard entry point for Wi-Fi Signal Strength Analyzer."""

from __future__ import annotations

import logging
import time
from datetime import datetime
from typing import Dict, List

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from analyzer import build_reading, classify_signal
from scanner import WiFiNetwork, scan_networks

LOGGER = logging.getLogger(__name__)


def configure_logging() -> None:
    """Set app-level logging configuration."""
    if not logging.getLogger().handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        )


def quality_color_icon(quality: str) -> str:
    """Map quality label to colored indicator."""
    if quality in {"Excellent", "Good"}:
        return "🟢"
    if quality == "Weak":
        return "🟡"
    return "🔴"


def to_table_rows(networks: List[WiFiNetwork]) -> pd.DataFrame:
    """Build dataframe rows for UI display."""
    rows = []
    for network in networks:
        quality = classify_signal(network.signal)
        rows.append(
            {
                "SSID": network.ssid,
                "Signal Strength (dBm)": network.signal,
                "Signal Quality": quality,
                "Indicator": quality_color_icon(quality),
            }
        )
    return pd.DataFrame(rows)


def update_history(selected_ssid: str, networks: List[WiFiNetwork]) -> None:
    """Append selected network reading to session history."""
    target = next((item for item in networks if item.ssid == selected_ssid), None)
    if not target:
        return
    reading = build_reading(datetime.now(), target.ssid, target.signal, target.security)
    st.session_state.history.append(reading)


def draw_signal_chart(target_ssid: str) -> None:
    """Render signal strength trend chart for selected SSID."""
    filtered = [item for item in st.session_state.history if item.ssid == target_ssid]
    if not filtered:
        st.info("No signal history yet for selected network.")
        return

    chart_data = pd.DataFrame(
        {
            "Time": [item.timestamp for item in filtered],
            "Signal Strength (dBm)": [item.signal for item in filtered],
        }
    )

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(chart_data["Time"], chart_data["Signal Strength (dBm)"], marker="o", linewidth=1.8)
    ax.set_title(f"Signal Strength vs Time ({target_ssid})")
    ax.set_xlabel("Time")
    ax.set_ylabel("Signal Strength (dBm)")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.autofmt_xdate()
    st.pyplot(fig, clear_figure=True)


def initialize_state() -> None:
    """Initialize Streamlit session-state values."""
    if "networks" not in st.session_state:
        st.session_state.networks: List[WiFiNetwork] = []
    if "history" not in st.session_state:
        st.session_state.history = []
    if "selected_ssid" not in st.session_state:
        st.session_state.selected_ssid = None
    if "last_scan_time" not in st.session_state:
        st.session_state.last_scan_time = None


def run_scan() -> None:
    """Perform one Wi-Fi scan and update session state."""
    try:
        networks = scan_networks()
    except (RuntimeError, PermissionError) as exc:
        LOGGER.error("Scan failed: %s", exc)
        st.error(f"Scan error: {exc}")
        return
    except Exception as exc:  # pylint: disable=broad-except
        LOGGER.exception("Unexpected scanner failure.")
        st.error(f"Unexpected error: {exc}")
        return

    st.session_state.networks = networks
    st.session_state.last_scan_time = datetime.now()

    if networks and (
        st.session_state.selected_ssid is None
        or st.session_state.selected_ssid not in [item.ssid for item in networks]
    ):
        st.session_state.selected_ssid = networks[0].ssid

    if st.session_state.selected_ssid:
        update_history(st.session_state.selected_ssid, networks)


def render_dashboard() -> None:
    """Render full Streamlit dashboard."""
    st.set_page_config(page_title="Wi-Fi Signal Strength Analyzer", layout="wide")
    st.title("📶 Wi-Fi Signal Strength Analyzer")
    st.caption("Scan nearby networks, classify signal quality, and monitor trends in real-time.")

    left_col, right_col = st.columns([2, 1])
    with left_col:
        scan_clicked = st.button("🔍 Scan Networks", use_container_width=True)
    with right_col:
        auto_refresh = st.toggle("⏱️ Auto refresh", value=False)

    refresh_seconds = st.slider("Refresh interval (seconds)", min_value=2, max_value=20, value=5)

    if scan_clicked:
        run_scan()

    networks: List[WiFiNetwork] = st.session_state.networks
    ssids = [network.ssid for network in networks]
    selected_ssid = st.selectbox(
        "📡 Select network to monitor",
        options=ssids if ssids else ["No networks found"],
        index=ssids.index(st.session_state.selected_ssid) if st.session_state.selected_ssid in ssids else 0,
        disabled=not ssids,
    )
    if ssids:
        st.session_state.selected_ssid = selected_ssid

    stats_col1, stats_col2, stats_col3 = st.columns(3)
    stats_col1.metric("Networks Found", len(networks))
    stats_col2.metric(
        "Last Scan",
        st.session_state.last_scan_time.strftime("%H:%M:%S")
        if st.session_state.last_scan_time
        else "--",
    )
    stats_col3.metric("Tracked Points", len(st.session_state.history))

    st.subheader("📋 Network Table")
    table_df = to_table_rows(networks) if networks else pd.DataFrame()
    if table_df.empty:
        st.info("Click 'Scan Networks' to discover nearby Wi-Fi networks.")
    else:
        st.dataframe(table_df, use_container_width=True, hide_index=True)

    st.subheader("📈 Signal Trend")
    if ssids and st.session_state.selected_ssid:
        draw_signal_chart(st.session_state.selected_ssid)
    else:
        st.info("No network selected for monitoring yet.")

    if auto_refresh:
        # Keep rerunning app to update results every few seconds.
        time.sleep(refresh_seconds)
        run_scan()
        st.rerun()


def main() -> None:
    """Application entry point."""
    configure_logging()
    initialize_state()
    render_dashboard()


if __name__ == "__main__":
    main()
