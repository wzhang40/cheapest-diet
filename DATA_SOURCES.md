# Where every number comes from

Web sources were read on 2026-12-14 (raw ingredients) and 2026-12-15
(ready-to-eat foods). Every food's price source and date is also in its row of
`data/foods_*.csv`.

## Nutrients

| Data | Source | File |
| --- | --- | --- |
| Nutrients per 100 g for the 43 foods in both examples, and the inedible share ("refuse") | USDA National Nutrient Database for Standard Reference, Release 28 (SR28), public domain. FoodData Central now distributes the same data as "SR Legacy": https://fdc.nal.usda.gov/download-datasets. Copy used: https://github.com/alyssaq/usda-sqlite (checked against USDA's documentation: 8,789 foods, 150 nutrients, 679,045 nutrient rows) | `data/usda_sr28_extract.csv` |
| Multivitamin contents | Supplement Facts for Equate Complete Multivitamin, Adults, 200 count: https://target.com/p/equate-complete-multivitamin-tablets-200-count-immune-support-metabolism-vision-overall-well-being/-/A-1001827458 and https://www.walmart.com/ip/14711329 (share of vitamin A as beta-carotene) | `data/label_nutrients.csv` |
| Iodine in iodized salt, milk and eggs | NIH Office of Dietary Supplements, iodine fact sheet (from the USDA/FDA/ODS iodine database, 2024): https://ods.od.nih.gov/factsheets/Iodine-HealthProfessional/ | `data/label_nutrients.csv` |

SR28 has no entry for store-brand toasted oat cereal, so the entry for the
leading brand (SR28 08013) stands in for it. The SR28 numbers of every food are
in the `nutrients_from` column of the foods files.

## Requirements

| Data | Source |
| --- | --- |
| RDAs and AIs for vitamins, elements and macronutrients; ULs for vitamins and elements | National Academies, Dietary Reference Intakes summary tables (2019), https://www.ncbi.nlm.nih.gov/books/NBK545442/ (tables J-2, J-3, J-4, J-8 and J-9) |
| Indispensable amino acid RDAs for adults (mg/kg/day): histidine 14, isoleucine 19, leucine 42, lysine 38, methionine + cysteine 19, phenylalanine + tyrosine 33, threonine 20, tryptophan 5, valine 24 | Institute of Medicine, DRIs for Energy, Carbohydrate, Fiber, Fat, Fatty Acids, Cholesterol, Protein, and Amino Acids (2005), chapter 10: https://books.nap.edu/read/10490/chapter/12 |
| Protein at most 35% of energy; fiber 14 g per 1,000 kcal; sodium chronic-disease limit 2,300 mg | Same DRI reports |

## Prices

Government prices come first: the BLS Average Price Data, U.S. city average,
November 2026, https://www.bls.gov/regions/mid-atlantic/data/averageretailfoodandenergyprices_usandmidwest_table.htm
Where BLS has no recent value, the price is a Walmart.com listing (usually the
store's own Great Value brand), as shown in web search results. Walmart prices
change often and differ between stores.

### Both examples

| Food | Price | Source |
| --- | --- | --- |
| Sugar, bananas, tomatoes | BLS | table above |
| Rolled oats (42 oz) | $4.18 | https://www.walmart.com/ip/10314925 |
| Peanut butter (40 oz) | $3.98 | https://www.walmart.com/ip/10315479 |
| Soybean oil (48 fl oz) | $3.57 | https://www.walmart.com/ip/10451002 |
| Iodized salt (26 oz) | $0.94 | https://www.walmart.com/ip/10448316 |
| Nonfat milk powder (64 oz) | $19.67 | https://www.walmart.com/ip/10415475 |
| Green cabbage (per lb) | $0.78 | https://www.walmart.com/ip/44391042 |
| Carrots (2 lb) | $2.08 | https://www.walmart.com/ip/10535757 |
| Multivitamin (200 count) | $9.82 | https://www.walmart.com/ip/14711329 |

### Raw ingredients only

| Food | Price | Source |
| --- | --- | --- |
| White flour, rice, pasta, dried beans, whole milk, eggs, cheddar, whole chicken, chicken legs, ground beef, potatoes, romaine, strawberries; electricity ($0.194/kWh) | BLS | table above |
| Lentils (4 lb) | $5.63 | https://www.walmart.com/ip/180780865 |
| Yellow onions (3 lb) | $2.84 | https://www.walmart.com/ip/10447842 |
| Whole wheat flour (Gold Medal 5 lb) | $6.12 | https://www.walmart.com/ip/10311314 |
| Value of time: federal minimum wage | $7.25/h | U.S. Department of Labor, via https://fred.stlouisfed.org/series/STTMINWGFG |

### Ready-to-eat foods only

| Food | Price | Source |
| --- | --- | --- |
| White bread | $1.875/lb | BLS |
| Canned pinto beans (15.5 oz) | $0.86 | https://www.walmart.com/ip/10534043 |
| Canned pink salmon (14.75 oz) | $3.46 | https://www.walmart.com/ip/10534321 |
| Canned light tuna in water (5 oz) | $0.96 | https://www.walmart.com/ip/11965048 |
| Canned cut green beans (14.5 oz) | $0.78 | https://www.walmart.com/ip/10448318 |
| Canned whole kernel corn (15 oz) | $0.76 | https://www.walmart.com/ip/10315427 |
| Canned spinach (13.5 oz) | $1.32 | https://www.walmart.com/ip/10451500 |
| Canned diced tomatoes (14.5 oz) | $0.96 | https://www.walmart.com/ip/10450990 |
| Saltine crackers (16 oz) | $1.88 | https://www.walmart.com/ip/10315375 |
| Dry roasted peanuts (16 oz) | $2.58 | https://www.walmart.com/ip/10448531 |
| Raisins (20 oz) | $4.38 | https://www.walmart.com/ip/20896168 |
| Gala apples (3 lb) | $2.38 | https://www.walmart.com/ip/44390958 |
| Navel oranges (4 lb) | $3.76 | https://www.walmart.com/ip/44391012 |
| Sardines in oil (3.75 oz) | $1.12 | Walmart.com search listing (item page not recorded) |
| Canned chicken breast (5 oz) | $1.24 | Walmart.com search listing (item page not recorded) |
| Toasted oat cereal (18 oz) | $2.47 | Walmart.com search listing (item page not recorded) |
| Flour tortillas (16 oz) | $1.98 | Walmart.com search listing (item page not recorded) |

Canned fish is priced by net weight; the drained share (tuna 89%, sardines
87%) comes from the can weights and drained weights in SR28's household
measures, and is in the `edible_fraction` column.

## Cooking energy (raw ingredients only; estimates)

Electric stove. Heating water from 20 °C to boiling takes
4.186 kJ/(kg·°C) × 80 °C = 335 kJ = 0.093 kWh per liter; at an assumed 75%
burner efficiency that is about 0.125 kWh per liter. A pot kept at a simmer is
assumed to draw 0.5 kW; a skillet 1.2 kW; a rolling boil 1.0 kW.

| Food | Assumed batch | kWh per batch | kWh per kg (rounded, in the foods file) |
| --- | --- | --- | --- |
| Rice | 0.5 kg + 1 L water, 20 min simmer | 0.125 + 0.17 ≈ 0.32 | 0.6 |
| Pasta | 0.5 kg in 4 L water, 10 min boil | 0.50 + 0.17 ≈ 0.67 | 1.3 |
| Dried beans | 0.5 kg (soaked) in 2 L, 90 min simmer | 0.25 + 0.75 ≈ 1.0 | 2.0 |
| Lentils | 0.5 kg in 1.5 L, 25 min simmer | 0.19 + 0.21 ≈ 0.40 | 0.8 |
| Oats | 0.5 kg in 1 L, 5 min | 0.125 + 0.04 ≈ 0.17 | 0.35 |
| Flour (flatbread) | 0.5 kg flour, skillet 20 min | 0.40 | 0.8 |
| Potatoes | 1 kg in 2 L, 20 min | 0.25 + 0.1 + 0.17 ≈ 0.52 | 0.5 |
| Eggs | 12 eggs in 1.5 L, 12 min | 0.19 + 0.04 + 0.1 ≈ 0.33 per 0.6 kg | 0.55 |
| Chicken | 1.5 kg in 3 L, 60 min simmer | 0.38 + 0.15 + 0.5 ≈ 1.03 | 0.7 |
| Ground beef | 0.5 kg, skillet 15 min | 0.30 | 0.6 |

Hands-on minutes per kilogram (`active_min_per_kg`) are rough estimates for
batch cooking: 10 for most grains and legumes, 20 for dried beans (sorting,
soaking) and ground beef, 60 for flatbread, 5–10 for washing and cutting
vegetables, 0 for foods eaten as they are. In the ready-to-eat example both
are 0.
