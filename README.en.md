# Rahkaran-DataLens

![Animated map of the sales and inventory reporting pipeline](docs/media/datalens.gif)

[فارسی](README.md) · [4K film](docs/media/datalens.mp4) · [Renderer](tools/render_hero.py) · [MIT license](LICENSE)

**sdaryan edition**, adapted from [hoseinBI/Rahkaran_Data_crowl](https://github.com/hoseinBI/Rahkaran_Data_crowl/tree/f3bb1ac6c39c39dfe7a93c9433f09f5f1100267d). Selenium exports spreadsheets from reports your account is authorized to read. Python then imports the sheets into SQLite and builds Persian sales reports. No upstream databases, reports or credentials ship with this edition.

## Try it offline

From the project root with Python 3.11:

```sh
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The PDF smoke test uses a temporary SQLite database with synthetic sales. No Chrome, tenant or credentials are needed for tests.

## Export a report

Install Chrome and a compatible driver. Use a staging tenant and a read-only ERP account. Set the variables listed in [.env.example](.env.example) in the process environment; the scripts do not automatically read `.env`. For hourly sales, set `RAHKARAN_USERNAME`, `RAHKARAN_PASSWORD`, `RAHKARAN_LOGIN_URL` and `HOURLY_SALE_URL`, then run:

```sh
python HourlySaleScraper.py
python CashTypeSale.py
```

The first command **replaces** `HourlySale` in `RowData.db`; back up local data first. The second writes a PDF for today's sales into `cashtype_reports/`. Each export gets its own folder under `downloads/`. Set `DATALENS_FONT` to a Persian TTF path to override the default font. Keep local databases, screenshots and exports private.

See [jobs and prerequisites](docs/jobs.md) before scheduling. Store mappings, Persian column labels, filters and browser selectors are deployment-specific. Browser flows have not been verified against a live tenant.
