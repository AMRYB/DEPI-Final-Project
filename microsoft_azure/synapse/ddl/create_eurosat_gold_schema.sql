CREATE SCHEMA gold;
GO

CREATE TABLE gold.DimEuroSATClass (
    class_sk INT IDENTITY(1,1) NOT NULL,
    class_name NVARCHAR(100) NOT NULL,
    CONSTRAINT PK_DimEuroSATClass PRIMARY KEY NONCLUSTERED (class_sk) NOT ENFORCED
);
GO

CREATE TABLE gold.FactEuroSATSplit (
    class_name NVARCHAR(100) NOT NULL,
    train_count INT NOT NULL,
    validation_count INT NOT NULL,
    test_count INT NOT NULL,
    total_count INT NOT NULL,
    load_utc DATETIME2 NOT NULL
);
GO

CREATE TABLE gold.FactModelPerformance (
    class_name NVARCHAR(100) NOT NULL,
    precision FLOAT NOT NULL,
    recall FLOAT NOT NULL,
    f1_score FLOAT NOT NULL,
    support INT NOT NULL,
    load_utc DATETIME2 NOT NULL
);
GO

CREATE TABLE gold.FactProjectKpi (
    kpi_name NVARCHAR(100) NOT NULL,
    kpi_value FLOAT NULL,
    kpi_text NVARCHAR(200) NULL,
    load_utc DATETIME2 NOT NULL
);
GO

CREATE VIEW gold.vw_EuroSATDashboard AS
SELECT
    s.class_name,
    s.train_count,
    s.validation_count,
    s.test_count,
    s.total_count,
    p.precision,
    p.recall,
    p.f1_score,
    p.support
FROM gold.FactEuroSATSplit AS s
LEFT JOIN gold.FactModelPerformance AS p
    ON s.class_name = p.class_name;
GO

