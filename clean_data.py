import os
import pandas as pd


def print_rule_result(rule_name, before, after):
    print(f"\n{rule_name}")
    print("-" * 45)
    print("Rows before:", len(before))
    print("Rows after:", len(after))
    print("Distinct SKU IDs before:", before["sku_id"].nunique())
    print("Distinct SKU IDs after:", after["sku_id"].nunique())


def clean_data():
    df = pd.read_csv("data/raw_daily_sales.csv")

    print("INITIAL DATA")
    print("Rows:", len(df))
    print("Distinct SKU IDs:", df["sku_id"].nunique())

    before = df.copy()
    df = df.drop_duplicates()
    print_rule_result("RULE 1: Remove exact duplicates", before, df)

    before = df.copy()
    df["sku_id"] = (
        df["sku_id"].astype("string").str.strip().str.upper()
    )
    print_rule_result("RULE 2: Normalize SKU IDs", before, df)

    before = df.copy()
    df["price_inr"] = pd.to_numeric(
        df["selling_price"]
        .astype(str)
        .str.extract(r"(\d+(?:\.\d+)?)", expand=False),
        errors="coerce"
    )
    print_rule_result("RULE 3: Clean selling prices", before, df)

    before = df.copy()
    df["units_sold"] = pd.to_numeric(
        df["units_sold"], errors="coerce"
    )

    error_count = (df["units_sold"] > 1000).sum()
    df.loc[df["units_sold"] > 1000, "units_sold"] = pd.NA

    print("Values blanked because units_sold > 1000:", error_count)
    print_rule_result("RULE 4: Handle entry errors", before, df)

    df = df[["sale_date", "sku_id", "units_sold", "price_inr"]]

    os.makedirs("data", exist_ok=True)
    df.to_csv("data/clean_daily_sales.csv", index=False)

    print("\nCLEANING COMPLETED")
    print("Final rows:", len(df))
    print("Final distinct SKU IDs:", df["sku_id"].nunique())
    print("Total blank units_sold:", df["units_sold"].isna().sum())
    print("Total blank prices:", df["price_inr"].isna().sum())
    print("Unique prices:", sorted(df["price_inr"].dropna().unique()))
    print("Saved: data/clean_daily_sales.csv")


if __name__ == "__main__":
    clean_data()
