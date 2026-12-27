import sqlite3
import sys

import pandas as pd

from config import DATABASE, EXPORTS, SQL_FILE

QUERY_NAMES = [
    "city_summary", "hourly_demand", "weekday_vs_weekend", "monthly_demand",
    "connector_summary", "underutilized_stations", "station_rank_in_city", "rising_stations",
]


def main():
    if not DATABASE.exists():
        sys.exit("Database not found. Run 02_clean_data.py first.")
    queries = [q.strip() for q in SQL_FILE.read_text().split(";") if q.strip()]
    connection = sqlite3.connect(DATABASE)
    for number, (name, query) in enumerate(zip(QUERY_NAMES, queries), start=1):
        result = pd.read_sql_query(query, connection)
        result.to_csv(EXPORTS / f"sql_q{number}_{name}.csv", index=False)
        print(f"\nQ{number}: {name}")
        print(result.head(12).to_string(index=False))
    connection.close()


if __name__ == "__main__":
    main()
