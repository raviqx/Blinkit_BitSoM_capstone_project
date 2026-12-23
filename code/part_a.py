import sys
sys.path.insert(0, ".")

import os
import pandas as pd
from helpers import load_csv, drop_exact_duplicates, count_distinct, fmt


def clean_cluster(val):
    s = str(val).strip().lower()
    mapping = {
        "andheri": "Andheri",
        "andheri w": "Andheri",
        "powai": "Powai",
        "thane": "Thane",
        "koramangala": "Koramangala",
        "kormangala": "Koramangala",
        "whitefield": "Whitefield",
        "white field": "Whitefield",
        "hsr": "HSR Layout",
        "hsr layout": "HSR Layout",
    }
    return mapping[s]


def clean_category(val):
    s = str(val).strip().lower().replace(" and ", " & ")
    return s.title()


def extract_hour(ts):
    return int(str(ts)[11:13])


def assign_band(hour):
    if 6 <= hour <= 10:
        return "Morning"
    elif 11 <= hour <= 14:
        return "Lunch"
    elif 15 <= hour <= 18:
        return "Afternoon"
    else:
        return "Evening"


def get_clean_data(return_metrics=False):
    # Load raw orders
    df_raw = load_csv("data/orders_raw.csv")
    raw_rows = int(len(df_raw))

    # Rule 1: Drop exact duplicate rows keeping the first occurrence
    df = drop_exact_duplicates(df_raw).copy()
    rows_after_dedupe = int(len(df))
    duplicate_rows = int(raw_rows - rows_after_dedupe)

    # Rule 2: Count defects after deduplication and before any replacement
    blank_delivery_min = int(df["delivery_min"].isna().sum())
    impossible_delivery = int((df["delivery_min"] > 90).sum())
    impossible_distance = int((df["distance_km"] > 10).sum())
    distinct_cluster_spellings_before = count_distinct(df["cluster"])
    distinct_category_spellings_before = count_distinct(df["category"])

    # Rule 3: Standardise text spellings
    df["cluster"] = df["cluster"].map(clean_cluster)
    df["category"] = df["category"].map(clean_category)
    distinct_cluster_after = count_distinct(df["cluster"])
    distinct_category_after = count_distinct(df["category"])

    # Rule 4: Compute medians of valid values BEFORE replacing impossible values
    valid_delivery_mask = df["delivery_min"] <= 90
    valid_distance_mask = df["distance_km"] <= 10
    median_valid_delivery = float(df.loc[valid_delivery_mask, "delivery_min"].median())
    median_valid_distance = float(df.loc[valid_distance_mask, "distance_km"].median())

    # Replace impossible values (>90 min, >10 km) with pre-computed valid medians; leave NaNs blank
    df.loc[df["delivery_min"] > 90, "delivery_min"] = median_valid_delivery
    df.loc[df["distance_km"] > 10, "distance_km"] = median_valid_distance

    # Rule 5: Drop rows with blank delivery_min
    df = df.dropna(subset=["delivery_min"]).copy()
    rows_clean = int(len(df))

    # Rule 6: Derived columns
    df["order_date"] = pd.to_datetime(df["order_ts"]).dt.normalize()
    df["order_hour"] = df["order_ts"].map(extract_hour)
    df["band"] = df["order_hour"].map(assign_band)
    df["on_time"] = (df["delivery_min"] <= 10).astype(int)
    df["on_time_strict"] = (df["delivery_min"] < 10).astype(int)
    df["fruits_veg"] = (df["category"] == "Fruits & Vegetables").astype(int)
    df["evening_peak"] = (df["band"] == "Evening").astype(int)

    if not return_metrics:
        return df

    # Compute summary metrics in exact required order
    metrics = [
        ("raw_rows", raw_rows),
        ("duplicate_rows", duplicate_rows),
        ("rows_after_dedupe", rows_after_dedupe),
        ("blank_delivery_min", blank_delivery_min),
        ("impossible_delivery", impossible_delivery),
        ("impossible_distance", impossible_distance),
        ("distinct_cluster_spellings_before", distinct_cluster_spellings_before),
        ("distinct_category_spellings_before", distinct_category_spellings_before),
        ("distinct_cluster_after", distinct_cluster_after),
        ("distinct_category_after", distinct_category_after),
        ("median_valid_delivery", median_valid_delivery),
        ("median_valid_distance", median_valid_distance),
        ("rows_clean", rows_clean),
        ("distinct_order_dates", count_distinct(df["order_date"])),
        ("orders_mumbai", int((df["city"] == "Mumbai").sum())),
        ("orders_bengaluru", int((df["city"] == "Bengaluru").sum())),
        ("on_time_pct", float(df["on_time"].mean() * 100.0)),
        ("on_time_pct_strict", float(df["on_time_strict"].mean() * 100.0)),
        ("mean_delivery_min", float(df["delivery_min"].mean())),
        ("median_delivery_min", float(df["delivery_min"].median())),
        ("fruits_veg_orders", int(df["fruits_veg"].sum())),
        ("evening_peak_orders", int(df["evening_peak"].sum())),
    ]
    return df, metrics


if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    _, results = get_clean_data(return_metrics=True)

    output_path = "outputs/part_a_results.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        for key, val in results:
            f.write(f"{key} = {fmt(val)}\n")

    print(f"Wrote {output_path}:")
    with open(output_path, "r", encoding="utf-8") as f:
        print(f.read())
