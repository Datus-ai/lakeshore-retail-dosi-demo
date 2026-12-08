"""Convert Microsoft's Lakeshore Retail CSV sample to StarRocks SQL."""

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "source"
DATABASE = "lakeshore_retail"
FILES = [
    "dimlocations.csv",
    "dimsuppliers.csv",
    "dimproducts.csv",
    "dim_refrigeration_units.csv",
    "fact_inventory_positions.csv",
    "factshipments.csv",
    "refrigeration_telemetry.csv",
    "sales_from_pbix.csv",
]
TABLES = {
    "dimlocations.csv": "lakeshore_locations",
    "dimsuppliers.csv": "lakeshore_suppliers",
    "dimproducts.csv": "lakeshore_products",
    "dim_refrigeration_units.csv": "lakeshore_refrigeration_units",
    "fact_inventory_positions.csv": "lakeshore_inventory_positions",
    "factshipments.csv": "lakeshore_shipments",
    "refrigeration_telemetry.csv": "lakeshore_refrigeration_telemetry",
    "sales_from_pbix.csv": "lakeshore_sales",
}
INTS = {
    "selling_area_sq_ft", "storage_capacity_pallets", "shelf_life_days",
    "quantity", "units", "on_hand_quantity", "safety_stock_quantity",
    "reorder_point_quantity", "inbound_quantity", "shelf_available_units",
    "shelf_capacity_units", "inventory_status",
}
DECIMALS = {
    "standard_unit_price", "standard_unit_cost", "net_sales_amount",
    "cost_amount", "discount_amount",
}
FLOATS = {
    "latitude", "longitude", "service_level_target_pct", "minimum_storage_temp_c",
    "maximum_storage_temp_c", "minimum_safe_temp_c", "maximum_safe_temp_c",
    "temperature_c", "humidity_pct",
}
BOOLS = {"active", "sell_by_date_required", "temperature_controlled", "door_open"}
DATES = {"commissioned_date"}
TIMESTAMPS = {
    "snapshot_date_time", "next_delivery_date_time", "scheduled_arrival",
    "estimated_arrival", "timestamp", "sale_timestamp",
}


def snake(name: str) -> str:
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def kind(name: str) -> str:
    if name in INTS:
        return "INT"
    if name in DECIMALS:
        return "DECIMAL(12,2)"
    if name in FLOATS:
        return "DOUBLE"
    if name in BOOLS:
        return "BOOLEAN"
    if name in DATES:
        return "DATE"
    if name in TIMESTAMPS:
        return "DATETIME"
    return "VARCHAR(256)"


def literal(value: str, typ: str) -> str:
    if not value:
        return "NULL"
    if typ == "BOOLEAN":
        return "TRUE" if value.lower() == "true" else "FALSE"
    if typ in {"INT", "DOUBLE", "DECIMAL(12,2)"}:
        return value
    if typ == "DATETIME":
        value = value.replace("T", " ").removesuffix("Z")
    return "'" + value.replace("'", "''").replace("\\", "\\\\") + "'"


def main() -> None:
    ddl = [f"USE `{DATABASE}`;", ""]
    inserts = [f"USE `{DATABASE}`;", ""]
    checks = [f"USE `{DATABASE}`;", ""]
    for filename in FILES:
        with (SOURCE / filename).open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            original = reader.fieldnames or []
        columns = [snake(x) for x in original]
        types = [kind(x) for x in columns]
        table = TABLES[filename]
        ddl.append(f"CREATE TABLE IF NOT EXISTS `{table}` (\n" + ",\n".join(
            f"  `{col}` {typ}" for col, typ in zip(columns, types)
        ) + f"\n) ENGINE=OLAP\nDUPLICATE KEY(`{columns[0]}`)\nDISTRIBUTED BY HASH(`{columns[0]}`) BUCKETS 1\nPROPERTIES (\"replication_num\" = \"1\");\n")
        for start in range(0, len(rows), 100):
            chunk = rows[start:start + 100]
            rendered = []
            for row in chunk:
                rendered.append("(" + ", ".join(
                    literal(row[orig], typ) for orig, typ in zip(original, types)
                ) + ")")
            inserts.append(f"INSERT INTO `{table}` VALUES\n" + ",\n".join(rendered) + ";\n")
        checks.append(f"SELECT '{table}' AS table_name, COUNT(*) AS row_count FROM `{table}`;")
        print(f"{table}: {len(rows)} rows")
    (ROOT / "01_create_tables.sql").write_text("\n".join(ddl) + "\n")
    (ROOT / "02_insert_data.sql").write_text("\n".join(inserts) + "\n")
    (ROOT / "03_verify.sql").write_text("\n".join(checks) + "\n")


if __name__ == "__main__":
    main()
