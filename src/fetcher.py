import csv
import os
import sys
import time
import requests
from typing import Optional

BASE_URL = "https://api.raporty.pse.pl/api/his-wlk-cal"
COLUMNS = ["dtime_utc", "business_date", "demand", "wi", "pv"]


def main() -> None:
    start_date = "2025-12-01"
    end_date = "2026-11-30"
    output_path = os.path.join("data", "pse_raw_15min.csv")

    print(f"Downloading data from PSE ({start_date} -> {end_date})...")
    records = fetch_pse_data(start_date, end_date)
    save_to_csv(records, output_path)
    print(f"Saved {len(records)} rows to file {output_path}.")


def fetch_pse_data(start_date: str, end_date: str) -> list[dict]:
    """Fetch all paginated records from PSE API within the given date range."""
    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0",
    }
    params = {
        "$filter": f"business_date ge '{start_date}' and business_date le '{end_date}'",
        "$select": ",".join(COLUMNS),
    }

    url = BASE_URL
    all_records = []
    page = 1

    while url:
        data = fetch_page(url, headers, params)
        rows = data.get("value", [])
        all_records.extend(rows)

        print(f"Page {page}: downloaded {len(rows)} rows (total: {len(all_records)})")

        url = data.get("nextLink")
        params = None
        page += 1

        if url:
            time.sleep(0.3)

    return all_records


def fetch_page(
    url: str,
    headers: dict,
    params: Optional[dict] = None,
    max_retries: int = 3,
) -> dict:
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            if attempt == max_retries:
                sys.exit(f"API connection error after {max_retries} attempts: {e}")
            wait_time = attempt * 3
            print(
                f"Timeout/error (attempt {attempt}/{max_retries}): {e}. "
                f"Retrying in {wait_time}s..."
            )
            time.sleep(wait_time)

    return {}


def save_to_csv(records: list[dict], filepath: str) -> None:
    if not records:
        sys.exit("No data returned from API.")

    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()

        for row in records:
            if row.get("pv") is None:
                row["pv"] = 0.0
            if row.get("wi") is None:
                row["wi"] = 0.0
            writer.writerow(row)


if __name__ == "__main__":
    main()