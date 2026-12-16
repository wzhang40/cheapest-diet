# Ready-to-eat store foods, water only

**Cost: $4.42 per day** ($30.93 per week, $1,612.97 per year).

Foods sold ready to eat, including multi-ingredient packaged foods, for someone with only filtered room-temperature water: no stove, no hot water and no refrigerator. No fuel or labor cost.

- Person: Reference adult, 70 kg, 2000 kcal a day.
- Foods available: 28. Foods chosen: 8.
- Electricity $0.00/kWh; cooking time valued at $0.00/hour.
- Only foods that are safe to eat without cooking and keep at room temperature until eaten. An opened can should be eaten within 2 hours.
- Prices: BLS U.S. city average, November 2026, or Walmart.com, December 2026 (see the foods file).
- This is the output of a math model, not medical or dietary advice.

## What to eat each day

| Food | Eat per day | Buy per day | Cost per day |
| --- | --- | --- | --- |
| Milk powder, nonfat, vitamins A and D added (mixed with water) | 149 g | 149 g | $1.62 |
| Pink salmon, canned, with bones and liquid | 162 g | 162 g | $1.34 |
| Rolled oats, soaked in water (not cooked) | 125 g | 125 g | $0.44 |
| Cabbage, green, raw | 160 g | 200 g | $0.34 |
| Peanut butter, smooth | 96 g | 96 g | $0.34 |
| Pinto beans, canned, with liquid | 144 g | 144 g | $0.28 |
| Vegetable (soybean) oil | 17 g | 17 g | $0.05 |
| Multivitamin/multimineral tablet (Equate Complete, Adults) | 0.37 tablet | - | $0.02 |

Buying the food: $4.42. Cooking fuel: $0.00. Cooking time: $0.00.

## Rules that set the price

How much more a day the diet would cost if the rule were one unit stricter.

| Rule | Bound | Extra cost per unit |
| --- | --- | --- |
| choline_mg (min) | 550 mg | $0.0126 |
| calcium_mg (max) | 2500 mg | $0.000573 |
| energy_kcal (max) | 2100 kcal | $0.000651 |
| sodium_mg (max) | 2300 mg | $0.000191 |
| fiber_g (min) | 28 g | $0.0105 |
| vitamin_c_mg (min) | 90 mg | $0.00264 |
| alpha_linolenic_acid_g (min) | 1.6 g | $0.125 |
| iron_mg (min) | 18 mg | $0.000315 |

## Every limited component

| Component | Total | Min | Max | At a limit |
| --- | --- | --- | --- | --- |
| energy_kcal | 2100 kcal | 2000 | 2100 | max |
| protein_g | 130.5 g | 56 | 175 |  |
| carbohydrate_g | 214.7 g | 130 |  |  |
| fiber_g | 28 g | 28 |  | min |
| linoleic_acid_g | 23.68 g | 17 |  |  |
| alpha_linolenic_acid_g | 1.6 g | 1.6 |  | min |
| histidine_mg | 3347 mg | 980 |  |  |
| isoleucine_mg | 6186 mg | 1330 |  |  |
| leucine_mg | 1.081e+04 mg | 2940 |  |  |
| lysine_mg | 8823 mg | 2660 |  |  |
| methionine_cysteine_mg | 4413 mg | 1330 |  |  |
| phenylalanine_tyrosine_mg | 1.134e+04 mg | 2310 |  |  |
| threonine_mg | 5305 mg | 1400 |  |  |
| tryptophan_mg | 1620 mg | 350 |  |  |
| valine_mg | 7196 mg | 1680 |  |  |
| vitamin_a_rae_ug | 1481 ug | 900 |  |  |
| retinol_ug | 1360 ug |  | 3000 |  |
| vitamin_c_mg | 90 mg | 90 | 2000 | min |
| vitamin_d_ug | 47.81 ug | 15 | 100 |  |
| vitamin_e_mg | 17.75 mg | 15 | 1000 |  |
| vitamin_k_ug | 169.1 ug | 120 |  |  |
| thiamin_mg | 2.098 mg | 1.2 |  |  |
| riboflavin_mg | 3.994 mg | 1.3 |  |  |
| niacin_mg | 34.04 mg | 16 |  |  |
| vitamin_b6_mg | 2.592 mg | 1.3 | 100 |  |
| folate_dfe_ug | 572.1 ug | 400 |  |  |
| folic_acid_ug | 148 ug |  | 1000 |  |
| vitamin_b12_ug | 15.29 ug | 2.4 |  |  |
| pantothenic_acid_mg | 12.43 mg | 5 |  |  |
| choline_mg | 550 mg | 550 | 3500 | min |
| calcium_mg | 2500 mg | 1000 | 2500 | max |
| copper_mg | 1.513 mg | 0.9 | 10 |  |
| iodine_ug | 599.6 ug | 150 | 1100 |  |
| iron_mg | 18 mg | 18 | 45 | min |
| magnesium_mg | 641.3 mg | 420 |  |  |
| magnesium_supplement_mg | 18.5 mg |  | 350 |  |
| manganese_mg | 7.759 mg | 2.3 | 11 |  |
| phosphorus_mg | 3027 mg | 700 | 4000 |  |
| potassium_mg | 4782 mg | 3400 |  |  |
| selenium_ug | 155.2 ug | 55 | 400 |  |
| sodium_mg | 2300 mg | 1500 | 2300 | max |
| zinc_mg | 19.92 mg | 11 | 40 |  |

45 USDA values were missing and count as zero; see missing_values.csv.

## The solution as a matrix

Each food column holds its price and nutrients per unit (the prices c on top of the matrix A). Multiply each column by the amount in the first row and add across: that gives the Total column (c.x and A x), which must lie between Min and Max. Only the 8 foods used are shown; matrix.csv has all 28.

| Row | Unit | Milk powder, nonfat, vitamins A and D added (mixed with water) | Pink salmon, canned, with bones and liquid | Rolled oats, soaked in water (not cooked) | Cabbage, green, raw | Peanut butter, smooth | Pinto beans, canned, with liquid | Vegetable (soybean) oil | Multivitamin/multimineral tablet (Equate Complete, Adults) | Total | Min | Max | At a limit |
| --- | --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --- |
| unit_of_food | | 100 g | 100 g | 100 g | 100 g | 100 g | 100 g | 100 g | tablet | | | | |
| amount | units per day | 1.491 | 1.618 | 1.248 | 1.597 | 0.9591 | 1.436 | 0.1736 | 0.3699 |  |  |  |  |
| amount_max | units per day |  |  |  |  |  |  |  | 1 |  |  |  |  |
| cost_usd | USD per unit | 1.084 | 0.8274 | 0.3511 | 0.2149 | 0.351 | 0.1957 | 0.2731 | 0.0491 | 4.419 |  |  |  |
| energy_kcal | kcal | 358 | 129 | 379 | 25 | 598 | 82 | 884 | 0 | 2,100 | 2,000 | 2,100 | max |
| protein_g | g | 35.1 | 19.68 | 13.15 | 1.28 | 22.21 | 4.6 | 0 | 0 | 130.5 | 56 | 175 |  |
| carbohydrate_g | g | 52.19 | 0 | 67.7 | 5.8 | 22.31 | 15.18 | 0 | 0 | 214.7 | 130 |  |  |
| fiber_g | g | 0 | 0 | 10.1 | 2.5 | 5 | 4.6 | 0 | 0 | 28 | 28 |  | min |
| linoleic_acid_g | g | 0.018 | 0.091 | 2.2 | 0.017 | 12.26 | 0.086 | 50.95 | 0 | 23.68 | 17 |  |  |
| alpha_linolenic_acid_g | g | 0.011 | 0.052 | 0.1 | 0 | 0.028 | 0.118 | 6.789 | 0 | 1.6 | 1.6 |  | min |
| histidine_mg | mg | 952 | 521 | 275 | 22 | 557 | 120 | 0 | 0 | 3,347 | 980 |  |  |
| isoleucine_mg | mg | 2,124 | 916 | 503 | 30 | 616 | 189 | 0 | 0 | 6,186 | 1,330 |  |  |
| leucine_mg | mg | 3,438 | 1,500 | 980 | 41 | 1,546 | 338 | 0 | 0 | 10,808 | 2,940 |  |  |
| lysine_mg | mg | 2,784 | 1,689 | 637 | 44 | 681 | 294 | 0 | 0 | 8,823 | 2,660 |  |  |
| methionine_cysteine_mg | mg | 1,205 | 706 | 662 | 23 | 494 | 96 | 0 | 0 | 4,413 | 1,330 |  |  |
| phenylalanine_tyrosine_mg | mg | 3,388 | 1,523 | 1,060 | 51 | 2,031 | 330 | 0 | 0 | 11,340 | 2,310 |  |  |
| threonine_mg | mg | 1,584 | 1,023 | 382 | 35 | 525 | 176 | 0 | 0 | 5,305 | 1,400 |  |  |
| tryptophan_mg | mg | 495 | 212 | 182 | 11 | 231 | 51 | 0 | 0 | 1,620 | 350 |  |  |
| valine_mg | mg | 2,349 | 1,056 | 688 | 42 | 782 | 216 | 0 | 0 | 7,196 | 1,680 |  |  |
| vitamin_a_rae_ug | ug | 709 | 17 | 0 | 5 | 0 | 0 | 0 | 1,050 | 1,481 | 900 |  |  |
| retinol_ug | ug | 709 | 17 | 0 | 0 | 0 | 0 | 0 | 745.5 | 1,360 |  | 3,000 |  |
| vitamin_c_mg | mg | 5.6 | 0 | 0 | 36.6 | 0 | 0.7 | 0 | 60 | 90 | 90 | 2,000 | min |
| vitamin_d_ug | ug | 11 | 13.7 | 0 | 0 | 0 | 0 | 0 | 25 | 47.81 | 15 | 100 |  |
| vitamin_e_mg | mg | 0.01 | 0.64 | 0.42 | 0.15 | 9.1 | 0.55 | 8.18 | 13.5 | 17.75 | 15 | 1,000 |  |
| vitamin_k_ug | ug | 0 | 0.5 | 2 | 76 | 0.3 | 2.1 | 183.9 | 25 | 169.1 | 120 |  |  |
| thiamin_mg | mg | 0.413 | 0.023 | 0.46 | 0.061 | 0.15 | 0.052 | 0 | 1.5 | 2.098 | 1.2 |  |  |
| riboflavin_mg | mg | 1.744 | 0.186 | 0.155 | 0.04 | 0.192 | 0.016 | 0 | 1.7 | 3.994 | 1.3 |  |  |
| niacin_mg | mg | 0.891 | 6.536 | 1.125 | 0.234 | 13.11 | 0.268 | 0 | 20 | 34.04 | 16 |  |  |
| vitamin_b6_mg | mg | 0.345 | 0.3 | 0.1 | 0.124 | 0.441 | 0.074 | 0 | 2 | 2.592 | 1.3 | 100 |  |
| folate_dfe_ug | ug | 50 | 15 | 32 | 43 | 87 | 24 | 0 | 667 | 572.1 | 400 |  |  |
| folic_acid_ug | ug | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 400 | 148 |  | 1,000 |  |
| vitamin_b12_ug | ug | 3.99 | 4.4 | 0 | 0 | 0 | 0 | 0 | 6 | 15.29 | 2.4 |  |  |
| pantothenic_acid_mg | mg | 3.235 | 0.55 | 1.12 | 0.212 | 1.137 | 0.136 | 0 | 10 | 12.43 | 5 |  |  |
| choline_mg | mg | 167.8 | 87.8 | 40.4 | 10.7 | 63 | 20.8 | 0.2 | 0 | 550 | 550 | 3,500 | min |
| calcium_mg | mg | 1,231 | 215 | 52 | 40 | 49 | 47 | 0 | 200 | 2,500 | 1,000 | 2,500 | max |
| copper_mg | mg | 0.041 | 0.069 | 0.391 | 0.019 | 0.422 | 0.162 | 0 | 0.5 | 1.513 | 0.9 | 10 |  |
| iodine_ug | ug | 365 | 0 | 0 | 0 | 0 | 0 | 0 | 150 | 599.6 | 150 | 1,100 |  |
| iron_mg | mg | 0.31 | 0.64 | 4.25 | 0.47 | 1.74 | 1.47 | 0.05 | 18 | 18 | 18 | 45 | min |
| magnesium_mg | mg | 117 | 30 | 138 | 12 | 168 | 33 | 0 | 50 | 641.3 | 420 |  |  |
| magnesium_supplement_mg | mg | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 50 | 18.5 |  | 350 |  |
| manganese_mg | mg | 0.02 | 0.024 | 3.63 | 0.16 | 1.665 | 0.318 | 0 | 2.3 | 7.759 | 2.3 | 11 |  |
| phosphorus_mg | mg | 985 | 337 | 410 | 26 | 335 | 92 | 0 | 20 | 3,027 | 700 | 4,000 |  |
| potassium_mg | mg | 1,705 | 344 | 362 | 170 | 558 | 276 | 0 | 80 | 4,782 | 3,400 |  |  |
| selenium_ug | ug | 27.3 | 33.2 | 28.9 | 0.3 | 4.1 | 0 | 0 | 55 | 155.2 | 55 | 400 |  |
| sodium_mg | mg | 549 | 403 | 6 | 18 | 426 | 268 | 0 | 0 | 2,300 | 1,500 | 2,300 | max |
| zinc_mg | mg | 4.41 | 0.76 | 3.64 | 0.18 | 2.51 | 0.56 | 0.01 | 11 | 19.92 | 11 | 40 |  |
