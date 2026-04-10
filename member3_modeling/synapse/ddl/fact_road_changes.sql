-- =============================================
-- Fact: fact_road_changes
-- Tracks every detected change (NEW / MODIFIED / REMOVED)
-- =============================================

IF OBJECT_ID('gold.fact_road_changes', 'U') IS NOT NULL
    DROP TABLE gold.fact_road_changes;

CREATE TABLE gold.fact_road_changes
(
    change_id           BIGINT IDENTITY(1,1) NOT NULL,
    road_sk             BIGINT          NOT NULL,
    region_sk           INT             NOT NULL,
    date_sk             INT             NOT NULL,
    change_type         VARCHAR(20)     NOT NULL,   -- NEW / MODIFIED / REMOVED
    length_change_m     FLOAT           NULL,
    length_before_m     FLOAT           NULL,
    length_after_m      FLOAT           NULL,
    confidence          FLOAT           NOT NULL,
    source_tile_id      VARCHAR(100)    NULL,
    detected_at         DATETIME2       NOT NULL DEFAULT SYSUTCDATETIME()
)
WITH
(
    DISTRIBUTION = HASH(road_sk),
    CLUSTERED COLUMNSTORE INDEX,
    PARTITION (date_sk RANGE RIGHT FOR VALUES
        (20240101, 20250101, 20260101, 20270101))
);
