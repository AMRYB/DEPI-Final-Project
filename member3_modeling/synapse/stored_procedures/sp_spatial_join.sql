-- =============================================
-- Stored Procedure: sp_spatial_join
-- Matches newly extracted road geometries to existing dim_roads
-- using a buffer-based spatial proximity check.
-- =============================================

CREATE PROCEDURE gold.sp_spatial_join
    @region_sk      INT,
    @buffer_meters  FLOAT = 10.0
AS
BEGIN
    SET NOCOUNT ON;

    -- Truncate the staging table for matches
    TRUNCATE TABLE staging.spatial_matches;

    -- Match each new vector to the closest existing road within the buffer
    INSERT INTO staging.spatial_matches
        (new_road_sk, existing_road_sk, distance_m, overlap_pct)
    SELECT
        s.road_sk      AS new_road_sk,
        d.road_sk      AS existing_road_sk,
        geometry::STGeomFromText(s.geometry_wkt, 4326)
            .STDistance(geometry::STGeomFromText(d.geometry_wkt, 4326)) AS distance_m,
        -- Approximation: ratio of intersection length to new geometry length
        CASE
            WHEN geometry::STGeomFromText(s.geometry_wkt, 4326)
                    .STIntersects(geometry::STGeomFromText(d.geometry_wkt, 4326)) = 1
            THEN
                geometry::STGeomFromText(s.geometry_wkt, 4326)
                    .STIntersection(geometry::STGeomFromText(d.geometry_wkt, 4326))
                    .STLength() / NULLIF(s.length_m, 0)
            ELSE 0
        END             AS overlap_pct
    FROM staging.road_vectors s
    INNER JOIN gold.dim_roads d
        ON d.region_sk = s.region_sk
        AND d.is_current = 1
    WHERE s.region_sk = @region_sk
        AND geometry::STGeomFromText(s.geometry_wkt, 4326)
                .STDistance(geometry::STGeomFromText(d.geometry_wkt, 4326)) <= @buffer_meters;

    PRINT 'Spatial matching complete for region ' + CAST(@region_sk AS VARCHAR);
END;
