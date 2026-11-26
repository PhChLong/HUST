# The Discount Test - Report

## 1. Experiment design

- Business question and decision: Should the product team roll out a 20% discount to increase purchase conversion without reducing revenue per user? The decision is to ship, iterate, or stop the discount rollout.
- Treatment, control, and randomization unit: Treatment is discount_offer = 1 (20% discount offer) and control is discount_offer = 0 (no offer), randomized at the user level (unit_id).
- Metrics: The primary metric is purchase conversion (purchased) and the guardrail metric is revenue_per_user.
- Hypotheses and parameters: H0: conversion(treatment) = conversion(control); H1: conversion(treatment) != conversion(control), with alpha = 0.05, minimum detectable effect (MDE) = +5 percentage points, and target power = 80%.
- Sample size: Detecting a +5 percentage point lift from a 25% baseline at alpha = 0.05 and 80% power requires about 1,100 users per group, and the randomized_experiment cohort has 1,500 users per group (3,000 total), so the sample is sufficient.

![DAG](dag.png)

## 2. Results

Code and full output: lab.ipynb. Plots: dag.png, results.png.

historical_targeting:

| Metric | No-offer (n = 731) | Offer (n = 169) | Difference | p-value | Conclusion (alpha = 0.05) |
| --- | --- | --- | --- | --- | --- |
| Conversion | 0.2148 | 0.4615 | +0.2468 | < 0.000001 | Significant |
| Mean revenue_per_user | 32.87 | 57.01 | +24.13 | 0.000017 | Significant |

randomized_experiment:

| Metric | No-offer (n = 1500) | Offer (n = 1500) | Difference | p-value | Conclusion (alpha = 0.05) |
| --- | --- | --- | --- | --- | --- |
| Conversion | 0.2580 | 0.2907 | +0.0327 (+3.27 pp) | 0.049514 | Significant |
| Mean revenue_per_user | 39.51 | 34.33 | -5.18 | 0.024104 | Significant |

![Results](results.png)

## 3. Interpretation and decision

- Why the historical comparison is misleading: In the DAG, prior_engagement, seasonality_index, and inventory_pressure are confounders that influence both discount_offer and purchased. Because historical_targeting was not randomized, targeting selection gave discounts to users or periods already more likely to convert, inflating the observed differences.
- Controlling for time_on_site_min: No. In the DAG, time_on_site_min is a mediator on the causal path from discount_offer to purchased, so controlling for it would block part of the total treatment effect. Randomization already balances the confounders between treatment and control.
- P-value in business language: Assuming the discount has no true effect, the p-value is the probability of observing a difference at least as large as the one in our test purely by random chance.
- Type I and Type II errors: A Type I error here is concluding the 20% discount raises conversion and rolling it out when the true lift is zero, giving away margin for nothing. A Type II error is missing a true conversion lift of 5 pp or more and dropping a profitable offer.
- Decision (ship, iterate, or stop): Do not ship. In the randomized experiment, conversion rises by +3.27 pp (p = 0.049514), which is statistically significant at alpha = 0.05 but below the +5 pp MDE, while the revenue_per_user guardrail drops significantly by -5.18 currency units (p = 0.024104). Choose iterate, such as testing a smaller discount or a targeted offer for price-sensitive segments.

## 4. Recommendation

In the randomized experiment, offering a 20% discount increased purchase conversion by +3.27 percentage points (from 0.2580 to 0.2907) while reducing mean revenue per user by 5.18 currency units (from 39.51 to 34.33). Both differences are statistically significant at alpha = 0.05 (p = 0.049514 for conversion and p = 0.024104 for revenue per user), although the conversion lift is borderline significant and falls short of the +5 percentage point minimum detectable effect. We recommend iterating rather than shipping the broad 20% discount, for example, by testing a smaller discount or targeted offers, noting that this decision relies on short-term experiment results that do not capture potential long-term repeat-purchase effects.
