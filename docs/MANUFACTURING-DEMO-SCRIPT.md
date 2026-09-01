# AP-200 manufacturing demo — word-for-word script

**Site:** `http://127.0.0.1:8000` · **Company:** Ascra Technologies · **Today on this site:** 1 September 2026  
**Login:** Administrator (so every pane is visible)  
**Length:** about 25 minutes · **Product story:** industrial process pump **AP-200**

Keep this document open. Text in **bold quotes** is what you say. Lines in `[brackets]` are what you do. Do not invent OEE, OTIF, rupee “loss today”, MTBF, or CAPA — those are not in this ERPNext site.

A one-page run-of-show with the same IDs lives beside chat as a canvas if you want a glance sheet while you speak.

---

## Before the client sits down

1. Bench and site are running. Open Desk, confirm company **Ascra Technologies**.
2. Open **Operations** in the sidebar → click **Operations Desk**. Route is `/app/manufacturing-operations`.
3. Confirm the page title **Operations**, the insight line under it (today: machine malfunction), and KPIs roughly: Plan achieved **19.4%**, Overdue **1**, Short of material **2**, Job cards **6**, Downtime **142 min**, Rejection **50%**, Orders due **2**.
4. Do not cancel or amend the seeded documents during the demo.

---

## Act 1 — Open as Operations Head (3 minutes)

**[On Operations Desk. Do not click yet. Gesture at the title and the line under it.]**

**“This is the first screen a production head should see in the morning. Not a list of every work order in the company — a control tower.”**

**“The line under the title is the sharpest issue the system found. Today that is machine malfunction. We will come back to that machine.”**

**[Point at the KPI row, left to right.]**

**“These numbers are not marketing tiles. Each one is counted from live ERPNext documents for Ascra Technologies, for the week 26 August to 1 September.”**

- **Plan achieved 19.4%.** **“This week we planned 31 pumps and booked 6 as produced. That is a hard week — and it is honest, because one large order cannot even start.”**
- **Overdue work orders 1.** **“One order is past its planned end date and still open.”**
- **Work orders short of material 2.** **“Two open orders cannot fully issue stock. The shortage is the same part: the motor.”**
- **Ongoing job cards 6.** **“Job cards are the shop-floor tickets against operations. Six are still open, in process, or on hold.”**
- **Downtime today 142 minutes.** **“Logged stoppage on a workstation, not a guess.”**
- **Rejection rate 50%.** **“One rejected in-process inspection out of two in this week. Small sample, loud signal.”**
- **Orders due in 3 days 2.** **“Two sales orders are due by 3 September and nothing has been delivered yet.”**

**“I am logged in as Administrator so you see production, quality, stock, and sales together. In a live company a Manufacturing Manager would see the factory panes. Sales orders would appear for someone with Selling roles. An operator would mainly see job cards.”**

**“Let me show you the product this factory actually makes, then we will drill the exceptions.”**

---

## Act 2 — The product, the recipe, the plant (4 minutes)

### Item — what you buy, make, and sell

**[Awesome Bar → Item → AP-200.]**

**DocType: Item.** Function: master for anything you stock, buy, sell, or manufacture.

Important fields to point at:

| Field | Why it matters |
|---|---|
| Item Code / Item Name | `AP-200` · AP-200 Industrial Process Pump |
| Item Group | Products (finished). Raw materials sit in Raw Material |
| Is Stock Item | On — inventory and valuation |
| Include Item in Manufacturing | On — allowed on BOM and work orders |
| Default Material Request Type | Manufacture — demand should create production, not a purchase |
| Is Sales Item | On for the pump; off for most raw materials |
| Valuation Rate / Standard Rate | Costing vs selling (₹28,500 valuation, ₹45,000 list) |
| Item Defaults | Company, default warehouse, income and expense accounts, cost center |

**“AP-200 is the finished pump. It is a stock item, it is sold, and it is manufactured — not purchased.”**

**[Open Item AP-MOTOR in a new tab if you can, or search AP-MOTOR.]**

**“AP-MOTOR is the 2HP motor. Stock item, purchased, included in manufacturing. Same pattern for AP-HOUSING, the casting, and AP-SEAL, the seal kit. AP-SCRAP is turnings we recover into the Scrap warehouse.”**

### BOM — the recipe

**[Awesome Bar → BOM → BOM-AP-200-001.]**

**DocType: BOM (Bill of Materials).** Function: the engineering recipe — what goes in, what operations run, what scrap comes out, at what cost.

Important fields:

| Field | On this record |
|---|---|
| Item | AP-200 |
| Quantity | 1 (recipe is per pump) |
| Company | Ascra Technologies |
| Is Active / Is Default | Both on — work orders pick this BOM |
| With Operations | On — submitting a work order will create job cards |
| Routing | AP-200 Standard Route |
| Transfer Material Against | Work Order |
| Inspection Required | Off — we still log quality against job cards without blocking manufacture |
| Items | 1× AP-HOUSING, 1× AP-MOTOR, 1× AP-SEAL from Stores - AT |
| Scrap Items | AP-SCRAP |

**“One pump consumes one housing, one motor, one seal. Operations are not a comment on the BOM — they are a routing: Machine Housing on CNC-01, Fit Motor on PRESS-02, Final Test on PRESS-02.”**

### Plant — where work happens

**[Quick, Awesome Bar.]**

- **Plant Floor** `Main Assembly Floor` — groups machines; warehouse **Work In Progress - AT**.
- **Workstation Type** `CNC Cell`.
- **Workstation** `CNC-01` (Production), `PRESS-02` (Idle / in use via job cards), `CNC-04` (**Problem**).
- **Operation** `Machine Housing`, `Fit Motor`, `Final Test`.
- **Routing** `AP-200 Standard Route` — sequence and minutes.

**Workstation fields to mention:** Workstation Name, Type, Plant Floor, Production Capacity, Warehouse, Status, hour rates (electricity, labour, rent), working hours 08:00–17:00.

**“Status on the workstation is the live state of the machine. Problem and Maintenance are what the control tower treats as floor exceptions. This is not ERPNext Maintenance Schedule — that module is customer after-sales service. Plant stoppages are Downtime Entry plus workstation status.”**

**[Back to Operations Desk.]**

---

## Act 3 — Demand: Sales Order (3 minutes)

**[Click KPI “Orders due in 3 days” or open Sales Order SAL-ORD-2026-00001.]**

**DocType: Sales Order.** Function: confirmed customer demand. Manufacturing does not start from a quotation. A work order can be linked to a sales order line so production is pegged to a delivery date.

Important fields:

| Field | SAL-ORD-2026-00001 | SAL-ORD-2026-00002 |
|---|---|---|
| Customer | Meridian Industrial Pvt Ltd | Harbor Utilities Ltd |
| Customer PO | MI-4508 | HU-8821 |
| Transaction Date | today | 30 Aug 2026 |
| Delivery Date | **2 Sep 2026** (tomorrow) | **3 Sep 2026** |
| Order Type | Sales | Sales |
| Item / Qty / Rate | AP-200 × 10 @ ₹45,000 | AP-200 × 6 @ ₹45,000 |
| Warehouse | Finished Goods - AT | Finished Goods - AT |
| % Delivered | 0 | 0 |
| Grand Total | ₹4,50,000 | ₹2,70,000 |

**“Meridian wants ten pumps tomorrow. Harbor wants six by the day after. Percent delivered is still zero on both. That does not always mean the factory has done nothing — it means we have not posted a Delivery Note. Harbor’s six pumps are already in Finished Goods. Meridian is the one that is genuinely late on the line.”**

**“A Manufacturing User cannot create this document. Sales owns demand. Production consumes it.”**

**[Optional: Customer form — Customer Type Company, Group Commercial, Territory India, GST Category Unregistered, billing address in Maharashtra.]**

---

## Act 4 — Work Orders: the four states of this factory (5 minutes)

**[Operations Desk → Production pane, or Work Order list.]**

**DocType: Work Order.** Function: the production order. It explodes the BOM into required materials, planned operations, and target warehouses. Status is the factory’s contract with planning.

Statuses you will see: **Not Started**, **In Process**, **Completed**. (Also Draft, Submitted, Stopped, Closed, Cancelled — we are not using those today.)

Important fields on every work order: Production Item, BOM, Qty, Company, Source / WIP / FG / Scrap warehouses, Sales Order (optional), Planned Start / Planned End, Required Items (qty required vs transferred vs available), Operations (completed qty per operation).

### The healthy close — Harbor

**[Open MFG-WO-2026-00001.]**

**“Work order 00001. Six pumps for Harbor. Status Completed. Produced qty 6 of 6. This is what ‘done’ looks like: materials were transferred from Stores to WIP, job cards were completed for each operation, then a Stock Entry with purpose Manufacture put six AP-200 into Finished Goods and booked scrap.”**

### The overdue customer order — Meridian

**[Open MFG-WO-2026-00002. Or click “Overdue by 2 days” on the desk.]**

**“Work order 00002. Ten pumps for Meridian. Status In Process. Produced 4 of 10. Planned end date is 30 August — two days ago. This is the overdue tile. Four are made; six are not. And it is also short of motors for the remaining six, because we only have three motors left in Stores.”**

### The order that cannot start

**[Open MFG-WO-2026-00003. Or click “Cannot start — 17 short on AP-MOTOR”.]**

**“Work order 00003. Twenty pumps, not linked to a sales order — think of it as a stock-build. Status Not Started. Produced zero. Required motors: 20. Available in Stores: 3. Shortage 17. The floor should not pretend this is running.”**

### The live run

**[Open MFG-WO-2026-00004.]**

**“Work order 00004. Five pumps, in process, produced zero. Materials have been transferred to WIP — you will see five of each raw material sitting in Work In Progress. Job cards are open. This is the batch on the machines right now.”**

**“Notice the warehouses. Raw material starts in Stores - AT. Transfer for manufacture moves it to Work In Progress - AT. Manufacture puts the pump in Finished Goods - AT and scrap in Scrap - AT. That is perpetual inventory. Accounts will follow those movements.”**

---

## Act 5 — Materials, purchase, and why the motor is the bottleneck (3 minutes)

**[Operations Desk → Material readiness, or Stock → Stock Balance filtered to AP-MOTOR.]**

**Current bins (approximate):**

| Item | Warehouse | Qty |
|---|---|---|
| AP-MOTOR | Stores - AT | **3** |
| AP-MOTOR | Work In Progress - AT | 5 |
| AP-HOUSING / AP-SEAL | Stores - AT | 65 each |
| AP-200 | Finished Goods - AT | **10** (6 Harbor + 4 Meridian) |
| AP-SCRAP | Scrap - AT | 2 |

**DocType: Stock Entry.** Function: the only document that actually moves qty and value. For manufacturing you will use:

| Purpose | Meaning |
|---|---|
| Material Receipt | Opening / purchased stock into Stores |
| Material Transfer for Manufacture | Stores → WIP against a work order |
| Manufacture | WIP consumed, FG and scrap received |

**[Awesome Bar → Purchase Order → PUR-ORD-2026-00001.]**

**DocType: Purchase Order.** Function: commitment to a supplier. Does not put stock in until Purchase Receipt.

| Field | Value |
|---|---|
| Supplier | Volt Motor Works |
| Item | AP-MOTOR × 25 @ ₹9,800 |
| Schedule Date | 5 Sep 2026 |
| Status | To Receive and Bill |
| Grand Total | ₹2,45,000 |
| Warehouse | Stores - AT |

**“Twenty-five motors are already on order. They are not in the bin yet. The control tower is correct to say we are short today. Material Request MAT-MR-2026-00001 is the internal signal that purchasing used. That is the loop: work order sees shortage → material request or purchase order → receipt → then the twenty-qty work order can start.”**

**DocType: Material Request.** Type Purchase, company Ascra Technologies, item AP-MOTOR, target Stores.

**DocType: Supplier** Volt Motor Works (and Deccan Castings for housings if they ask). Conventional fields: supplier group, type Company, country India, billing address.

---

## Act 6 — Shop floor: Job Card, workstation, downtime (4 minutes)

**[Operations Desk → Shop floor, or click “Job card on hold”.]**

**DocType: Job Card.** Function: one operation on one work order, for a quantity, at a workstation. This is what an operator actually starts and stops.

Statuses here: **Open**, **Work In Progress**, **On Hold**, **Completed**.

Important fields: Work Order, Operation, Workstation, For Quantity, Total Completed Qty, Time Logs (Employee, From Time, To Time, Completed Qty), Status.

Live tickets against **MFG-WO-2026-00004** (qty 5):

| Job Card | Operation | Workstation | Status |
|---|---|---|---|
| PO-JOB00010 | Machine Housing | CNC-01 | Work In Progress |
| PO-JOB00011 | Fit Motor | PRESS-02 | **On Hold** |
| PO-JOB00012 | Final Test | PRESS-02 | Work In Progress |

**“Rajesh Kulkarni, employee HR-EMP-00001, Machine Operator, is the name on the time logs. Fit Motor is on hold — that is the yellow action on the desk. We do not have to guess which operation is stuck.”**

**[Open Workstation CNC-04.]**

**“CNC-04 is not producing. Status is Problem. That is why the desk says workstation problem on the Main Assembly Floor.”**

**[Open Downtime Entry DT-00001.]**

**DocType: Downtime Entry.** Function: timed machine stoppage. It is not a work order and not a maintenance visit to a customer.

| Field | Value |
|---|---|
| Workstation | CNC-04 |
| Operator | Rajesh Kulkarni |
| From / To | today 08:10 → 10:32 |
| Downtime | 142 minutes |
| Stop Reason | Machine malfunction |
| Remarks | Spindle overheat; maintenance called |

**“One hundred forty-two minutes is the downtime KPI. The reason code is a fixed list — malfunction, electricity, operator error, and so on — so you can chart stoppages without a spreadsheet.”**

**[If they ask for Plant Floor visual: Go to → Plant Floor.]**

---

## Act 7 — Quality (2 minutes)

**[Operations Desk → Quality, or Quality Inspection MAT-QA-2026-00001.]**

**DocType: Quality Inspection.** Function: accept or reject a sample against Incoming, Outgoing, or **In Process** work. In Process can reference a Job Card.

Important fields: Naming Series, Report Date, Inspection Type, Reference Type / Name, Item Code, Sample Size, Inspected By, Status (Accepted / Rejected), Remarks. Company is set so the desk can filter.

| Name | Status | Date | Against |
|---|---|---|---|
| MAT-QA-2026-00001 | **Rejected** | 1 Sep 2026 | Job Card PO-JOB00012 (Final Test) |
| MAT-QA-2026-00002 | Accepted | 31 Aug 2026 | Job Card PO-JOB00011 |

**“Rejected: seal face scored, leak at 6 bar, hold the batch. That is a quality manager’s decision, logged on the job card that was testing the pump. We did not turn on ‘inspection required’ on the BOM, because that setting can block the manufacture stock entry until a QI exists. For this plant we inspect in process and still let the warehouse post.”**

**“Priya Menon, HR-EMP-00002, is the Quality Inspector on the employee master. Inspected By on the QI is the user who signed it.”**

---

## Act 8 — Stock value and accounts (3 minutes)

**[Stock workspace → Stock Ledger, or Chart of Accounts. Open one Manufacture Stock Entry from MFG-WO-2026-00001 via the work order’s Connections.]**

**“Because perpetual inventory is on for this company, every manufacture entry writes general ledger: Stock In Hand moves between warehouses, and Cost of Goods Sold is used when you sell. You do not maintain a separate ‘production accounts’ book.”**

Point at, do not lecture:

- **Company** Ascra Technologies · currency INR · FY 2026–2027 (1 Apr 2026 – 31 Mar 2027).
- **Warehouses** with account **Stock In Hand - AT**: Stores, WIP, Finished Goods, Scrap.
- **Cost Center** Main - AT on item defaults.
- **Item Price**: Standard Selling ₹45,000 for AP-200; Standard Buying for the three raw materials.
- **Project** AP-200 Pump Line — work orders and sales orders can carry it for reporting.

**“Harbor’s six pumps are already valued in Finished Goods. The sales order is still undelivered, so revenue is not booked. The next commercial documents would be Delivery Note and Sales Invoice. I am not posting those in this walkthrough so you can still see delivery risk on the desk.”**

If they want the purchase side: **Purchase Invoice** after **Purchase Receipt** of PUR-ORD-2026-00001 would credit the supplier and debit stock.

---

## Act 9 — Close and what we are not claiming (2 minutes)

**[Return to Operations Desk. Pause.]**

**“So the morning picture is this. CNC-04 is down 142 minutes. Meridian’s order is two days late and still short of motors. A twenty-pump build cannot start. Fit Motor on the live batch is on hold. Quality rejected a final test this morning. Harbor is physically ready to ship and commercially not shipped. All of that is the same set of documents — Item, BOM, Sales Order, Work Order, Job Card, Stock Entry, Quality Inspection, Downtime Entry, Purchase Order.”**

**“What this site is not doing today: overall equipment effectiveness, on-time-in-full as a branded KPI, mean time between failures, CAPA, or a rupee ‘loss today’ number. Those need extra design. What you have is native ERPNext manufacturing, stock, and accounts, with a role-aware desk on top so a head of operations does not have to open ten lists to find the exception.”**

**“If we go live, the first process we would lock with you is: sales order to production plan to work order, material transfer, job cards, manufacture, quality, then delivery note. The documents are already here.”**

Stop. Take questions.

---

## If they ask you to click further

**Production Plan** — planning document that can create work orders from sales orders or material requests. We created work orders directly so the desk already has exceptions. Demo creating one only if they insist; do not submit a plan that duplicates qty.

**Delivery Note** — would clear Harbor’s 0% delivered. Do not submit unless they ask to see the KPI disappear.

**Visual Plant Floor** — workstation tiles for Main Assembly Floor.

**Roles:** Manufacturing Manager, Manufacturing User, Operator (plant floor / job cards), Quality Manager, Stock User, Sales User. Operator without job-card permission sees almost nothing useful — be honest.

---

## Seeded ID cheat sheet

| What | ID |
|---|---|
| Finished item | AP-200 |
| BOM | BOM-AP-200-001 |
| Routing | AP-200 Standard Route |
| Sales orders | SAL-ORD-2026-00001 (Meridian), SAL-ORD-2026-00002 (Harbor) |
| Work orders | MFG-WO-2026-00001 Completed · 00002 overdue · 00003 short · 00004 running |
| Job cards (live) | PO-JOB00010, PO-JOB00011 (on hold), PO-JOB00012 |
| Quality | MAT-QA-2026-00001 Rejected, MAT-QA-2026-00002 Accepted |
| Purchase order | PUR-ORD-2026-00001 |
| Material request | MAT-MR-2026-00001 |
| Downtime | DT-00001 |
| Employees | HR-EMP-00001 Rajesh Kulkarni, HR-EMP-00002 Priya Menon |
| Workstations | CNC-01, CNC-04 (Problem), PRESS-02 |

Re-seed if needed (idempotent):

```bash
bench --site astro.com execute ascra_theme.setup.seed_manufacturing_demo.execute
```
