(a) Three Bottleneck Patterns
The three worst-performing cluster | band cells (lowest "on_time_pct`") are:
1. Andheri | Evening — 8.2627%
2.Koramangala | Evening — 30.5785%
3. Whitefiled | Lunch— 51.4986%

Together, these three cells account for 1323 clean orders. The fourth-lowest cell is Powai | Evening  at 70.1717%, which (70.1717 - 51.4896 )= 18.6821 percentage points higher than the third-worst cell.

(b) Lowest Band, Category, and Cluster
- Lowest band: Evening (54.2256%)
- Lowest category: Fruits&Vegetables (62.8239%)
- Lowest cluster: Andheri (64.9351%)

A cluster-level average alone hides time-band bottlenecks because strong off-peak performance pulls up a cluster's overall score and masks severe evening-peak (or lunch-peak) slowdowns inside specific clusters.

 (c) Boundary Note (<= 10 vs. < 10)
Across all clean orders, on_time_pct (defined as delivery_min <= 10) is 77.9025%, while on_time_pct_strict (defined as delivery_min < 10) is 65.0905% — a gap of [77.9025 - 65.0905] = 12.812% percentage points . Because delivery times are rounded to whole minutes, a large share of orders land exactly 10 minutes, so "within 10 minutes" must always be pinned explicitly as <= 10 or < 10 to prevent teams from reporting inconsistent SLA figures.

(d) Test 1 — Bottleneck Cells vs. All Other Orders
- H0: mean(8.1374) ≥ mean(12.0907)
- H1: mean(8.1374) < mean(12.0907) (one-tailed, α = 0.05)
- Result: Non-bottleneck mean = 8.1374 min vs. bottleneck mean = 12.0907 min; Welch's t = -52.8482, df =1676.2445, one-tailed p = 0.0000.
- Decision: Reject H0? - yes (since p is compared against α = 0.05).
- Type I error: Concluding that the other orders are genuinely faster than the three bottleneck cells when, in reality, the difference happened by random chance—leading Blinkit to spend operations budget fixing cells that are not actually worse.
- Why the p-value overstates the evidence: The three bottleneck cells were selected after looking at the data specifically because they performed worst, so testing them against the rest is not a fair, pre-specified comparison and exaggerates statistical significance.

 (e) Test 2 — Control Comparison (Thane vs. Powai)
- H0: mean(8.2602) ≥ mean(8.3104)
- H1: mean(8.2602) < mean(8.3104) (one-tailed, α = 0.05)
- Result: Thane mean = 8.2602 min vs. Powai mean = 8.3104 min; Welch's t = -0.6139, df = 2882.7790, one-tailed p = 0.2697.
- Decision: Reject H0? - no
- Interpretation: Failing to reject H0 does “not” prove that Thane and Powai have equal delivery times; it only means this four-week sample does not provide strong enough evidence to conclude Thane is faster.
- Type II error: Failing to detect a real speed advantage in Thane (missing that Powai is genuinely slower) because of sample noise, leaving a real operational gap unaddressed.

(f) Correlation, Not Causation
A cell-level slowdown only shows “where” the 10-minute promise breaks, not “why”—it captures correlation rather than causation. A possible “lurking variable” is a “rider shortage during peak demand” (or traffic congestion / longer delivery distances / heavier order baskets) that drives up wait times in specific clusters and hours.
