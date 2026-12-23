import sys
sys.path.insert(0, ".")

import pandas as pd
from helpers import load_csv, drop_exact_duplicates, welch_test, fmt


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
    return mapping.get(s, val)


def clean_category(val):
    s = str(val).strip().lower().replace(" and ", " & ")
    return s.title()


def get_band(hour):
    if 6 <= hour <= 10:
        return "Morning"
    elif 11 <= hour <= 14:
        return "Lunch"
    elif 15 <= hour <= 18:
        return "Afternoon"
    else:
        return "Evening"


def get_clean_data(raw_path="data/orders_raw.csv"):
    raw_df = load_csv(raw_path)
    df = drop_exact_duplicates(raw_df).copy()

    # Standardise text
    df["cluster"] = df["cluster"].map(clean_cluster)
    df["category"] = df["category"].map(clean_category)

    # Replace impossible values with median of valid values (computed BEFORE replacement)
    med_del = float(df.loc[df["delivery_min"] <= 90, "delivery_min"].median())
    med_dist = float(df.loc[df["distance_km"] <= 10, "distance_km"].median())
    df.loc[df["delivery_min"] > 90, "delivery_min"] = med_del
    df.loc[df["distance_km"] > 10, "distance_km"] = med_dist

    # Drop blank delivery times
    df = df.dropna(subset=["delivery_min"]).copy()

    # Derived columns
    df["order_date"] = pd.to_datetime(df["order_ts"]).dt.normalize()
    df["order_hour"] = df["order_ts"].map(lambda ts: int(ts[11:13]))
    df["band"] = df["order_hour"].map(get_band)
    df["on_time"] = (df["delivery_min"] <= 10).astype(int)
    df["on_time_strict"] = (df["delivery_min"] < 10).astype(int)
    df["fruits_veg"] = (df["category"] == "Fruits & Vegetables").astype(int)
    df["evening_peak"] = (df["band"] == "Evening").astype(int)
    return df


def summarize(df, key_col):
    table = pd.DataFrame({
        "orders": df.groupby(key_col)["order_id"].count(),
        "on_time_pct": df.groupby(key_col)["on_time"].mean() * 100,
        "mean_delivery_min": df.groupby(key_col)["delivery_min"].mean(),
    })
    return table.sort_values(by="on_time_pct", ascending=True)


if __name__ == "__main__":
    df = get_clean_data()

    # Combined key: cluster | band
    df["cell"] = df["cluster"] + " | " + df["band"]

    # Summary tables (sorted by on_time_pct ascending — worst first)
    cell_table = summarize(df, "cell")
    cell_table = cell_table[cell_table["orders"] >= 150]
    band_table = summarize(df, "band")
    category_table = summarize(df, "category")
    cluster_table = summarize(df, "cluster")

    # Save the 4 CSVs
    cell_table.to_csv("outputs/part_b_cell_table.csv", index_label="cell", float_format="%.4f")
    band_table.to_csv("outputs/part_b_band_table.csv", index_label="band", float_format="%.4f")
    category_table.to_csv("outputs/part_b_category_table.csv", index_label="category", float_format="%.4f")
    cluster_table.to_csv("outputs/part_b_cluster_table.csv", index_label="cluster", float_format="%.4f")

    # Top 3 bottleneck cells (lowest on_time_pct)
    top3_cells = list(cell_table.index[:3])
    fourth_cell = cell_table.index[3]
    bottleneck_mask = df["cell"].isin(top3_cells)

    # Test 1: orders NOT in top 3 bottleneck cells vs. orders IN them
    t1_a = df.loc[~bottleneck_mask, "delivery_min"]
    t1_b = df.loc[bottleneck_mask, "delivery_min"]
    t1_ma, t1_mb, t1_t, t1_df, t1_p = welch_test(t1_a, t1_b)

    # Test 2: Thane vs. Powai (control comparison)
    t2_a = df.loc[df["cluster"] == "Thane", "delivery_min"]
    t2_b = df.loc[df["cluster"] == "Powai", "delivery_min"]
    t2_ma, t2_mb, t2_t, t2_df, t2_p = welch_test(t2_a, t2_b)

    results = [
        ("cells_with_150_or_more", int(len(cell_table))),
        ("bottleneck_1", top3_cells[0]),
        ("bottleneck_1_on_time_pct", float(cell_table.loc[top3_cells[0], "on_time_pct"])),
        ("bottleneck_2", top3_cells[1]),
        ("bottleneck_2_on_time_pct", float(cell_table.loc[top3_cells[1], "on_time_pct"])),
        ("bottleneck_3", top3_cells[2]),
        ("bottleneck_3_on_time_pct", float(cell_table.loc[top3_cells[2], "on_time_pct"])),
        ("fourth_lowest_cell", fourth_cell),
        ("fourth_lowest_on_time_pct", float(cell_table.loc[fourth_cell, "on_time_pct"])),
        ("lowest_band", band_table.index[0]),
        ("lowest_band_on_time_pct", float(band_table.iloc[0]["on_time_pct"])),
        ("lowest_category", category_table.index[0]),
        ("lowest_category_on_time_pct", float(category_table.iloc[0]["on_time_pct"])),
        ("lowest_cluster", cluster_table.index[0]),
        ("lowest_cluster_on_time_pct", float(cluster_table.iloc[0]["on_time_pct"])),
        ("bottleneck_orders", int(bottleneck_mask.sum())),
        ("test1_mean_a", float(t1_ma)),
        ("test1_mean_b", float(t1_mb)),
        ("test1_t", float(t1_t)),
        ("test1_df", float(t1_df)),
        ("test1_p_one_tail", float(t1_p)),
        ("test1_reject_h0", bool(t1_p < 0.05)),
        ("test2_mean_a", float(t2_ma)),
        ("test2_mean_b", float(t2_mb)),
        ("test2_t", float(t2_t)),
        ("test2_df", float(t2_df)),
        ("test2_p_one_tail", float(t2_p)),
        ("test2_reject_h0", bool(t2_p < 0.05)),
    ]

    with open("outputs/part_b_results.txt", "w") as f:
        for k, v in results:
            f.write(f"{k} = {fmt(v)}\n")

    print("Part B complete! Saved outputs/part_b_results.txt and 4 CSVs.")
