"""Build the local DuckDB sample from the attributed source CSV files."""

import csv
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "lakeshore_retail.duckdb"

SOURCES = {
    "dimlocations.csv": "lakeshore_locations",
    "dimsuppliers.csv": "lakeshore_suppliers",
    "dimproducts.csv": "lakeshore_products",
    "dim_refrigeration_units.csv": "lakeshore_refrigeration_units",
    "fact_inventory_positions.csv": "lakeshore_inventory_positions",
    "factshipments.csv": "lakeshore_shipments",
    "refrigeration_telemetry.csv": "lakeshore_refrigeration_telemetry",
    "sales_from_pbix.csv": "lakeshore_sales",
}
INTEGER = set("selling_area_sq_ft storage_capacity_pallets shelf_life_days quantity units on_hand_quantity safety_stock_quantity reorder_point_quantity inbound_quantity shelf_available_units shelf_capacity_units inventory_status".split())
DECIMAL = set("standard_unit_price standard_unit_cost net_sales_amount cost_amount discount_amount".split())
DOUBLE = set("latitude longitude service_level_target_pct minimum_storage_temp_c maximum_storage_temp_c minimum_safe_temp_c maximum_safe_temp_c temperature_c humidity_pct".split())
BOOLEAN = set("active sell_by_date_required temperature_controlled door_open".split())
DATE = {"commissioned_date"}
TIMESTAMP = set("snapshot_date_time next_delivery_date_time scheduled_arrival estimated_arrival timestamp sale_timestamp".split())


def snake(name):
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def sql_type(name):
    if name in INTEGER:
        return "INTEGER"
    if name in DECIMAL:
        return "DECIMAL(12,2)"
    if name in DOUBLE:
        return "DOUBLE"
    if name in BOOLEAN:
        return "BOOLEAN"
    if name in DATE:
        return "DATE"
    if name in TIMESTAMP:
        return "TIMESTAMP"
    return "VARCHAR"


def build():
    sql = []
    for filename, table in SOURCES.items():
        path = ROOT / "source" / filename
        with path.open(encoding="utf-8-sig", newline="") as file:
            fields = csv.DictReader(file).fieldnames
        columns = []
        for field in fields:
            col = snake(field)
            columns.append(f'CAST(NULLIF("{field}", \'\') AS {sql_type(col)}) AS "{col}"')
        sql.append(f'DROP TABLE IF EXISTS "{table}";')
        sql.append(f'CREATE TABLE "{table}" AS SELECT {", ".join(columns)} FROM read_csv(\'{path}\', header=true, all_varchar=true);')
    subprocess.run(["duckdb", str(DB), "-c", "\n".join(sql)], check=True)
    subprocess.run(["duckdb", str(DB), "-c", "SELECT table_name, estimated_size AS row_count FROM duckdb_tables() WHERE table_name LIKE 'lakeshore_%' ORDER BY table_name;"], check=True)


if __name__ == "__main__":
    build()
