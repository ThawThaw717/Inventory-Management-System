from app.inventory import InventoryService
from app.gui import InventoryApp

if __name__ == "__main__":
    service = InventoryService()
    app = InventoryApp(service)
    app.mainloop()
