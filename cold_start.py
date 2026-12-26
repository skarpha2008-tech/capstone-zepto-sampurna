import os
import pandas as pd
import numpy as np

from forecast import festive_multipliers

weekly = pd.read_csv("data/weekly_demand.csv")
sku_master = pd.read_csv("data/sku_master.csv")
calendar = pd.read_csv("data/calendar.csv")


def identify_cold_start_skus():

    recent_history = weekly[
        (weekly["week_no"].between(133, 144)) &
        (weekly["is_festive_week"] == 0)
    ]

    counts = (
        recent_history
        .groupby("sku_id")["weekly_units"]
        .count()
        .reset_index(name="n_weeks")
    )

    return counts[counts["n_weeks"] < 4]


def make_cold_start_forecast(origin=144):

    multipliers = festive_multipliers(origin)
    cold_skus = identify_cold_start_skus()

    recent_history = weekly[
        (weekly["week_no"].between(133, 144)) &
        (weekly["is_festive_week"] == 0)
    ]

    future_calendar = (
        calendar[
            calendar["week_no"].between(origin + 1, origin + 4)
        ][["week_no", "week_start", "festival_label"]]
        .drop_duplicates()
        .sort_values("week_no")
    )

    results = []
    interval_results = []

    for _, cold_sku in cold_skus.iterrows():

        sku_id = cold_sku["sku_id"]
        n_weeks = int(cold_sku["n_weeks"])

        sku_info = sku_master[
            sku_master["sku_id"] == sku_id
        ].iloc[0]

        category = sku_info["category"]

        history = recent_history[
            recent_history["sku_id"] == sku_id
        ]["weekly_units"].dropna()

        baseline_units = history.mean()
        sample_sd = history.std(ddof=1)

        standard_error = sample_sd / np.sqrt(n_weeks)

        lower_baseline = (
            baseline_units - 1.96 * standard_error
        )

        upper_baseline = (
            baseline_units + 1.96 * standard_error
        )

        interval_results.append({
            "sku_id": sku_id,
            "n_weeks": n_weeks,
            "baseline_units": baseline_units,
            "sample_sd": sample_sd,
            "lower_baseline": lower_baseline,
            "upper_baseline": upper_baseline
        })

        price = weekly[
            weekly["sku_id"] == sku_id
        ]["price_inr"].dropna().iloc[-1]

        for _, week in future_calendar.iterrows():

            festival = week["festival_label"]
            multiplier = 1.0

            if pd.notna(festival) and str(festival).strip():

                match = multipliers[
                    (multipliers["category"] == category) &
                    (multipliers["festival_label"] == festival)
                ]

                if not match.empty:
                    multiplier = match.iloc[0]["multiplier"]

            forecast_units = baseline_units * multiplier

            results.append({
                "sku_id": sku_id,
                "week_no": int(week["week_no"]),
                "week_start": week["week_start"],
                "festival_label": festival,
                "n_weeks": n_weeks,
                "baseline_units": baseline_units,
                "multiplier": multiplier,
                "forecast_units": forecast_units,
                "price_inr": price,
                "value_inr": forecast_units * price
            })

    return (
        pd.DataFrame(results),
        pd.DataFrame(interval_results)
    )


def navratri_reality_check():

    multipliers = festive_multipliers(144)

    recent_history = weekly[
        (weekly["week_no"].between(133, 144)) &
        (weekly["is_festive_week"] == 0)
    ]

    cold_skus = identify_cold_start_skus()

    results = []

    actual_navratri = weekly[
        weekly["week_no"].isin([143, 144]) &
        (weekly["festival_label"] == "Navratri")
    ]

    for _, cold_sku in cold_skus.iterrows():

        sku_id = cold_sku["sku_id"]

        category = sku_master.loc[
            sku_master["sku_id"] == sku_id,
            "category"
        ].iloc[0]

        history = recent_history[
            recent_history["sku_id"] == sku_id
        ]["weekly_units"].dropna()

        baseline_units = history.mean()

        match = multipliers[
            (multipliers["category"] == category) &
            (multipliers["festival_label"] == "Navratri")
        ]

        multiplier = (
            match.iloc[0]["multiplier"]
            if not match.empty else 1.0
        )

        predicted = baseline_units * multiplier

        actual_rows = actual_navratri[
            actual_navratri["sku_id"] == sku_id
        ]

        for _, row in actual_rows.iterrows():

            actual = row["weekly_units"]

            results.append({
                "sku_id": sku_id,
                "week_no": int(row["week_no"]),
                "baseline_units": baseline_units,
                "navratri_multiplier": multiplier,
                "predicted_units": predicted,
                "actual_units": actual,
                "ape_percent": abs(actual - predicted) / actual * 100
            })

    return pd.DataFrame(results)


if __name__ == "__main__":

    os.makedirs("outputs", exist_ok=True)

    cold_forecast, intervals = make_cold_start_forecast()

    cold_forecast.to_csv(
        "outputs/forecast_cold_start.csv",
        index=False
    )

    intervals.to_csv(
        "outputs/cold_start_intervals.csv",
        index=False
    )

    reality_check = navratri_reality_check()

    reality_check.to_csv(
        "outputs/navratri_reality_check.csv",
        index=False
    )

    print("\nCOLD-START FORECAST COMPLETED")
    print("Forecast rows:", len(cold_forecast))
    print("Cold-start SKUs:",
          cold_forecast["sku_id"].unique())

    print("\nCOLD-START FORECAST SUMMARY")
    print("Total units:",
          round(cold_forecast["forecast_units"].sum(), 2))

    print("Total value (INR):",
          round(cold_forecast["value_inr"].sum(), 2))

    print("\nBASELINE UNCERTAINTY INTERVALS")
    print(intervals.round(2).to_string(index=False))

    print("\nNAVRATRI REALITY CHECK")
    print(reality_check.round(2).to_string(index=False))

    print("\nSaved:")
    print("outputs/forecast_cold_start.csv")
    print("outputs/cold_start_intervals.csv")
    print("outputs/navratri_reality_check.csv")
