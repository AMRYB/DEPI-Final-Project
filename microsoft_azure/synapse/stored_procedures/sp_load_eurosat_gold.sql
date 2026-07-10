CREATE OR ALTER PROCEDURE gold.sp_load_eurosat_gold
AS
BEGIN
    SET NOCOUNT ON;


    DECLARE @load_utc DATETIME2 = SYSUTCDATETIME();

    

    INSERT INTO gold.FactProjectKpi (kpi_name, kpi_value, kpi_text, load_utc)
    VALUES ('last_gold_load_completed', NULL, 'Gold load procedure executed', @load_utc);
END;
GO

