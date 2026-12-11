# Job reference · راهنمای اسکریپت‌ها

Run from the repository root. All browser jobs require `RAHKARAN_USERNAME` and `RAHKARAN_PASSWORD`. The first three also require `RAHKARAN_LOGIN_URL`; the others open their own report URL and rely on the authorized deployment's login screen.

| Script | Report URL variable | Replaced table in RowData.db |
|---|---|---|
| SaleScraper.py | SALE_URL | Sale |
| HourlySaleScraper.py | HOURLY_SALE_URL | HourlySale |
| InventoryScraper.py | INVENTORY_URL | Inventory |
| InventoryManagementScraper.py | INVENTORY_MANAGEMENT_URL | InventoryManagement |
| PurchaseScraper.py | PURCHASE_URL | Purchase |
| TransferScraper.py | TRANSFER_URL | Transfer |

`AllRowUpdate.py` runs the sale, inventory, transfer and purchase jobs in sequence. `lahzeie.py` orchestrates hourly sales and reporting; review it before scheduling. `CombinedSale.py`, `FilteredGeneralSale.py` and `CashTypeSale.py` depend on the expected Persian columns in `HourlySale`. `InventoryManagement.py` is a separate transformation that expects a privately provisioned `G&S.db` with `ProductINV`, `WHMapping`, `ProductSale` and `Coding`; the scrapers alone do not create these inputs.

Before automation, check store mappings, filters and Jalali date windows using staging records. Do not run jobs concurrently against the same DB. Retain or purge local downloads according to your organization's policy. No test certifies ERP totals or compatibility with every layout.
