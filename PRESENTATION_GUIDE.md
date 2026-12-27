# Live Presentation Guide (about 12-15 minutes)

| Min | What you show | What you say |
|---|---|---|
| 0-1 | Title slide | "I analyzed EV charging demand across 12 Indian cities to help plan where to add chargers." |
| 1-2 | Problem + objective | Operators need to know where, when and how much demand exists, and which stations underperform. |
| 2-3 | Data | Simulated 6-month session data, 61 stations. Messy on purpose: duplicates, spelling variants (Bangalore/Bengaluru), missing and invalid values, mixed date formats. |
| 3-5 | Run `02_clean_data.py` live | Show the cleaning log: 54,456 -> 53,082 rows. Explain each fix and why. |
| 5-7 | Open SQL file / run `03_run_sql.py` | Show Q1 city ranking, Q2 peak hours, Q6 underutilized (CTE + join), Q7 window function. |
| 7-8 | Power BI heatmap (matrix) | Weekday/weekend and evening peak. |
| 8-10 | Model | Target, features, chronological split (why not random). Show the metrics table; be honest: RF slightly beats baseline. |
| 10-13 | Power BI | Walk through 4 pages; use slicers live (pick Delhi, then Q2 months). |
| 13-14 | Recommendations | The 5 points in README section 5. |
| 14-15 | Limits + next steps | Simulated data, no grid/traffic data; next: real dataset, add lag features, map visual. |

## Questions you may get (with answers)
- **Why chronological split?** Random split leaks future patterns into training; forecasting must train on past, test on future.
- **Why is R2 only 0.55?** Hourly counts per city are noisy; the model captures hour/city patterns, not random variation. Baseline gets 0.52, so gains are modest.
- **Why did Linear Regression do worse?** Demand by hour is non-linear (two peaks); a straight line can't fit that.
- **How did you define utilization?** Charging minutes divided by minutes in the period; flagged stations below 50% of their city's average.
- **Is the data real?** No, it is simulated. The same steps apply to real data, but the column mapping, cities and dates in the code would need changes.
- **How did you handle missing values?** Dropped rows without a start time; imputed energy with the median per connector type.

## Resume bullets
- Cleaned 54K simulated EV charging records with Python (Pandas, NumPy): removed duplicates, standardized city names, fixed timestamps, handled missing and invalid values.
- Wrote SQL (joins, aggregations, subqueries, window functions) to find peak hours, top cities and underutilized stations.
- Compared Linear Regression and Random Forest with a chronological split (Random Forest MAE 0.715, R2 0.545; baseline MAE 0.728).
- Built a 4-page Power BI dashboard covering KPIs, peak hours, station utilization and forecasts.
