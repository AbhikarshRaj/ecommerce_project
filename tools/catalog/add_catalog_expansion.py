"""Add the illustrated MarketLane catalog expansion to an existing database."""

import csv
import sqlite3
from contextlib import closing
from pathlib import Path

from app.database import category_id, subcategory_id


ROOT = Path(__file__).resolve().parents[2]
CATALOG = Path(__file__).with_name("catalog_expansion.csv")
EXISTING_SUBCATEGORIES = {
    "P-0e208ef00c874f27b86f26c94e00cbdd": "T-Shirts",
    "P-70b52fc648b346e6b18be78fe7d32af0": "Trousers",
    "P-9916a2f4fd674f56968108937b01b324": "Ties",
    "P-c545d553661045e7ae9e9dd22012b39e": "Computer Accessories",
    "P-0dbfe16e8f1d41bb89a74412a2ad8091": "Writing Tools",
}


def main():
    with CATALOG.open(encoding="utf-8", newline="") as file:
        products = list(csv.DictReader(file))

    for product in products:
        image = ROOT / "app" / "static" / product["image_path"]
        if not image.is_file():
            raise FileNotFoundError(image)

    database = ROOT / "instance" / "ecommerce.db"
    with closing(sqlite3.connect(database.as_uri() + "?mode=rw", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        with db:
            db.execute("BEGIN IMMEDIATE")
            inserted = 0
            for product in products:
                parent = category_id(db, product["category"])
                subcategory = subcategory_id(db, parent, product["subcategory"])
                result = db.execute(
                    """
                    INSERT INTO products (
                        id, name, category_id, subcategory_id, price_paise, stock,
                        image_path, brand, colour, gender, size, material
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO NOTHING
                    """,
                    (
                        product["id"], product["name"], parent, subcategory,
                        int(product["price_paise"]), int(product["stock"]),
                        product["image_path"], product["brand"] or None,
                        product["colour"], product["gender"], product["size"],
                        product["material"],
                    ),
                )
                inserted += result.rowcount

            for product_id, name in EXISTING_SUBCATEGORIES.items():
                row = db.execute(
                    "SELECT category_id FROM products WHERE id = ? AND subcategory_id IS NULL",
                    (product_id,),
                ).fetchone()
                if row is not None:
                    subcategory = subcategory_id(db, row["category_id"], name)
                    db.execute(
                        "UPDATE products SET subcategory_id = ? WHERE id = ?",
                        (subcategory, product_id),
                    )

            total = db.execute("SELECT COUNT(*) FROM products WHERE is_active = 1").fetchone()[0]
    print(f"Added {inserted} products. Active catalog total: {total}.")


if __name__ == "__main__":
    main()
