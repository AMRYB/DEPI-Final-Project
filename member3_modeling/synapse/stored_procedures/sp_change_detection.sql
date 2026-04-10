-- =============================================
-- Stored Procedure: sp_change_detection
-- Compares newly extracted roads against current dim_roads
-- and classifies each as NEW, MODIFIED, or REMOVED.
-- =============================================

CREATE PROCEDURE gold.sp_change_detection
    @processing_date    DATE,
    @region_sk          INT,
    @buffer_meters      FLOAT = 10.0
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @date_sk INT = CAST(FORMAT(@processing_date, 'yyyyMMdd') AS INT);

    -- Step 1: Identify NEW roads
    -- (in staging but not matching any current road)
    INSERT INTO gold.fact_road_changes
        (road_sk, region_sk, date_sk, change_type,
         length_after_m, confidence, source_tile_id)
    SELECT
        s.road_sk,
        @region_sk,
        @date_sk,
        'NEW',
        s.length_m,
        s.confidence,
        s.source_tile_id
    FROM staging.road_vectors s
    WHERE s.region_sk = @region_sk
      AND NOT EXISTS (
        SELECT 1 FROM gold.dim_roads d
        WHERE d.is_current = 1
          AND d.region_sk = @region_sk
          -- Spatial proximity check (delegated to sp_spatial_join)
          AND d.road_sk IN (
              SELECT existing_road_sk FROM staging.spatial_matches
              WHERE new_road_sk = s.road_sk
          )
      );

    -- Step 2: Identify MODIFIED roads
    -- (matched but geometry differs significantly)
    INSERT INTO gold.fact_road_changes
        (road_sk, region_sk, date_sk, change_type,
         length_before_m, length_after_m, length_change_m,
         confidence, source_tile_id)
    SELECT
        m.existing_road_sk,
        @region_sk,
        @date_sk,
        'MODIFIED',
        d.length_m,
        s.length_m,
        s.length_m - d.length_m,
        s.confidence,
        s.source_tile_id
    FROM staging.spatial_matches m
    INNER JOIN staging.road_vectors s ON s.road_sk = m.new_road_sk
    INNER JOIN gold.dim_roads d ON d.road_sk = m.existing_road_sk
    WHERE d.is_current = 1
      AND ABS(s.length_m - d.length_m) / d.length_m > 0.05;   -- >5% change

    -- Step 3: Identify REMOVED roads
    -- (current road has no match in latest detection AND area was scanned)
    INSERT INTO gold.fact_road_changes
        (road_sk, region_sk, date_sk, change_type,
         length_before_m, confidence)
    SELECT
        d.road_sk,
        @region_sk,
        @date_sk,
        'REMOVED',
        d.length_m,
        0.95
    FROM gold.dim_roads d
    WHERE d.is_current = 1
      AND d.region_sk = @region_sk
      AND NOT EXISTS (
        SELECT 1 FROM staging.spatial_matches m
        WHERE m.existing_road_sk = d.road_sk
      )
      AND EXISTS (
        SELECT 1 FROM staging.scanned_tiles t
        WHERE t.region_sk = @region_sk AND t.scan_date = @processing_date
      );

    PRINT 'Change detection complete for region ' + CAST(@region_sk AS VARCHAR);
END;
