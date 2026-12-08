# Lakeshore Retail: a DOSI business demo

A fictional retailer's CFO needs board metrics that agree across teams and can be traced to source records. This self-contained demo shows how [DOSI](https://dosi.datus.ai/) gives an AI agent one semantic model for sales, inventory, shipments, and cold-chain readings, plus an ontology for business concepts and their relationships.

The default path uses a bundled **local DuckDB** file. No cloud account, password, or remote warehouse is needed.

To launch the demo, run `python3 -m http.server 8000` from this repository's root, then open [the dashboard](http://127.0.0.1:8000/demo/dashboard.html) or [the report](http://127.0.0.1:8000/demo/report.html).

## Start here

1. Install the [DOSI CLI](https://dosi.datus.ai/) and open this repository in Codex or Claude Code. Ask your agent: “Use the local DuckDB sample, validate the DOSI model, and tell me net sales and sales cost with the generated SQL.”
2. Or run these commands yourself:

   ```sh
   dosi validate --model dosi
   dosi query --model dosi --db warehouse/lakeshore_retail.duckdb --metrics net_sales,sales_cost --execute
   dosi select --model dosi --db warehouse/lakeshore_retail.duckdb --from BelowSafetyStockPosition --fields BelowSafetyStockPosition.stocked_at.name,BelowSafetyStockPosition.for_product.name,BelowSafetyStockPosition.on_hand_quantity,BelowSafetyStockPosition.safety_stock_quantity --execute
   ```

   Expected net sales: **75,901.99**; sales cost: **39,414.95**; below-safety-stock positions: **3**.
3. Open the [Board Operating Pulse dashboard](demo/dashboard.html), [Seattle frozen-goods investigation report](demo/report.html), and [model lineage view](dosi/lineage.html). Both HTML outputs expose the DOSI queries and SQL behind their figures.
4. Follow the [demo story and questions](DEMO_GUIDE_EN.md). See [AGENTS.md](AGENTS.md) for instructions for a coding agent.

## Architecture

```mermaid
flowchart LR
  CSV[Microsoft Lakeshore Retail sample CSVs] --> DB[(Local DuckDB)]
  DB --> SM[DOSI semantic model: datasets, joins, metrics]
  O[DOSI ontology: Store, Product, Shipment, Inventory Position, Reading] --> MAP[Concept mapping]
  SM --> MAP
  MAP --> AGENT[Agent using DOSI query and select]
  AGENT --> DASH[Board dashboard]
  AGENT --> REPORT[Seattle investigation report]
```

The dashboard groups governed metrics by region, category, and store. Its store view shows availability, stock exceptions, inbound shipments, and temperature readings. The report uses those separate evidence streams to explain what deserves investigation without asserting an unproven cause. The local HTML files display a checked-in DOSI result snapshot; rerun the refresh command to update them after data changes.

## Files

- [`dosi/model.yaml`](dosi/model.yaml): default DuckDB semantic model. Fact tables keep their separate grains; atomic and derived metrics specify the calculations.
- [`dosi/ontology.yaml`](dosi/ontology.yaml): business concepts, roles, inheritance, and derived types.
- [`dosi/mapping.yaml`](dosi/mapping.yaml): binds concepts to the default semantic model.
- [`warehouse/lakeshore_retail.duckdb`](warehouse/lakeshore_retail.duckdb): ready-to-query local sample, built from [`warehouse/source/`](warehouse/source/).
- [`warehouse/build_duckdb.py`](warehouse/build_duckdb.py): reproducibly rebuilds the local database. Requires the `duckdb` command-line tool.
- [`demo/data.json`](demo/data.json): DOSI SQL and rows used by the dashboard and report. Refresh with `python3 build_demo_outputs.py`.
- [`warehouse/starrocks/`](warehouse/starrocks/): optional StarRocks database setup, table DDL, sample inserts, checks, and a STARROCKS dialect model and mapping.

## Optional StarRocks setup

Create a fresh database and load the same fictional sample:

```sh
mysql -h YOUR_HOST -P 9030 -u YOUR_USER -p < warehouse/starrocks/00_create_database.sql
mysql -h YOUR_HOST -P 9030 -u YOUR_USER -p < warehouse/starrocks/01_create_tables.sql
mysql -h YOUR_HOST -P 9030 -u YOUR_USER -p < warehouse/starrocks/02_insert_data.sql
mysql -h YOUR_HOST -P 9030 -u YOUR_USER -p < warehouse/starrocks/03_verify.sql
```

The INSERT script is for a fresh database. These are StarRocks statements, with `replication_num = 1` for a single-node demo; adjust replication for your cluster. Use [`warehouse/starrocks/model.yaml`](warehouse/starrocks/model.yaml) and [`warehouse/starrocks/mapping.yaml`](warehouse/starrocks/mapping.yaml) if you switch DOSI to that warehouse. Configure credentials locally according to the [DOSI connection guide](https://dosi.datus.ai/); do not commit them. The DuckDB path remains the default.

## Rebuild and verify

```sh
python3 warehouse/build_duckdb.py
python3 build_demo_outputs.py
dosi validate --model dosi
dosi lineage view --model dosi --out dosi/lineage.html --no-open
```

The source sample is attributed under the [Microsoft sample license notice](SOURCE_LICENSE.txt). New project code and documentation are under [Apache License 2.0](LICENSE). No customer data or credentials are included.
