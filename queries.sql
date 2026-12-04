-- ============================================================================
-- insurance-sql-analysis — 10 SQL queries on the 1,338-row insurance data
-- Database: insurance.db (built by load_data.py)
-- Tables: insurance(age, sex, bmi, children, smoker, region, charges)
--         region_lookup(region, region_full_name)
-- Run all queries:  sqlite3 insurance.db < queries.sql
-- Or one at a time: sqlite3 insurance.db ".read queries.sql"
-- ============================================================================

-- Q1 — Average charges by smoker status and sex (GROUP BY, two dimensions)
-- Question: do smokers pay more, and does it differ by sex?
SELECT smoker,
       sex,
       COUNT(*) AS n,
       ROUND(AVG(charges), 2) AS avg_charges
FROM insurance
GROUP BY smoker, sex
ORDER BY smoker, sex;

-- Q2 — Average charges by region (GROUP BY)
-- Question: which region has the highest average charges?
SELECT region,
       COUNT(*) AS n,
       ROUND(AVG(charges), 2) AS avg_charges
FROM insurance
GROUP BY region
ORDER BY avg_charges DESC;

-- Q3 — Average charges by age band (CASE)
-- Question: how do average charges change with age?
-- Bands: 18-30, 31-45, 46-60, 60+ (ages 61-64 fall in the open-ended 60+ band).
SELECT CASE
           WHEN age BETWEEN 18 AND 30 THEN '18-30'
           WHEN age BETWEEN 31 AND 45 THEN '31-45'
           WHEN age BETWEEN 46 AND 60 THEN '46-60'
           ELSE '60+'
       END AS age_band,
       COUNT(*) AS n,
       ROUND(AVG(charges), 2) AS avg_charges
FROM insurance
GROUP BY age_band
ORDER BY MIN(age);

-- Q4 — Regions whose average charges exceed the overall average (HAVING)
-- Question: which regions are above the overall average charge?
SELECT region,
       COUNT(*) AS n,
       ROUND(AVG(charges), 2) AS avg_charges
FROM insurance
GROUP BY region
HAVING AVG(charges) > (SELECT AVG(charges) FROM insurance)
ORDER BY avg_charges DESC;

-- Q5 — Smokers vs non-smokers as a multiple of the overall average (CTE)
-- Question: how many times the overall average do smokers and non-smokers pay?
WITH overall AS (
    SELECT AVG(charges) AS avg_all
    FROM insurance
),
by_smoker AS (
    SELECT smoker,
           COUNT(*) AS n,
           AVG(charges) AS avg_charges
    FROM insurance
    GROUP BY smoker
)
SELECT b.smoker,
       b.n,
       ROUND(b.avg_charges, 2) AS avg_charges,
       ROUND(b.avg_charges / o.avg_all, 2) AS multiple_of_overall
FROM by_smoker b
CROSS JOIN overall o
ORDER BY b.avg_charges DESC;

-- Q6 — Rank regions by average charges (window function RANK())
-- Question: where does each region rank on average charges?
SELECT region,
       COUNT(*) AS n,
       ROUND(AVG(charges), 2) AS avg_charges,
       RANK() OVER (ORDER BY AVG(charges) DESC) AS charge_rank
FROM insurance
GROUP BY region
ORDER BY charge_rank;

-- Q7 — Average charges by full region name (JOIN)
-- Question: same as Q2, but with readable region names via a lookup table.
-- The lookup is the honest second table: the source data has only one
-- table, so region_lookup maps short codes to full names.
SELECT rl.region_full_name,
       COUNT(*) AS n,
       ROUND(AVG(i.charges), 2) AS avg_charges
FROM insurance i
JOIN region_lookup rl ON i.region = rl.region
GROUP BY rl.region_full_name
ORDER BY avg_charges DESC;

-- Q8 — Average charges by BMI band (CASE + GROUP BY)
-- Question: how do charges vary across BMI categories?
-- Bands follow the standard cutoffs: underweight <18.5, healthy 18.5-24.9,
-- overweight 25-29.9, obese >=30.
SELECT CASE
           WHEN bmi < 18.5 THEN 'underweight'
           WHEN bmi < 25 THEN 'healthy'
           WHEN bmi < 30 THEN 'overweight'
           ELSE 'obese'
       END AS bmi_band,
       COUNT(*) AS n,
       ROUND(AVG(charges), 2) AS avg_charges
FROM insurance
GROUP BY bmi_band
ORDER BY avg_charges DESC;

-- Q9 — Top 10 highest-charge patients who are above their own group's
-- average (correlated subquery + ORDER BY + LIMIT)
-- Question: who are the most expensive patients, and how do they compare
-- with the average for their own smoker group?
SELECT age,
       sex,
       bmi,
       children,
       smoker,
       region,
       ROUND(charges, 2) AS charges,
       (SELECT ROUND(AVG(charges), 2)
        FROM insurance i2
        WHERE i2.smoker = i1.smoker) AS group_avg_charges
FROM insurance i1
WHERE charges > (SELECT AVG(charges)
                 FROM insurance i2
                 WHERE i2.smoker = i1.smoker)
ORDER BY charges DESC
LIMIT 10;

-- Q10 — Average charges by number of children (GROUP BY)
-- Question: does having more children track with higher charges?
SELECT children,
       COUNT(*) AS n,
       ROUND(AVG(charges), 2) AS avg_charges
FROM insurance
GROUP BY children
ORDER BY children;
