-- =============================================
-- View: vw_road_updates
-- Reporting view that combines facts and dimensions
-- for Power BI consumption.
-- =============================================

CREATE OR ALTER VIEW gold.vw_road_updates AS
SELECT
    f.change_id,
    t.full_date            AS change_date,
    t.year,
    t.month,
    t.month_name,
    t.quarter,
    r.region_code,
    r.region_name,
    r.country,
    f.change_type,
    d.road_class,
    d.length_m             AS current_length_m,
    f.length_before_m,
    f.length_after_m,
    f.length_change_m,
    f.confidence,
    d.status,
    d.valid_from,
    d.valid_to,
    f.detected_at
FROM gold.fact_road_changes f
INNER JOIN gold.dim_roads   d ON d.road_sk   = f.road_sk
INNER JOIN gold.dim_regions r ON r.region_sk = f.region_sk
INNER JOIN gold.dim_time    t ON t.date_sk   = f.date_sk;
