import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from config import CLEAN_CSV, END_DATE, EXPORTS, PERIOD_DAYS, START_DATE, TEST_START

FEATURES = ["city", "hour", "weekday", "month", "is_weekend", "stations_in_city"]


def hourly_demand(df):
    df = df.assign(ts=df["start_time"].dt.floor("h"))
    counts = df.groupby(["city", "ts"]).size().rename("sessions").reset_index()
    hours = pd.date_range(START_DATE, f"{END_DATE} 23:00", freq="h")
    grid = pd.MultiIndex.from_product([sorted(df.city.unique()), hours], names=["city", "ts"])
    data = grid.to_frame(index=False).merge(counts, on=["city", "ts"], how="left").fillna({"sessions": 0})
    data = data.merge(df.groupby("city")["station_id"].nunique().rename("stations_in_city"), on="city")
    data["hour"] = data.ts.dt.hour
    data["weekday"] = data.ts.dt.weekday
    data["month"] = data.ts.dt.month
    data["is_weekend"] = (data.weekday >= 5).astype(int)
    return data


def score(name, actual, predicted):
    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))
    r2 = r2_score(actual, predicted)
    print(f"{name:<26} MAE={mae:.3f}  RMSE={rmse:.3f}  R2={r2:.3f}")
    return dict(model=name, MAE=round(mae, 3), RMSE=round(rmse, 3), R2=round(r2, 3))


def train_models(data):
    x = pd.get_dummies(data[FEATURES], columns=["city"])
    y = data["sessions"]
    train = data.ts < TEST_START
    test = ~train

    averages = data[train].groupby(["city", "hour"])["sessions"].mean().rename("base").reset_index()
    baseline = data[test].merge(averages, on=["city", "hour"], how="left")["base"].values
    results = [score("Baseline (city-hour avg)", y[test], baseline)]

    linear = LinearRegression().fit(x[train], y[train])
    results.append(score("Linear Regression", y[test], linear.predict(x[test])))

    forest = RandomForestRegressor(n_estimators=200, max_depth=14, min_samples_leaf=5,
                                   random_state=42, n_jobs=-1).fit(x[train], y[train])
    predicted = forest.predict(x[test])
    results.append(score("Random Forest", y[test], predicted))

    importance = pd.Series(forest.feature_importances_, index=x.columns).sort_values(ascending=False)
    return results, data[test], predicted, importance


def station_utilization(df):
    keys = ["station_id", "city", "location", "connector_type", "station_capacity_kw"]
    table = df.groupby(keys).agg(sessions=("session_id", "count"), energy_kwh=("energy_kwh", "sum"),
                                 minutes=("duration_min", "sum")).reset_index()
    table["utilization_pct"] = (100 * table.minutes / (PERIOD_DAYS * 24 * 60)).round(2)
    return table.drop(columns="minutes")


def weekday_hour_table(df):
    pivot = df.pivot_table(index="weekday", columns="hour", values="session_id", aggfunc="count")
    return pivot.reset_index().melt(id_vars="weekday", var_name="hour", value_name="sessions")


def main():
    df = pd.read_csv(CLEAN_CSV, parse_dates=["start_time"])
    results, test, predicted, importance = train_models(hourly_demand(df))

    forecast = test[["city", "ts", "hour", "sessions"]].rename(
        columns={"ts": "datetime", "sessions": "actual_sessions"})
    forecast["predicted_sessions"] = predicted.round(2)

    pd.DataFrame(results).to_csv(EXPORTS / "model_metrics.csv", index=False)
    forecast.to_csv(EXPORTS / "forecast_actual_vs_predicted.csv", index=False)
    importance.head(10).rename("importance").to_csv(EXPORTS / "feature_importance.csv")
    station_utilization(df).to_csv(EXPORTS / "station_utilization.csv", index=False)
    weekday_hour_table(df).to_csv(EXPORTS / "heatmap_weekday_hour.csv", index=False)


if __name__ == "__main__":
    main()
