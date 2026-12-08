import tempfile
import unittest
from pathlib import Path
from app.inventory import InventoryService


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.service = InventoryService(Path(self.temp.name) / "inventory.json")

    def tearDown(self):
        self.temp.cleanup()

    def test_add_product(self):
        self.service.add_product("A1", "Mouse", "Accessory", "10", "4")
        self.assertEqual(len(self.service.list_products()), 1)

    def test_prevent_negative_stock(self):
        product_id = self.service.add_product("B1", "Keyboard", "Accessory", "20", "2")
        with self.assertRaises(ValueError):
            self.service.change_stock(product_id, "OUT", "3")

    def test_stock_in_and_out(self):
        product_id = self.service.add_product("C1", "Cable", "Accessory", "2", "5")
        self.service.change_stock(product_id, "OUT", "2")
        self.assertEqual(self.service.list_products()[0]["quantity"], 3)


if __name__ == "__main__":
    unittest.main()
