(a) Three Fixes in Priority Order

Based on the final regression model (model_n = 8734 clean orders, model_r2 = 0.6790), the three candidate fixes ranked purely by estimated minutes saved across four weeks are:
1. shorter_radius_0_5km — 9028.5037 minutes saved (coef_distance_km = 2.0674 × 0.5 km × 8734 orders)
2. evening_peak_capacity — 7017.7456 minutes saved (coef_evening_peak = 2.5454 × evening_peak_orders)
3. fruits_veg_picking — 2960.5123 minutes saved (coef_fruits_veg = 1.5656 × fruits_veg_orders)

Recommended Operational Priority Order
For the regional operations director, the recommended execution order differs from the raw minutes-saved ranking:
1. Priority 1 — evening_peak_capacity (7017.7456 minutes saved): Directly targets the two worst bottleneck cells identified in Part B — Andheri | Evening (8.2627% on time) and Koramangala | Evening (30.5785% on time), as well as the worst overall time band (Evening, 54.2256% on time). Adding rider capacity during 19:00–22:00 is faster to deploy than changing store locations or delivery radii, and immediately relieves the acute SLA failures.
2. Priority 2 — fruits_veg_picking (2960.5123 minutes saved): Targets the slowest product category (Fruits & Vegetables, 62.8239% on time). Streamlining dark-store picking is an internal process fix that does not turn away customers or shrink serviceable zones, making it the best second step to execute alongside peak capacity.
3. Priority 3 — shorter_radius_0_5km (9028.5037 minutes saved): Although cutting average delivery distance by 0.5 km yields the largest total minutes saved across the four-week dataset, it is ranked third for immediate action because shrinking the delivery radius either cuts out existing customers (losing revenue) or requires opening new dark stores (high capital cost and long lead time).

(Difference note: Pure minutes saved puts shorter_radius_0_5km first by 2010.7581 minutes over evening_peak_capacity [9028.5037 − 7017.7456], but operational priority puts evening_peak_capacity first because it directly addresses the worst evening bottlenecks without sacrificing order coverage or requiring new real estate.)

(b) Full Model vs. Final Model (Multicollinearity)

In the predictor correlation check, corr_riders_evening_peak is -0.9607, far exceeding the 0.70 threshold for multicollinearity (whereas corr_items_distance is only -0.0158, showing essentially no overlap). Because riders_per_open_order and evening_peak carry nearly the same information, fitting both together in the full model (full_model_r2 = 0.6792) distorts the coefficients:
- full_model_coef_evening_peak = 2.7852 minutes
- full_model_coef_riders = +0.2662 minutes

A positive coefficient on riders_per_open_order makes no operational sense—it implies that having more riders online per open order makes deliveries slower by 0.2662 minutes. This wrong-looking sign is a classic symptom of multicollinearity, and riders_per_open_order is a demand-driven ratio that drops whenever orders surge rather than a lever set directly in isolation. Dropping riders_per_open_order barely changes model fit (model_r2 = 0.6790 vs. full_model_r2 = 0.6792, a difference of just 0.0002) while giving a clean, interpretable coef_evening_peak of 2.5454 minutes (p = 0.0000) and stable, statistically significant estimates for items (0.3472), distance_km (2.0674), and fruits_veg (1.5656).

(c) Flagged Cluster Residual and Model Limits

After scoring every clean order with the final model and averaging residual = delivery_min - prediction per cluster:
- Flagged cluster (residual > +0.5 min): Andheri
- Top residual cluster mean: 0.9345 minutes

A mean residual of +0.9345 minutes in Andheri means that even after accounting for basket size (items), distance (distance_km), evening peak (evening_peak), and Fruits & Vegetables orders, Andheri deliveries still run nearly a full minute slower than the model predicts. This exposes a clear limit of the model: it misses a lurking variable specific to Andheri—such as chronic local traffic congestion, dark-store dispatch delays, or rider shortages—that is not captured in the four predictors. Operations should investigate Andheri directly rather than assuming a uniform city-wide fix will bring it in line with other clusters.

(d) Randomised A/B Test Design for the First Fix (evening_peak_capacity)

To test whether adding rider capacity during evening peak hours (19:00–22:00) truly reduces delivery times before rolling it out across all clusters:
- Unit of randomisation: Store-evenings (pairing each dark store and date over a two-to-four-week trial window, starting with high-delay clusters like Andheri and Koramangala).
- Control group: Store-evenings operating under current baseline rider scheduling.
- Test group: Store-evenings assigned the increased evening-peak rider capacity.
- Primary metric:delivery_min (with on_time_pct tracked as a secondary check).
- Hypotheses (one-tailed Welch's t-test):
  - H0: mean(delivery_min of test) ≥ mean(delivery_min of control)
  - H1:mean(delivery_min of test) < mean(delivery_min of control)
- Significance level: α = 0.05 (reject H0 if p_one_tail < 0.05).

Caveat: Regression estimates reflect historical correlation, not causation. Even though the final model estimates that eliminating the evening-peak penalty saves 2.5454 minutes per order (7017.7456 minutes total), adding riders alone may not recover the full amount if other bottlenecks—such as in-store picking queues or Andheri-specific road congestion—become the new constraint.
