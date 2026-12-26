
import os
import pandas as pd
import numpy as np

from forecast import make_forecast

# Load weekly demand data
weekly = pd.read_csv("data/weekly_demand.csv")

# Load SKU category information
sku_master = pd.read_csv("data/sku_master.csv")

# Historical forecast origins
origins = [94, 113, 134]


def ape(actual, forecast):
    """
    Calculate Absolute Percentage Error in percentage.
    """
    if actual == 0 or pd.isna(actual) or pd.isna(forecast):
        return np.nan

    return abs(actual - forecast) / actual * 100


def run_backtest():
    """
    Generate historical forecasts and compare
    them with actual demand.
    """

    all_results = []

    for origin in origins:

        print("\nProcessing forecast origin:", origin)

        # Generate festive-adjusted forecast
        forecast = make_forecast(origin)

        # Match actual demand with forecast
        results = forecast.merge(
            weekly[["sku_id", "week_no", "weekly_units"]],
            on=["sku_id", "week_no"],
            how="inner"
        )

        # Rename actual demand column
        results = results.rename(
            columns={"weekly_units": "actual_units"}
        )

        # Baseline-only forecast
        results["no_uplift_forecast"] = results["baseline_units"]

        # Calculate errors for both models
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

        # Store forecast origin
        results["origin"] = origin

        all_results.append(results)

    # Combine all historical forecasts
    backtest_results = pd.concat(
        all_results,
        ignore_index=True
    )

    return backtest_results


def calculate_mape(backtest_results):
    """
    Calculate overall, festive/non-festive,
    and category-wise MAPE.
    """

    # Overall MAPE
    overall = pd.DataFrame({
        "Model": [
            "Festive-adjusted model",
            "Baseline-only model"
        ],
        "MAPE (%)": [
            backtest_results["ape_model"].mean(),
            backtest_results["ape_no_uplift"].mean()
        ]
    })

    # Identify festive and non-festive weeks
    backtest_results = backtest_results.copy()

    backtest_results["week_type"] = np.where(
        backtest_results["festival_label"].notna() &
        (backtest_results["festival_label"].astype(str).str.strip() != ""),
        "Festive",
        "Non-festive"
    )

    festive_mape = (
        backtest_results
        .groupby("week_type")
        .agg(
            festive_adjusted_mape=("ape_model", "mean"),
            baseline_only_mape=("ape_no_uplift", "mean")
        )
        .reset_index()
    )

    # Category-wise MAPE
    category_data = backtest_results.merge(
        sku_master[["sku_id", "category"]],
        on="sku_id",
        how="left"
    )

    category_mape = (
        category_data
        .groupby("category")
        .agg(
            festive_adjusted_mape=("ape_model", "mean"),
            baseline_only_mape=("ape_no_uplift", "mean")
        )
        .reset_index()
    )

    return overall, festive_mape, category_mape


def calculate_error_bounds(backtest_results):
    """
    Calculate relative error statistics,
    empirical coverage, and forecast interval coverage.
    """

    results = backtest_results.copy()

    # Calculate relative forecast error
    results["relative_error"] = (
        (results["actual_units"] - results["forecast_units"]) /
        results["forecast_units"]
    )

    # Mean and standard deviation
    mu = results["relative_error"].mean()
    s = results["relative_error"].std()

    # Empirical coverage
    within_1s = (
        (results["relative_error"] >= mu - s) &
        (results["relative_error"] <= mu + s)
    ).mean() * 100

    within_2s = (
        (results["relative_error"] >= mu - 2 * s) &
        (results["relative_error"] <= mu + 2 * s)
    ).mean() * 100

    # Forecast uncertainty bounds
    results["lower_units"] = (
        results["forecast_units"] * (1 + mu - 1.96 * s)
    )

    results["upper_units"] = (
        results["forecast_units"] * (1 + mu + 1.96 * s)
    )

    # Actual demand inside forecast bounds
    inside_band = (
        (results["actual_units"] >= results["lower_units"]) &
        (results["actual_units"] <= results["upper_units"])
    )

    interval_coverage = inside_band.mean() * 100

    return mu, s, within_1s, within_2s, interval_coverage


def main():

    # Create outputs folder if it does not exist
    os.makedirs("outputs", exist_ok=True)

    # Run historical backtesting
    backtest_results = run_backtest()

    # Save historical backtest results
    backtest_results.to_csv(
        "outputs/backtest.csv",
        index=False
    )

    print("\nBACKTEST RESULTS")
    print("Total rows:", len(backtest_results))

    # C2: MAPE calculations
    overall, festive, category = calculate_mape(backtest_results)

    print("\nC2: OVERALL FORECASTING ACCURACY")
    print(overall.round(2).to_string(index=False))

    print("\nC2: FESTIVE VS NON-FESTIVE MAPE")
    print(festive.round(2).to_string(index=False))

    print("\nC2: MAPE BY CATEGORY")
    print(category.round(2).to_string(index=False))

    # C3: Error statistics
    mu, s, within_1s, within_2s, coverage = (
        calculate_error_bounds(backtest_results)
    )

    # Generate the main four-week forecast
    forecast = make_forecast(144)

    # Add uncertainty bounds
    forecast["lower_units"] = (
        forecast["forecast_units"] * (1 + mu - 1.96 * s)
    )

    forecast["upper_units"] = (
        forecast["forecast_units"] * (1 + mu + 1.96 * s)
    )

    # Save complete forecast
    forecast.to_csv(
        "outputs/forecast_next4w.csv",
        index=False
    )

    print("\nMAIN FORECAST WITH UNCERTAINTY BOUNDS SAVED")
    print("Forecast rows:", len(forecast))

    print("\nC3: FORECAST ERROR STATISTICS")
    print("Mean error (mu):", round(mu, 4))
    print("Standard deviation (s):", round(s, 4))

    print("\nC3: EMPIRICAL ERROR COVERAGE")
    print("Within 1 standard deviation:", round(within_1s, 2), "%")
    print("Within 2 standard deviations:", round(within_2s, 2), "%")

    print("\nC3: HISTORICAL FORECAST INTERVAL COVERAGE")
    print("Coverage percentage:", round(coverage, 2), "%")

    print("\nBACKTESTING COMPLETED")
    print("Saved: outputs/backtest.csv")
    print("Saved: outputs/forecast_next4w.csv")


if __name__ == "__main__":
    main()

