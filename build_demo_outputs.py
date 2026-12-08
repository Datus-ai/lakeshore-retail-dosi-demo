"""Refresh the standalone demo pages' data using the project's DOSI model.

Run from this folder; the bundled DuckDB database is used by default.
No credentials are read or stored by this script.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent


QUERIES = {
    "sales_totals": ["query", "--metrics", "net_sales,sales_cost,gross_margin_amount,gross_margin_ratio,total_discount,sale_line_count,units_sold"],
    "sales_by_region": ["query", "--metrics", "net_sales,gross_margin_ratio", "--group-by", "locations.region"],
    "sales_by_category": ["query", "--metrics", "net_sales,gross_margin_ratio,units_sold,total_discount", "--group-by", "products.category"],
    "sales_by_store": ["query", "--metrics", "net_sales,gross_margin_ratio", "--group-by", "locations.name"],
    "inventory_totals": ["query", "--metrics", "on_shelf_availability_ratio,below_safety_stock_positions,inventory_shortfall_units"],
    "inventory_by_store": ["query", "--metrics", "on_shelf_availability_ratio,below_safety_stock_positions,inventory_shortfall_units", "--group-by", "locations.name"],
    "frozen_inventory_by_store": ["query", "--metrics", "on_shelf_availability_ratio,below_safety_stock_positions", "--group-by", "locations.name", "--context-filter", "products.storage_class = 'FROZEN'"],
    "stores": ["select", "--from", "Store", "--fields", "Store.name,Store.region,Store.priority_tier", "--limit", "100"],
    "frozen_products": ["select", "--from", "products", "--fields", "product_name,storage_class,maximum_storage_temp_c", "--where", "products.storage_class = 'FROZEN'", "--limit", "100"],
    "shipments_by_destination": ["query", "--metrics", "shipment_count,shipped_units", "--group-by", "shipments_to_destinations.name"],
    "inbound_shipments": ["select", "--from", "Shipment", "--fields", "Shipment.id,Shipment.delivers_to.name,Shipment.contains_product.name,Shipment.scheduled_arrival,Shipment.estimated_arrival", "--limit", "100"],
    "telemetry_totals": ["query", "--metrics", "above_safe_temp_readings,telemetry_reading_count"],
    "telemetry_by_store": ["query", "--metrics", "above_safe_temp_readings,telemetry_reading_count", "--group-by", "locations.name"],
    "low_stock_rows": ["select", "--from", "BelowSafetyStockPosition", "--fields", "BelowSafetyStockPosition.stocked_at.name,BelowSafetyStockPosition.stocked_at.region,BelowSafetyStockPosition.stocked_at.priority_tier,BelowSafetyStockPosition.for_product.name,BelowSafetyStockPosition.for_product.storage_class,BelowSafetyStockPosition.on_hand_quantity,BelowSafetyStockPosition.safety_stock_quantity,BelowSafetyStockPosition.snapshot_at", "--limit", "100"],
    "late_shipment_destinations": ["select", "--from", "LateShipment", "--fields", "LateShipment.id,LateShipment.contains_product.name,LateShipment.delivers_to.name,LateShipment.scheduled_arrival,LateShipment.estimated_arrival", "--limit", "100"],
    "late_shipment_origins": ["select", "--from", "LateShipment", "--fields", "LateShipment.id,LateShipment.originates_at.name", "--limit", "100"],
    "high_temperature_rows": ["select", "--from", "RefrigerationReading", "--fields", "RefrigerationReading.observed_at,RefrigerationReading.temperature_c,RefrigerationReading.observed_on.id,RefrigerationReading.observed_on.maximum_safe_temp_c,RefrigerationReading.observed_on.operates_at.name", "--where", "RefrigerationReading.temperature_c > RefrigerationReading.observed_on.maximum_safe_temp_c", "--limit", "100"],
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--connection", help="Optional named DOSI connection for another warehouse")
    parser.add_argument("--connections", help="Optional path to a local DOSI connections file")
    parser.add_argument("--db", default="warehouse/lakeshore_retail.duckdb", help="Local DuckDB file")
    args = parser.parse_args()
    common = ["--model", "dosi", "--execute", "--format", "json"]
    if args.connection:
        common += ["--connection", args.connection]
    else:
        common += ["--db", args.db]
    if args.connections:
        common += ["--connections", args.connections]

    results: dict[str, dict] = {}
    for name, spec in QUERIES.items():
        process = subprocess.run(
            ["dosi", *spec, *common], cwd=ROOT, text=True, capture_output=True, check=False
        )
        if process.returncode:
            raise SystemExit(f"DOSI {name} failed:\n{process.stderr.strip() or process.stdout.strip()}")
        answer = json.loads(process.stdout)
        results[name] = {"rows": answer["rows"], "sql": answer["sql"], "request": spec}
        print(f"{name}: {len(answer['rows'])} row(s)")

    totals = results["sales_totals"]["rows"][0]
    inventory = results["inventory_totals"]["rows"][0]
    low_rows = results["low_stock_rows"]["rows"]
    assert len(low_rows) == inventory["below_safety_stock_positions"], "Low-stock count differs from detail rows"
    assert sum(row["safety_stock_quantity"] - row["on_hand_quantity"] for row in low_rows) == inventory["inventory_shortfall_units"], "Shortfall differs from detail rows"
    assert abs(totals["net_sales"] - totals["sales_cost"] - totals["gross_margin_amount"]) < 0.01, "Margin reconciliation failed"
    assert len(results["high_temperature_rows"]["rows"]) == results["telemetry_totals"]["rows"][0]["above_safe_temp_readings"], "Temperature detail count differs from metric"

    payload = {
        "model": "lakeshore_retail",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": "DOSI against the bundled Lakeshore Retail DuckDB sample" if not args.connection else "DOSI against the configured warehouse",
        "results": results,
    }
    out = ROOT / "demo"
    out.mkdir(exist_ok=True)
    serialized = json.dumps(payload, ensure_ascii=False, indent=2)
    (out / "data.json").write_text(serialized + "\n", encoding="utf-8")
    (out / "data.js").write_text("window.LAKESHORE_DEMO_DATA = " + serialized + ";\n", encoding="utf-8")
    print(f"Wrote {out / 'data.json'} and {out / 'data.js'}")


if __name__ == "__main__":
    main()
