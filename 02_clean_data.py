import sqlite3

import numpy as np
import pandas as pd

from config import CLEAN_CSV, DATABASE, EXPORTS, RAW_CSV

CITY_NAMES = {
    "bangalore": "Bengaluru", "bengaluru": "Bengaluru", "new delhi": "Delhi", "delhi": "Delhi",
    "bombay": "Mumbai", "mumbai": "Mumbai", "madras": "Chennai", "chennai": "Chennai",
    "hyderabad": "Hyderabad",
}

CONNECTOR_NAMES = {
    "ccs2": "CCS2", "chademo": "CHAdeMO", "type 2 ac": "Type 2 AC", "bharat dc-001": "Bharat DC-001",
}


def standardise_text(df):
    key = df["city"].str.strip().str.lower()
    df["city"] = key.map(CITY_NAMES).fillna(df["city"].str.strip().str.title())
    df["connector_type"] = df["connector_type"].str.strip().str.lower().map(CONNECTOR_NAMES)
    area = df["location"].str.replace(r"^\S.*? - ", "", regex=True)
    df["location"] = df["city"] + " - " + area
    return df


def parse_times(df):
    iso = pd.to_datetime(df["start_time"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    indian = pd.to_datetime(df["start_time"], format="%d/%m/%Y %H:%M", errors="coerce")
    df["start_time"] = iso.fillna(indian)
    df["end_time"] = pd.to_datetime(df["end_time"], format="mixed", errors="coerce")
    return df


def fix_energy(df, log):
    invalid = (df["energy_kwh"] <= 0) | (df["energy_kwh"] > 150)
    log.append(("Invalid/outlier energy values set to missing", int(invalid.sum())))
    df.loc[invalid, "energy_kwh"] = np.nan
    log.append(("Missing energy imputed (median by connector)", int(df["energy_kwh"].isna().sum())))
    median = df.groupby("connector_type")["energy_kwh"].transform("median")
    df["energy_kwh"] = df["energy_kwh"].fillna(median)
    return df


def add_features(df):
    start = df["start_time"].dt
    df["date"] = start.date.astype(str)
    df["hour"] = start.hour
    df["weekday"] = start.day_name()
    df["weekday_num"] = start.weekday
    df["month"] = start.month
    df["month_name"] = start.strftime("%b")
    df["is_weekend"] = (df["weekday_num"] >= 5).astype(int)
    df["period"] = np.where(df["hour"].between(17, 21), "Evening Peak",
                            np.where(df["hour"].between(8, 11), "Morning Peak", "Off-Peak"))
    return df


def main():
    df = pd.read_csv(RAW_CSV)
    log = [("Raw rows", len(df))]

    before = len(df)
    df = df.drop_duplicates(subset="session_id", keep="first")
    log.append(("Duplicate rows removed", before - len(df)))

    df = parse_times(standardise_text(df))
    before = len(df)
    df = df.dropna(subset=["start_time"])
    log.append(("Rows dropped: missing start_time", before - len(df)))

    df = fix_energy(df, log)
    df = df[df["duration_min"] > 0].copy()
    df = add_features(df).sort_values("start_time").reset_index(drop=True)
    log.append(("Clean rows", len(df)))

    df.to_csv(CLEAN_CSV, index=False)
    connection = sqlite3.connect(DATABASE)
    df.to_sql("sessions", connection, if_exists="replace", index=False)
    connection.close()

    pd.DataFrame(log, columns=["step", "rows"]).to_csv(EXPORTS / "cleaning_log.csv", index=False)
    for step, rows in log:
        print(f"{step:<50}{rows:>10,}")


if __name__ == "__main__":
    main()
