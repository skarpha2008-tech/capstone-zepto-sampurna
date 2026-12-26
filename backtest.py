import os
import pandas as pd
import numpy as np

from forecast import make_forecast

weekly = pd.read_csv("data/weekly_demand.csv")
sku_master = pd.read_csv("data/sku_master.csv")

origins = [94, 113, 134]


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def run_backtest():

    all_results = []

    for origin in origins:

        print("\nProcessing forecast origin:", origin)

        forecast = make_forecast(origin)

        results = forecast.merge(
            weekly[["sku_id", "week_no", "weekly_units"]],
            on=["sku_id", "week_no"],
            how="inner"
        )

        results = results.rename(
            columns={"weekly_units": "actual_units"}
        )

        results["no_uplift_forecast"] = results["baseline_units"]

        results["ape_model"] = results.apply(
            lambda row: ape(
                row["actual_units"],
                row["forecast_units"]
            ),
            axis=1
        )

        results["ape_no_uplift"] = results.apply(
            lambda row: ape(
                row["actual_units"],
                row["no_uplift_forecast"]
            ),
            axis=1
        )

        results["origin"] = origin

        all_results.append(results)

    return pd.concat(all_results, ignore_index=True)


def calculate_mape(results):

    overall = pd.DataFrame({
        "Model": [
            "Festive-adjusted model",
            "Baseline-only model"
        ],
        "MAPE (%)": [
            results["ape_model"].mean(),
            results["ape_no_uplift"].mean()
        ]
    })

    data = results.copy()

    data["week_type"] = np.where(
        data["festival_label"].notna() &
        (data["festival_label"].astype(str).str.strip() != ""),
        "Festive",
        "Non-festive"
    )

    festive = (
        data
        .groupby("week_type")
        .agg(
            festive_adjusted_mape=("ape_model", "mean"),
            baseline_only_mape=("ape_no_uplift", "mean")
        )
        .reset_index()
    )

    category_data = data.merge(
        sku_master[["sku_id", "category"]],
        on="sku_id",
        how="left"
    )

    category = (
        category_data
        .groupby("category")
        .agg(
            festive_adjusted_mape=("ape_model", "mean"),
            baseline_only_mape=("ape_no_uplift", "mean")
        )
        .reset_index()
    )

    return overall, festive, category


def calculate_error_bounds(results):

    data = results.copy()

    data["relative_error"] = (
        (data["actual_units"] - data["forecast_units"]) /
        data["forecast_units"]
    )

    mu = data["relative_error"].mean()
    s = data["relative_error"].std()

    within_1s = (
        (data["relative_error"] >= mu - s) &
        (data["relative_error"] <= mu + s)
    ).mean() * 100

    within_2s = (
        (data["relative_error"] >= mu - 2 * s) &
        (data["relative_error"] <= mu + 2 * s)
    ).mean() * 100

    data["lower_units"] = (
        data["forecast_units"] * (1 + mu - 1.96 * s)
    )

    data["upper_units"] = (
        data["forecast_units"] * (1 + mu + 1.96 * s)
    )

    inside_band = (
        (data["actual_units"] >= data["lower_units"]) &
        (data["actual_units"] <= data["upper_units"])
    )

    interval_coverage = inside_band.mean() * 100

    return mu, s, within_1s, within_2s, interval_coverage


def main():

    os.makedirs("outputs", exist_ok=True)

    results = run_backtest()

    results.to_csv(
        "outputs/backtest.csv",
        index=False
    )

    print("\nTOTAL BACKTEST ROWS:", len(results))

    overall, festive, category = calculate_mape(results)

    print("\nC2: OVERALL MAPE")
    print(overall.round(2).to_string(index=False))

    print("\nC2: FESTIVE AND NON-FESTIVE MAPE")
    print(festive.round(2).to_string(index=False))

    print("\nC2: CATEGORY MAPE")
    print(category.round(2).to_string(index=False))

    mu, s, within_1s, within_2s, coverage = (
        calculate_error_bounds(results)
    )

    forecast = make_forecast(144)

    forecast["lower_units"] = (
        forecast["forecast_units"] * (1 + mu - 1.96 * s)
    )

    forecast["upper_units"] = (
        forecast["forecast_units"] * (1 + mu + 1.96 * s)
    )

    forecast.to_csv(
        "outputs/forecast_next4w.csv",
        index=False
    )

    print("\nC3: RELATIVE ERROR STATISTICS")
    print("Mean error (mu):", round(mu, 4))
    print("Standard deviation (s):", round(s, 4))

    print("\nC3: EMPIRICAL COVERAGE")
    print("Within 1 standard deviation:",
          round(within_1s, 2), "%")

    print("Within 2 standard deviations:",
          round(within_2s, 2), "%")

    print("Historical interval coverage:",
          round(coverage, 2), "%")

    print("\nBACKTESTING COMPLETED")
    print("Saved: outputs/backtest.csv")
    print("Saved: outputs/forecast_next4w.csv")


if __name__ == "__main__":
    main()
