"""Plotting utilities for Wi-Fi signal strength trends."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Sequence

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

LOGGER = logging.getLogger(__name__)


def plot_signal_strength(
    timestamps: Sequence[datetime], signals: Sequence[int], ssid: str | None = None
) -> None:
    """Plot signal strength (dBm) over time."""
    if not timestamps or not signals:
        LOGGER.warning("No data available to plot.")
        print("No signal data available to plot.")
        return

    title = "Wi-Fi Signal Strength vs Time"
    if ssid:
        title = f"Wi-Fi Signal Strength vs Time ({ssid})"

    plt.figure(figsize=(10, 5))
    plt.plot(timestamps, signals, marker="o", linestyle="-", linewidth=1.6)
    plt.title(title)
    plt.xlabel("Time")
    plt.ylabel("Signal Strength (dBm)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.show()


def init_live_plot(ssid: str | None = None):
    """Initialize live matplotlib figure and return plotting objects."""
    plt.ion()
    fig, ax = plt.subplots(figsize=(10, 5))
    (line,) = ax.plot([], [], marker="o", linestyle="-", linewidth=1.6)
    title = "Wi-Fi Signal Strength vs Time"
    if ssid:
        title = f"Wi-Fi Signal Strength vs Time ({ssid})"
    ax.set_title(title)
    ax.set_xlabel("Time")
    ax.set_ylabel("Signal Strength (dBm)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M:%S"))
    fig.autofmt_xdate()
    fig.tight_layout()
    plt.show(block=False)
    return fig, ax, line


def update_live_plot(fig, ax, line, timestamps: Sequence[datetime], signals: Sequence[int]) -> None:
    """Update live plot with latest points."""
    if not timestamps or not signals:
        return
    line.set_data(timestamps, signals)
    ax.relim()
    ax.autoscale_view()
    fig.canvas.draw()
    fig.canvas.flush_events()
    plt.pause(0.001)
