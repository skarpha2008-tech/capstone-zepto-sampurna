
import os
import pandas as pd


def print_rule_result(rule_name, before, after):
    """Print row counts and distinct SKU IDs before and after a cleaning rule."""

    print(f"\n{rule_name}")
    print("-" * 45)

    print("Rows before:", len(before))
    print("Rows after:", len(after))

    print("Distinct SKU IDs before:", before["sku_id"].nunique())
    print("Distinct SKU IDs after:", after["sku_id"].nunique())


def clean_data():
    """Clean raw daily sales data and save the cleaned CSV."""

    # Load raw data
    df = pd.read_csv("data/raw_daily_sales.csv")

    print("INITIAL DATA")
    print("Rows:", len(df))
    print("Distinct SKU IDs:", df["sku_id"].nunique())

    # RULE 1: Remove exact duplicate rows
    before = df.copy()

    df = df.drop_duplicates()

    print_rule_result("RULE 1: Remove exact duplicates", before, df)

    # RULE 2: Strip spaces and convert SKU IDs to uppercase
    before = df.copy()

    df["sku_id"] = df["sku_id"].astype("string").str.strip().str.upper()

    print_rule_result("RULE 2: Normalize SKU IDs", before, df)

    # RULE 3: Convert selling prices into numeric values
    before = df.copy()

    df["price_inr"] = pd.to_numeric(
        df["selling_price"]
        .astype(str)
        .str.replace(r"[^0-9.]", "", regex=True),
        errors="coerce"
    )

    print_rule_result("RULE 3: Clean selling prices", before, df)

    # RULE 4: Convert units sold to numeric
    before = df.copy()

    df["units_sold"] = pd.to_numeric(
        df["units_sold"],
        errors="coerce"
    )

    # Treat values above 1000 as entry errors
    error_count = (df["units_sold"] > 1000).sum()

    df.loc[df["units_sold"] > 1000, "units_sold"] = pd.NA

    print("Values blanked because units_sold > 1000:", error_count)

    print_rule_result("RULE 4: Handle entry errors", before, df)

    # Keep only the required columns
    df = df[
        ["sale_date", "sku_id", "units_sold", "price_inr"]
    ]

    # Create data folder if necessary
    os.makedirs("data", exist_ok=True)

    # Save cleaned data
    df.to_csv("data/clean_daily_sales.csv", index=False)

    print("\nCLEANING COMPLETED")
    print("Final rows:", len(df))
    print("Final distinct SKU IDs:", df["sku_id"].nunique())
    print("Total blank units_sold:", df["units_sold"].isna().sum())
    print("Total blank prices:", df["price_inr"].isna().sum())
    print("Saved: data/clean_daily_sales.csv")


if __name__ == "__main__":
    clean_data()
