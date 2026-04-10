-- =============================================
-- Dimension: dim_roads
-- SCD Type 2 - tracks road history over time
-- =============================================

IF OBJECT_ID('gold.dim_roads', 'U') IS NOT NULL
    DROP TABLE gold.dim_roads;

CREATE TABLE gold.dim_roads
(
    road_sk         BIGINT IDENTITY(1,1) NOT NULL,
    osm_id          VARCHAR(50)          NULL,
    geometry_wkt    NVARCHAR(MAX)        NOT NULL,   -- WKT geometry
    road_class      VARCHAR(50)          NOT NULL,
    length_m        FLOAT                NOT NULL,
    region_sk       INT                  NOT NULL,
    status          VARCHAR(20)          NOT NULL,   -- ACTIVE / REMOVED
    valid_from      DATE                 NOT NULL,
    valid_to        DATE                 NULL,       -- NULL = current version
    is_current      BIT                  NOT NULL,
    confidence      FLOAT                NOT NULL,
    created_at      DATETIME2            NOT NULL DEFAULT SYSUTCDATETIME(),
    updated_at      DATETIME2            NULL
)
WITH
(
    DISTRIBUTION = HASH(region_sk),
    CLUSTERED COLUMNSTORE INDEX
);

-- Index for fast current-version lookups
CREATE INDEX ix_dim_roads_current ON gold.dim_roads (is_current, region_sk);
