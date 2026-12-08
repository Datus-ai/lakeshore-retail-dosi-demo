# Agent guide

This repository demonstrates DOSI on a fictional retail sample. Use `dosi/model.yaml`, `dosi/ontology.yaml`, and `dosi/mapping.yaml` with `warehouse/lakeshore_retail.duckdb` by default. Validate before querying. Use DOSI `query` for governed metrics and `select` for detail rows; show generated SQL and explain the relevant business concept path. Do not bypass the model with ad hoc SQL for modeled questions.

To launch the demo UI, run `python3 -m http.server 8000` from the repository root and open `http://127.0.0.1:8000/demo/dashboard.html`; the report is at `/demo/report.html`.

Start with: “What are net sales, sales cost, and gross margin?” Then ask: “Which stock positions are below safety stock?” and “Trace Seattle's frozen-goods stock, shipment, and refrigeration evidence.” Compare aggregate counts with selected detail rows. Keep sales, stock snapshots, shipments, and telemetry at their distinct grains. A temperature exception is not proof of product loss, and a late shipment cannot cause an earlier stock snapshot.

The checked-in dashboard and report are reference outputs using `demo/data.json`. Refresh the snapshot with `python3 build_demo_outputs.py` after changing data. If a user chooses StarRocks, follow the optional instructions in README and use `warehouse/starrocks/model.yaml` and its mapping; never commit connection details.
