import numpy as np
import pandas as pd

from config import END_DATE, EXPORTS, RAW_CSV, START_DATE

CITIES = {
    "Bengaluru": (9, 1.5, 12.9716, 77.5946),
    "Delhi": (9, 1.4, 28.6139, 77.2090),
    "Mumbai": (8, 1.3, 19.0760, 72.8777),
    "Hyderabad": (6, 1.1, 17.3850, 78.4867),
    "Chennai": (6, 1.0, 13.0827, 80.2707),
    "Pune": (5, 1.0, 18.5204, 73.8567),
    "Kolkata": (4, 0.8, 22.5726, 88.3639),
    "Ahmedabad": (4, 0.8, 23.0225, 72.5714),
    "Jaipur": (3, 0.6, 26.9124, 75.7873),
    "Kochi": (3, 0.7, 9.9312, 76.2673),
    "Chandigarh": (2, 0.6, 30.7333, 76.7794),
    "Lucknow": (2, 0.5, 26.8467, 80.9462),
}

CONNECTORS = {
    "CCS2": ([30, 60, 120], True, 0.40),
    "CHAdeMO": ([50], True, 0.10),
    "Type 2 AC": ([7.4, 22], False, 0.38),
    "Bharat DC-001": ([15, 30], True, 0.12),
}

AREAS = [
    "Airport Road", "City Mall", "Tech Park", "Metro Station", "Highway Plaza",
    "Railway Station", "Hospital Road", "Residential Hub", "Business District",
]

SPELLINGS = {
    "Bengaluru": ["Bangalore", "bengaluru ", "BENGALURU", "Bengaluru"],
    "Delhi": ["New Delhi", "delhi", "DELHI", "Delhi"],
    "Mumbai": ["Bombay", "mumbai", "MUMBAI ", "Mumbai"],
    "Chennai": ["chennai", "Madras", "Chennai"],
    "Hyderabad": ["hyderabad", "Hyderabad "],
}

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def build_stations(rng):
    names = list(CONNECTORS)
    weights = [CONNECTORS[name][2] for name in names]
    rows = []
    for city, (count, multiplier, _, _) in CITIES.items():
        for _ in range(count):
            connector = rng.choice(names, p=weights)
            capacity = float(rng.choice(CONNECTORS[connector][0]))
            demand = 0.15 if rng.random() < 0.12 else rng.uniform(0.7, 1.4)
            growth = rng.uniform(0.25, 0.45) if rng.random() < 0.15 else rng.uniform(0.0, 0.12)
            rows.append(dict(
                station_id=f"ST{len(rows) + 1:03d}",
                city=city,
                location=f"{city} - {rng.choice(AREAS)}",
                connector_type=connector,
                station_capacity_kw=capacity,
                city_mult=multiplier,
                station_factor=demand,
                growth=growth,
            ))
    return pd.DataFrame(rows)


def hourly_profiles():
    h = np.arange(24)
    weekday = (0.4 + 2.2 * np.exp(-((h - 9) ** 2) / 6) + 3.0 * np.exp(-((h - 19) ** 2) / 5)
               + 1.2 * np.exp(-((h - 13) ** 2) / 8))
    weekend = (0.5 + 1.2 * np.exp(-((h - 11) ** 2) / 10) + 2.2 * np.exp(-((h - 17) ** 2) / 12)
               + 1.5 * np.exp(-((h - 20) ** 2) / 8))
    weekday[0:5] *= 0.35
    weekend[0:5] *= 0.4
    return weekday / weekday.sum(), weekend / weekend.sum()


def build_sessions(rng, stations):
    weekday, weekend = hourly_profiles()
    days = pd.date_range(START_DATE, END_DATE)
    frames = []
    for _, station in stations.iterrows():
        fast = CONNECTORS[station.connector_type][1]
        for i, day in enumerate(days):
            is_weekend = day.weekday() >= 5
            rate = 4.0 * station.city_mult * station.station_factor * (1 + station.growth * i / len(days) * 2)
            rate *= 1.15 if is_weekend else 1.0
            n = rng.poisson(rate)
            if n == 0:
                continue
            hours = rng.choice(24, size=n, p=weekend if is_weekend else weekday)
            minutes = rng.integers(0, 60, n)
            if fast:
                energy = np.clip(rng.normal(28, 10, n), 5, 70)
                duration = energy / (station.station_capacity_kw * 0.75) * 60 + rng.normal(4, 2, n)
            else:
                energy = np.clip(rng.normal(10, 4, n), 2, 30)
                duration = energy / (station.station_capacity_kw * 0.85) * 60 + rng.normal(6, 3, n)
            duration = np.clip(duration, 8, 600)
            start = day + pd.to_timedelta(hours, "h") + pd.to_timedelta(minutes, "m")
            end = start + pd.to_timedelta(duration, "m")
            frames.append(pd.DataFrame(dict(
                station_id=station.station_id,
                city=station.city,
                location=station.location,
                connector_type=station.connector_type,
                station_capacity_kw=station.station_capacity_kw,
                start_time=start,
                end_time=end,
                energy_kwh=energy.round(2),
                duration_min=duration.round(1),
            )))
    sessions = pd.concat(frames, ignore_index=True).sample(frac=1, random_state=1).reset_index(drop=True)
    sessions.insert(0, "session_id", [f"S{i:06d}" for i in range(1, len(sessions) + 1)])
    return sessions


def add_data_problems(rng, df):
    mask = df.city.isin(SPELLINGS) & (rng.random(len(df)) < 0.35)
    df.loc[mask, "city"] = [rng.choice(SPELLINGS[city]) for city in df.loc[mask, "city"]]
    df["connector_type"] = df["connector_type"].where(rng.random(len(df)) > 0.04,
                                                      df["connector_type"].str.lower())
    df.loc[rng.random(len(df)) < 0.025, "energy_kwh"] = np.nan
    df.loc[rng.random(len(df)) < 0.01, "start_time"] = pd.NaT
    df.loc[rng.random(len(df)) < 0.004, "energy_kwh"] = -5
    df.loc[rng.random(len(df)) < 0.003, "energy_kwh"] = 999
    df["start_time"] = df["start_time"].dt.strftime(TIME_FORMAT)
    df["end_time"] = pd.to_datetime(df["end_time"]).dt.strftime(TIME_FORMAT)
    other = df.start_time.notna() & (rng.random(len(df)) < 0.03)
    df.loc[other, "start_time"] = pd.to_datetime(df.loc[other, "start_time"]).dt.strftime("%d/%m/%Y %H:%M")
    duplicates = df.sample(frac=0.015, random_state=7)
    return pd.concat([df, duplicates], ignore_index=True).sample(frac=1, random_state=3).reset_index(drop=True)


def save_coordinates():
    rows = [(city, "India", f"{lat:.4f}", f"{lon:.4f}") for city, (_, _, lat, lon) in CITIES.items()]
    columns = ["city", "country", "latitude", "longitude"]
    pd.DataFrame(rows, columns=columns).to_csv(EXPORTS / "city_coordinates.csv", index=False)


def main():
    rng = np.random.default_rng(42)
    stations = build_stations(rng)
    raw = add_data_problems(rng, build_sessions(rng, stations))
    raw.to_csv(RAW_CSV, index=False)
    save_coordinates()
    print(f"Raw dataset: {len(raw):,} rows, {len(stations)} stations, {len(CITIES)} cities")


if __name__ == "__main__":
    main()
