import tkinter as tk
from tkinter import ttk, messagebox
from app.dialogs import ProductDialog, StockDialog


class InventoryApp(tk.Tk):
    def __init__(self, service):
        super().__init__()
        self.service = service
        self.title("Inventory Management System")
        self.geometry("1180x720")
        self.minsize(960, 600)
        self.configure(bg="#f3f5f9")
        self.selected_id = None
        self._style()
        self._build_layout()
        self.show_dashboard()

    def _style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 10),
                        background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background="#e9edf5", foreground="#263247")
        style.map("Treeview", background=[("selected", "#dbeafe")],
                  foreground=[("selected", "#172554")])
        style.configure("TButton", font=("Segoe UI", 10), padding=(10, 7))
        style.configure("TEntry", padding=7)
        style.configure("TCombobox", padding=6)

    def _build_layout(self):
        sidebar = tk.Frame(self, bg="#17243a", width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="INVENTORY", bg="#17243a", fg="white",
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=22, pady=(28, 3))
        tk.Label(sidebar, text="MANAGEMENT SYSTEM", bg="#17243a", fg="#aab8cc",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=23, pady=(0, 28))
        for label, command in [
            ("Dashboard", self.show_dashboard),
            ("Products", self.show_products),
            ("Low Stock", self.show_low_stock),
            ("Stock History", self.show_history),
        ]:
            tk.Button(sidebar, text="   " + label, command=command, anchor="w",
                      bg="#253650", fg="white", activebackground="#344b6d",
                      activeforeground="white", relief="flat", bd=0,
                      font=("Segoe UI", 11), padx=12, pady=12,
                      cursor="hand2").pack(fill="x", padx=12, pady=4)
        tk.Label(sidebar, text="JSON STORAGE  •  OFFLINE", bg="#17243a",
                 fg="#93a4bc", font=("Segoe UI", 8)).pack(side="bottom", pady=18)

        self.content = tk.Frame(self, bg="#f3f5f9")
        self.content.pack(side="left", fill="both", expand=True)
        self.header = tk.Frame(self.content, bg="white", height=68)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        self.page_title = tk.Label(self.header, text="Dashboard", bg="white",
                                   fg="#17243a", font=("Segoe UI", 18, "bold"))
        self.page_title.pack(side="left", padx=28)
        self.body = tk.Frame(self.content, bg="#f3f5f9")
        self.body.pack(fill="both", expand=True, padx=24, pady=22)

    def clear_body(self, title):
        for child in self.body.winfo_children():
            child.destroy()
        self.page_title.config(text=title)

    def card(self, parent, title, value, subtitle):
        frame = tk.Frame(parent, bg="white", highlightbackground="#e5e9f0",
                         highlightthickness=1)
        tk.Label(frame, text=title.upper(), bg="white", fg="#718096",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=18, pady=(16, 5))
        tk.Label(frame, text=value, bg="white", fg="#17243a",
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=18)
        tk.Label(frame, text=subtitle, bg="white", fg="#8491a5",
                 font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(3, 15))
        return frame

    def show_dashboard(self):
        self.clear_body("Dashboard")
        summary = self.service.summary()
        cards = tk.Frame(self.body, bg="#f3f5f9")
        cards.pack(fill="x")
        values = [
            ("Products", str(summary["product_count"]), "Registered products"),
            ("Total Units", f'{summary["total_units"]:,}', "Units in inventory"),
            ("Stock Value", f'{summary["stock_value"]:,.2f}', "Current inventory value"),
            ("Low Stock", str(summary["low_stock_count"]), "Need attention"),
        ]
        for i, item in enumerate(values):
            card = self.card(cards, *item)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            cards.columnconfigure(i, weight=1)
        section = tk.Frame(self.body, bg="white", highlightbackground="#e5e9f0",
                           highlightthickness=1)
        section.pack(fill="both", expand=True, pady=(22, 0))
        tk.Label(section, text="Recent Products", bg="white", fg="#17243a",
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=18, pady=16)
        self._product_tree(section, self.service.list_products()[:8])

    def _product_tree(self, parent, products):
        cols = ("id", "sku", "name", "category", "price", "quantity", "reorder")
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=12)
        headings = {"id":"ID", "sku":"SKU", "name":"Product Name",
                    "category":"Category", "price":"Price",
                    "quantity":"Quantity", "reorder":"Reorder Level"}
        widths = {"id":55, "sku":110, "name":220, "category":150,
                  "price":110, "quantity":100, "reorder":120}
        for col in cols:
            tree.heading(col, text=headings[col])
            tree.column(col, width=widths[col], anchor="center")
        tree.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        tree.tag_configure("low", background="#fff1f0")
        for p in products:
            tag = ("low",) if p["quantity"] <= p["reorder_level"] else ()
            tree.insert("", "end", values=(
                p["id"], p["sku"], p["name"], p["category"],
                f'{p["price"]:.2f}', p["quantity"], p["reorder_level"]
            ), tags=tag)
        return tree

    def show_products(self):
        self.clear_body("Products")
        toolbar = tk.Frame(self.body, bg="#f3f5f9")
        toolbar.pack(fill="x", pady=(0, 14))
        ttk.Button(toolbar, text="+ Add Product", command=self.add_product).pack(side="left")
        ttk.Button(toolbar, text="Update Selected", command=self.update_product).pack(side="left", padx=8)
        ttk.Button(toolbar, text="Delete Selected", command=self.delete_product).pack(side="left")
        ttk.Button(toolbar, text="Stock IN", command=lambda: self.stock_change("IN")).pack(side="left", padx=(18, 4))
        ttk.Button(toolbar, text="Stock OUT", command=lambda: self.stock_change("OUT")).pack(side="left")
        self.search_var = tk.StringVar()
        search = ttk.Entry(toolbar, textvariable=self.search_var, width=28)
        search.pack(side="right", padx=(6, 0))
        search.bind("<KeyRelease>", lambda _e: self.refresh_products())
        ttk.Label(toolbar, text="Search:").pack(side="right")
        panel = tk.Frame(self.body, bg="white", highlightbackground="#e5e9f0",
                         highlightthickness=1)
        panel.pack(fill="both", expand=True)
        self.product_tree = self._product_tree(panel, self.service.list_products())
        self.product_tree.bind("<<TreeviewSelect>>", self._select_product)
        self.product_tree.bind("<Double-1>", lambda _e: self.update_product())

    def _select_product(self, _event=None):
        selected = self.product_tree.selection()
        self.selected_id = int(self.product_tree.item(selected[0], "values")[0]) if selected else None

    def refresh_products(self):
        if not hasattr(self, "product_tree") or not self.product_tree.winfo_exists():
            return
        for item in self.product_tree.get_children():
            self.product_tree.delete(item)
        keyword = self.search_var.get()
        products = self.service.search_products(keyword) if keyword else self.service.list_products()
        for p in products:
            tag = ("low",) if p["quantity"] <= p["reorder_level"] else ()
            self.product_tree.insert("", "end", values=(
                p["id"], p["sku"], p["name"], p["category"],
                f'{p["price"]:.2f}', p["quantity"], p["reorder_level"]
            ), tags=tag)

    def _require_selection(self):
        if not self.selected_id:
            messagebox.showwarning("Select Product", "Please select a product first.")
            return None
        return self.selected_id

    def add_product(self):
        dialog = ProductDialog(self, "Add Product")
        self.wait_window(dialog)
        if dialog.result:
            try:
                self.service.add_product(**dialog.result)
                self.refresh_products()
                messagebox.showinfo("Success", "Product added successfully.")
            except ValueError as exc:
                messagebox.showerror("Input Error", str(exc))

    def update_product(self):
        product_id = self._require_selection()
        if product_id is None:
            return
        product = next(p for p in self.service.list_products() if p["id"] == product_id)
        dialog = ProductDialog(self, "Update Product", product)
        self.wait_window(dialog)
        if dialog.result:
            try:
                self.service.update_product(product_id, **dialog.result)
                self.refresh_products()
                messagebox.showinfo("Success", "Product updated successfully.")
            except ValueError as exc:
                messagebox.showerror("Input Error", str(exc))

    def delete_product(self):
        product_id = self._require_selection()
        if product_id is None:
            return
        if not messagebox.askyesno("Confirm Delete", "Delete the selected product?"):
            return
        try:
            self.service.delete_product(product_id)
            self.selected_id = None
            self.refresh_products()
            messagebox.showinfo("Success", "Product deleted.")
        except ValueError as exc:
            messagebox.showerror("Cannot Delete", str(exc))

    def stock_change(self, kind):
        product_id = self._require_selection()
        if product_id is None:
            return
        dialog = StockDialog(self, kind)
        self.wait_window(dialog)
        if dialog.result:
            try:
                self.service.change_stock(product_id, kind, dialog.result["quantity"],
                                          dialog.result["note"])
                self.refresh_products()
                messagebox.showinfo("Success", f"Stock {kind} completed.")
            except ValueError as exc:
                messagebox.showerror("Stock Error", str(exc))

    def show_low_stock(self):
        self.clear_body("Low Stock Report")
        panel = tk.Frame(self.body, bg="white", highlightbackground="#e5e9f0",
                         highlightthickness=1)
        panel.pack(fill="both", expand=True)
        products = self.service.low_stock()
        tk.Label(panel, text=f"{len(products)} product(s) at or below reorder level",
                 bg="white", fg="#9a3412", font=("Segoe UI", 11, "bold")).pack(
                     anchor="w", padx=18, pady=14)
        self._product_tree(panel, products)

    def show_history(self):
        self.clear_body("Stock Movement History")
        panel = tk.Frame(self.body, bg="white", highlightbackground="#e5e9f0",
                         highlightthickness=1)
        panel.pack(fill="both", expand=True)
        cols = ("date", "sku", "name", "type", "quantity", "note")
        tree = ttk.Treeview(panel, columns=cols, show="headings")
        labels = {"date":"Date", "sku":"SKU", "name":"Product",
                  "type":"Type", "quantity":"Quantity", "note":"Note"}
        widths = {"date":160, "sku":110, "name":200, "type":90, "quantity":100, "note":260}
        for col in cols:
            tree.heading(col, text=labels[col])
            tree.column(col, width=widths[col], anchor="center")
        tree.pack(fill="both", expand=True, padx=16, pady=16)
        for item in self.service.history():
            tree.insert("", "end", values=(
                item["created_at"], item["sku"], item["name"],
                item["type"], item["quantity"], item["note"]
            ))
