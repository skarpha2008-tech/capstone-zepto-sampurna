import os
import pandas as pd
import numpy as np

weekly = pd.read_csv("data/weekly_demand.csv")
weekly["week_start"] = pd.to_datetime(weekly["week_start"])

sku_master = pd.read_csv("data/sku_master.csv")
calendar = pd.read_csv("data/calendar.csv")


def baseline(sku_id, week_no):
    """
    Calculate the mean weekly demand from the previous
    12 weeks, excluding festive weeks.

    At least four valid non-festive observations are required.
    """

    history = weekly[
        (weekly["sku_id"] == sku_id) &
        (weekly["week_no"] >= week_no - 12) &
        (weekly["week_no"] <= week_no - 1) &
        (weekly["is_festive_week"] == 0)
    ]

    valid_units = history["weekly_units"].dropna()

    if len(valid_units) < 4:
        return np.nan

    return valid_units.mean()


def festive_multipliers(origin):
    """
    Calculate category-level festive multipliers using
    historical festive ratios available up to the origin.
    """

    data = weekly.merge(
        sku_master[["sku_id", "category"]],
        on="sku_id",
        how="left"
    )

    festive_data = data[
        (data["is_festive_week"] == 1) &
        (data["week_no"] <= origin)
    ]

    ratios = []

    for _, row in festive_data.iterrows():

        base = baseline(
            row["sku_id"],
            int(row["week_no"])
        )

        if pd.isna(base) or base == 0:
            continue

        ratio = row["weekly_units"] / base

        if pd.notna(ratio):
            ratios.append({
                "category": row["category"],
                "festival_label": row["festival_label"],
                "ratio": ratio
            })

    ratio_df = pd.DataFrame(ratios)

    if ratio_df.empty:
        return pd.DataFrame(
            columns=["category", "festival_label", "multiplier"]
        )

    multipliers = (
        ratio_df
        .groupby(["category", "festival_label"])["ratio"]
        .mean()
        .reset_index()
        .rename(columns={"ratio": "multiplier"})
    )

    return multipliers


def make_forecast(origin):
    """
    Generate a four-week SKU-level forecast using
    historical information available up to the origin.
    """

    multipliers = festive_multipliers(origin)

    future_calendar = (
        calendar[
            calendar["week_no"].between(origin + 1, origin + 4)
        ][["week_no", "week_start", "festival_label"]]
        .drop_duplicates()
        .sort_values("week_no")
    )

    results = []

    for _, sku in sku_master.iterrows():

        sku_id = sku["sku_id"]
        category = sku["category"]

        base = baseline(sku_id, origin + 1)

        if pd.isna(base):
            continue

        price_values = (
            weekly.loc[
                weekly["sku_id"] == sku_id,
                "price_inr"
            ].dropna()
        )

        if price_values.empty:
            continue

        price = price_values.iloc[-1]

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

            forecast_units = base * multiplier
            value_inr = forecast_units * price

            results.append({
                "sku_id": sku_id,
                "week_no": int(week["week_no"]),
                "week_start": week["week_start"],
                "festival_label": festival,
                "baseline_units": base,
                "multiplier": multiplier,
                "forecast_units": forecast_units,
                "price_inr": price,
                "value_inr": value_inr
            })

    return pd.DataFrame(results)


def main():

    os.makedirs("outputs", exist_ok=True)

    origin = 144

    forecast_df = make_forecast(origin)

    forecast_df.to_csv(
        "outputs/forecast_next4w.csv",
        index=False
    )

    excluded_skus = sorted(
        set(sku_master["sku_id"]) -
        set(forecast_df["sku_id"])
    )

    print("\nMAIN FORECAST COMPLETED")
    print("Forecast origin:", origin)
    print("Forecast rows:", len(forecast_df))

    print("\nWEEKLY FORECAST SUMMARY")

    weekly_summary = (
        forecast_df
        .groupby(["week_no", "week_start"])
        .agg(
            forecast_units=("forecast_units", "sum"),
            forecast_value_inr=("value_inr", "sum")
        )
        .reset_index()
    )

    print(weekly_summary.round(2).to_string(index=False))

    print("\nTOTAL FORECAST UNITS:",
          round(forecast_df["forecast_units"].sum(), 2))

    print("TOTAL FORECAST VALUE (INR):",
          round(forecast_df["value_inr"].sum(), 2))

    print("\nCOLD-START SKUS EXCLUDED FROM MAIN FORECAST:")
    print(excluded_skus)

    print("\nSaved: outputs/forecast_next4w.csv")


if __name__ == "__main__":
    main()
