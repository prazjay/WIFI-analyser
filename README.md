# Wi-Fi Signal Strength Analyzer

A modern Streamlit dashboard that scans nearby Wi-Fi networks, shows RSSI signal strength in dBm, classifies signal quality, and monitors selected network strength over time.

## Features

- Streamlit dashboard UI with clean layout and emoji/icons
- `Scan Networks` button for on-demand scans
- Real-time auto-refresh every few seconds
- Dropdown to monitor a specific SSID
- Network table columns:
  - SSID
  - Signal Strength (dBm)
  - Signal Quality
  - Color indicator
- Signal quality classification:
  - `>= -50`: Excellent
  - `-60 to -50`: Good
  - `-70 to -60`: Weak
  - `< -70`: Very Weak
- Color indicators:
  - Green (`🟢`) = Strong
  - Yellow (`🟡`) = Medium
  - Red (`🔴`) = Weak
- Signal trend graph (signal strength vs time)
- Reuses backend scanning and analyzer logic from `scanner.py` and `analyzer.py`
- Error handling and logging for Wi-Fi adapter/permission issues

## Project Structure

```text
wifi-analyzer/
│── main.py
│── scanner.py
│── analyzer.py
│── visualizer.py
│── requirements.txt
│── README.md
```

## Installation

1. Open terminal in project folder.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## How to Run

Run the dashboard:

```bash
streamlit run main.py
```

In the app:
1. Click `🔍 Scan Networks`
2. Choose a network from `📡 Select network to monitor`
3. Enable `⏱️ Auto refresh` for continuous updates
4. Adjust refresh interval slider as needed

## Dashboard Output Explanation

- `📋 Network Table` shows currently visible SSIDs with signal strength and quality.
- `📈 Signal Trend` shows time-series data for the selected network.
- Metrics show:
  - total networks found
  - last scan time
  - tracked points count

## Notes for Windows

- Ensure Wi-Fi is enabled and adapter is active.
- Run terminal as a normal user first; if scanning fails, try elevated permissions.
- `pywifi` requires `comtypes` on Windows (already included in requirements).

