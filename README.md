# Lakeshore Retail: a DOSI business demo

A fictional retailer's CFO needs board metrics that agree across teams and can be traced to source records. This self-contained demo shows how [DOSI](https://dosi.datus.ai/) gives an AI agent one semantic model for sales, inventory, shipments, and cold-chain readings, plus an ontology for business concepts and their relationships.

The default path uses a bundled **local DuckDB** file. No cloud account, password, or remote warehouse is needed.

## Quickstart from a fresh machine

You do **not** need to download this repository first to use the Agent path. Both paths use the bundled DuckDB sample; neither needs a StarRocks account.

### With a coding Agent

Open Codex, Claude Code, or another coding Agent in a folder where it may create a new project. Paste this prompt:

> Set up and run the public demo at https://github.com/Datus-ai/lakeshore-retail-dosi-demo. Clone it into a new `lakeshore-retail-dosi-demo` folder. Install DOSI for this coding Agent by following https://dosi.datus.ai/agent-install.md, then open the cloned project. Follow its AGENTS.md. Use the bundled DuckDB file; do not ask me for warehouse credentials. Validate the model, query net sales and sales cost through DOSI, and show the generated SQL. Launch the local dashboard and report, give me their URLs, and explain the Seattle stock, shipment, and refrigeration evidence. If installing the plugin requires a restart or a step in my Agent's UI, tell me the exact step and continue after I complete it.

Expected first answer: net sales **75,901.99** and sales cost **39,414.95**. The [DOSI Agent install guide](https://dosi.datus.ai/agents/quickstart/) covers the supported Agent setup.

### Run it yourself

Prerequisites: Git, Python 3, and a terminal on macOS or Linux. The dashboard needs only Python; querying the semantic model also needs the DOSI CLI.

```sh
git clone https://github.com/Datus-ai/lakeshore-retail-dosi-demo.git
cd lakeshore-retail-dosi-demo
python3 -m http.server 8000
```

Open the [Lakeshore Operations Portal](http://127.0.0.1:8000/demo/portal/) to explore the board dashboard and the [Seattle investigation](http://127.0.0.1:8000/demo/portal/?page=report). The checked-in [lineage view](dosi/lineage.html) is available too. Press Ctrl-C in the terminal to stop the server.

To run fresh DOSI queries, open a **second terminal** in the cloned repository. [Install DOSI](https://dosi.datus.ai/install/) and verify the sample:

```sh
curl -fsSL https://dosi.datus.ai/install.sh | sh
~/.local/bin/dosi validate --model dosi
~/.local/bin/dosi query --model dosi --db warehouse/lakeshore_retail.duckdb --metrics net_sales,sales_cost --execute
~/.local/bin/dosi select --model dosi --db warehouse/lakeshore_retail.duckdb --from BelowSafetyStockPosition --fields BelowSafetyStockPosition.stocked_at.name,BelowSafetyStockPosition.for_product.name,BelowSafetyStockPosition.on_hand_quantity,BelowSafetyStockPosition.safety_stock_quantity --execute
```

The final command returns **3** below-safety-stock positions. Follow the [demo story and questions](DEMO_GUIDE_EN.md) for a complete walkthrough. See [AGENTS.md](AGENTS.md) for Agent instructions.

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

The portal hosts two standalone HTML exports made with Data. The dashboard lets you filter metrics by region and drill into store-level stock and temperature readings. The report follows Seattle's stock, delivery ETA, and refrigeration readings, then shows how the West-region priority-store screen narrowed the investigation. Both exports embed reviewed results from DOSI queries against the bundled DuckDB sample.

## Files

- [`dosi/model.yaml`](dosi/model.yaml): default DuckDB semantic model. Fact tables keep their separate grains; atomic and derived metrics specify the calculations.
- [`dosi/ontology.yaml`](dosi/ontology.yaml): business concepts, roles, inheritance, and derived types.
- [`dosi/mapping.yaml`](dosi/mapping.yaml): binds concepts to the default semantic model.
- [`warehouse/lakeshore_retail.duckdb`](warehouse/lakeshore_retail.duckdb): ready-to-query local sample, built from [`warehouse/source/`](warehouse/source/).
- [`warehouse/build_duckdb.py`](warehouse/build_duckdb.py): reproducibly rebuilds the local database. Requires the `duckdb` command-line tool.
- [`demo/portal/`](demo/portal/): Lakeshore Operations Portal with the [Data dashboard](demo/dashboard.html) and [Data report](demo/report.html).
- [`demo/data.json`](demo/data.json): query requests, generated SQL, and rows for reproducing the views. Refresh with `python3 build_demo_outputs.py`.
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

The refresh script re-runs the DOSI queries and rebuilds the evidence snapshot. To show changed results in the portal, rebuild and replace the two standalone Data HTML exports using that snapshot.

The source sample is attributed under the [Microsoft sample license notice](SOURCE_LICENSE.txt). Original project code and documentation are under [Apache License 2.0](LICENSE). The bundled Data exports retain their [upstream third-party notices](demo/DATA_THIRD_PARTY_NOTICES.txt).
