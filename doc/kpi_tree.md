North star metric - on time delivery 
percentage of on time delivery - on_time_pct = 77.9025
Influencing metrics 
evening_peak_orders = 2757/ rows_clean = 8734 = 31.57%
first metric our north star is evening peak orders the percentage is 31%
The evening peak order will affect the on time delivery because the riders might be less due to increase in order demand which can not be fulfilled. It is the responsibility of the capacity lead to arrange more riders during evening peak hours.
second metric is Fruit and vegetables order
fruits_veg_orders = 1891 / rows_clean = 8734 = 21.65%
The picking of fruits and vegetables order from the dark store can be time consuming which affects the delivery time and there by the on time delivery percentage. It is the responsibility of the dark store manager to store the fruits and vegetables in small batches or in a particular zone which is easy for the rider to pick up and delivery it.
Third metric is Daily order volume
rows_clean = 8734 / distinct_order_dates = 28 = 311.93
The daily order volume averages to 311.93 per day, if the order increases on a single day and there are less number of riders the time of delivery will increase which inturn decrease the percentage of on time delivery. The responsibility of the demand planning team is to predict number of orders based on the day/month and arrange riders to keep up with the demand.
Guardrails:
on_time_pct_strict = 65.0905, The quality analyst should make sure that this percentage does not drop below 65%, if the team is pushed to delivery in less than or equal to 10mins, it might be a risk for the delivery time to cluster at 10mins.
median_delivery_min = 9.0000 , The operations team must make sure that the median time does not increase, they need to fix the overall time delivery instead of focusing on the rare scenarios
blank_delivery_min = 266 / rows_after_dedupe = 9000 = 2.96%
The Engineering team should not put pressure on hitting the target which might lead to having blank data records to hide late deliveries.
The KPI tree is descriptive and Part C is prescriptive, it will show how to the influencing metrics are fixed and how the fixes will affect the north star.
