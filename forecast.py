
import pandas as pd
import numpy as np

# Load weekly demand data
weekly = pd.read_csv("data/weekly_demand.csv")
weekly["week_start"] = pd.to_datetime(weekly["week_start"])

# Load SKU master data
sku_master = pd.read_csv("data/sku_master.csv")

# Load calendar data
calendar = pd.read_csv("data/calendar.csv")


def baseline(sku_id, week_no):
    """
    Calculate normal demand using the previous 12 weeks.
    Only non-festive weeks are considered.
    At least 4 non-festive weeks are required.
    """

    history = weekly[
        (weekly["sku_id"] == sku_id) &
        (weekly["week_no"] >= week_no - 12) &
        (weekly["week_no"] <= week_no - 1) &
        (weekly["is_festive_week"] == 0)
    ]

    n_weeks = history["weekly_units"].count()

    if n_weeks < 4:
        return np.nan

    return history["weekly_units"].mean()


def festive_multipliers(origin):
    """
    Calculate average festive demand multipliers
    for each category and festival using data up to origin.
    """

    data = weekly.merge(
        sku_master[["sku_id", "category"]],
        on="sku_id",
        how="left"
    )

    ratios = []

    festive_data = data[
        (data["is_festive_week"] == 1) &
        (data["week_no"] <= origin)
    ]

    for _, row in festive_data.iterrows():

        sku_id = row["sku_id"]
        week_no = int(row["week_no"])

        base = baseline(sku_id, week_no)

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
    Generate four-week SKU-level demand and revenue forecasts.
    Only historical data up to the origin is used.
    """

    multipliers = festive_multipliers(origin)

    # Identify the next four weeks
    future_calendar = (
        calendar[calendar["week_no"].between(origin + 1, origin + 4)]
        [["week_no", "week_start", "festival_label"]]
        .drop_duplicates()
        .sort_values("week_no")
    )

    results = []

    # Calculate forecast for each SKU
    for _, sku in sku_master.iterrows():

        sku_id = sku["sku_id"]
        category = sku["category"]

        base = baseline(sku_id, origin + 1)

        # Skip SKUs without a valid baseline
        if pd.isna(base):
            continue

        for _, week in future_calendar.iterrows():

            festival = week["festival_label"]

            # Default multiplier for non-festive weeks
            multiplier = 1.0

            # Apply category-festival multiplier if available
            if pd.notna(festival) and str(festival).strip() != "":
                match = multipliers[
                    (multipliers["category"] == category) &
                    (multipliers["festival_label"] == festival)
                ]

                if not match.empty:
                    multiplier = match.iloc[0]["multiplier"]

            forecast_units = base * multiplier

            price = weekly[
                weekly["sku_id"] == sku_id
            ]["price_inr"].dropna().iloc[-1]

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





if __name__ == "__main__":
    import os

    os.makedirs("outputs", exist_ok=True)

    forecast_df = make_forecast(144)

    forecast_df.to_csv(
        "outputs/forecast_next4w.csv",
        index=False
    )

    print("MAIN FORECAST COMPLETED")
    print("Forecast rows:", len(forecast_df))
    print("Total forecast units:", round(forecast_df["forecast_units"].sum(), 2))
    print("Total forecast value:", round(forecast_df["value_inr"].sum(), 2))
    print("Saved: outputs/forecast_next4w.csv")
