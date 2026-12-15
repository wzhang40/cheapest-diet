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
