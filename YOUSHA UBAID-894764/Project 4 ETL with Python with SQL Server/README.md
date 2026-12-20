# Project 01: ETL with Python

## Project objective
Acquire information about the world's largest banks, transform USD market
capitalization into GBP, EUR and INR, save the transformed data to CSV and
SQLite, run SQL queries, and verify the log entries.

## Project files
- `etl_project.py` — complete Python ETL pipeline (all 7 tasks).
- `exchange_rate.csv` — currency conversion rates supplied with the project.
- `Largest_banks_data.csv` — supplied bank data used as an offline fallback.
- `Largest_banks_transformed.csv` — generated transformed output.
- `Banks.db` — generated SQLite database containing `Largest_banks`.
- `code_log.txt` — execution log.
- `requirements.txt` — required Python packages.

## Setup
Use Python 3.10 or newer. Open a terminal in this folder and run:

```bash
python -m pip install -r requirements.txt
```

## Run
```bash
python etl_project.py
```

The program attempts to extract a bank market-capitalization table from
Wikipedia. If the website is unavailable or its table layout has changed,
the program uses the supplied `Largest_banks_data.csv` file so the remaining
ETL stages can still run. The fallback is existing project data, not a
fresh web extraction.

## The seven tasks
1. **Logging function:** `log_progress()` appends timestamped messages.
2. **Extraction:** `extract()` attempts web extraction and has a local fallback.
3. **Transformation:** `transform()` converts USD values using the supplied rates.
4. **Loading to CSV:** `load_to_csv()` writes `Largest_banks_transformed.csv`.
5. **Loading to database:** `load_to_database()` creates/replaces the
   `Largest_banks` table in `Banks.db`.
6. **Database queries:** `run_queries()` executes SQL; the main program
   demonstrates top-five, average market cap, and total-bank queries.
7. **Log verification:** `verify_log_entries()` checks that required stages
   were logged.

## Currency-rate note
The rates in `exchange_rate.csv` are used as supplied by the project.
They are not live exchange rates and may be historical.

## Database query example
```sql
SELECT * FROM Largest_banks;
```
