
import os
import pandas as pd
import numpy as np

from forecast import festive_multipliers

# Load weekly demand
weekly = pd.read_csv("data/weekly_demand.csv")

# Load SKU master
sku_master = pd.read_csv("data/sku_master.csv")

# Load calendar
calendar = pd.read_csv("data/calendar.csv")


def make_cold_start_forecast(origin=144):

    # Calculate category-level festive multipliers
    multipliers = festive_multipliers(origin)

    # Identify cold-start SKUs
    recent_history = weekly[
        (weekly["week_no"].between(133, 144)) &
        (weekly["is_festive_week"] == 0)
    ]

    counts = (
        recent_history.groupby("sku_id")["weekly_units"]
        .count()
        .reset_index(name="n_weeks")
    )

    cold_skus = counts[counts["n_weeks"] < 4]

    results = []

    # Get the next four weeks
    future_calendar = (
        calendar[
            calendar["week_no"].between(origin + 1, origin + 4)
        ][["week_no", "week_start", "festival_label"]]
        .drop_duplicates()
        .sort_values("week_no")
    )

    for _, cold_sku in cold_skus.iterrows():

        sku_id = cold_sku["sku_id"]
        n_weeks = int(cold_sku["n_weeks"])

        sku_info = sku_master[
            sku_master["sku_id"] == sku_id
        ].iloc[0]

        category = sku_info["category"]

        # Own non-festive demand baseline
        history = recent_history[
            recent_history["sku_id"] == sku_id
        ]

        baseline_units = history["weekly_units"].mean()

        # Get price
        price = weekly[
            weekly["sku_id"] == sku_id
        ]["price_inr"].dropna().iloc[-1]

        for _, week in future_calendar.iterrows():

            festival = week["festival_label"]
            multiplier = 1.0

            if pd.notna(festival) and str(festival).strip() != "":

                match = multipliers[
                    (multipliers["category"] == category) &
                    (multipliers["festival_label"] == festival)
                ]

                if not match.empty:
                    multiplier = match.iloc[0]["multiplier"]

            forecast_units = baseline_units * multiplier

            value_inr = forecast_units * price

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
                "value_inr": value_inr
            })

    return pd.DataFrame(results)


if __name__ == "__main__":

    os.makedirs("outputs", exist_ok=True)

    cold_forecast = make_cold_start_forecast()

    cold_forecast.to_csv(
        "outputs/forecast_cold_start.csv",
        index=False
    )

    print("COLD-START FORECAST COMPLETED")
    print("Total rows:", len(cold_forecast))
    print("Cold-start SKUs:", cold_forecast["sku_id"].unique())

    print("\nCOLD-START FORECAST RESULTS")
    print(cold_forecast.to_string(index=False))
