"""
Project 01: ETL with Python
Acquiring and processing information on the world's largest banks.

Run:
    python etl_project.py

The script first tries to extract the latest table from Wikipedia.
If internet access is unavailable or the page format changes, it uses the
provided Largest_banks_data.csv as a local fallback so the full ETL pipeline
can still be demonstrated.
"""
from datetime import datetime
from pathlib import Path
import sqlite3
import logging

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent
EXCHANGE_RATE_FILE = BASE_DIR / "exchange_rate.csv"
FALLBACK_FILE = BASE_DIR / "Largest_banks_data.csv"
OUTPUT_CSV = BASE_DIR / "Largest_banks_transformed.csv"
DATABASE_FILE = BASE_DIR / "Banks.db"
LOG_FILE = BASE_DIR / "code_log.txt"
TABLE_NAME = "Largest_banks"

WIKI_URL = "https://en.wikipedia.org/wiki/List_of_largest_banks"
USER_AGENT = "Mozilla/5.0 (compatible; ETLStudentProject/1.0)"


def log_progress(message):
    """Append a timestamped message to the project log file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(f"{timestamp}: {message}\n")


def extract_from_web():
    """Extract the top 10 bank names and USD market caps from Wikipedia."""
    response = requests.get(
        WIKI_URL, headers={"User-Agent": USER_AGENT}, timeout=20
    )
    response.raise_for_status()
    tables = pd.read_html(response.text)

    for table in tables:
        # Normalize column names to make matching more tolerant.
        normalized = {str(col).strip().lower(): col for col in table.columns}
        bank_col = next(
            (original for name, original in normalized.items()
             if "bank" in name and ("name" in name or name == "bank")),
            None
        )
        market_col = next(
            (original for name, original in normalized.items()
             if "market cap" in name or "market capitalization" in name),
            None
        )
        if bank_col is None or market_col is None:
            continue

        result = table[[bank_col, market_col]].copy()
        result.columns = ["Bank name", "Market cap (US$ billion)"]
        result["Market cap (US$ billion)"] = (
            result["Market cap (US$ billion)"].astype(str)
            .str.replace(r"[^0-9.]", "", regex=True)
        )
        result["Market cap (US$ billion)"] = pd.to_numeric(
            result["Market cap (US$ billion)"], errors="coerce"
        )
        result = result.dropna()
        result["Bank name"] = result["Bank name"].astype(str).str.strip()
        result = result[result["Bank name"] != ""].head(10)
        if len(result) >= 1:
            result.insert(0, "Rank", range(1, len(result) + 1))
            return result.reset_index(drop=True)

    raise ValueError("Could not find a bank market-cap table on the source page.")


def extract():
    """Extract source data; use supplied local CSV if web extraction fails."""
    try:
        data = extract_from_web()
        print("Extracted bank data from Wikipedia.")
    except Exception as error:
        print(f"Web extraction unavailable ({error}).")
        print("Using the supplied CSV as the local extraction source.")
        if not FALLBACK_FILE.exists():
            raise FileNotFoundError(
                "Neither the web source nor Largest_banks_data.csv is available."
            )
        existing = pd.read_csv(FALLBACK_FILE)
        required = ["Bank name", "Market cap (US$ billion)"]
        missing = [column for column in required if column not in existing.columns]
        if missing:
            raise ValueError(f"Fallback CSV is missing columns: {missing}")
        data = existing[required].copy().head(10)
        data.insert(0, "Rank", range(1, len(data) + 1))

    data = data[["Rank", "Bank name", "Market cap (US$ billion)"]]
    data["Market cap (US$ billion)"] = pd.to_numeric(
        data["Market cap (US$ billion)"], errors="coerce"
    )
    data = data.dropna().reset_index(drop=True)
    log_progress("Data extraction complete. Initiating Transformation process")
    return data


def transform(data):
    """Convert USD market capitalization into GBP, EUR, and INR."""
    rates = pd.read_csv(EXCHANGE_RATE_FILE)
    rates["Currency"] = rates["Currency"].astype(str).str.upper().str.strip()
    rate_map = dict(zip(rates["Currency"], pd.to_numeric(rates["Rate"])))

    required_currencies = ["GBP", "EUR", "INR"]
    missing = [currency for currency in required_currencies
               if currency not in rate_map]
    if missing:
        raise ValueError(f"Exchange-rate CSV is missing: {missing}")

    transformed = data.copy()
    usd_values = transformed["Market cap (US$ billion)"]
    transformed["MC_GBP_Billion"] = (usd_values * rate_map["GBP"]).round(2)
    transformed["MC_EUR_Billion"] = (usd_values * rate_map["EUR"]).round(2)
    transformed["MC_INR_Billion"] = (usd_values * rate_map["INR"]).round(2)

    log_progress("Data transformation complete. Initiating Loading process")
    return transformed


def load_to_csv(data):
    """Save transformed data to a CSV file."""
    data.to_csv(OUTPUT_CSV, index=False)
    log_progress("Data saved to CSV file")
    print(f"Transformed data saved to: {OUTPUT_CSV.name}")


def load_to_database(data):
    """Load transformed data into the SQLite database table."""
    with sqlite3.connect(DATABASE_FILE) as connection:
        data.to_sql(TABLE_NAME, connection, if_exists="replace", index=False)
    log_progress("Data loaded to Database as a table, Executing queries")
    print(f"Data loaded into {DATABASE_FILE.name}, table '{TABLE_NAME}'.")


def run_queries(query, database=DATABASE_FILE):
    """Run a SQL query against the Largest_banks table and return the result."""
    with sqlite3.connect(database) as connection:
        return pd.read_sql_query(query, connection)


def verify_log_entries():
    """Check that all seven ETL stages have been recorded in the log."""
    required_messages = [
        "Preliminaries complete. Initiating ETL process",
        "Data extraction complete. Initiating Transformation process",
        "Data transformation complete. Initiating Loading process",
        "Data saved to CSV file",
        "Data loaded to Database as a table, Executing queries",
        "Process Complete",
    ]
    if not LOG_FILE.exists():
        print("Log verification failed: log file does not exist.")
        return False

    log_text = LOG_FILE.read_text(encoding="utf-8")
    missing = [message for message in required_messages if message not in log_text]
    if missing:
        print("Log verification: missing entries:")
        for message in missing:
            print(" -", message)
        return False

    print("Log verification successful: all required ETL log entries were found.")
    return True


def main():
    """Run the complete Extract, Transform, and Load workflow."""
    log_progress("Preliminaries complete. Initiating ETL process")

    extracted_data = extract()
    transformed_data = transform(extracted_data)

    load_to_csv(transformed_data)
    load_to_database(transformed_data)

    print("\nQuery 1: Top 5 banks by USD market capitalization")
    print(run_queries(
        f'SELECT "Rank", "Bank name", "Market cap (US$ billion)" '
        f'FROM {TABLE_NAME} ORDER BY "Market cap (US$ billion)" DESC LIMIT 5'
    ).to_string(index=False))

    print("\nQuery 2: Average USD market capitalization")
    print(run_queries(
        f'SELECT ROUND(AVG("Market cap (US$ billion)"), 2) '
        f'AS average_market_cap_usd FROM {TABLE_NAME}'
    ).to_string(index=False))

    print("\nQuery 3: Number of banks in the database")
    print(run_queries(
        f'SELECT COUNT(*) AS total_banks FROM {TABLE_NAME}'
    ).to_string(index=False))

    log_progress("Process Complete")
    verified = verify_log_entries()
    if not verified:
        raise RuntimeError("The ETL log verification did not pass.")
    print("\nETL project completed successfully.")


if __name__ == "__main__":
    main()
