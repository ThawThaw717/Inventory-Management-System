import tkinter as tk
from tkinter import ttk


class BaseDialog(tk.Toplevel):
    def __init__(self, parent, title):
        super().__init__(parent)
        self.title(title)
        self.transient(parent)
        self.grab_set()
        self.resizable(False, False)
        self.result = None
        self.frame = ttk.Frame(self, padding=20)
        self.frame.pack(fill="both", expand=True)

    def add_field(self, label, row, value=""):
        ttk.Label(self.frame, text=label).grid(row=row, column=0, sticky="w", pady=7, padx=(0, 15))
        entry = ttk.Entry(self.frame, width=32)
        entry.grid(row=row, column=1, sticky="ew", pady=7)
        entry.insert(0, str(value))
        return entry

    def buttons(self, row, callback):
        area = ttk.Frame(self.frame)
        area.grid(row=row, column=0, columnspan=2, sticky="e", pady=(16, 0))
        ttk.Button(area, text="Cancel", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(area, text="Save", command=callback).pack(side="right")


class ProductDialog(BaseDialog):
    def __init__(self, parent, title, product=None):
        super().__init__(parent, title)
        p = product or {}
        if product:
            fields = [
                ("Name", p.get("name", "")),
                ("Category", p.get("category", "")),
                ("Price", p.get("price", "")),
                ("Reorder Level", p.get("reorder_level", 5)),
            ]
        else:
            fields = [
                ("SKU", ""), ("Name", ""), ("Category", ""),
                ("Price", "0"), ("Opening Quantity", "0"), ("Reorder Level", "5"),
            ]
        self.entries = {}
        for row, (label, value) in enumerate(fields):
            self.entries[label] = self.add_field(label, row, value)
        self.buttons(len(fields), self.save)
        self.bind("<Return>", lambda _e: self.save())

    def save(self):
        values = {key: entry.get().strip() for key, entry in self.entries.items()}
        if any(not value for value in values.values()):
            from tkinter import messagebox
            messagebox.showerror("Missing Information", "Please fill in every field.", parent=self)
            return
        if "SKU" in values:
            self.result = {
                "sku": values["SKU"], "name": values["Name"],
                "category": values["Category"], "price": values["Price"],
                "quantity": values["Opening Quantity"], "reorder": values["Reorder Level"]
            }
        else:
            self.result = {
                "name": values["Name"], "category": values["Category"],
                "price": values["Price"], "reorder": values["Reorder Level"]
            }
        self.destroy()


class StockDialog(BaseDialog):
    def __init__(self, parent, kind):
        super().__init__(parent, f"Stock {kind}")
        self.quantity = self.add_field("Quantity", 0, "1")
        self.note = self.add_field("Note (optional)", 1, "")
        self.buttons(2, self.save)

    def save(self):
        self.result = {"quantity": self.quantity.get().strip(),
                       "note": self.note.get().strip()}
        self.destroy()
