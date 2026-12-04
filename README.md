# SQL Analysis of Insurance Cost Data

SQL analysis of a 1,338-row insurance dataset in SQLite: aggregations, `CASE`
bands, `HAVING`, CTEs, window functions (`RANK()`), a `JOIN` through a lookup
table, and correlated subqueries — with the results charted in
Matplotlib/Seaborn.

Every number below is the actual output of the query in `queries.sql`,
run against `insurance.db`. Nothing is pre-filled or estimated.

## Dataset

`insurance.csv` — 1,338 patients, 7 columns (`age`, `sex`, `bmi`,
`children`, `smoker`, `region`, `charges`), no missing values. Reused from
the [Insurance Cost Predictor](https://github.com/AdityaPatil7900/Insurance-Cost-Predictor-Model)
project, where the same data was modelled with Linear Regression
(R² 0.758) and shipped as a Streamlit app. Overall average charge:
**$13,270.42**.

## Tech

SQL, SQLite, Python, Pandas, Matplotlib, Seaborn.

## How to run

```bash
python load_data.py   # insurance.csv -> insurance.db (tables: insurance, region_lookup)
python analysis.py    # runs the queries, prints results, saves charts to charts/
sqlite3 insurance.db < queries.sql   # or run the 10 queries directly
```

`insurance.db` is generated locally and gitignored — rebuild it with
`load_data.py` any time.

## Findings

### Q1 — Average charges by smoker status and sex (GROUP BY)
| smoker | sex | n | avg charges |
|---|---|---|---|
| no | female | 547 | $8,762.30 |
| no | male | 517 | $8,087.20 |
| yes | female | 115 | $30,679.00 |
| yes | male | 159 | $33,042.01 |

Male smokers average the most ($33,042.01); male non-smokers the least
($8,087.20).

### Q2 — Average charges by region (GROUP BY)
| region | n | avg charges |
|---|---|---|
| southeast | 364 | $14,735.41 |
| northeast | 324 | $13,406.38 |
| northwest | 325 | $12,417.58 |
| southwest | 325 | $12,346.94 |

Southeast is the most expensive region; southwest the cheapest. The spread
between highest and lowest region is $2,388.47.

### Q3 — Average charges by age band (CASE)
| age band | n | avg charges |
|---|---|---|
| 18–30 | 444 | $9,397.55 |
| 31–45 | 394 | $12,647.46 |
| 46–60 | 409 | $16,340.99 |
| 60+ | 91 | $21,063.16 |

Charges rise steadily with age: the 60+ band averages 2.24× the 18–30 band.

### Q4 — Regions above the overall average (HAVING)
Only two regions average above the overall $13,270.42: **southeast**
($14,735.41) and **northeast** ($13,406.38). Northwest ($12,417.58) and
southwest ($12,346.94) are below it.

### Q5 — Smokers vs non-smokers as a multiple of the overall average (CTE)
| smoker | n | avg charges | multiple of overall |
|---|---|---|---|
| yes | 274 | $32,050.23 | 2.42× |
| no | 1,064 | $8,434.27 | 0.64× |

**Smokers average $32,050.23 vs $8,434.27 for non-smokers — 3.80× as much.**
Smoking is by far the strongest single driver of charges in this data.

![Average charges by smoker status](charts/avg_charges_by_smoker.png)

### Q6 — Rank regions by average charges (RANK() window function)
1. Southeast — $14,735.41
2. Northeast — $13,406.38
3. Northwest — $12,417.58
4. Southwest — $12,346.94

### Q7 — Average charges by full region name (JOIN)
Joins `insurance` to a small `region_lookup(region, region_full_name)`
table. Same numbers as Q2 with readable names: Southeast $14,735.41,
Northeast $13,406.38, Northwest $12,417.58, Southwest $12,346.94. The
lookup is the honest second table here — the source data has only one
table, so the join maps short region codes to full names rather than
joining unrelated data.

### Q8 — Average charges by BMI band (CASE + GROUP BY)
| BMI band | n | avg charges |
|---|---|---|
| obese (≥30) | 707 | $15,552.34 |
| overweight (25–29.9) | 386 | $10,987.51 |
| healthy (18.5–24.9) | 225 | $10,409.34 |
| underweight (<18.5) | 20 | $8,852.20 |

The obese band (707 patients, over half the data) averages the most;
underweight the least — but note the underweight group is small (n = 20).

![Average charges by BMI band](charts/avg_charges_by_bmi_band.png)

### Q9 — Top 10 highest-charge patients above their own group's average (correlated subquery)
All 10 are smokers. The highest charge in the data is **$63,770.43**
(a 54-year-old female smoker in the southeast, BMI 47.41), against a
smoker-group average of $32,050.23.

| age | sex | bmi | children | smoker | region | charges | group avg |
|---|---|---|---|---|---|---|---|
| 54 | female | 47.41 | 0 | yes | southeast | $63,770.43 | $32,050.23 |
| 45 | male | 30.36 | 0 | yes | southeast | $62,592.87 | $32,050.23 |
| 52 | male | 34.49 | 3 | yes | northwest | $60,021.40 | $32,050.23 |
| 31 | female | 38.10 | 1 | yes | northeast | $58,571.07 | $32,050.23 |
| 33 | female | 35.53 | 0 | yes | northwest | $55,135.40 | $32,050.23 |
| 60 | male | 32.80 | 0 | yes | southwest | $52,590.83 | $32,050.23 |
| 28 | male | 36.40 | 1 | yes | southwest | $51,194.56 | $32,050.23 |
| 64 | male | 36.96 | 2 | yes | southeast | $49,577.66 | $32,050.23 |
| 59 | male | 41.14 | 1 | yes | southeast | $48,970.25 | $32,050.23 |
| 44 | female | 38.06 | 0 | yes | southeast | $48,885.14 | $32,050.23 |

### Q10 — Average charges by number of children (GROUP BY)
| children | n | avg charges |
|---|---|---|
| 0 | 574 | $12,365.98 |
| 1 | 324 | $12,731.17 |
| 2 | 240 | $15,073.56 |
| 3 | 157 | $15,355.32 |
| 4 | 25 | $13,850.66 |
| 5 | 18 | $8,786.04 |

Charges are highest for 2–3 children and lowest for 5, but the 4- and
5-children groups are small (n = 25 and 18), so that tail is not a strong
signal.

## SQL techniques covered

- Aggregation + `GROUP BY` (Q1, Q2, Q10)
- `CASE` bands (Q3 age, Q8 BMI)
- `HAVING` with a scalar subquery (Q4)
- Common Table Expression, `WITH` (Q5)
- Window function `RANK()` over an aggregate (Q6)
- `JOIN` through a lookup table (Q7)
- Correlated subquery (Q9)

## Project structure

```
insurance-sql-analysis/
├── insurance.csv      # 1,338 rows, reused from Insurance Cost Predictor
├── load_data.py       # csv -> insurance.db (sqlite3)
├── queries.sql        # the 10 queries, numbered + commented
├── analysis.py        # read_sql + 2 Matplotlib/Seaborn charts
├── charts/            # PNGs produced by analysis.py
├── insurance.db       # generated locally, gitignored
└── README.md
```

## Author

Aditya Patil — MS in Artificial Intelligence, Worcester Polytechnic Institute.
GitHub: [AdityaPatil7900](https://github.com/AdityaPatil7900) ·
LinkedIn: [aditya-patil-aj7900](https://www.linkedin.com/in/aditya-patil-aj7900/)
