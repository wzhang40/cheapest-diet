# Any food, cooking free

**Cost: $1.96 per day** ($13.72 per week, $715.63 per year).

Every food from both other examples, raw ingredients and ready-to-eat foods alike, in a kitchen with a stove and a refrigerator. Cooking fuel and time are not counted, so only the shelf price matters.

- Person: Reference adult, 70 kg, 2000 kcal a day.
- Foods available: 44. Foods chosen: 9.
- Electricity $0.00/kWh; cooking time valued at $0.00/hour.
- A food that is in both lists (peanut butter, milk powder, oats, cabbage and others) is bought at the same price either way and counts once.
- Prices: BLS U.S. city average, November 2026, or Walmart.com, December 2026 (see the foods files).
- This is the output of a math model, not medical or dietary advice.

## What to eat each day

| Food | Eat per day | Buy per day | Cost per day |
| --- | --- | --- | --- |
| Beans, dried (pinto) | 151 g | 151 g | $0.54 |
| Eggs, large | 119 g | 135 g | $0.46 |
| Milk powder, nonfat, instant, vitamins A and D added | 41 g | 41 g | $0.44 |
| Wheat flour, white, all-purpose, enriched | 248 g | 248 g | $0.29 |
| Cabbage, green, raw | 46 g | 58 g | $0.10 |
| Vegetable (soybean) oil | 27 g | 27 g | $0.07 |
| Multivitamin/multimineral tablet (Equate Complete, Adults) | 1.00 tablet | - | $0.05 |
| Oranges, navel | 2 g | 3 g | $0.01 |
| Salt, table, iodized | 3 g | 3 g | $0.00 |

Buying the food: $1.96. Cooking fuel: $0.00. Cooking time: $0.00.

## Rules that set the price

How much more a day the diet would cost if the rule were one unit stricter.

| Rule | Bound | Extra cost per unit |
| --- | --- | --- |
| choline_mg (min) | 550 mg | $0.00104 |
| calcium_mg (min) | 1000 mg | $0.000533 |
| energy_kcal (min) | 2000 kcal | $0.000241 |
| vitamin_c_mg (min) | 90 mg | $0.00419 |
| Multivitamin/multimineral tablet (Equate Complete, Adults) (food_max) | 1 tablet | $0.318 |
| potassium_mg (min) | 3400 mg | $8.34e-05 |
| vitamin_k_ug (min) | 120 ug | $0.000118 |
| linoleic_acid_g (min) | 17 g | $0.000751 |
| sodium_mg (min) | 1500 mg | $2.94e-06 |

## Every limited component

| Component | Total | Min | Max | At a limit |
| --- | --- | --- | --- | --- |
| energy_kcal | 2000 kcal | 2000 | 2100 | min |
| protein_g | 88.04 g | 56 | 175 |  |
| carbohydrate_g | 309.4 g | 130 |  |  |
| fiber_g | 31.37 g | 28 |  |  |
| linoleic_acid_g | 17 g | 17 |  | min |
| alpha_linolenic_acid_g | 2.328 g | 1.6 |  |  |
| histidine_mg | 2182 mg | 980 |  |  |
| isoleucine_mg | 3889 mg | 1330 |  |  |
| leucine_mg | 6844 mg | 2940 |  |  |
| lysine_mg | 4868 mg | 2660 |  |  |
| methionine_cysteine_mg | 2955 mg | 1330 |  |  |
| phenylalanine_tyrosine_mg | 7188 mg | 2310 |  |  |
| threonine_mg | 3252 mg | 1400 |  |  |
| tryptophan_mg | 1081 mg | 350 |  |  |
| valine_mg | 4546 mg | 1680 |  |  |
| vitamin_a_rae_ug | 1534 ug | 900 |  |  |
| retinol_ug | 1227 ug |  | 3000 |  |
| vitamin_c_mg | 90 mg | 90 | 2000 | min |
| vitamin_d_ug | 31.89 ug | 15 | 100 |  |
| vitamin_e_mg | 17.53 mg | 15 | 1000 |  |
| vitamin_k_ug | 120 ug | 120 |  | min |
| thiamin_mg | 4.775 mg | 1.2 |  |  |
| riboflavin_mg | 4.527 mg | 1.3 |  |  |
| niacin_mg | 37.01 mg | 16 |  |  |
| vitamin_b6_mg | 3.23 mg | 1.3 | 100 |  |
| folate_dfe_ug | 2281 ug | 400 |  |  |
| folic_acid_ug | 782.4 ug |  | 1000 |  |
| vitamin_b12_ug | 8.697 ug | 2.4 |  |  |
| pantothenic_acid_mg | 15.53 mg | 5 |  |  |
| choline_mg | 550 mg | 550 | 3500 | min |
| calcium_mg | 1000 mg | 1000 | 2500 | min |
| copper_mg | 2.322 mg | 0.9 | 10 |  |
| iodine_ug | 517.7 ug | 150 | 1100 |  |
| iron_mg | 39.65 mg | 18 | 45 |  |
| magnesium_mg | 439.1 mg | 420 |  |  |
| magnesium_supplement_mg | 50 mg |  | 350 |  |
| manganese_mg | 5.85 mg | 2.3 | 11 |  |
| phosphorus_mg | 1563 mg | 700 | 4000 |  |
| potassium_mg | 3400 mg | 3400 |  | min |
| selenium_ug | 229.3 ug | 55 | 400 |  |
| sodium_mg | 1500 mg | 1500 | 2300 | min |
| zinc_mg | 19.62 mg | 11 | 40 |  |

59 USDA values were missing and count as zero; see missing_values.csv.

## The solution as a matrix

Each food column holds its price and nutrients per unit (the prices c on top of the matrix A). Multiply each column by the amount in the first row and add across: that gives the Total column (c.x and A x), which must lie between Min and Max. Only the 9 foods used are shown; matrix.csv has all 44.

| Row | Unit | Beans, dried (pinto) | Eggs, large | Milk powder, nonfat, instant, vitamins A and D added | Wheat flour, white, all-purpose, enriched | Cabbage, green, raw | Vegetable (soybean) oil | Multivitamin/multimineral tablet (Equate Complete, Adults) | Oranges, navel | Salt, table, iodized | Total | Min | Max | At a limit |
| --- | --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --- |
| unit_of_food | | 100 g | 100 g | 100 g | 100 g | 100 g | 100 g | tablet | 100 g | 100 g | | | | |
| amount | units per day | 1.513 | 1.191 | 0.4102 | 2.483 | 0.4637 | 0.2729 | 1 | 0.02027 | 0.02771 |  |  |  |  |
| amount_max | units per day |  |  |  |  |  |  | 1 |  |  |  |  |  |  |
| cost_usd | USD per unit | 0.356 | 0.3834 | 1.084 | 0.1157 | 0.2149 | 0.2731 | 0.0491 | 0.3048 | 0.1275 | 1.961 |  |  |  |
| energy_kcal | kcal | 347 | 143 | 358 | 364 | 25 | 884 | 0 | 49 | 0 | 2,000 | 2,000 | 2,100 | min |
| protein_g | g | 21.42 | 12.56 | 35.1 | 10.33 | 1.28 | 0 | 0 | 0.91 | 0 | 88.04 | 56 | 175 |  |
| carbohydrate_g | g | 62.55 | 0.72 | 52.19 | 76.31 | 5.8 | 0 | 0 | 12.54 | 0 | 309.4 | 130 |  |  |
| fiber_g | g | 15.5 | 0 | 0 | 2.7 | 2.5 | 0 | 0 | 2.2 | 0 | 31.37 | 28 |  |  |
| linoleic_acid_g | g | 0.17 | 1.555 | 0.018 | 0.391 | 0.017 | 50.95 | 0 | 0.023 | 0 | 17 | 17 |  | min |
| alpha_linolenic_acid_g | g | 0.237 | 0.048 | 0.011 | 0.022 | 0 | 6.789 | 0 | 0.009 | 0 | 2.328 | 1.6 |  |  |
| histidine_mg | mg | 556 | 309 | 952 | 230 | 22 | 0 | 0 | 13 | 0 | 2,182 | 980 |  |  |
| isoleucine_mg | mg | 871 | 671 | 2,124 | 357 | 30 | 0 | 0 | 17 | 0 | 3,889 | 1,330 |  |  |
| leucine_mg | mg | 1,558 | 1,086 | 3,438 | 710 | 41 | 0 | 0 | 29 | 0 | 6,844 | 2,940 |  |  |
| lysine_mg | mg | 1,356 | 912 | 2,784 | 228 | 44 | 0 | 0 | 38 | 0 | 4,868 | 2,660 |  |  |
| methionine_cysteine_mg | mg | 446 | 652 | 1,205 | 402 | 23 | 0 | 0 | 19 | 0 | 2,955 | 1,330 |  |  |
| phenylalanine_tyrosine_mg | mg | 1,522 | 1,179 | 3,388 | 832 | 51 | 0 | 0 | 34 | 0 | 7,188 | 2,310 |  |  |
| threonine_mg | mg | 810 | 556 | 1,584 | 281 | 35 | 0 | 0 | 18 | 0 | 3,252 | 1,400 |  |  |
| tryptophan_mg | mg | 237 | 167 | 495 | 127 | 11 | 0 | 0 | 9 | 0 | 1,081 | 350 |  |  |
| valine_mg | mg | 998 | 858 | 2,349 | 415 | 42 | 0 | 0 | 26 | 0 | 4,546 | 1,680 |  |  |
| vitamin_a_rae_ug | ug | 0 | 160 | 709 | 0 | 5 | 0 | 1,050 | 12 | 0 | 1,534 | 900 |  |  |
| retinol_ug | ug | 0 | 160 | 709 | 0 | 0 | 0 | 745.5 | 0 | 0 | 1,227 |  | 3,000 |  |
| vitamin_c_mg | mg | 6.3 | 0 | 5.6 | 0 | 36.6 | 0 | 60 | 59.1 | 0 | 90 | 90 | 2,000 | min |
| vitamin_d_ug | ug | 0 | 2 | 11 | 0 | 0 | 0 | 25 | 0 | 0 | 31.89 | 15 | 100 |  |
| vitamin_e_mg | mg | 0.21 | 1.05 | 0.01 | 0.06 | 0.15 | 8.18 | 13.5 | 0.15 | 0 | 17.53 | 15 | 1,000 |  |
| vitamin_k_ug | ug | 5.6 | 0.3 | 0 | 0.3 | 76 | 183.9 | 25 | 0 | 0 | 120 | 120 |  | min |
| thiamin_mg | mg | 0.713 | 0.04 | 0.413 | 0.785 | 0.061 | 0 | 1.5 | 0.068 | 0 | 4.775 | 1.2 |  |  |
| riboflavin_mg | mg | 0.212 | 0.457 | 1.744 | 0.494 | 0.04 | 0 | 1.7 | 0.051 | 0 | 4.527 | 1.3 |  |  |
| niacin_mg | mg | 1.174 | 0.075 | 0.891 | 5.904 | 0.234 | 0 | 20 | 0.425 | 0 | 37.01 | 16 |  |  |
| vitamin_b6_mg | mg | 0.474 | 0.17 | 0.345 | 0.044 | 0.124 | 0 | 2 | 0.079 | 0 | 3.23 | 1.3 | 100 |  |
| folate_dfe_ug | ug | 525 | 47 | 50 | 291 | 43 | 0 | 667 | 34 | 0 | 2,281 | 400 |  |  |
| folic_acid_ug | ug | 0 | 0 | 0 | 154 | 0 | 0 | 400 | 0 | 0 | 782.4 |  | 1,000 |  |
| vitamin_b12_ug | ug | 0 | 0.89 | 3.99 | 0 | 0 | 0 | 6 | 0 | 0 | 8.697 | 2.4 |  |  |
| pantothenic_acid_mg | mg | 0.785 | 1.533 | 3.235 | 0.438 | 0.212 | 0 | 10 | 0.261 | 0 | 15.53 | 5 |  |  |
| choline_mg | mg | 66.2 | 293.8 | 167.8 | 10.4 | 10.7 | 0.2 | 0 | 8.4 | 0 | 550 | 550 | 3,500 | min |
| calcium_mg | mg | 113 | 56 | 1,231 | 15 | 40 | 0 | 200 | 43 | 24 | 1,000 | 1,000 | 2,500 | min |
| copper_mg | mg | 0.893 | 0.072 | 0.041 | 0.144 | 0.019 | 0 | 0.5 | 0.039 | 0.03 | 2.322 | 0.9 | 10 |  |
| iodine_ug | ug | 0 | 62 | 365 | 0 | 0 | 0 | 150 | 0 | 5,200 | 517.7 | 150 | 1,100 |  |
| iron_mg | mg | 5.07 | 1.75 | 0.31 | 4.64 | 0.47 | 0.05 | 18 | 0.13 | 0.33 | 39.65 | 18 | 45 |  |
| magnesium_mg | mg | 176 | 12 | 117 | 22 | 12 | 0 | 50 | 11 | 1 | 439.1 | 420 |  |  |
| magnesium_supplement_mg | mg | 0 | 0 | 0 | 0 | 0 | 0 | 50 | 0 | 0 | 50 |  | 350 |  |
| manganese_mg | mg | 1.148 | 0.028 | 0.02 | 0.682 | 0.16 | 0 | 2.3 | 0.029 | 0.1 | 5.85 | 2.3 | 11 |  |
| phosphorus_mg | mg | 411 | 198 | 985 | 108 | 26 | 0 | 20 | 23 | 0 | 1,563 | 700 | 4,000 |  |
| potassium_mg | mg | 1,393 | 138 | 1,705 | 107 | 170 | 0 | 80 | 166 | 8 | 3,400 | 3,400 |  | min |
| selenium_ug | ug | 27.9 | 30.7 | 27.3 | 33.9 | 0.3 | 0 | 55 | 0 | 0.1 | 229.3 | 55 | 400 |  |
| sodium_mg | mg | 12 | 142 | 549 | 2 | 18 | 0 | 0 | 1 | 38,758 | 1,500 | 1,500 | 2,300 | min |
| zinc_mg | mg | 2.28 | 1.29 | 4.41 | 0.7 | 0.18 | 0.01 | 11 | 0.08 | 0.1 | 19.62 | 11 | 40 |  |
