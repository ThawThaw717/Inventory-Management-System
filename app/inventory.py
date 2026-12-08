import json
from pathlib import Path
from datetime import datetime


class InventoryService:
    """Business logic and JSON persistence for the inventory application."""

    def __init__(self, data_file="data/inventory.json"):
        self.path = Path(data_file)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.save({"products": [], "movements": [], "next_id": 1})

    def load(self):
        try:
            with self.path.open("r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError) as exc:
            raise ValueError(f"Could not read inventory data: {exc}") from exc

    def save(self, data):
        temp = self.path.with_suffix(".tmp")
        with temp.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
        temp.replace(self.path)

    @staticmethod
    def text(value, label):
        value = str(value).strip()
        if not value:
            raise ValueError(f"{label} cannot be empty.")
        return value

    @staticmethod
    def integer(value, label, zero=True):
        try:
            number = int(str(value).strip())
        except (TypeError, ValueError):
            raise ValueError(f"{label} must be a whole number.")
        if number < 0 or (not zero and number == 0):
            raise ValueError(f"{label} must be {'zero or greater' if zero else 'greater than zero'}.")
        return number

    @staticmethod
    def price(value):
        try:
            number = round(float(str(value).strip()), 2)
        except (TypeError, ValueError):
            raise ValueError("Price must be a valid number.")
        if number < 0:
            raise ValueError("Price cannot be negative.")
        return number

    @staticmethod
    def now():
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def add_product(self, sku, name, category, price, quantity, reorder=5):
        sku = self.text(sku, "SKU").upper()
        name = self.text(name, "Product name")
        category = self.text(category, "Category")
        price = self.price(price)
        quantity = self.integer(quantity, "Quantity")
        reorder = self.integer(reorder, "Reorder level")
        data = self.load()
        if any(p["sku"].casefold() == sku.casefold() for p in data["products"]):
            raise ValueError("This SKU already exists.")
        product_id = data["next_id"]
        data["next_id"] += 1
        data["products"].append({
            "id": product_id, "sku": sku, "name": name, "category": category,
            "price": price, "quantity": quantity, "reorder_level": reorder,
            "created_at": self.now()
        })
        if quantity:
            data["movements"].append(
                self.movement(product_id, sku, name, "IN", quantity, "Opening stock")
            )
        self.save(data)
        return product_id

    def movement(self, product_id, sku, name, kind, quantity, note):
        return {
            "product_id": product_id, "sku": sku, "name": name,
            "type": kind, "quantity": quantity, "note": note,
            "created_at": self.now()
        }

    def list_products(self):
        return sorted(self.load()["products"], key=lambda p: p["name"].casefold())

    def search_products(self, keyword):
        keyword = str(keyword).strip().casefold()
        return [
            p for p in self.list_products()
            if keyword in p["sku"].casefold()
            or keyword in p["name"].casefold()
            or keyword in p["category"].casefold()
        ]

    def find(self, data, product_id):
        product_id = self.integer(product_id, "Product ID", zero=False)
        for product in data["products"]:
            if product["id"] == product_id:
                return product
        raise ValueError("Product not found.")

    def update_product(self, product_id, name, category, price, reorder):
        data = self.load()
        product = self.find(data, product_id)
        product.update(
            name=self.text(name, "Name"),
            category=self.text(category, "Category"),
            price=self.price(price),
            reorder_level=self.integer(reorder, "Reorder level")
        )
        self.save(data)

    def delete_product(self, product_id):
        data = self.load()
        product = self.find(data, product_id)
        if any(m["product_id"] == product["id"] for m in data["movements"]):
            raise ValueError("This product has stock history and cannot be deleted.")
        data["products"].remove(product)
        self.save(data)

    def change_stock(self, product_id, kind, quantity, note=""):
        data = self.load()
        product = self.find(data, product_id)
        quantity = self.integer(quantity, "Quantity", zero=False)
        kind = str(kind).upper()
        if kind not in ("IN", "OUT"):
            raise ValueError("Stock type must be IN or OUT.")
        if kind == "OUT" and quantity > product["quantity"]:
            raise ValueError(f"Not enough stock. Available quantity: {product['quantity']}.")
        product["quantity"] += quantity if kind == "IN" else -quantity
        data["movements"].append(
            self.movement(product["id"], product["sku"], product["name"],
                          kind, quantity, str(note).strip())
        )
        self.save(data)

    def low_stock(self):
        return [p for p in self.list_products() if p["quantity"] <= p["reorder_level"]]

    def history(self):
        return list(reversed(self.load()["movements"][-100:]))

    def summary(self):
        products = self.list_products()
        return {
            "product_count": len(products),
            "total_units": sum(p["quantity"] for p in products),
            "stock_value": sum(p["price"] * p["quantity"] for p in products),
            "low_stock_count": len(self.low_stock())
        }
