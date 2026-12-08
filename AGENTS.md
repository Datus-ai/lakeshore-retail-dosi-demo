# Agent guide

## Quickstart before the repository is downloaded

The user may arrive with only the public URL. In that case, clone `https://github.com/Datus-ai/lakeshore-retail-dosi-demo.git` into a new folder, install DOSI for your Agent following `https://dosi.datus.ai/agent-install.md`, and open the cloned folder. If your Agent needs a plugin reload or restart, tell the user exactly what to do and resume afterward. Do not request StarRocks credentials; the demo defaults to bundled DuckDB.

After cloning, validate with `dosi validate --model dosi` and query with `dosi query --model dosi --db warehouse/lakeshore_retail.duckdb --metrics net_sales,sales_cost --execute`. Expected values: 75,901.99 and 39,414.95. Launch the UI from the repository root with `python3 -m http.server 8000` and give the user `http://127.0.0.1:8000/demo/dashboard.html` and `http://127.0.0.1:8000/demo/report.html`.

This repository demonstrates DOSI on a fictional retail sample. Use `dosi/model.yaml`, `dosi/ontology.yaml`, and `dosi/mapping.yaml` with `warehouse/lakeshore_retail.duckdb` by default. Validate before querying. Use DOSI `query` for governed metrics and `select` for detail rows; show generated SQL and explain the relevant business concept path. Do not bypass the model with ad hoc SQL for modeled questions.

Start with: “What are net sales, sales cost, and gross margin?” Then ask: “Which stock positions are below safety stock?” and “Trace Seattle's frozen-goods stock, shipment, and refrigeration evidence.” Compare aggregate counts with selected detail rows. Keep sales, stock snapshots, shipments, and telemetry at their distinct grains. A temperature exception is not proof of product loss, and a late shipment cannot cause an earlier stock snapshot.

The checked-in dashboard and report are reference outputs using `demo/data.json`. Refresh the snapshot with `python3 build_demo_outputs.py` after changing data. If a user chooses StarRocks, follow the optional instructions in README and use `warehouse/starrocks/model.yaml` and its mapping; never commit connection details.
