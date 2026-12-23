import sys
sys.path.insert(0, ".")
sys.path.insert(0, "code")

import pandas as pd
from part_b import get_clean_data
from helpers import ols_report, fmt

if __name__ == "__main__":
    df = get_clean_data()

    # 1. Check predictors for multicollinearity
    predictors = ["items", "distance_km", "evening_peak", "fruits_veg", "riders_per_open_order"]
    corr = df[predictors].corr()
    corr_riders_evening_peak = float(corr.loc["riders_per_open_order", "evening_peak"])
    corr_items_distance = float(corr.loc["items", "distance_km"])

    # 2. Fit the FULL model (all 5 predictors)
    full_table, full_r2, full_n = ols_report(df[predictors], df["delivery_min"])
    full_coef_evening_peak = float(full_table.loc["evening_peak", "coef"])
    full_coef_riders = float(full_table.loc["riders_per_open_order", "coef"])

    # 3. Fit the FINAL model (drop riders_per_open_order)
    final_predictors = ["items", "distance_km", "evening_peak", "fruits_veg"]
    final_table, model_r2, model_n = ols_report(df[final_predictors], df["delivery_min"])

    # Save regression table to CSV
    final_table.to_csv("outputs/part_c_regression.csv", index_label="term", float_format="%.4f")

    coef_intercept = float(final_table.loc["intercept", "coef"])
    p_intercept = float(final_table.loc["intercept", "p_value"])
    coef_items = float(final_table.loc["items", "coef"])
    p_items = float(final_table.loc["items", "p_value"])
    coef_distance_km = float(final_table.loc["distance_km", "coef"])
    p_distance_km = float(final_table.loc["distance_km", "p_value"])
    coef_evening_peak = float(final_table.loc["evening_peak", "coef"])
    p_evening_peak = float(final_table.loc["evening_peak", "p_value"])
    coef_fruits_veg = float(final_table.loc["fruits_veg", "coef"])
    p_fruits_veg = float(final_table.loc["fruits_veg", "p_value"])

    # 4. Size the three candidate fixes (minutes saved over 4 weeks)
    evening_peak_orders = int(df["evening_peak"].sum())
    fruits_veg_orders = int(df["fruits_veg"].sum())

    fixes = [
        ("evening_peak_capacity", coef_evening_peak * evening_peak_orders),
        ("fruits_veg_picking", coef_fruits_veg * fruits_veg_orders),
        ("shorter_radius_0_5km", coef_distance_km * 0.5 * model_n),
    ]
    fixes.sort(key=lambda x: x[1], reverse=True)

    # 5. Compute predictions and residuals by cluster
    def predict_row(row):
        return (
            coef_intercept
            + coef_items * row["items"]
            + coef_distance_km * row["distance_km"]
            + coef_evening_peak * row["evening_peak"]
            + coef_fruits_veg * row["fruits_veg"]
        )

    df["prediction"] = df.apply(predict_row, axis=1)
    df["residual"] = df["delivery_min"] - df["prediction"]

    resid_by_cluster = (
        df.groupby("cluster")["residual"]
        .mean()
        .sort_values(ascending=False)
    )
    resid_by_cluster.to_csv(
        "outputs/part_c_residual_by_cluster.csv",
        index_label="cluster",
        header=["residual"],
        float_format="%.4f",
    )

    flagged = sorted(resid_by_cluster[resid_by_cluster > 0.5].index.tolist())
    clusters_flagged = "; ".join(flagged) if flagged else "none"
    top_residual_cluster = resid_by_cluster.index[0]
    top_residual_cluster_mean = float(resid_by_cluster.iloc[0])

    # 6. Write outputs/part_c_results.txt in the exact required order
    results = [
        ("corr_riders_evening_peak", corr_riders_evening_peak),
        ("corr_items_distance", corr_items_distance),
        ("full_model_r2", float(full_r2)),
        ("full_model_coef_evening_peak", full_coef_evening_peak),
        ("full_model_coef_riders", full_coef_riders),
        ("model_n", int(model_n)),
        ("model_r2", float(model_r2)),
        ("coef_intercept", coef_intercept),
        ("p_intercept", p_intercept),
        ("coef_items", coef_items),
        ("p_items", p_items),
        ("coef_distance_km", coef_distance_km),
        ("p_distance_km", p_distance_km),
        ("coef_evening_peak", coef_evening_peak),
        ("p_evening_peak", p_evening_peak),
        ("coef_fruits_veg", coef_fruits_veg),
        ("p_fruits_veg", p_fruits_veg),
        ("fix_rank_1", fixes[0][0]),
        ("fix_rank_1_minutes_saved", float(fixes[0][1])),
        ("fix_rank_2", fixes[1][0]),
        ("fix_rank_2_minutes_saved", float(fixes[1][1])),
        ("fix_rank_3", fixes[2][0]),
        ("fix_rank_3_minutes_saved", float(fixes[2][1])),
        ("clusters_flagged_residual_gt_0_5", clusters_flagged),
        ("top_residual_cluster", top_residual_cluster),
        ("top_residual_cluster_mean", top_residual_cluster_mean),
    ]

    with open("outputs/part_c_results.txt", "w") as f:
        for k, v in results:
            f.write(f"{k} = {fmt(v)}\n")

    print("Part C complete! Saved outputs/part_c_results.txt and both CSVs.")
