# Power BI File Placeholder

The actual `road_dashboard.pbix` file will be created in Power BI Desktop and committed here.

## Steps to create:
1. Open Power BI Desktop
2. Get Data → Azure Synapse Analytics
3. Connect to `syn-road-extraction-prod.sql.azuresynapse.net`
4. Select the `gold.vw_road_updates` view
5. Build the visuals as described in `dataset_model.md`
6. Save as `road_dashboard.pbix`
7. Commit the file to this folder
8. Publish to the Power BI Service workspace
