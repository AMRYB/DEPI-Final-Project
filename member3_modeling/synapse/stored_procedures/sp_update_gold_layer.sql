-- =============================================
-- Stored Procedure: sp_update_gold_layer
-- Applies detected changes to dim_roads using SCD Type 2.
-- =============================================

CREATE PROCEDURE gold.sp_update_gold_layer
    @processing_date DATE,
    @region_sk       INT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @date_sk INT = CAST(FORMAT(@processing_date, 'yyyyMMdd') AS INT);

    ---------------------------------------------------------------
    -- 1. Insert NEW roads
    ---------------------------------------------------------------
    INSERT INTO gold.dim_roads
        (osm_id, geometry_wkt, road_class, length_m, region_sk,
         status, valid_from, valid_to, is_current, confidence)
    SELECT
        NULL,
        s.geometry_wkt,
        s.road_class,
        s.length_m,
        s.region_sk,
        'ACTIVE',
        @processing_date,
        NULL,
        1,
        s.confidence
    FROM staging.road_vectors s
    INNER JOIN gold.fact_road_changes f
        ON f.road_sk = s.road_sk
        AND f.date_sk = @date_sk
        AND f.change_type = 'NEW';

    ---------------------------------------------------------------
    -- 2. Process MODIFIED roads (SCD Type 2)
    ---------------------------------------------------------------
    -- Expire the old version
    UPDATE d
    SET valid_to = @processing_date,
        is_current = 0,
        updated_at = SYSUTCDATETIME()
    FROM gold.dim_roads d
    INNER JOIN gold.fact_road_changes f
        ON f.road_sk = d.road_sk
        AND f.date_sk = @date_sk
        AND f.change_type = 'MODIFIED'
    WHERE d.is_current = 1;

    -- Insert the new version
    INSERT INTO gold.dim_roads
        (osm_id, geometry_wkt, road_class, length_m, region_sk,
         status, valid_from, valid_to, is_current, confidence)
    SELECT
        d.osm_id,
        s.geometry_wkt,
        s.road_class,
        s.length_m,
        s.region_sk,
        'ACTIVE',
        @processing_date,
        NULL,
        1,
        s.confidence
    FROM staging.road_vectors s
    INNER JOIN gold.fact_road_changes f
        ON f.road_sk = s.road_sk
        AND f.date_sk = @date_sk
        AND f.change_type = 'MODIFIED'
    INNER JOIN gold.dim_roads d
        ON d.road_sk = f.road_sk;

    ---------------------------------------------------------------
    -- 3. Mark REMOVED roads as inactive
    ---------------------------------------------------------------
    UPDATE d
    SET status = 'REMOVED',
        valid_to = @processing_date,
        is_current = 0,
        updated_at = SYSUTCDATETIME()
    FROM gold.dim_roads d
    INNER JOIN gold.fact_road_changes f
        ON f.road_sk = d.road_sk
        AND f.date_sk = @date_sk
        AND f.change_type = 'REMOVED'
    WHERE d.is_current = 1;

    PRINT 'Gold layer updated for region ' + CAST(@region_sk AS VARCHAR);
END;
