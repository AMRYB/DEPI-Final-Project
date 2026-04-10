-- =============================================
-- Dimension: dim_regions
-- =============================================

IF OBJECT_ID('gold.dim_regions', 'U') IS NOT NULL
    DROP TABLE gold.dim_regions;

CREATE TABLE gold.dim_regions
(
    region_sk       INT IDENTITY(1,1) NOT NULL,
    region_code     VARCHAR(20)       NOT NULL,
    region_name     NVARCHAR(100)     NOT NULL,
    country         NVARCHAR(50)      NOT NULL,
    boundary_wkt    NVARCHAR(MAX)     NOT NULL,
    area_km2        FLOAT             NULL,
    population      BIGINT            NULL,
    created_at      DATETIME2         NOT NULL DEFAULT SYSUTCDATETIME()
)
WITH
(
    DISTRIBUTION = REPLICATE,
    CLUSTERED INDEX (region_sk)
);

-- Seed data for Egypt regions
INSERT INTO gold.dim_regions (region_code, region_name, country, boundary_wkt) VALUES
('EG-CAI',  N'Cairo', N'Egypt', 'POLYGON((31.0 29.9, 31.5 29.9, 31.5 30.2, 31.0 30.2, 31.0 29.9))'),
('EG-GIZ',  N'Giza',  N'Egypt', 'POLYGON((30.9 29.8, 31.3 29.8, 31.3 30.1, 30.9 30.1, 30.9 29.8))'),
('EG-ALX',  N'Alexandria', N'Egypt', 'POLYGON((29.8 31.1, 30.1 31.1, 30.1 31.3, 29.8 31.3, 29.8 31.1))');
