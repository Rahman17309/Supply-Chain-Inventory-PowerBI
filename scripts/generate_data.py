"""
Synthetic data generator - Supply Chain & Inventory Dashboard
Trivana Home Appliances Pvt Ltd (fictional Indian consumer-durables brand)

Period: FY2024-25 and FY2025-26 (1 Apr 2024 - 31 Mar 2026), amounts in Rs.
Trivana sources finished appliances from 18 contract manufacturers / importers
and sells them to dealers from 6 regional warehouses.

Built-in story (what the dashboard should uncover):
  * Supplier OTIF (on-time-in-full) falls sharply in FY26. Three suppliers cause
    most of it: Coolbreeze Electricals (AC importer - port congestion at Nhava
    Sheva + BIS certification hold-ups from Apr 2025), Arctic Line Industries
    (refrigerators, Baddi - capacity crunch from Jun 2025) and Sudha Appliances
    (washing machines, Chakan - new-plant ramp-up from Aug 2025). They supply
    the fast-moving A-class models.
  * Late and short deliveries cause stockouts of A-class SKUs (worst in the
    Apr-Jun 2025 AC season) -> lost sales.
  * To save some of those sales, warehouses cross-ship stock to each other by
    air / express road, so premium freight and freight cost % of sales jump.
  * At the same time slow C-class models are over-stocked: their demand fell
    ~32% in FY26 but replenishment still used FY25 forecasts and 75-day order
    cover -> days of supply and excess inventory climb.

Run: python generate_data.py   (needs pandas, numpy; seed 42)
"""
import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
os.makedirs(OUT, exist_ok=True)

START = pd.Timestamp("2024-04-01")
days = pd.date_range(START, "2026-03-31", freq="D")
ND = len(days)
FY26 = pd.Timestamp("2025-04-01")

# ------------------------------------------------------------------ warehouses
wh = pd.DataFrame([
    (1, "Bhiwandi DC", "Bhiwandi", "Maharashtra", "West", 0.24),
    (2, "Farukhnagar DC", "Gurugram", "Haryana", "North", 0.22),
    (3, "Hoskote DC", "Bengaluru", "Karnataka", "South", 0.17),
    (4, "Sriperumbudur DC", "Chennai", "Tamil Nadu", "South", 0.13),
    (5, "Uluberia DC", "Kolkata", "West Bengal", "East", 0.12),
    (6, "Changodar DC", "Ahmedabad", "Gujarat", "West", 0.12),
], columns=["WarehouseID", "Warehouse", "City", "State", "Region", "w"])
W = len(wh)

# ------------------------------------------------------------------ suppliers
sup = pd.DataFrame([
    (1, "Coolbreeze Electricals", "Shenzhen", "Guangdong", "China", "Import", "Air Conditioners", 42),
    (2, "Himgiri Cooling Systems", "Sri City", "Andhra Pradesh", "India", "Domestic", "Air Conditioners", 16),
    (3, "Arctic Line Industries", "Baddi", "Himachal Pradesh", "India", "Domestic", "Refrigerators", 14),
    (4, "Shital Refrigeration", "Ranjangaon", "Maharashtra", "India", "Domestic", "Refrigerators", 15),
    (5, "Kaveri Cold Tech", "Sanand", "Gujarat", "India", "Domestic", "Refrigerators", 13),
    (6, "Sudha Appliances", "Chakan", "Maharashtra", "India", "Domestic", "Washing Machines", 12),
    (7, "Laundrix Electro", "Neemrana", "Rajasthan", "India", "Domestic", "Washing Machines", 14),
    (8, "Nirmal Aqua Systems", "Noida", "Uttar Pradesh", "India", "Domestic", "Water Purifiers", 10),
    (9, "Jalshakti Filters", "Hosur", "Tamil Nadu", "India", "Domestic", "Water Purifiers", 11),
    (10, "Rasoi Kitchenware", "Rajkot", "Gujarat", "India", "Domestic", "Kitchen Appliances", 9),
    (11, "Annapurna Electricals", "Faridabad", "Haryana", "India", "Domestic", "Kitchen Appliances", 10),
    (12, "Ningbo HomeTech", "Ningbo", "Zhejiang", "China", "Import", "Kitchen Appliances", 38),
    (13, "Pawan Fans & Motors", "Coimbatore", "Tamil Nadu", "India", "Domestic", "Fans & Coolers", 9),
    (14, "Thandak Coolers", "Indore", "Madhya Pradesh", "India", "Domestic", "Fans & Coolers", 10),
    (15, "Vayu Electricals", "Haridwar", "Uttarakhand", "India", "Domestic", "Fans & Coolers", 12),
    (16, "Gangotri Appliances", "Roorkee", "Uttarakhand", "India", "Domestic", "Water Purifiers", 12),
    (17, "Tejas Electrotech", "Hosur", "Tamil Nadu", "India", "Domestic", "Washing Machines", 13),
    (18, "Sagar Coolers", "Ahmedabad", "Gujarat", "India", "Domestic", "Air Conditioners", 15),
], columns=["SupplierID", "Supplier", "City", "State", "Country", "SupplierType", "Category", "PlannedLeadDays"])
BAD = {1: pd.Timestamp("2025-04-01"), 3: pd.Timestamp("2025-06-01"), 6: pd.Timestamp("2025-08-01")}

# ------------------------------------------------------------------ products
cats = {  # n SKUs, price lo-hi, kg, base daily national units (median), season by fiscal month Apr..Mar
    "Air Conditioners": (18, 28000, 52000, 46, 55, [2.3, 2.4, 1.9, 1.1, 0.8, 0.7, 0.6, 0.5, 0.4, 0.45, 0.7, 1.4]),
    "Refrigerators": (20, 16000, 60000, 58, 50, [1.3, 1.35, 1.2, 1.0, 0.95, 1.0, 1.1, 1.0, 0.8, 0.75, 0.75, 0.95]),
    "Washing Machines": (18, 14000, 38000, 40, 45, [0.9, 0.9, 0.95, 1.0, 1.0, 1.15, 1.35, 1.3, 0.95, 0.85, 0.85, 0.9]),
    "Water Purifiers": (16, 8000, 22000, 9, 40, [1.2, 1.25, 1.15, 1.0, 0.95, 0.9, 0.95, 0.9, 0.85, 0.9, 0.9, 1.05]),
    "Kitchen Appliances": (26, 1500, 9000, 4, 70, [0.85, 0.85, 0.9, 0.95, 1.0, 1.1, 1.35, 1.3, 1.0, 0.9, 0.85, 0.9]),
    "Fans & Coolers": (22, 1800, 12000, 8, 80, [2.0, 2.1, 1.5, 0.9, 0.7, 0.6, 0.55, 0.5, 0.45, 0.6, 1.0, 1.6]),
}
NAMES = {
    "Air Conditioners": ["1.0T 3-Star Split AC", "1.5T 3-Star Split AC", "1.5T 5-Star Inverter AC", "2.0T 3-Star Split AC", "1.5T Window AC",
                         "1.0T 5-Star Inverter AC", "2.0T 5-Star Inverter AC", "1.5T Hot & Cold AC", "0.8T Compact AC"],
    "Refrigerators": ["190L Direct Cool", "240L Frost Free", "260L Frost Free", "310L Frost Free", "340L Convertible", "480L Side-by-Side",
                      "560L French Door", "215L Direct Cool 5-Star", "330L Bottom Freezer", "185L Single Door"],
    "Washing Machines": ["6.5kg Semi-Auto", "7kg Top Load", "7.5kg Top Load", "8kg Front Load", "9kg Front Load", "7kg Front Load", "10kg Top Load",
                         "8.5kg Semi-Auto", "9kg Washer Dryer"],
    "Water Purifiers": ["RO+UV 7L", "RO+UV+UF 8L", "UV Wall-Mount", "RO Under-Sink", "Copper RO 10L", "Gravity 15L", "Alkaline RO 9L", "UV+UF 6L"],
    "Kitchen Appliances": ["Mixer Grinder 750W", "Mixer Grinder 500W", "Induction Cooktop", "Electric Kettle 1.5L", "OTG 28L", "Air Fryer 4L",
                           "Juicer Mixer", "Hand Blender", "Sandwich Maker", "Rice Cooker 1.8L", "Chimney 60cm", "Microwave 20L", "Microwave 28L Convection"],
    "Fans & Coolers": ["Ceiling Fan 1200mm", "BLDC Ceiling Fan", "Pedestal Fan", "Wall Fan", "Desert Cooler 70L", "Personal Cooler 20L",
                       "Tower Cooler 40L", "Exhaust Fan", "Table Fan", "Window Cooler 50L", "Tower Fan"],
}
prows = []
sid = 1
for cat, (n, lo, hi, kg, med, season) in cats.items():
    names = NAMES[cat]
    sups = sup[sup.Category == cat].SupplierID.values
    for i in range(n):
        base_name = names[i % len(names)]
        variant = ["", " Pro", " Plus", " Neo"][i // len(names)]
        price = round(rng.uniform(lo, hi) / 100) * 100 - 10
        prows.append(dict(SKU=f"TRV-{sid:04d}", Product=f"{base_name}{variant}", Category=cat,
                          UnitPrice=price, UnitCost=round(price * rng.uniform(0.66, 0.76), 0),
                          WeightKg=round(kg * rng.uniform(0.8, 1.25), 1),
                          base=med * 0.13 * rng.lognormal(0, 0.75), cat_sups=sups))
        sid += 1
prod = pd.DataFrame(prows)
prod["AnnualRev"] = prod.base * 365 * prod.UnitPrice
prod = prod.sort_values("AnnualRev", ascending=False).reset_index(drop=True)
cum = prod.AnnualRev.cumsum() / prod.AnnualRev.sum()
prod["ABCClass"] = np.where(cum <= 0.70, "A", np.where(cum <= 0.90, "B", "C"))
# A-class AC / fridge / washer models are sourced mainly from the big (later troubled) suppliers
sup_choice = []
for _, r in prod.iterrows():
    s = r.cat_sups
    bad = [x for x in s if x in BAD]
    if bad and r.ABCClass == "A" and rng.random() < 0.85:
        sup_choice.append(bad[0])
    elif bad and rng.random() < 0.25:
        sup_choice.append(bad[0])
    else:
        good = [x for x in s if x not in BAD]
        sup_choice.append(int(rng.choice(good)))
prod["SupplierID"] = sup_choice
prod = prod.sort_values("SKU").reset_index(drop=True)
S = len(prod)

# ------------------------------------------------------------------ daily simulation (S x W)
fm = ((days.month.values - 4) % 12)                       # fiscal month index 0..11
season = np.array([cats[c][5] for c in prod.Category])    # S x 12
base = prod.base.values[:, None] * wh.w.values[None, :]   # S x W expected daily units
isC = (prod.ABCClass.values == "C")[:, None]
isA = (prod.ABCClass.values == "A")[:, None]
cls = prod.ABCClass.values
ss_days = np.select([cls == "A", cls == "B"], [10, 12], 20)[:, None]
cover = np.select([cls == "A", cls == "B"], [30, 45], 75)[:, None]
lead = sup.set_index("SupplierID").PlannedLeadDays.reindex(prod.SupplierID).values[:, None]
p_sup = prod.SupplierID.values
p_type = sup.set_index("SupplierID").SupplierType.reindex(p_sup).values
weight = prod.WeightKg.values
price = prod.UnitPrice.values
cost = prod.UnitCost.values


def season_ahead(t, horizon):
    idx = (fm[t] + np.arange(0, max(1, int(horizon // 30) + 1))) % 12
    return season[:, idx].mean(axis=1)[:, None]


def trend(t):
    d = days[t]
    g = 1.0 + 0.10 * (t / 365)                            # 10% underlying growth per year
    tr = np.full((S, 1), g)
    if d >= FY26:
        tr = np.where(isC, g * 0.68, tr)                  # older C-class models fade in FY26
    return tr


plan_horizon = (lead + ss_days + cover / 2)
plan0 = base * season_ahead(0, 60)
on_hand = np.round(plan0 * (lead + ss_days + cover / 2) * np.where(isC, 1.25, 1.0))
arrivals = np.zeros((ND + 200, S, W))
on_order = np.zeros((S, W))
po_rows = []
mon = {k: np.zeros((24, S, W)) for k in ["open", "rcpt", "dem", "local", "xin", "xout", "lost", "close", "sodays", "onhand_sum"]}
ship_daily = []  # (t, origin_w, dest_w, kg, kind)
po_no = 0

for t in range(ND):
    d = days[t]
    mi = (d.year - 2024) * 12 + d.month - 4
    if d.day == 1:
        mon["open"][mi] = on_hand
    # receipts
    rc = arrivals[t]
    on_hand += rc
    on_order -= rc
    mon["rcpt"][mi] += rc
    # demand
    lam = base * season[:, [fm[t]]] * trend(t) * np.where(d.dayofweek == 6, 0.6, 1.0)
    dem = rng.poisson(lam)
    local = np.minimum(on_hand, dem)
    lost = dem - local
    on_hand -= local
    # cross-ship from the best-stocked warehouse (A and B classes)
    xin = np.zeros((S, W)); xout = np.zeros((S, W))
    tot_lost = lost.sum(axis=1)
    rows = np.where((tot_lost > 0) & (cls != "C"))[0]
    if len(rows):
        donor = on_hand[rows].argmax(axis=1)
        avail = np.maximum(on_hand[rows, donor] - (lam[rows, donor] * 12), 0)
        want = np.floor(tot_lost[rows] * 0.55)
        give = np.minimum(want, np.floor(avail))
        for k, s in enumerate(rows):
            if give[k] <= 0:
                continue
            share = lost[s] / tot_lost[s]
            alloc = np.floor(share * give[k])
            alloc[donor[k]] = 0
            g = alloc.sum()
            if g <= 0:
                continue
            xin[s] += alloc
            xout[s, donor[k]] += g
            on_hand[s, donor[k]] -= g
            for wd in np.where(alloc > 0)[0]:
                ship_daily.append((t, donor[k], wd, alloc[wd] * weight[s], "X"))
    lost = lost - xin
    mon["dem"][mi] += dem; mon["local"][mi] += local; mon["xin"][mi] += xin; mon["xout"][mi] += xout
    mon["lost"][mi] += lost
    mon["sodays"][mi] += (on_hand <= 0) & (lam > 0.05)
    mon["onhand_sum"][mi] += on_hand
    # regular outbound kg per warehouse
    kg_w = (local * weight[:, None]).sum(axis=0)
    for w_ in range(W):
        ship_daily.append((t, w_, w_, kg_w[w_], "R"))
    # replenishment: (s, Q) policy on planned (FY25-based for C class) demand
    plan_tr = np.where(isC & (d >= FY26), 1.0 + 0.10 * (t / 365), trend(t))
    plan_d = base * season_ahead(t, lead.max() + 30) * plan_tr
    rop = plan_d * (lead + ss_days)
    pos = on_hand + on_order
    need = pos <= rop
    if need.any():
        si, wi = np.where(need)
        q = np.ceil(plan_d[si, wi] * cover[si, 0] / 5) * 5
        q = np.maximum(q, 5)
        for k in range(len(si)):
            s, w_ = si[k], wi[k]
            sp = p_sup[s]
            bad_now = sp in BAD and d >= BAD[sp]
            L = int(lead[s, 0])
            if bad_now:
                p_late, late = 0.62, 1 + rng.gamma(2.5, 6.5)
                p_full, fill = 0.70, rng.uniform(0.55, 0.92)
            else:
                p_late, late = (0.055 if p_type[s] == "Domestic" else 0.09), 1 + rng.gamma(1.6, 2.0)
                p_full, fill = 0.975, rng.uniform(0.75, 0.97)
            is_late = rng.random() < p_late
            delay = int(round(late)) if is_late else -int(rng.integers(0, 3))
            in_full = rng.random() < p_full
            qr = q[k] if in_full else np.floor(q[k] * fill)
            arr = t + L + delay
            arrivals[arr, s, w_] += qr
            on_order[s, w_] += qr
            po_no += 1
            po_rows.append((f"PO{240000 + po_no}", days[t].date(), (days[t] + pd.Timedelta(days=L)).date(),
                            (START + pd.Timedelta(days=arr)).date(), int(sp), prod.SKU[s], int(wh.WarehouseID[w_]),
                            int(q[k]), int(qr), float(cost[s])))
    if t == ND - 1 or days[t + 1].day == 1:
        mon["close"][mi] = on_hand

# ------------------------------------------------------------------ fact_purchase_orders
po = pd.DataFrame(po_rows, columns=["POLineID", "OrderDate", "PromisedDate", "ReceivedDate", "SupplierID", "SKU", "WarehouseID",
                                    "QtyOrdered", "QtyReceived", "UnitCost"])
po["ReceivedDate"] = pd.to_datetime(po.ReceivedDate)
po.loc[po.ReceivedDate > pd.Timestamp("2026-03-31"), ["ReceivedDate"]] = pd.NaT   # still open at year end
po = po[pd.to_datetime(po.PromisedDate) <= pd.Timestamp("2026-03-31")].reset_index(drop=True)
po["Status"] = np.where(po.ReceivedDate.notna(), "Received", "Open - overdue")
po["DelayDays"] = np.where(po.ReceivedDate.notna(), (po.ReceivedDate - pd.to_datetime(po.PromisedDate)).dt.days, np.nan)
po["ActualLeadDays"] = np.where(po.ReceivedDate.notna(), (po.ReceivedDate - pd.to_datetime(po.OrderDate)).dt.days, np.nan)
po["OnTime"] = np.where(po.ReceivedDate.notna(), (po.DelayDays <= 0), False).astype(int)
po["InFull"] = np.where(po.ReceivedDate.notna(), (po.QtyReceived >= po.QtyOrdered * 0.98), False).astype(int)
po["OTIF"] = po.OnTime * po.InFull
po.loc[po.ReceivedDate.isna(), "QtyReceived"] = 0
po["OrderValue"] = po.QtyOrdered * po.UnitCost
po["ReceivedDate"] = po.ReceivedDate.dt.date

# ------------------------------------------------------------------ fact_inventory (monthly)
months = pd.date_range(START, periods=24, freq="MS")
inv = []
for mi, m in enumerate(months):
    nd = m.days_in_month
    for s in range(S):
        for w_ in range(W):
            dem = mon["dem"][mi, s, w_]
            inv.append((m.date(), prod.SKU[s], int(wh.WarehouseID[w_]), int(mon["open"][mi, s, w_]), int(mon["rcpt"][mi, s, w_]),
                        int(dem), int(mon["local"][mi, s, w_]), int(mon["xin"][mi, s, w_]), int(mon["xout"][mi, s, w_]),
                        int(mon["lost"][mi, s, w_]), int(mon["close"][mi, s, w_]), int(mon["sodays"][mi, s, w_]),
                        round(mon["onhand_sum"][mi, s, w_] / nd, 1)))
inv = pd.DataFrame(inv, columns=["MonthStart", "SKU", "WarehouseID", "OpeningUnits", "ReceiptUnits", "DemandUnits", "LocalSalesUnits",
                                 "CrossShipInUnits", "CrossShipOutUnits", "LostSalesUnits", "ClosingUnits", "StockoutDays", "AvgOnHandUnits"])
pp = prod.set_index("SKU")
inv.insert(3, "SupplierID", inv.SKU.map(pp.SupplierID))
inv["SoldUnits"] = inv.LocalSalesUnits + inv.CrossShipInUnits
inv["SalesValue"] = inv.SoldUnits * inv.SKU.map(pp.UnitPrice)
inv["COGS"] = inv.SoldUnits * inv.SKU.map(pp.UnitCost)
inv["LostSalesValue"] = inv.LostSalesUnits * inv.SKU.map(pp.UnitPrice)
inv["ClosingValue"] = inv.ClosingUnits * inv.SKU.map(pp.UnitCost)
# excess = stock above 90 days of this month's demand rate
dd = inv.DemandUnits / inv.MonthStart.map(lambda x: pd.Timestamp(x).days_in_month)
inv["ExcessUnits"] = np.maximum(inv.ClosingUnits - np.ceil(dd * 90), 0).astype(int)
inv["ExcessValue"] = inv.ExcessUnits * inv.SKU.map(pp.UnitCost)

# ------------------------------------------------------------------ fact_shipments (outbound freight)
RATE = {"Road FTL": 15.5, "Road LTL": 26.0, "Rail": 11.0, "Air Express": 145.0, "Express Road": 52.0}
LOAD = {"Road FTL": 7000, "Road LTL": 900, "Rail": 16000, "Air Express": 220, "Express Road": 1400}
DIST = {(a, b): (1.0 if a == b else 1.0) for a in range(W) for b in range(W)}
far = {("West", "East"), ("East", "West"), ("North", "South"), ("South", "North"), ("North", "East"), ("East", "North"),
       ("South", "East"), ("East", "South"), ("West", "South"), ("South", "West"), ("North", "West"), ("West", "North")}
reg = wh.Region.values
sh = []
agg = {}
for t, o, dw, kg, kind in ship_daily:
    key = (t, o, dw, kind)
    agg[key] = agg.get(key, 0) + kg
sn = 0
for (t, o, dw, kind), kg in sorted(agg.items()):
    if kg <= 0:
        continue
    d = days[t]
    infl = 1.0 if d < FY26 else 1.045  # diesel / rate revision in FY26
    if kind == "R":
        mix = [("Road FTL", 0.56), ("Road LTL", 0.30), ("Rail", 0.14)]
        dist = 1.0
    else:
        mix = [("Air Express", 0.55), ("Express Road", 0.45)]
        dist = 1.6 if (reg[o], reg[dw]) in far else 1.15
    for mode, sh_ in mix:
        mkg = kg * sh_
        n = max(1, int(round(mkg / LOAD[mode] * rng.uniform(0.85, 1.15)))) if mkg >= LOAD[mode] * 0.25 else (1 if rng.random() < mkg / (LOAD[mode] * 0.25) else 0)
        if n == 0:
            continue
        parts = rng.dirichlet(np.ones(n) * 6) * mkg
        for p in parts:
            sn += 1
            fc = p * RATE[mode] * dist * infl * rng.uniform(0.92, 1.08)
            ontime = int(rng.random() < (0.93 if kind == "R" else 0.88))
            sh.append((f"SH{500000 + sn}", d.date(), int(wh.WarehouseID[o]), int(wh.WarehouseID[dw]), mode,
                       "Expedited cross-ship" if kind == "X" else "Regular dealer delivery", round(p, 1), round(fc, 0), ontime))
ship = pd.DataFrame(sh, columns=["ShipmentID", "ShipDate", "OriginWarehouseID", "DestWarehouseID", "Mode", "ShipmentType",
                                 "WeightKg", "FreightCost", "DeliveredOnTime"])

# ------------------------------------------------------------------ write
prod_out = prod[["SKU", "Product", "Category", "ABCClass", "SupplierID", "UnitPrice", "UnitCost", "WeightKg"]]
prod_out.to_csv(os.path.join(OUT, "dim_product.csv"), index=False)
sup.drop(columns=["Category"]).assign(Category=sup.Category).to_csv(os.path.join(OUT, "dim_supplier.csv"), index=False)
wh.drop(columns="w").to_csv(os.path.join(OUT, "dim_warehouse.csv"), index=False)
po.drop(columns=["DelayDays"]).assign(DelayDays=po.DelayDays).to_csv(os.path.join(OUT, "fact_purchase_orders.csv"), index=False)
inv.to_csv(os.path.join(OUT, "fact_inventory.csv"), index=False)
ship.to_csv(os.path.join(OUT, "fact_shipments.csv"), index=False)
print("SKUs", S, "PO lines", len(po), "inventory rows", len(inv), "shipments", len(ship))
