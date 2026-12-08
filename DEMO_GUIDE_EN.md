# Lakeshore Retail: a Dosi agent demo

## Purpose

**Demo premise (fictional):** A CFO needs to give the board a consistent view of sales and margin, then explain which operational signals deserve investigation. Rather than asking an agent to invent SQL and business rules for each question, we let it use the definitions and relationships already in Dosi.

The active [semantic model](dosi/model.yaml), [ontology](dosi/ontology.yaml), and [concept mapping](dosi/mapping.yaml) live in `dosi/`. The default model reads eight tables from a bundled local DuckDB file. The demo works with any agent that can use Dosi; the walkthrough below starts with Claude Code and Codex.

The Lakeshore Operations Portal includes the [Board Operating Pulse dashboard](demo/dashboard.html) and the [Seattle frozen-goods investigation report](demo/report.html). Both are standalone Data HTML exports built from the [DOSI result snapshot](demo/data.json). DOSI supplies governed queries and records. The Agent uses those results to compose the visualizations and narrative.

## Setup: Claude Code or Codex

**1. Open this repository in your agent.** The default model is `dosi/model.yaml`, and the bundled database is `warehouse/lakeshore_retail.duckdb`. No server or credentials are required. Install the DOSI CLI and either the [Claude Code plugin](https://dosi.datus.ai/agents/quickstart/) or [Codex plugin](https://dosi.datus.ai/agents/codex/).

**2. Ask the agent:** “Use this repository's DOSI model and local DuckDB file. Validate the model, then query net_sales and sales_cost. Show the generated SQL and result.” The expected values are **75,901.99** and **39,414.95**.

**3. Open the finished outputs.** Run `python3 -m http.server 8000` from the repository root, then open the [board dashboard](http://127.0.0.1:8000/demo/portal/) and [Seattle investigation report](http://127.0.0.1:8000/demo/portal/?page=report) in the portal. The [DOSI result snapshot](demo/data.json) records SQL and rows behind each view.

For a terminal check:

```sh
dosi validate --model dosi
dosi query --model dosi --db warehouse/lakeshore_retail.duckdb --metrics net_sales,sales_cost --execute
```

To rebuild the database from the attributed CSVs, run `python3 warehouse/build_duckdb.py`. To refresh the published query snapshot, run `python3 build_demo_outputs.py`. [StarRocks DDL, inserts, and a matching model](warehouse/starrocks/) are optional.

## The story in seven scenes

| Scene | What to do in the agent | Point to make |
| --- | --- | --- |
| 1. The board question | Open the [dashboard](demo/dashboard.html), ask Q1, then request the definitions and generated SQL for net sales and gross margin %. | One governed definition feeds a reviewable board view, not just a chat answer. |
| 2. Find where to look | Ask Q2 and Q3. Compare regions and categories without changing the metric formulas. | The same measures work at different business cuts. |
| 3. Move to store operations | Ask Q4 and Q5, then use Q6 to draw the subtype relationship and the path from ontology to semantic model, metrics, and detail rows. | A summary becomes a list of specific store–product positions, with a visible definition and query path. |
| 4. Follow replenishment | Ask Q7 and Q8. Focus on Seattle's late shipment. | The ontology distinguishes a shipment's origin from its destination even though both use the location table. |
| 5. Check the cold-chain signal | Ask Q9 and Q10. Open a Seattle temperature reading. | The agent can trace a reading to its unit and store, while keeping the evidence boundary visible. |
| 6. Show the business graph | Ask Q11 and Q12, then open the [ontology graph](dosi/lineage.html#concepts) and [inheritance view](dosi/lineage.html#inheritance). | Product subtypes and named relationships make the business vocabulary navigable. |
| 7. Close with trust | Open the [Seattle report](demo/report.html), ask Q13 to screen Western priority stores, then use its story and reproduction prompt to compare the Agent's evidence, gaps, and SQL. | DOSI can feed a traceable narrative report; a useful answer includes limitations and provenance. |

**Suggested spoken transition:** “We began with the numbers the board asks for. Now let's trace one operational question from a metric to the exact records behind it.”

**Suggested close:** “Dosi keeps metric calculations and business relationships in one reviewed layer. The agent can move from a board-level number to the records worth checking, while telling us where the available evidence stops.”

### Presenter talk track (about 7–9 minutes)

**Opening — the problem.** “Imagine a retail CFO preparing for a board meeting. The first question sounds easy: what did we sell, and what margin did we make? The hard part is getting one answer that everyone can inspect and reuse. In this demo, we ask a coding agent, Dosi supplies the semantic definitions and relationships, and DuckDB executes the resulting SQL.” Open the finished board dashboard, then move to the chat to reproduce its key figures.

**Business performance.** “We start with the board numbers: 75,901.99 in net sales and 48.07% gross margin. Notice that the agent can explain the formula and show the SQL behind it. Now I can ask for the same metric by region and category without changing the definition.” Ask Q1–Q3. Point out that West has the largest sales total and Household the lowest category margin; describe these as observations, not causes.

**Operational drill-down.** “A board number rarely ends the conversation. Let's see what store operations might need attention.” Ask Q4–Q6. Have the agent render both Mermaid diagrams from Q6, then open `BelowSafetyStockPosition` in the [ontology graph](dosi/lineage.html#inheritance). Show the three Vanilla Bean Ice Cream positions. Explain that the subtype selects rows using the on-hand versus safety-stock test; the count of three and 35-unit shortfall are separately defined aggregate metrics.

**Replenishment path.** “Seattle is one of those stores, so I want to inspect replenishment. The model knows that a shipment has both an origin distribution center and a destination store.” Ask Q7–Q8. Show SH-1001's five-hour estimated delay and the two distinct location roles. The inventory snapshot precedes the shipment's scheduled arrival; do not say the delay caused the earlier low stock.

**Cold-chain path.** “There is one more signal to examine: refrigeration readings at the store.” Ask Q9–Q10. Open a Seattle reading warmer than the unit's safe maximum. Explain that the model can follow `Reading → Unit → Store`, but has no `Product → Unit` assignment. A temperature reading is not a documented product-loss event.

**The business vocabulary.** “The ontology also tells the agent which products are frozen or perishable and how a product links to a supplier.” Ask Q11–Q12 and show the inheritance view. Keep sales, inventory, shipments, and readings at their own grains; a product name alone is not a safe join for summing all four fact datasets together.

**Close.** Open the finished Seattle report and ask Q13: which Western priority stores meet the cross-domain screen? Follow the report into Seattle's plain-language timeline: refrigeration readings, a low stock snapshot, then a shipment expected late. Ask the Agent to identify which team should check each issue and what the available data cannot establish. “The useful outcome isn't just a confident answer. It's a metric we can recalculate, a path to its evidence, and a clear statement of what remains unknown. DOSI feeds governed data to the Agent; the Agent can turn it into a dashboard or report without silently changing the business definitions.” Run the optional wrap-up prompt.

### What the outputs demonstrate

- **Governed reuse:** `net_sales` and `gross_margin_ratio` keep the same definitions across total, region, category, and store views.
- **Derived metrics and detail:** low-stock count and shortfall are computed from the inventory snapshot; the `BelowSafetyStockPosition` subtype returns the exact rows behind the alert.
- **Business paths:** the ontology distinguishes stores, products, shipment origins and destinations, and refrigeration units. The mapping binds those concepts to semantic-model fields.
- **Warehouse execution:** DOSI generates SQL, and DuckDB executes it. Inspect the sources attached to a dashboard metric or report section, or open the [result snapshot](demo/data.json) for the generated SQL and returned rows.
- **Evidence-aware presentation:** the dashboard supports a board-level scan and store drill-down; the report composes several distinct evidence streams into an investigation without claiming causation the model cannot establish.

After the sample changes, run `python3 build_demo_outputs.py` to refresh the query snapshot. The portal exports embed the checked-in snapshot. Use the prompts below to rebuild the two views from the refreshed results and export them to `demo/dashboard.html` and `demo/report.html`.

**Prompt to reproduce the dashboard with an Agent:**

> Build a compact board dashboard from this project's DOSI model. Use DOSI `query` for net sales, sales cost, gross margin amount and ratio, discounts, sale lines, and units sold; group sales by region, category, and store using the same metric definitions. Add store-level on-shelf availability, below-safety-stock positions, shortfall units, shipment count, and above-safe temperature readings. Use DOSI `select` for the low-stock and late-shipment records shown on store drill-down. Make the source SQL inspectable. Keep sales, the single inventory snapshot, shipments, and five-minute telemetry at their distinct grains. Compare against [the finished dashboard](demo/dashboard.html).

**Prompt to reproduce the business-facing report with an Agent:**

> Which Tier 1 stores in the West have frozen products below safety stock, frozen-only on-shelf availability under 95%, and a refrigeration unit with above-limit readings in the 60 minutes before the August 28 18:50 UTC stock snapshot? For each candidate, show the next inbound shipment for the affected product and its estimated arrival. Then explain what we still need to confirm before calling it a product-level cold-chain exception. Use DOSI metrics and ontology paths, and include the generated SQL. Compare against [the finished report](demo/report.html).

## Questions and expected answers

### 1. Establish the board numbers

**Ask:** “What are net sales, sales cost, gross margin amount, and gross margin percentage in this sample? Explain each definition and show the generated SQL.”

**Expected:** Net sales **75,901.99**; sales cost **39,414.95**; gross margin amount **36,487.04**; gross margin percentage **48.07%**. The margin percentage is `(net sales − sales cost) / net sales`, not an average of row-level percentages. The SQL should read `lakeshore_retail.lakeshore_sales`.

### 2. Compare regions using the same definition

**Ask:** “Compare net sales and gross margin percentage by region. Which region has the highest net sales? Show the Dosi SQL.”

**Expected:** West **37,477.72 / 48.14%**; East **25,612.80 / 48.09%**; Central **12,811.47 / 47.84%**. West leads in net sales. Differences in margin percentage are small; do not present them as an explained cause. The query should join sales to locations on `store_id = location_id`.

### 3. Look inside the merchandise mix

**Ask:** “Compare units sold, net sales, discount amount, and gross margin percentage by product category. Which category stands out?”

**Expected:** Frozen has the most net sales (**27,136.48**) and the most recorded discount (**1,391.18**), with **4,024** units and **50.55%** margin. Household has the lowest category margin (**41.81%**) on **16,744.77** net sales. The same sale-line population and margin formula should be used for every category.

### 4. Find stock positions that need attention

**Ask:** “Which store–product positions are below safety stock? Show each store, product, on-hand quantity, safety stock, and shortfall.”

**Expected:** Three positions, all for Vanilla Bean Ice Cream at the inventory snapshot of **2026-08-28 18:50**:

| Store | On hand | Safety stock | Shortfall |
| --- | ---: | ---: | ---: |
| Denver Market | 7 | 18 | 11 |
| Portland Market | 6 | 18 | 12 |
| Seattle Market | 8 | 20 | 12 |

Total positive shortfall: **35 units**. The rule compares each position's `on_hand_quantity` with its own `safety_stock_quantity`; it does not rely on the source `inventory_status` code.

### 5. Compare shelf availability by store

**Ask:** “Which stores have the lowest on-shelf availability percentage, and how many low-stock positions does each have?”

**Expected:** Portland **92.11% / 1**; Seattle **92.55% / 1**; Denver **92.62% / 1**. Boston, New York, and San Francisco each show **100% / 0** in this single inventory snapshot. The ratio is `shelf_available_units / shelf_capacity_units`, aggregated at the selected snapshot grain; it is not a time-series trend.

### 6. Show how the low-stock subtype works

**Ask:** “Use the project's actual DOSI ontology, mapping, and semantic model. Draw two Mermaid diagrams: (1) show `InventoryPosition` and its derived subtype `BelowSafetyStockPosition`, including the rule and the `stocked_at` and `for_product` relationships; (2) show the execution path from the ontology rule through the mapped semantic-model field to both the aggregate metrics and the matching detail rows. Run DOSI `query` for `below_safety_stock_positions` and `inventory_shortfall_units`, then DOSI `select` from `BelowSafetyStockPosition`. Label the grain and snapshot time, include the generated SQL, and compare the count with the returned rows. Do not invent a direct ontology-to-metric mapping if the YAML maps the concept to a dataset field.”

**Expected:** `BelowSafetyStockPosition` extends `InventoryPosition` and is derived when `below_safety_stock` is true. The model calculates that flag from `on_hand_quantity < safety_stock_quantity`. Dosi select should return the **three rows in Q4**, not a manually assembled list. Explain that an inventory position is identified by store, product, and snapshot time.

**Expected relationship diagram:**

```mermaid
flowchart LR
    IP[InventoryPosition] -- stocked_at --> Store[Store]
    IP -- for_product --> Product[Product]
    Low[BelowSafetyStockPosition] -- extends --> IP
    Rule{"below_safety_stock = true<br/>on_hand_quantity &lt; safety_stock_quantity"} -- derives --> Low
```

**Expected query-path diagram:**

```mermaid
flowchart LR
    O["Ontology<br/>BelowSafetyStockPosition extends InventoryPosition<br/>derived_by: below_safety_stock = true"]
    M["Concept mapping<br/>InventoryPosition.below_safety_stock<br/>→ inventory_positions.below_safety_stock"]
    D["Semantic dataset<br/>inventory_positions<br/>on_hand_quantity &lt; safety_stock_quantity"]
    O --> M --> D
    D --> Q["DOSI query<br/>below_safety_stock_positions<br/>inventory_shortfall_units"]
    D --> S["DOSI select<br/>BelowSafetyStockPosition"]
    Q --> SQL["DOSI-generated SQL"]
    S --> SQL
    SQL --> W["DuckDB executes SQL<br/>and returns results"]
    W --> A["Aggregates: 3 positions<br/>35 shortfall units"]
    W --> R["Detail: 3 store–product–snapshot rows"]
```

The mapping connects the **ontology concept property** to the **semantic dataset field**. The metrics are defined in the semantic model and use that field or the same underlying quantities. `select` applies the derived subtype predicate to return rows; `query` aggregates over the inventory snapshot. The diagrams are a visual explanation of those definitions and calls, not a claim that DOSI automatically renders Mermaid or that the ontology itself calculates the 35 units.

### 7. Investigate the late replenishment

**Ask:** “Which replenishment shipments are estimated to arrive more than four hours late? Show the product, origin, destination, scheduled arrival, and estimated arrival.”

**Expected:** One `LateShipment`: **SH-1001**, carrying Vanilla Bean Ice Cream from **Ontario Distribution Center** to **Seattle Market**. Scheduled arrival: **2026-08-28 21:00**; estimated arrival: **2026-08-29 02:00**; estimated delay: **5 hours**. The shipment record and Seattle's low-stock position are related clues for investigation, not proof that the delay caused the shortage.

### 8. Explain the two location roles

**Ask:** “Why can the same locations table answer both ‘where did a shipment originate?’ and ‘where was it delivered?’ Show the named ontology paths and the shipment counts by each role.”

**Expected:** `Shipment.originates_at → DistributionCenter` uses `from_location_id`; `Shipment.delivers_to → Store` uses `to_store_id`. By origin: Ontario **4**, Chicago **2**, New Jersey **2** shipments. By destination: Denver **2**, Seattle **2**, and Boston, New York, Portland, San Francisco **1 each**. In the current DOSI version, request origin and destination name projections separately if one `select` call cannot project both roles.

### 9. Find out-of-range refrigeration readings

**Ask:** “Which stores have refrigeration readings above their units' safe maximum temperature? Count the readings by store and trace the records to their units.”

**Expected:** Seattle **8**, San Francisco **8**, and Denver **8** readings, for **24** above-limit readings in total. Portland, Boston, and New York have **0**. Each store has **578** telemetry readings in the sample; the full dataset has **3,468**. This counts individual readings, not incidents or affected products.

### 10. Inspect one reading and state the evidence limit

**Ask:** “Show a Seattle reading above the safe maximum. Can we conclude that Vanilla Bean Ice Cream was damaged?”

**Expected:** One example is **2026-08-28 18:20**, temperature **−13.70 °C**, against that unit's maximum safe temperature of **−18 °C**. The reading is warmer than the limit. **Do not conclude that the ice cream was damaged**: the sample does not map a specific product or inventory position to a refrigeration unit, nor define exposure duration or spoilage criteria.

### 11. Demonstrate product inheritance

**Ask:** “How do `FrozenProduct` and `PerishableProduct` relate to `Product`, and which sample products belong to each subtype?”

**Expected:** Both are derived subtypes of `Product`, using `storage_class`. Frozen has **three** products: Vanilla Bean Ice Cream, Four Cheese Pizza, and Wild Blueberries. Perishable has **two**: Organic Whole Milk and Garden Salad Kit. The remaining products are still Products; they do not automatically belong to either subtype.

### 12. Trace a product through business concepts

**Ask:** “Trace Vanilla Bean Ice Cream to its supplier, sales, and store-level inventory. Which paths are defined, and what should not be joined into one total?”

**Expected:** Its supplier is **Northstar Frozen Foods**. The ontology has `Product.supplied_by → Supplier`, `Sale.for_product → Product`, and `InventoryPosition.for_product → Product` with `InventoryPosition.stocked_at → Store`. Query sales measures and inventory measures at their own grains. **Do not directly join sale lines to inventory positions and sum both sides**; that can multiply fact rows. The three below-safety-stock positions in Q4 are valid inventory examples for this product.

### 13. Screen Western priority stores across domains

**Ask:** “Which Tier 1 stores in the West have frozen products below safety stock, frozen-only on-shelf availability below 95%, and above-limit refrigeration-unit readings within 60 minutes before the August 28 18:50 UTC inventory snapshot? For each candidate, show the next inbound shipment for that low-stock product and its estimated arrival. Explain whether this establishes a product-level cold-chain exception.”

**Expected:** **Seattle Market** is the sole **screening candidate**: Tier 1 / West; Vanilla Bean Ice Cream **8 on hand vs 20 safety stock**; frozen-only on-shelf availability **77.78%**; **8** recent above-limit readings on unit `RU-SEA-01`; next listed inbound shipment for that product is **SH-1001**, estimated **2026-08-29 02:00 UTC**. Portland is Tier 1 / West with frozen availability **75.51%** and a low-stock frozen item, but **no** recent above-limit unit reading. San Francisco is Tier 1 / West with recent above-limit readings, but frozen availability is **100%** and it has no frozen low-stock position. The sample does **not** identify which product was stored in which refrigeration unit, so the stricter product-level, >20-minute cold-chain exception in [Microsoft's tutorial](https://learn.microsoft.com/en-us/fabric/iq/ontology/tutorial-2-enrich-ontology) remains unverified. The 60-minute “recent” window and 95% shelf target are explicit demo screening choices; 95% comes from the tutorial's metadata, while its final question leaves “recent” unspecified. The report shows the screening path and DOSI-generated SQL.

## Optional wrap-up prompt

> Summarize the board metrics, the three low-stock positions, the late Seattle shipment, and the out-of-range refrigeration readings. Separate verified facts from hypotheses. For every number, name its Dosi metric or detail query and its grain. Tell me what additional data would be required to determine whether a product was exposed to an unsafe temperature.

**Expected wrap-up:** The agent should connect the investigation steps without claiming a causal chain. The missing product-to-unit assignment and exposure evidence are material gaps. It should also avoid “last month” language: sales, inventory, shipments, and telemetry in this sample have different time grains and timestamp assumptions.

## Verification and caveats

- `dosi validate --model dosi --format json` reports **0 issues, 0 compile errors, 0 warnings**.
- The first acceptance numbers are net sales **75,901.99**, cost **39,414.95**, discounts **3,989.52**, and **1,344** sale lines.
- `gross_margin_ratio` and `on_shelf_availability_ratio` are stored as 0–1 ratios; display them as percentages.
- Inventory is a **store–product snapshot**, sales are **sale lines**, shipments are **shipment records**, and telemetry is **five-minute readings**. Keep these grains separate in analysis.
- Sale timestamps from the embedded Power BI sample have no verified timezone; some CSV timestamps were stored as UTC wall-clock values. Do not infer precise cross-source timing or causality from the demo.
- The sample has no customer entities, product-to-refrigeration-unit assignment, spoilage events, or approved inventory valuation period. It cannot answer customer, product-loss, or inventory-turns questions as currently modeled.

The source package is described in the [dataset README](README.md). Its original sample files come from Microsoft's [Fabric Lakeshore Retail ontology tutorial](https://learn.microsoft.com/fabric/iq/ontology/tutorial-0-introduction); the [source license notice](SOURCE_LICENSE.txt) accompanies them.
