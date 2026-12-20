# Supply Chain & Inventory Dashboard — Power BI

**Supplier OTIF fell from 90.7% to 69.7%. Stockouts lost ₹25.7 Cr of sales while slow models piled up. Which suppliers, which products, and what is it costing?**

An end-to-end Power BI project for **Trivana Home Appliances Pvt Ltd**, a fictional Indian consumer-durables brand. Trivana sources 120 appliance models (ACs, refrigerators, washing machines, water purifiers, kitchen appliances, fans and coolers) from 18 contract manufacturers and importers. It sells them to dealers from 6 regional warehouses: Bhiwandi, Gurugram, Bengaluru, Chennai, Kolkata and Ahmedabad. The data covers two fiscal years (FY2024-25 and FY2025-26, April to March), with values in ₹. The report tracks supplier delivery performance (OTIF), customer fill rate and stockouts, inventory health (days of supply, turns, excess stock) and outbound freight cost.

![Overview page](images/01_executive_summary.jpg)

<p align="center"><img src="images/supply_network.gif" width="520" alt="Animated supply network: suppliers, port, DC hub, regional DC and dealers with moving shipments"><br><sub>The animated supply-network GIF that sits in the report's filter panel (made for this project with <code>scripts/make_gif.py</code>)</sub></p>

---

## 1. Business problem

In FY26 Trivana's sales grew only 3%, although demand for its best-selling models kept rising. Dealers complained about missing ACs and refrigerators in peak season, finance flagged a jump in air-freight bills, and the warehouses were full of slow models. The COO wanted to know:

1. Are our suppliers delivering on time and in full? Which ones are not?
2. How much revenue are we losing to stockouts, and where?
3. Is our inventory in the right products, or are we carrying the wrong stock?
4. Why is freight cost rising faster than sales?

## 2. Key results (FY26 vs FY25)

| KPI | FY25 | FY26 | Change |
|---|---|---|---|
| Net sales | ₹732.28 Cr | ₹754.03 Cr | +3.0% |
| Supplier OTIF (on time and in full) | 90.7% | 69.7% | **−21.0 pts** |
| On-time / In-full | 93.4% / 97.1% | 74.8% / 86.6% | −18.6 / −10.5 pts |
| Avg delay of late PO lines | 4.2 days | 15.0 days | **+10.8 days** |
| Lost sales (stockouts) | ₹0.32 Cr | ₹25.65 Cr | **3.3% of demand** |
| Customer fill rate (units) | 99.98% | 98.35% | −1.6 pts |
| Stockout rate (SKU-warehouse days) | 0.06% | 2.2% | +2.2 pts |
| Inventory (31 March) | ₹65.92 Cr | ₹62.37 Cr | −5.4% |
| Days of supply: A-class / C-class | 39 / 84 | 32 / **125** | A short, C overstocked |
| Excess stock (above 90 days of demand) | ₹1.43 Cr | ₹3.95 Cr | **+176%** |
| Freight % of sales | 2.11% | 2.41% | +0.30 pts |
| Expedited (express cross-ship) freight | ₹0.01 Cr | ₹1.89 Cr | 10.4% of freight |

*OTIF counts a PO line as a success only if it arrived on or before the promised date with at least 98% of the ordered quantity. POs still open after their promised date count as failures. Days of supply = period-end inventory value ÷ (COGS ÷ days in the period).*

## 3. Insights

- **Three suppliers broke the supply chain.** Coolbreeze Electricals (AC importer, Shenzhen: Nhava Sheva port congestion and BIS certification hold-ups from April 2025) fell to **35.8%** OTIF. Arctic Line Industries (refrigerators, Baddi: capacity crunch from June 2025) fell to **43.7%**, and Sudha Appliances (washing machines, Chakan: new-plant ramp-up from August 2025) to **53.3%**. Together they caused **88.5% of all failed PO lines** and hold 69% of PO value. The other 15 suppliers *improved* to **93.5%**.
- **Late deliveries turned into lost sales.** The three suppliers make most of the fast-moving A-class models. Their lines arrived **15–17 days late** on average, while safety stock covered only 10 days. Lost sales reached **₹25.65 Cr**: ACs ₹11.5 Cr (worst in the May–June 2025 season), refrigerators ₹10.2 Cr and washing machines ₹3.9 Cr. **99.9%** of the lost sales were on models from these 3 suppliers.
- **Saving sales got expensive.** Warehouses cross-shipped 3,328 units to each other by air and express road. That cost **₹1.89 Cr** in expedited freight (almost zero in FY25), so freight per unit sold rose from ₹387 to ₹462 and freight went from **2.11% to 2.41%** of sales.
- **At the same time the wrong stock piled up.** Demand for older C-class models fell ~32% in FY26, but replenishment still used FY25 forecasts and 75-day order cover. C-class days of supply rose from **84 to 125**, and excess stock nearly tripled to **₹3.95 Cr**, 96% of it C-class (ceiling and table fans, coolers, entry refrigerators). A-class cover fell from 39 to 32 days.

## 4. Recommendations

| # | Action | Estimated impact |
|---|---|---|
| 1 | Before the April–June 2026 AC season, add 15 days of safety stock for A-class models from the 3 problem suppliers, until their OTIF is back above 90% | ₹14.3 Cr more stock, about **₹2.6 Cr a year** to carry (18%), protecting **₹25.7 Cr** of sales |
| 2 | Move ~40% of the problem suppliers' A-class volume to reliable alternates (Himgiri, Shital, Kaveri, Laundrix, Tejas: 93–95% OTIF) and add OTIF penalty clauses below 90% | Recovering 60% of lost sales ≈ **₹15 Cr revenue / ₹4.4 Cr gross margin** a year |
| 3 | With availability fixed, stop routine express cross-shipping; keep it for A-class only, approved by the planning head | Saves most of the **₹1.89 Cr** expedited freight, bringing freight back to ~2.1% of sales |
| 4 | Re-set C-class forecasts to the FY26 run-rate, cut order cover from 75 to 45 days and clear the excess through dealer schemes | Frees **₹3.95 Cr** of working capital and **~₹0.7 Cr a year** of carrying cost |

Together these protect roughly **₹5–6 Cr a year of margin and cost**, and free ~₹4 Cr of cash tied up in slow stock.

## 5. Dashboard pages

The report uses a dark "control tower" layout. A left panel holds the synced filters (fiscal year, category, region, ABC class) and an animated supply-network GIF. A pill-shaped page navigator sits in the top bar, and every chart filters the page when clicked.

| Page | What it answers |
|---|---|
| **Overview** | KPI tiles (net sales, lost sales, supplier OTIF, fill rate, days of supply, freight % of sales); sparklines for sales, OTIF and express freight; monthly OTIF against last year with lost sales; an OTIF gauge against the 95% target; a purchase-order funnel (due → received → on time → on time & in full); a lost-sales donut by category; key insights |
| **Suppliers** | On-time %, in-full %, average delay, the problem suppliers' share of failures, lead-time slip, open overdue lines; a supplier bubble chart (delay vs OTIF, bubble = PO value); OTIF of the 3 problem suppliers vs the rest by month; a supplier scorecard; PO lines by delay band |
| **Inventory & Freight** | Period-end inventory, turns, C-class days of supply, excess stock, stockout rate, express freight; month-end inventory by ABC class; express freight and freight % of sales against last year; a list of over-stocked models; excess stock by ABC class; recommendations with ₹ impact |

![Suppliers page](images/02_supplier_performance.jpg)
![Inventory & Freight page](images/03_inventory_freight.jpg)

## 6. Data model

The model is a **star schema** with 3 fact tables at different grains and 4 shared dimension tables.

```
                        dim_date
            ┌──────────────┼───────────────┐
            |              |               |
fact_purchase_orders  fact_inventory  fact_shipments
   (PO line)        (SKU × DC × month)  (shipment)
     |  |  |           |  |  |  |          |  ┆ (inactive: destination DC)
     |  |  └───── dim_warehouse ───────────┘
     |  └──────── dim_product
     └─────────── dim_supplier
```

| Table | Rows | Description |
|---|---|---|
| `fact_purchase_orders` | 9,408 | One row per PO line: order, promised and received dates, supplier, model, warehouse, quantity ordered and received, value, on-time / in-full / OTIF flags, delay days, status |
| `fact_inventory` | 17,280 | Monthly snapshot per model and warehouse: opening, receipts, demand, local sales, cross-ship in/out, lost sales, closing stock, stockout days, sales value, COGS, closing and excess value |
| `fact_shipments` | 12,689 | Outbound shipments: date, origin and destination warehouse, mode (road FTL/LTL, rail, air express, express road), regular or expedited, weight, freight cost |
| `dim_product` | 120 | Model, category, ABC class (by revenue), main supplier, price, cost, weight |
| `dim_supplier` | 18 | Supplier, city, state, country, domestic / import, planned lead time, category |
| `dim_warehouse` | 6 | Warehouse, city, state, region |
| `dim_date` | 730 | DAX calendar with fiscal year, fiscal quarter and fiscal month (April–March) |
| `PO Funnel` | 4 | Small DAX table of funnel stages (due → received → on time → on time & in full) that drives the funnel visual |

- Purchase orders join the calendar on the **promised date** (OTIF is measured when a line is due). The order date has an inactive relationship. Shipments have an inactive relationship to the destination warehouse.
- Inventory value, excess stock and days of supply are **semi-additive**: they use the last month in the filter context.
- Delay bands are a calculated column with a hidden sort-order column. The data path is a **Power Query parameter** (`DataFolder`); auto date/time is off and implicit measures are discouraged.

## 7. DAX highlights

There are 78 measures in display folders: Supplier Performance, Sales & Service, Inventory, Freight and Cards.

```DAX
OTIF % = DIVIDE ( [OTIF Lines], [PO Lines] )

Problem Supplier Share of Failures % =
DIVIDE ( CALCULATE ( [Failed Lines], fact_purchase_orders[SupplierID] IN { 1, 3, 6 } ), [Failed Lines] )

Closing Inventory Value =                       -- semi-additive: last month in context
VAR m = MAX ( fact_inventory[MonthStart] )
RETURN CALCULATE ( SUM ( fact_inventory[ClosingValue] ), dim_date[Date] = m )

Days of Supply =
DIVIDE ( [Closing Inventory Value], DIVIDE ( [COGS], COUNTROWS ( dim_date ) ) )

Inventory Turns =
DIVIDE ( [COGS], [Avg Inventory Value] ) * DIVIDE ( 12, DISTINCTCOUNT ( fact_inventory[MonthStart] ) )

Freight % of Sales =                            -- freight is booked per shipment, not per product
DIVIDE ( [Freight Cost], CALCULATE ( [Sales Value], REMOVEFILTERS ( dim_product ) ) )

XS Excess Value =                               -- drives the over-stocked models list
VAR v = [Excess Inventory Value] RETURN IF ( v > 0, v )

PO Funnel Value =                               -- one measure feeds all four funnel stages
VAR s = SELECTEDVALUE ( 'PO Funnel'[Order] )
RETURN SWITCH ( s, 1, [PO Lines], 2, [Received Lines], 3, [On-Time Lines], 4, [OTIF Lines] )
```

The full list is in [`DAX_Measures.md`](DAX_Measures.md). The key figures were checked in DAX query view against an independent pandas calculation and match for both years: OTIF 90.7% / 69.7%, problem suppliers' share of failures 44.9% / 88.5%, net sales ₹732.28 / ₹754.03 Cr, lost sales ₹0.32 / ₹25.65 Cr, days of supply 46.1 / 42.4, C-class days of supply 84.1 / 125.4, excess stock ₹1.43 / ₹3.95 Cr, expedited freight ₹0.01 / ₹1.89 Cr and inventory turns 9.64 / 10.76.

## 8. Tools and techniques

Power BI Desktop · Power Query (M) · DAX · star schema with multiple fact tables at different grains · supply-chain KPIs (OTIF, on-time, in-full, fill rate, stockout rate, lead-time slip, days of supply, inventory turns, excess stock, freight % of sales) · ABC classification · semi-additive snapshot measures · inactive relationships · time intelligence (SAMEPERIODLASTYEAR) · gauge against target, funnel, bubble chart, donuts and sparklines · heatmap and gradient conditional formatting · dark custom theme · animated GIF in an image visual · synced slicers · page navigator · **PBIP / TMDL / PBIR project format** (the model and every visual are text files, so changes can be reviewed in Git) · Python (pandas, NumPy) with a daily inventory simulation to generate the dataset

## 9. Repository structure

```
├── Supply_Chain_Inventory_Dashboard.pbix            # open in Power BI Desktop
├── Supply_Chain_Inventory_Dashboard.pbip            # project file (text-based, Git-friendly)
├── Supply_Chain_Inventory_Dashboard.SemanticModel/  # TMDL: tables, measures, relationships
├── Supply_Chain_Inventory_Dashboard.Report/         # report pages and visuals (PBIR JSON)
├── data/                                            # 6 CSV source tables
├── scripts/generate_data.py                         # reproducible data generator
├── scripts/make_gif.py                              # draws the animated supply-network GIF (Pillow)
├── DAX_Measures.md
└── images/                                          # dashboard screenshots
```

## 10. How to run

1. Clone the repo and open `Supply_Chain_Inventory_Dashboard.pbix` in Power BI Desktop.
2. Go to **Transform data → Manage parameters → DataFolder** and set it to your local `data\` folder path (it must end with `\`).
3. Click **Refresh**.

To regenerate the data: `python scripts/generate_data.py` (needs pandas and NumPy).

> The data is synthetic. `scripts/generate_data.py` (seed 42) runs a day-by-day inventory simulation: seasonal demand per model and warehouse, a reorder-point policy, supplier lead times with late and short deliveries, cross-shipping between warehouses when a model runs out, and outbound freight by mode. The supplier breakdowns in FY26 and the fading C-class demand are built in. Trivana Home Appliances and all suppliers are fictional. The carrying-cost rate (18%) and the ₹ impact estimates rest on stated assumptions and are meant as sizing, not forecasts.

---

**Author:** Rahman · Data Analyst · [LinkedIn](https://linkedin.com/in/rahman17309) · [Portfolio](https://rahman17309.github.io)
