"""Fetch live NAV history from mfapi.in for selected schemes and save raw CSVs."""
import time
from pathlib import Path

import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

FUNDS = {
    "119018": "HDFC Top 100 (now Large Cap)",
    "119598": "SBI Bluechip (now Large Cap)",
    "120586": "ICICI Bluechip (now Large Cap)",
    "118632": "Nippon Large Cap",
    "120465": "Axis Bluechip (now Large Cap)",
    "120152": "Kotak Bluechip (now Large Cap)",
}


def fetch_nav(code):
    """Ask mfapi.in for one scheme and return (official name, NAV table)."""
    response = requests.get("https://api.mfapi.in/mf/" + code, timeout=30)
    response.raise_for_status()
    result = response.json()

    table = pd.DataFrame(result["data"])
    table["date"] = pd.to_datetime(table["date"], format="%d-%m-%Y")
    table["nav"] = table["nav"].astype(float)
    return result["meta"]["scheme_name"], table


if __name__ == "__main__":
    for code, label in FUNDS.items():
        try:
            scheme_name, table = fetch_nav(code)
        except requests.RequestException as error:
            print(label, "-> failed:", error)
            continue

        table.to_csv(RAW_DIR / ("live_nav_" + code + ".csv"), index=False)
        print(label, "->", scheme_name, "|", len(table), "records")
        time.sleep(1)