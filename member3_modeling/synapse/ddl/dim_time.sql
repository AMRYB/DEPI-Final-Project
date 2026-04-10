-- =============================================
-- Dimension: dim_time
-- Standard date dimension
-- =============================================

IF OBJECT_ID('gold.dim_time', 'U') IS NOT NULL
    DROP TABLE gold.dim_time;

CREATE TABLE gold.dim_time
(
    date_sk         INT             NOT NULL,   -- YYYYMMDD
    full_date       DATE            NOT NULL,
    year            INT             NOT NULL,
    quarter         INT             NOT NULL,
    month           INT             NOT NULL,
    month_name      VARCHAR(20)     NOT NULL,
    day             INT             NOT NULL,
    day_of_week     INT             NOT NULL,
    day_name        VARCHAR(20)     NOT NULL,
    week_of_year    INT             NOT NULL,
    is_weekend      BIT             NOT NULL
)
WITH
(
    DISTRIBUTION = REPLICATE,
    CLUSTERED INDEX (date_sk)
);

-- Populate the date dimension (2020 - 2030)
DECLARE @StartDate DATE = '2020-01-01';
DECLARE @EndDate   DATE = '2030-12-31';

WITH DateSeq AS (
    SELECT @StartDate AS d
    UNION ALL
    SELECT DATEADD(DAY, 1, d) FROM DateSeq WHERE d < @EndDate
)
INSERT INTO gold.dim_time
SELECT
    CAST(FORMAT(d, 'yyyyMMdd') AS INT) AS date_sk,
    d                                  AS full_date,
    YEAR(d),
    DATEPART(QUARTER, d),
    MONTH(d),
    DATENAME(MONTH, d),
    DAY(d),
    DATEPART(WEEKDAY, d),
    DATENAME(WEEKDAY, d),
    DATEPART(WEEK, d),
    CASE WHEN DATEPART(WEEKDAY, d) IN (1, 7) THEN 1 ELSE 0 END
FROM DateSeq
OPTION (MAXRECURSION 0);
