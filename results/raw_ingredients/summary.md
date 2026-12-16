# Raw ingredients, home cooking

**Cost: $2.52 per day** ($17.64 per week, $920.00 per year).

Raw and minimally processed ingredients cooked at home on an electric stove. Hands-on cooking time counts as a cost.

- Person: Reference adult, 70 kg, 2000 kcal a day.
- Foods available: 27. Foods chosen: 9.
- Electricity $0.19/kWh; cooking time valued at $7.25/hour.
- Prices: BLS U.S. city average, November 2026, or Walmart.com, December 2026 (see the foods file).
- Electricity: BLS U.S. city average, November 2026. Time: federal minimum wage.
- This is the output of a math model, not medical or dietary advice.

## What to eat each day

| Food | Eat per day | Buy per day | Cost per day |
| --- | --- | --- | --- |
| Peanut butter, smooth | 165 g | 165 g | $0.58 |
| Milk powder, nonfat, instant, vitamins A and D added | 45 g | 45 g | $0.50 |
| Eggs, large | 84 g | 95 g | $0.41 |
| Beans, dried (pinto) | 64 g | 64 g | $0.41 |
| Lentils, dried | 79 g | 79 g | $0.35 |
| Cabbage, green, raw | 54 g | 68 g | $0.15 |
| Vegetable (soybean) oil | 25 g | 25 g | $0.07 |
| Multivitamin/multimineral tablet (Equate Complete, Adults) | 1.00 tablet | - | $0.05 |
| Salt, table, iodized | 1 g | 1 g | $0.00 |

Buying the food: $2.09. Cooking fuel: $0.05. Cooking time: $0.38.

## Rules that set the price

How much more a day the diet would cost if the rule were one unit stricter.

| Rule | Bound | Extra cost per unit |
| --- | --- | --- |
| potassium_mg (min) | 3400 mg | $0.000235 |
| choline_mg (min) | 550 mg | $0.00143 |
| calcium_mg (min) | 1000 mg | $0.000335 |
| vitamin_c_mg (min) | 90 mg | $0.0033 |
| energy_kcal (min) | 2000 kcal | $0.00013 |
| Multivitamin/multimineral tablet (Equate Complete, Adults) (food_max) | 1 tablet | $0.257 |
| fiber_g (min) | 28 g | $0.00682 |
| vitamin_k_ug (min) | 120 ug | $0.00086 |
| sodium_mg (min) | 1500 mg | $3.03e-06 |

## Every limited component

| Component | Total | Min | Max | At a limit |
| --- | --- | --- | --- | --- |
| energy_kcal | 2000 kcal | 2000 | 2100 | min |
| protein_g | 96.77 g | 56 | 175 |  |
| carbohydrate_g | 154 g | 130 |  |  |
| fiber_g | 28 g | 28 |  | min |
| linoleic_acid_g | 34.6 g | 17 |  |  |
| alpha_linolenic_acid_g | 2.007 g | 1.6 |  |  |
| histidine_mg | 2520 mg | 980 |  |  |
| isoleucine_mg | 3944 mg | 1330 |  |  |
| leucine_mg | 7431 mg | 2940 |  |  |
| lysine_mg | 5383 mg | 2660 |  |  |
| methionine_cysteine_mg | 2620 mg | 1330 |  |  |
| phenylalanine_tyrosine_mg | 8339 mg | 2310 |  |  |
| threonine_mg | 3275 mg | 1400 |  |  |
| tryptophan_mg | 1075 mg | 350 |  |  |
| valine_mg | 4688 mg | 1680 |  |  |
| vitamin_a_rae_ug | 1505 ug | 900 |  |  |
| retinol_ug | 1197 ug |  | 3000 |  |
| vitamin_c_mg | 90 mg | 90 | 2000 | min |
| vitamin_d_ug | 31.59 ug | 15 | 100 |  |
| vitamin_e_mg | 32.05 mg | 15 | 1000 |  |
| vitamin_k_ug | 120 ug | 120 |  | min |
| thiamin_mg | 3.144 mg | 1.2 |  |  |
| riboflavin_mg | 3.504 mg | 1.3 |  |  |
| niacin_mg | 45.07 mg | 16 |  |  |
| vitamin_b6_mg | 3.822 mg | 1.3 | 100 |  |
| folate_dfe_ug | 1610 ug | 400 |  |  |
| folic_acid_ug | 400 ug |  | 1000 |  |
| vitamin_b12_ug | 8.529 ug | 2.4 |  |  |
| pantothenic_acid_mg | 16.91 mg | 5 |  |  |
| choline_mg | 550 mg | 550 | 3500 | min |
| calcium_mg | 1000 mg | 1000 | 2500 | min |
| copper_mg | 2.454 mg | 0.9 | 10 |  |
| iodine_ug | 420 ug | 150 | 1100 |  |
| iron_mg | 31.13 mg | 18 | 45 |  |
| magnesium_mg | 546.7 mg | 420 |  |  |
| magnesium_supplement_mg | 50 mg |  | 350 |  |
| manganese_mg | 7.006 mg | 2.3 | 11 |  |
| phosphorus_mg | 1679 mg | 700 | 4000 |  |
| potassium_mg | 3400 mg | 3400 |  | min |
| selenium_ug | 117.9 ug | 55 | 400 |  |
| sodium_mg | 1500 mg | 1500 | 2300 | min |
| zinc_mg | 22.34 mg | 11 | 40 |  |

31 USDA values were missing and count as zero; see missing_values.csv.

## The solution as a matrix

Each food column holds its price and nutrients per unit (the prices c on top of the matrix A). Multiply each column by the amount in the first row and add across: that gives the Total column (c.x and A x), which must lie between Min and Max. Only the 9 foods used are shown; matrix.csv has all 27.

| Row | Unit | Peanut butter, smooth | Milk powder, nonfat, instant, vitamins A and D added | Eggs, large | Beans, dried (pinto) | Lentils, dried | Cabbage, green, raw | Vegetable (soybean) oil | Multivitamin/multimineral tablet (Equate Complete, Adults) | Salt, table, iodized | Total | Min | Max | At a limit |
| --- | --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --- |
| unit_of_food | | 100 g | 100 g | 100 g | 100 g | 100 g | 100 g | 100 g | tablet | 100 g | | | | |
| amount | units per day | 1.653 | 0.4466 | 0.8397 | 0.6428 | 0.786 | 0.544 | 0.2467 | 1 | 0.01056 |  |  |  |  |
| amount_max | units per day |  |  |  |  |  |  |  | 1 |  |  |  |  |  |
| cost_usd | USD per unit | 0.351 | 1.12 | 0.4907 | 0.6365 | 0.4466 | 0.2754 | 0.2731 | 0.0491 | 0.1275 | 2.521 |  |  |  |
| energy_kcal | kcal | 598 | 358 | 143 | 347 | 352 | 25 | 884 | 0 | 0 | 2,000 | 2,000 | 2,100 | min |
| protein_g | g | 22.21 | 35.1 | 12.56 | 21.42 | 24.63 | 1.28 | 0 | 0 | 0 | 96.77 | 56 | 175 |  |
| carbohydrate_g | g | 22.31 | 52.19 | 0.72 | 62.55 | 63.35 | 5.8 | 0 | 0 | 0 | 154 | 130 |  |  |
| fiber_g | g | 5 | 0 | 0 | 15.5 | 10.7 | 2.5 | 0 | 0 | 0 | 28 | 28 |  | min |
| linoleic_acid_g | g | 12.26 | 0.018 | 1.555 | 0.17 | 0.414 | 0.017 | 50.95 | 0 | 0 | 34.6 | 17 |  |  |
| alpha_linolenic_acid_g | g | 0.028 | 0.011 | 0.048 | 0.237 | 0.112 | 0 | 6.789 | 0 | 0 | 2.007 | 1.6 |  |  |
| histidine_mg | mg | 557 | 952 | 309 | 556 | 693 | 22 | 0 | 0 | 0 | 2,520 | 980 |  |  |
| isoleucine_mg | mg | 616 | 2,124 | 671 | 871 | 1,065 | 30 | 0 | 0 | 0 | 3,944 | 1,330 |  |  |
| leucine_mg | mg | 1,546 | 3,438 | 1,086 | 1,558 | 1,786 | 41 | 0 | 0 | 0 | 7,431 | 2,940 |  |  |
| lysine_mg | mg | 681 | 2,784 | 912 | 1,356 | 1,720 | 44 | 0 | 0 | 0 | 5,383 | 2,660 |  |  |
| methionine_cysteine_mg | mg | 494 | 1,205 | 652 | 446 | 532 | 23 | 0 | 0 | 0 | 2,620 | 1,330 |  |  |
| phenylalanine_tyrosine_mg | mg | 2,031 | 3,388 | 1,179 | 1,522 | 1,873 | 51 | 0 | 0 | 0 | 8,339 | 2,310 |  |  |
| threonine_mg | mg | 525 | 1,584 | 556 | 810 | 882 | 35 | 0 | 0 | 0 | 3,275 | 1,400 |  |  |
| tryptophan_mg | mg | 231 | 495 | 167 | 237 | 221 | 11 | 0 | 0 | 0 | 1,075 | 350 |  |  |
| valine_mg | mg | 782 | 2,349 | 858 | 998 | 1,223 | 42 | 0 | 0 | 0 | 4,688 | 1,680 |  |  |
| vitamin_a_rae_ug | ug | 0 | 709 | 160 | 0 | 2 | 5 | 0 | 1,050 | 0 | 1,505 | 900 |  |  |
| retinol_ug | ug | 0 | 709 | 160 | 0 | 0 | 0 | 0 | 745.5 | 0 | 1,197 |  | 3,000 |  |
| vitamin_c_mg | mg | 0 | 5.6 | 0 | 6.3 | 4.5 | 36.6 | 0 | 60 | 0 | 90 | 90 | 2,000 | min |
| vitamin_d_ug | ug | 0 | 11 | 2 | 0 | 0 | 0 | 0 | 25 | 0 | 31.59 | 15 | 100 |  |
| vitamin_e_mg | mg | 9.1 | 0.01 | 1.05 | 0.21 | 0.49 | 0.15 | 8.18 | 13.5 | 0 | 32.05 | 15 | 1,000 |  |
| vitamin_k_ug | ug | 0.3 | 0 | 0.3 | 5.6 | 5 | 76 | 183.9 | 25 | 0 | 120 | 120 |  | min |
| thiamin_mg | mg | 0.15 | 0.413 | 0.04 | 0.713 | 0.873 | 0.061 | 0 | 1.5 | 0 | 3.144 | 1.2 |  |  |
| riboflavin_mg | mg | 0.192 | 1.744 | 0.457 | 0.212 | 0.211 | 0.04 | 0 | 1.7 | 0 | 3.504 | 1.3 |  |  |
| niacin_mg | mg | 13.11 | 0.891 | 0.075 | 1.174 | 2.605 | 0.234 | 0 | 20 | 0 | 45.07 | 16 |  |  |
| vitamin_b6_mg | mg | 0.441 | 0.345 | 0.17 | 0.474 | 0.54 | 0.124 | 0 | 2 | 0 | 3.822 | 1.3 | 100 |  |
| folate_dfe_ug | ug | 87 | 50 | 47 | 525 | 479 | 43 | 0 | 667 | 0 | 1,610 | 400 |  |  |
| folic_acid_ug | ug | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 400 | 0 | 400 |  | 1,000 |  |
| vitamin_b12_ug | ug | 0 | 3.99 | 0.89 | 0 | 0 | 0 | 0 | 6 | 0 | 8.529 | 2.4 |  |  |
| pantothenic_acid_mg | mg | 1.137 | 3.235 | 1.533 | 0.785 | 2.14 | 0.212 | 0 | 10 | 0 | 16.91 | 5 |  |  |
| choline_mg | mg | 63 | 167.8 | 293.8 | 66.2 | 96.4 | 10.7 | 0.2 | 0 | 0 | 550 | 550 | 3,500 | min |
| calcium_mg | mg | 49 | 1,231 | 56 | 113 | 35 | 40 | 0 | 200 | 24 | 1,000 | 1,000 | 2,500 | min |
| copper_mg | mg | 0.422 | 0.041 | 0.072 | 0.893 | 0.754 | 0.019 | 0 | 0.5 | 0.03 | 2.454 | 0.9 | 10 |  |
| iodine_ug | ug | 0 | 365 | 62 | 0 | 0 | 0 | 0 | 150 | 5,200 | 420 | 150 | 1,100 |  |
| iron_mg | mg | 1.74 | 0.31 | 1.75 | 5.07 | 6.51 | 0.47 | 0.05 | 18 | 0.33 | 31.13 | 18 | 45 |  |
| magnesium_mg | mg | 168 | 117 | 12 | 176 | 47 | 12 | 0 | 50 | 1 | 546.7 | 420 |  |  |
| magnesium_supplement_mg | mg | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 50 | 0 | 50 |  | 350 |  |
| manganese_mg | mg | 1.665 | 0.02 | 0.028 | 1.148 | 1.393 | 0.16 | 0 | 2.3 | 0.1 | 7.006 | 2.3 | 11 |  |
| phosphorus_mg | mg | 335 | 985 | 198 | 411 | 281 | 26 | 0 | 20 | 0 | 1,679 | 700 | 4,000 |  |
| potassium_mg | mg | 558 | 1,705 | 138 | 1,393 | 677 | 170 | 0 | 80 | 8 | 3,400 | 3,400 |  | min |
| selenium_ug | ug | 4.1 | 27.3 | 30.7 | 27.9 | 0.1 | 0.3 | 0 | 55 | 0.1 | 117.9 | 55 | 400 |  |
| sodium_mg | mg | 426 | 549 | 142 | 12 | 6 | 18 | 0 | 0 | 38,758 | 1,500 | 1,500 | 2,300 | min |
| zinc_mg | mg | 2.51 | 4.41 | 1.29 | 2.28 | 3.27 | 0.18 | 0.01 | 11 | 0.1 | 22.34 | 11 | 40 |  |
