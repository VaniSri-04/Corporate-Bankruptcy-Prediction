USE corporate_distress_db;

-- 1. Total records in all tables
SELECT 'Polish Financials' AS table_name,
       COUNT(*) AS total_records
FROM polish_financials

UNION ALL

SELECT 'IBBI Liquidation', COUNT(*)
FROM ibbi_liquidation

UNION ALL

SELECT 'IBBI Resolution', COUNT(*)
FROM ibbi_resolution;


-- 2. Dataset-wise record distribution
SELECT
    dataset_year,
    COUNT(*) AS total_companies,
    SUM(CASE WHEN class = 1 THEN 1 ELSE 0 END) AS bankrupt,
    SUM(CASE WHEN class = 0 THEN 1 ELSE 0 END) AS non_bankrupt,
    ROUND(100.0 * SUM(class = 1) / COUNT(*), 2)
        AS bankruptcy_percentage
FROM polish_financials
GROUP BY dataset_year
ORDER BY dataset_year;


-- 3. Overall bankruptcy distribution
SELECT
    class,
    COUNT(*) AS total_records,
    ROUND(100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM polish_financials), 2)
        AS percentage
FROM polish_financials
GROUP BY class;


-- 4. Liquidation cases by NCLT bench
SELECT
    nclt_bench,
    COUNT(*) AS liquidation_cases
FROM ibbi_liquidation
GROUP BY nclt_bench
ORDER BY liquidation_cases DESC;


-- 5. Resolution cases by NCLT bench
SELECT
    nclt_bench,
    COUNT(*) AS resolution_cases
FROM ibbi_resolution
GROUP BY nclt_bench
ORDER BY resolution_cases DESC;


-- 6. Resolution value analysis
SELECT
    COUNT(*) AS total_cases,
    ROUND(SUM(total_admitted_claims), 2)
        AS total_admitted_claims,
    ROUND(SUM(realisable_amount_fc), 2)
        AS total_realisable_fc,
    ROUND(SUM(realisable_amount_oc), 2)
        AS total_realisable_oc
FROM ibbi_resolution;
