USE `lakeshore_retail`;

SELECT 'lakeshore_locations' AS table_name, COUNT(*) AS row_count FROM `lakeshore_locations`;
SELECT 'lakeshore_suppliers' AS table_name, COUNT(*) AS row_count FROM `lakeshore_suppliers`;
SELECT 'lakeshore_products' AS table_name, COUNT(*) AS row_count FROM `lakeshore_products`;
SELECT 'lakeshore_refrigeration_units' AS table_name, COUNT(*) AS row_count FROM `lakeshore_refrigeration_units`;
SELECT 'lakeshore_inventory_positions' AS table_name, COUNT(*) AS row_count FROM `lakeshore_inventory_positions`;
SELECT 'lakeshore_shipments' AS table_name, COUNT(*) AS row_count FROM `lakeshore_shipments`;
SELECT 'lakeshore_refrigeration_telemetry' AS table_name, COUNT(*) AS row_count FROM `lakeshore_refrigeration_telemetry`;
SELECT 'lakeshore_sales' AS table_name, COUNT(*) AS row_count FROM `lakeshore_sales`;
