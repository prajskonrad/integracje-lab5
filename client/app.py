import tkinter as tk
from tkinter import messagebox, ttk

from api_client import ApiError, OrdersApiClient

DEFAULT_BASE_URL = "http://localhost:8000"
DEFAULT_API_KEY = "tajny-klucz-123"
STATUSES = ["new", "processing", "shipped", "cancelled"]


class OrdersApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ERP - Klient zamówień")
        self.geometry("760x560")
        self.minsize(680, 520)

        self._build_connection_bar()
        self._build_list_section()
        self._build_create_section()
        self._build_statusbar()

    def _build_connection_bar(self):
        frame = ttk.LabelFrame(self, text="Połączenie")
        frame.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(frame, text="Adres serwera:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.url_var = tk.StringVar(value=DEFAULT_BASE_URL)
        ttk.Entry(frame, textvariable=self.url_var, width=34).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="X-API-KEY:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.key_var = tk.StringVar(value=DEFAULT_API_KEY)
        ttk.Entry(frame, textvariable=self.key_var, width=24).grid(row=0, column=3, padx=5, pady=5)

    def _build_list_section(self):
        frame = ttk.LabelFrame(self, text="Zamówienia")
        frame.pack(fill="both", expand=True, padx=10, pady=5)

        toolbar = ttk.Frame(frame)
        toolbar.pack(fill="x", padx=5, pady=5)
        ttk.Button(toolbar, text="Odśwież listę (GET /orders)", command=self.refresh_orders).pack(side="left")

        ttk.Label(toolbar, text="   ID:").pack(side="left")
        self.detail_id_var = tk.StringVar()
        ttk.Entry(toolbar, textvariable=self.detail_id_var, width=8).pack(side="left", padx=5)
        ttk.Button(toolbar, text="Pokaż szczegóły (GET /orders/{id})", command=self.show_detail).pack(side="left")

        columns = ("id", "customer", "product", "quantity", "status")
        headers = {"id": "ID", "customer": "Klient", "product": "Produkt",
                   "quantity": "Ilość", "status": "Status"}
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
        for col in columns:
            self.tree.heading(col, text=headers[col])
            self.tree.column(col, width=120 if col in ("customer", "product") else 70,
                             anchor="center" if col in ("id", "quantity", "status") else "w")
        self.tree.pack(fill="both", expand=True, padx=5, pady=(0, 5))
        self.tree.bind("<Double-1>", self._on_row_double_click)

    def _build_create_section(self):
        frame = ttk.LabelFrame(self, text="Nowe zamówienie (POST /orders)")
        frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame, text="Klient:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.customer_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.customer_var, width=22).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Produkt:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.product_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.product_var, width=22).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(frame, text="Ilość:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.quantity_var = tk.StringVar(value="1")
        ttk.Entry(frame, textvariable=self.quantity_var, width=22).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Status:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        self.status_var = tk.StringVar(value=STATUSES[0])
        ttk.Combobox(frame, textvariable=self.status_var, values=STATUSES,
                     state="readonly", width=20).grid(row=1, column=3, padx=5, pady=5)

        ttk.Button(frame, text="Dodaj zamówienie", command=self.create_order).grid(
            row=2, column=0, columnspan=4, pady=8)

    def _build_statusbar(self):
        self.status_text = tk.StringVar(value="Gotowy.")
        bar = ttk.Label(self, textvariable=self.status_text, relief="sunken", anchor="w")
        bar.pack(fill="x", side="bottom", ipady=2)

    def _client(self):
        return OrdersApiClient(self.url_var.get().strip(), self.key_var.get().strip())

    def _set_status(self, text):
        self.status_text.set(text)

    def refresh_orders(self):
        try:
            orders = self._client().list_orders()
        except ApiError as exc:
            self._set_status(f"Błąd: {exc}")
            messagebox.showerror("Błąd pobierania listy", str(exc))
            return

        self.tree.delete(*self.tree.get_children())
        for o in orders:
            self.tree.insert("", "end", values=(o.id, o.customer, o.product, o.quantity, o.status))
        self._set_status(f"Pobrano {len(orders)} zamówień.")

    def show_detail(self):
        raw = self.detail_id_var.get().strip()
        if not raw.isdigit():
            messagebox.showwarning("Niepoprawne ID", "Podaj liczbowe ID zamówienia.")
            return
        try:
            order = self._client().get_order(int(raw))
        except ApiError as exc:
            self._set_status(f"Błąd: {exc}")
            messagebox.showerror("Błąd pobierania szczegółów", str(exc))
            return

        messagebox.showinfo(
            f"Zamówienie #{order.id}",
            f"ID: {order.id}\nKlient: {order.customer}\nProdukt: {order.product}\n"
            f"Ilość: {order.quantity}\nStatus: {order.status}",
        )
        self._set_status(f"Pobrano szczegóły zamówienia #{order.id}.")

    def create_order(self):
        customer = self.customer_var.get().strip()
        product = self.product_var.get().strip()
        quantity_raw = self.quantity_var.get().strip()

        if not customer or not product:
            messagebox.showwarning("Brak danych", "Pola Klient i Produkt są wymagane.")
            return
        try:
            quantity = int(quantity_raw)
        except ValueError:
            messagebox.showwarning("Niepoprawna ilość", "Ilość musi być liczbą całkowitą.")
            return
        if quantity <= 0:
            messagebox.showwarning("Niepoprawna ilość", "Ilość musi być większa od 0.")
            return

        try:
            order = self._client().create_order(customer, product, quantity, self.status_var.get())
        except ApiError as exc:
            self._set_status(f"Błąd: {exc}")
            messagebox.showerror("Błąd dodawania", str(exc))
            return

        self._set_status(f"Dodano zamówienie #{order.id}.")
        messagebox.showinfo("Sukces", f"Dodano zamówienie #{order.id}.")
        self.customer_var.set("")
        self.product_var.set("")
        self.quantity_var.set("1")
        self.refresh_orders()

    def _on_row_double_click(self, event):
        selected = self.tree.focus()
        if not selected:
            return
        values = self.tree.item(selected, "values")
        if values:
            self.detail_id_var.set(values[0])
            self.show_detail()


if __name__ == "__main__":
    OrdersApp().mainloop()
