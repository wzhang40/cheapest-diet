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
