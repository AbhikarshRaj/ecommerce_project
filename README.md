# MarketLane

MarketLane is a Flask and SQLite storefront with a catalog, cart, wishlist, checkout, and an admin dashboard for products, orders, activity logs, and feedback.

## Run locally

Open this folder in VS Code and run these commands in its PowerShell terminal.

```powershell
python -m pip install -r requirements.txt
python run.py
```

- [Storefront](http://127.0.0.1:5000/)
- [Admin dashboard](http://127.0.0.1:5000/admin/)
- [Customer feedback](http://127.0.0.1:5000/admin/feedback)

To set the password for a fresh database, run `python -m flask --app run set-admin-password`.

## Project layout

| Location | Purpose |
| --- | --- |
| `app/` | Flask routes, database setup, templates, and static assets |
| `app/features/orders/` | Checkout, order handling, and the FIFO queue |
| `instance/` | Local SQLite database at `instance/ecommerce.db` and session files |
| `tools/diagnostics/` | Manual database and image checks |
| `tools/catalog/` | Manual catalog validation, image preparation, and import tools |
| `docs/` | Project documentation, including [activity logging](docs/Task6_Readme.md) |
| `archive/` | Earlier milestone installers and rollback copies, hidden in VS Code Explorer |

## Maintenance tools

Run tools as Python modules from the repository root so they can find the app and its local files.

```powershell
python -m tools.diagnostics.inspect_catalog_db
python -m tools.diagnostics.check_product_images
```

Catalog tools look for CSV inputs in the repository root. Image preparation and validation use `marketlane_100_products.csv`. The importer uses `marketlane_100_products_prepared.csv` and updates the SQLite database. The HTTP-based image tools also require `requests`.
