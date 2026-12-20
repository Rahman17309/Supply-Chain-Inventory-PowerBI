# DAX Measures — Supply Chain & Inventory Dashboard

78 measures in the `_Measures` table, grouped by display folder.


## Supplier Performance

| Measure | DAX |
|---|---|
| PO Lines | `COUNTROWS ( fact_purchase_orders )` |
| PO Value | `SUM ( fact_purchase_orders[OrderValue] )` |
| OTIF Lines | `CALCULATE ( COUNTROWS ( fact_purchase_orders ), fact_purchase_orders[OTIF] = 1 )` |
| Failed Lines | `[PO Lines] - [OTIF Lines]` |
| OTIF % | `DIVIDE ( [OTIF Lines], [PO Lines] )` |
| OTIF % PY | `CALCULATE ( [OTIF %], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| OTIF Change (pts) | `IF ( NOT ISBLANK ( [OTIF % PY] ), ( [OTIF %] - [OTIF % PY] ) * 100 )` |
| On-Time % | `DIVIDE ( CALCULATE ( COUNTROWS ( fact_purchase_orders ), fact_purchase_orders[OnTime] = 1 ), [PO Lines] )` |
| In-Full % | `DIVIDE ( CALCULATE ( COUNTROWS ( fact_purchase_orders ), fact_purchase_orders[InFull] = 1 ), [PO Lines] )` |
| Qty Fill Rate % | `DIVIDE ( SUM ( fact_purchase_orders[QtyReceived] ), SUM ( fact_purchase_orders[QtyOrdered] ) )` |
| Avg Delay (late lines) | `CALCULATE ( AVERAGE ( fact_purchase_orders[DelayDays] ), fact_purchase_orders[DelayDays] > 0 )` |
| Avg Actual Lead Days | `AVERAGE ( fact_purchase_orders[ActualLeadDays] )` |
| Avg Planned Lead Days | `AVERAGEX ( fact_purchase_orders, RELATED ( dim_supplier[PlannedLeadDays] ) )` |
| Lead Time Slip (days) | `[Avg Actual Lead Days] - [Avg Planned Lead Days]` |
| Open Overdue Lines | `CALCULATE ( COUNTROWS ( fact_purchase_orders ), fact_purchase_orders[Status] = "Open - overdue" )` |
| Received Lines | `CALCULATE ( COUNTROWS ( fact_purchase_orders ), fact_purchase_orders[Status] = "Received" )` |
| On-Time Lines | `CALCULATE ( COUNTROWS ( fact_purchase_orders ), fact_purchase_orders[OnTime] = 1 )` |
| OTIF Target | `0.95` |
| Gauge Min | `0` |
| Gauge Max | `1` |
| PO Funnel Value | `VAR s = SELECTEDVALUE ( 'PO Funnel'[Order] ) RETURN SWITCH ( s, 1, [PO Lines], 2, [Received Lines], 3, [On-Time Lines], 4, [OTIF Lines] )` |
| Problem Supplier OTIF % | `CALCULATE ( [OTIF %], fact_purchase_orders[SupplierID] IN { 1, 3, 6 } )` |
| Other Supplier OTIF % | `CALCULATE ( [OTIF %], NOT fact_purchase_orders[SupplierID] IN { 1, 3, 6 } )` |
| Problem Supplier Share of Failures % | `DIVIDE ( CALCULATE ( [Failed Lines], fact_purchase_orders[SupplierID] IN { 1, 3, 6 } ), [Failed Lines] )` |
| Problem Supplier Share of PO Value % | `DIVIDE ( CALCULATE ( [PO Value], fact_purchase_orders[SupplierID] IN { 1, 3, 6 } ), [PO Value] )` |

## Sales & Service

| Measure | DAX |
|---|---|
| Sales Value | `SUM ( fact_inventory[SalesValue] )` |
| Sales Value PY | `CALCULATE ( [Sales Value], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Sales YoY % | `DIVIDE ( [Sales Value] - [Sales Value PY], [Sales Value PY] )` |
| Demand Units | `SUM ( fact_inventory[DemandUnits] )` |
| Sold Units | `SUM ( fact_inventory[SoldUnits] )` |
| Lost Sales Units | `SUM ( fact_inventory[LostSalesUnits] )` |
| Lost Sales Value | `VAR v = SUM ( fact_inventory[LostSalesValue] ) RETURN IF ( v > 0, v )` |
| Lost Sales Value PY | `CALCULATE ( [Lost Sales Value], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Lost Sales % of Demand | `DIVIDE ( [Lost Sales Value], [Sales Value] + [Lost Sales Value] )` |
| Fill Rate % | `DIVIDE ( [Sold Units], [Demand Units] )` |
| Fill Rate % PY | `CALCULATE ( [Fill Rate %], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Stockout Rate % | `DIVIDE ( SUM ( fact_inventory[StockoutDays] ), COUNTROWS ( fact_inventory ) * 30.42 )` |
| Stockout Rate % PY | `CALCULATE ( [Stockout Rate %], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Cross-Ship Units | `SUM ( fact_inventory[CrossShipInUnits] )` |
| Cross-Ship Share % | `DIVIDE ( [Cross-Ship Units], [Sold Units] )` |
| Lost Sales from Problem Suppliers % | `DIVIDE ( CALCULATE ( [Lost Sales Value], fact_inventory[SupplierID] IN { 1, 3, 6 } ), [Lost Sales Value] )` |

## Inventory

| Measure | DAX |
|---|---|
| COGS | `SUM ( fact_inventory[COGS] )` |
| Closing Inventory Value | `VAR m = MAX ( fact_inventory[MonthStart] ) RETURN CALCULATE ( SUM ( fact_inventory[ClosingValue] ), dim_date[Date] = m )` |
| Closing Inventory Value PY | `CALCULATE ( [Closing Inventory Value], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Avg Inventory Value | `DIVIDE ( SUMX ( fact_inventory, fact_inventory[AvgOnHandUnits] * RELATED ( dim_product[UnitCost] ) ), DISTINCTCOUNT ( fact_inventory[MonthStart] ) )` |
| Inventory Turns | `DIVIDE ( [COGS], [Avg Inventory Value] ) * DIVIDE ( 12, DISTINCTCOUNT ( fact_inventory[MonthStart] ) )` |
| Days of Supply | `DIVIDE ( [Closing Inventory Value], DIVIDE ( [COGS], COUNTROWS ( dim_date ) ) )` |
| Days of Supply PY | `CALCULATE ( [Days of Supply], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Excess Inventory Value | `VAR m = MAX ( fact_inventory[MonthStart] ) RETURN CALCULATE ( SUM ( fact_inventory[ExcessValue] ), dim_date[Date] = m )` |
| Excess Inventory Value PY | `CALCULATE ( [Excess Inventory Value], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Excess Share % | `DIVIDE ( [Excess Inventory Value], [Closing Inventory Value] )` |
| C-Class Days of Supply | `CALCULATE ( [Days of Supply], dim_product[ABCClass] = "C" )` |
| XS Days of Supply | `IF ( [Excess Inventory Value] > 0, [Days of Supply] )` |
| XS Excess Value | `VAR v = [Excess Inventory Value] RETURN IF ( v > 0, v )` |
| XS Closing Units | `IF ( [Excess Inventory Value] > 0, VAR m = MAX ( fact_inventory[MonthStart] ) RETURN CALCULATE ( SUM ( fact_inventory[ClosingUnits] ), dim_date[Date] = m ) )` |

## Freight

| Measure | DAX |
|---|---|
| Freight Cost | `SUM ( fact_shipments[FreightCost] )` |
| Freight Cost PY | `CALCULATE ( [Freight Cost], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Freight % of Sales | `DIVIDE ( [Freight Cost], CALCULATE ( [Sales Value], REMOVEFILTERS ( dim_product ) ) )` |
| Freight % of Sales PY | `CALCULATE ( [Freight % of Sales], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Expedited Freight | `CALCULATE ( [Freight Cost], fact_shipments[ShipmentType] = "Expedited cross-ship" )` |
| Expedited Freight PY | `CALCULATE ( [Expedited Freight], SAMEPERIODLASTYEAR ( dim_date[Date] ) )` |
| Expedited Share % | `DIVIDE ( [Expedited Freight], [Freight Cost] )` |
| Regular Freight | `CALCULATE ( [Freight Cost], fact_shipments[ShipmentType] = "Regular dealer delivery" )` |
| Shipments | `COUNTROWS ( fact_shipments )` |
| Freight per Kg | `DIVIDE ( [Freight Cost], SUM ( fact_shipments[WeightKg] ) )` |
| Freight per Unit Sold | `DIVIDE ( [Freight Cost], CALCULATE ( [Sold Units], REMOVEFILTERS ( dim_product ) ) )` |
| Shipment On-Time % | `AVERAGE ( fact_shipments[DeliveredOnTime] )` |

## Cards

| Measure | DAX |
|---|---|
| Sales Value Cr | `DIVIDE ( [Sales Value], 1e7 )` |
| Lost Sales Value Cr | `DIVIDE ( [Lost Sales Value], 1e7 )` |
| PO Value Cr | `DIVIDE ( [PO Value], 1e7 )` |
| Closing Inventory Value Cr | `DIVIDE ( [Closing Inventory Value], 1e7 )` |
| Excess Inventory Value Cr | `DIVIDE ( [Excess Inventory Value], 1e7 )` |
| Expedited Freight Cr | `DIVIDE ( [Expedited Freight], 1e7 )` |
| Lost Sales Value L | `DIVIDE ( [Lost Sales Value], 1e5 )` |
| Lost Sales Value PY L | `DIVIDE ( [Lost Sales Value PY], 1e5 )` |
| Regular Freight Cr | `DIVIDE ( [Regular Freight], 1e7 )` |
| Expedited Freight L | `DIVIDE ( [Expedited Freight], 1e5 )` |
| Excess Inventory Value L | `DIVIDE ( [Excess Inventory Value], 1e5 )` |

## Calculated columns and tables

| Object | DAX |
|---|---|
| fact_purchase_orders[Delay Band] | `SWITCH ( TRUE (), fact_purchase_orders[Status] = "Open - overdue", "Still open", fact_purchase_orders[DelayDays] <= 0, "On time", fact_purchase_orders[DelayDays] <= 3, "1-3 days late", fact_purchase_orders[DelayDays] <= 7, "4-7 days late", fact_purchase_orders[DelayDays] <= 14, "8-14 days late", "15+ days late" )` |
| 'PO Funnel' (table) | `DATATABLE ( "Stage", STRING, "Order", INTEGER, { { "PO lines due", 1 }, { "Received", 2 }, { "On time", 3 }, { "On time & in full", 4 } } )` |

## Date table

```DAX
dim_date =
ADDCOLUMNS ( CALENDAR ( DATE ( 2024, 4, 1 ), DATE ( 2026, 3, 31 ) ), "Year", YEAR ( [Date] ), "Month No", MONTH ( [Date] ), "Month", FORMAT ( [Date], "MMM" ), "Month-Year", FORMAT ( [Date], "MMM-YY" ), "Fiscal Year", "FY" & ( YEAR ( [Date] ) + IF ( MONTH ( [Date] ) >= 4, 1, 0 ) ), "Fiscal Month No", MOD ( MONTH ( [Date] ) - 4, 12 ) + 1, "Fiscal Quarter", "Q" & ( INT ( MOD ( MONTH ( [Date] ) - 4, 12 ) / 3 ) + 1 ), "FY Quarter", "FY" & RIGHT ( YEAR ( [Date] ) + IF ( MONTH ( [Date] ) >= 4, 1, 0 ), 2 ) & " Q" & ( INT ( MOD ( MONTH ( [Date] ) - 4, 12 ) / 3 ) + 1 ), "FY Quarter Order", ( YEAR ( [Date] ) + IF ( MONTH ( [Date] ) >= 4, 1, 0 ) ) * 10 + INT ( MOD ( MONTH ( [Date] ) - 4, 12 ) / 3 ) + 1, "YearMonth", YEAR ( [Date] ) * 100 + MONTH ( [Date] ) )
```
