import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta
import os

COLOR_MAIN = "#FFFFFF"
COLOR_SECONDARY = "#D2F6E7"
COLOR_ACCENT = "#70B2AF"
COLOR_LOW_STOCK = "#FF8080"
FONT_NAME = "Calibri"
FONT_BOLD = (FONT_NAME, 10, "bold")
FONT_NORMAL = (FONT_NAME, 10)
FONT_LARGE_BOLD = (FONT_NAME, 12, "bold")
FONT_HEADER = (FONT_NAME, 18, "bold")


class Database:
    def __init__(self):
        self.config = {"host": "localhost", "database": "technosphere_db",
                       "user": "root", "password": ""}
        self.connection = None
        self.connect()

    def connect(self):
        try:
            self.connection = mysql.connector.connect(**self.config)
            if self.connection.is_connected():
                print(f"Connected to MySQL: {self.config['database']} on {self.config['host']}")
        except Error as e:
            print(f"DB Connection Error: {e}")
            messagebox.showerror("Ошибка БД",
                                 f"Не удалось подключиться к базе данных:\n{e}\n\n"
                                 "Проверьте настройки подключения.")

    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("MySQL connection closed")

    def _execute_query(self, query, params=None, fetch_mode=None):
        if not self.connection or not self.connection.is_connected():
            self.connect()
        if not self.connection or not self.connection.is_connected():
            return None
        cursor = self.connection.cursor(dictionary=True if fetch_mode in ('one', 'all') else None)
        result = None
        try:
            cursor.execute(query, params or ())
            if fetch_mode == 'one':
                result = cursor.fetchone()
            elif fetch_mode == 'all':
                result = cursor.fetchall()
            else:
                self.connection.commit()
                result = cursor.lastrowid
        except Error as e:
            print(f"DB Query Error: {e}\nQuery: {query}\nParams: {params}")
            self.connection.rollback()
            messagebox.showerror("Ошибка запроса",
                                 f"Произошла ошибка при выполнении операции:\n{e}")
            return None
        finally:
            cursor.close()
        return result

    def fetch_one(self, query, params=None):
        return self._execute_query(query, params, fetch_mode='one')

    def fetch_all(self, query, params=None):
        return self._execute_query(query, params, fetch_mode='all')

    def execute(self, query, params=None):
        return self._execute_query(query, params, fetch_mode='execute')


class ShopApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ТехноСфера")
        self.root.geometry("1000x700")
        self.root.minsize(900, 600)

        self.color_main, self.color_secondary, self.color_accent = COLOR_MAIN, COLOR_SECONDARY, COLOR_ACCENT
        self.color_low_stock = COLOR_LOW_STOCK
        self.font_name = FONT_NAME

        self.db = Database()
        self.current_user = None
        self.cart = []
        self.guest_mode = False

        self.show_login_window()

    def clear_window(self):
        for w in self.root.winfo_children():
            w.destroy()

    def show_login_window(self):
        self.clear_window()
        self.cart = []
        self.guest_mode = False
        self.current_user = None
        self.root.geometry("400x400")
        self.root.title("ТехноСфера — Вход")
        self.root.configure(bg=self.color_main)

        frame = tk.Frame(self.root, bg=self.color_main, relief="solid", bd=1)
        frame.place(relx=0.5, rely=0.5, anchor="center", width=300, height=320)

        tk.Label(frame, text="Вход в систему", font=(self.font_name, 18, "bold"),
                 bg=self.color_main).pack(pady=20)
        tk.Label(frame, text="Введите логин:", font=(self.font_name, 10),
                 bg=self.color_main).pack(anchor="w", padx=20)

        self.entry_login = tk.Entry(frame, font=(self.font_name, 12), width=25)
        self.entry_login.pack(pady=5)

        tk.Button(frame, text="Войти", font=(self.font_name, 12, "bold"),
                  bg=self.color_accent, fg="white", command=self.login).pack(pady=10)
        tk.Button(frame, text="Просмотр каталога (без входа)",
                  font=(self.font_name, 10), bg="#CCCCCC", fg="#333333",
                  command=self.show_guest_catalog).pack(pady=10)

        self.entry_login.bind("<Return>", lambda e: self.login())
        self.entry_login.focus()

    def show_guest_catalog(self):
        self.current_user = None
        self.show_catalog_window(guest_mode=True)

    def login(self):
        login = self.entry_login.get().strip()
        if not login:
            messagebox.showwarning("Внимание", "Поле логина не может быть пустым.")
            return
        user = self.db.fetch_one("SELECT * FROM users WHERE login = %s", (login,))
        if user:
            self.current_user = user
            self.show_catalog_window()
        else:
            messagebox.showerror("Ошибка авторизации",
                                 f"Пользователь «{login}» не найден.")
            self.entry_login.delete(0, tk.END)
            self.entry_login.focus()

    def create_header(self, title, show_back=False, show_orders=False):
        header = tk.Frame(self.root, bg=self.color_secondary, height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        if show_back:
            tk.Button(header, text="← Назад", font=FONT_NORMAL,
                      bg=self.color_accent, fg="white",
                      command=self.show_catalog_window).pack(side=tk.LEFT, padx=10, pady=25)

        tk.Label(header, text=title, font=FONT_HEADER,
                 bg=self.color_secondary, fg="#333333").pack(side=tk.LEFT, padx=20, pady=25)

        if self.current_user:
            fio = " ".join(p for p in [self.current_user.get('last_name'),
                                       self.current_user.get('first_name'),
                                       self.current_user.get('middle_name')] if p)
            role = self.current_user.get('role', 'user')
            tk.Label(header, text=f"Вы вошли как: {fio} ({role.capitalize()})",
                     font=FONT_NORMAL, bg=self.color_secondary,
                     fg=self.color_accent).pack(side=tk.RIGHT, padx=(0, 15), pady=25)

            is_mgr = role in ("admin", "manager")
            if show_orders and is_mgr:
                tk.Button(header, text="Заказы", font=FONT_NORMAL,
                          bg=self.color_accent, fg="white",
                          command=self.show_orders_window).pack(side=tk.RIGHT, padx=10, pady=25)
            tk.Button(header, text="Выход", font=FONT_NORMAL,
                      bg=self.color_accent, fg="white",
                      command=self.show_login_window).pack(side=tk.RIGHT, padx=10, pady=25)
        else:
            tk.Button(header, text="Войти", font=FONT_NORMAL,
                      bg=self.color_accent, fg="white",
                      command=self.show_login_window).pack(side=tk.RIGHT, padx=10, pady=25)

    def calculate_discount(self, product_id, base_price):
        today = datetime.now()
        first_cur = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        last_prev = first_cur - timedelta(days=1)
        first_prev = last_prev.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        q = """SELECT COUNT(oi.id) as cnt FROM orders o
             JOIN order_items oi ON o.id = oi.order_id
             WHERE oi.product_model_id = %s
             AND o.order_date >= %s AND o.order_date < %s"""
        r = self.db.fetch_one(q, (product_id, first_prev, first_cur))
        return float(base_price) * 0.75 if (r and r["cnt"] == 0) else float(base_price)

    def show_catalog_window(self, guest_mode=False):
        self.clear_window()
        self.guest_mode = guest_mode
        self.root.geometry("1000x700")
        self.root.title("ТехноСфера — Каталог товаров")
        self.root.configure(bg=self.color_main)

        self.create_header("Каталог товаров", show_back=False,
                           show_orders=not guest_mode)

        if not guest_mode:
            ff = tk.Frame(self.root, bg=self.color_main)
            ff.pack(fill=tk.X, padx=20, pady=10)

            tk.Label(ff, text="Поиск:", font=FONT_NORMAL, bg=self.color_main).pack(side=tk.LEFT, padx=(0, 5))
            self.search_var = tk.StringVar()
            se = tk.Entry(ff, textvariable=self.search_var, font=FONT_NORMAL, width=30)
            se.pack(side=tk.LEFT, padx=5)
            se.bind("<KeyRelease>", lambda e: self.refresh_catalog())

            tk.Label(ff, text="Категория:", font=FONT_NORMAL, bg=self.color_main).pack(side=tk.LEFT, padx=(20, 5))
            self.category_var = tk.StringVar()
            self.category_combo = ttk.Combobox(ff, textvariable=self.category_var, state="readonly", width=20, font=FONT_NORMAL)
            self.category_combo.pack(side=tk.LEFT, padx=5)
            self.category_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_catalog())

            tk.Label(ff, text="Сортировка:", font=FONT_NORMAL, bg=self.color_main).pack(side=tk.LEFT, padx=(20, 5))
            self.sort_var = tk.StringVar()
            self.sort_combo = ttk.Combobox(ff, textvariable=self.sort_var,
                                           values=["Без сортировки", "По цене (возрастание)", "По цене (убывание)"],
                                           state="readonly", width=22, font=FONT_NORMAL)
            self.sort_combo.pack(side=tk.LEFT, padx=5)
            self.sort_combo.set("Без сортировки")
            self.sort_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_catalog())

            self.cart_btn = tk.Button(ff, text=f"Корзина ({len(self.cart)})",
                                      font=(self.font_name, 10, "bold"),
                                      bg=self.color_accent, fg="white",
                                      command=self.show_cart_window)
            self.cart_btn.pack(side=tk.RIGHT, padx=10)
        else:
            info = tk.Frame(self.root, bg=self.color_secondary)
            info.pack(fill=tk.X, padx=20, pady=10)
            tk.Label(info, text="Режим просмотра. Для заказа войдите в систему.",
                     font=(self.font_name, 11), bg=self.color_secondary, fg="#333333").pack(pady=10)

        cf = tk.Frame(self.root, bg=self.color_main)
        cf.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.canvas = tk.Canvas(cf, bg=self.color_main, highlightthickness=0)
        sb = ttk.Scrollbar(cf, orient="vertical", command=self.canvas.yview)
        self.scroll_frame = tk.Frame(self.canvas, bg=self.color_main)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=sb.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.scroll_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        if not guest_mode:
            self._load_categories()
        self.refresh_catalog()

    def _on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _load_categories(self):
        cats = self.db.fetch_all("SELECT name FROM categories ORDER BY name")
        vals = ["Все категории"] + [c["name"] for c in cats]
        self.category_combo["values"] = vals
        self.category_combo.set("Все категории")

    def refresh_catalog(self):
        for w in self.scroll_frame.winfo_children():
            w.destroy()

        search = self.search_var.get().strip() if hasattr(self, "search_var") else ""
        category = self.category_var.get() if hasattr(self, "category_var") else "Все категории"
        sort = self.sort_var.get() if hasattr(self, "sort_var") else "Без сортировки"

        q = """SELECT pm.*, c.name AS category_name,
             COALESCE(SUM(s.quantity), 0) AS total_qty
             FROM product_model pm
             JOIN categories c ON pm.category_id = c.id
             LEFT JOIN stock_items s ON pm.id = s.product_model_id
             WHERE 1=1"""
        conds, params = [], {}

        if search:
            conds.append("(pm.name LIKE %(search)s OR pm.description LIKE %(search)s OR pm.production LIKE %(search)s)")
            params["search"] = f"%{search}%"
        if category and category != "Все категории":
            conds.append("c.name = %(category)s")
            params["category"] = category

        role = (self.current_user.get("role") if self.current_user else None) or ""
        if role not in ("admin", "manager"):
            conds.append("COALESCE(s.quantity, 0) > 0")

        if conds:
            q += " AND " + " AND ".join(conds)
        q += " GROUP BY pm.id "

        if sort == "По цене (возрастание)":
            q += " ORDER BY pm.price ASC"
        elif sort == "По цене (убывание)":
            q += " ORDER BY pm.price DESC"
        else:
            q += " ORDER BY pm.name"

        products = self.db.fetch_all(q, params)
        if not products:
            tk.Label(self.scroll_frame, text="Товары не найдены. Попробуйте изменить параметры поиска.",
                     font=(self.font_name, 14), bg=self.color_main).pack(pady=50)
            return

        for p in products:
            self._create_product_card(p)

        self.root.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _create_product_card(self, product):
        total_qty = int(product["total_qty"])
        bg = self.color_main
        if not self.guest_mode and 0 < total_qty <= 3:
            bg = self.color_low_stock
        elif total_qty == 0:
            bg = "#E0E0E0"

        card = tk.Frame(self.scroll_frame, bg=bg, relief="solid", bd=1, height=120, cursor="hand2")
        card.pack(fill=tk.X, pady=5, padx=5)
        card.pack_propagate(False)

        is_available = not self.guest_mode and total_qty > 0
        if is_available:
            card.bind("<Button-1>", lambda e, p=product: self.show_product_detail_window(p))
        elif total_qty == 0:
            card.configure(cursor="not-allowed")

        imgf = tk.Frame(card, bg=bg, width=100, height=100)
        imgf.pack(side=tk.LEFT, pady=10, padx=10)
        imgf.pack_propagate(False)
        tk.Label(imgf, text="[Фото]", bg=bg).pack(expand=True)

        inf = tk.Frame(card, bg=bg)
        inf.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)

        tk.Label(inf, text=f"{product['production']} | {product['name']}",
                 bg=bg, font=FONT_BOLD, anchor="w").pack(fill=tk.X)

        qty_text = "много" if total_qty > 5 else "мало" if total_qty > 0 else "нет"
        sc = self.color_accent if total_qty > 0 else "#333333"
        if 0 < total_qty <= 3:
            sc = "#FFA500"
        if total_qty == 0:
            sc = "#DC3545"
        tk.Label(inf, text=f"Категория: {product['category_name']} | Количество: {qty_text}",
                 bg=bg, font=FONT_NORMAL, anchor="w", fg=sc).pack(fill=tk.X, pady=2)

        desc = product["description"] or ""
        if len(desc) > 100:
            desc = desc[:100] + "..."
        tk.Label(inf, text=f"Описание: {desc}",
                 bg=bg, font=(self.font_name, 9), anchor="w", wraplength=350, justify="left").pack(fill=tk.X)

        fp = self.calculate_discount(product["id"], product["price"])
        pf = tk.Frame(card, bg=bg, width=120)
        pf.pack(side=tk.RIGHT, padx=20)
        pf.pack_propagate(False)
        tk.Label(pf, text=f"{int(fp)} ₽", font=(self.font_name, 16, "bold"),
                 bg=bg, fg=self.color_accent).pack(expand=True)


    def show_product_detail_window(self, product):
        self.clear_window()
        self.root.geometry("800x600")
        self.root.title(f"ТехноСфера — {product['name']}")
        self.root.configure(bg=self.color_main)
        self.create_header("Просмотр товара", show_back=True, show_orders=True)

        mf = tk.Frame(self.root, bg=self.color_main)
        mf.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

        lf = tk.Frame(mf, bg=self.color_main, width=250)
        lf.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 30))
        lf.pack_propagate(False)
        tk.Label(lf, text="[Изображение]", font=(self.font_name, 12), bg=self.color_main).pack(pady=50)

        rf = tk.Frame(mf, bg=self.color_main)
        rf.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        fp = self.calculate_discount(product["id"], product["price"])
        for label, value in [
            ("Производство:", product["production"] or "—"),
            ("Наименование:", product["name"]),
            ("Категория:", product["category_name"]),
            ("Цена со скидкой:", f"{int(fp)} ₽"),
            ("Описание:", product["description"] or "—"),
        ]:
            row = tk.Frame(rf, bg=self.color_main)
            row.pack(fill=tk.X, pady=4)
            tk.Label(row, text=label, font=FONT_BOLD, bg=self.color_main, width=20, anchor="w").pack(side=tk.LEFT)
            tk.Label(row, text=value, font=FONT_NORMAL, bg=self.color_main, anchor="w", wraplength=400).pack(side=tk.LEFT, fill=tk.X, expand=True)

        bf = tk.Frame(rf, bg=self.color_main)
        bf.pack(fill=tk.X, pady=20)

        def add_action():
            self.add_to_cart_dialog_with_subcategory(product, fp)

        tk.Button(bf, text="Добавить в корзину", font=FONT_LARGE_BOLD,
                  bg=self.color_accent, fg="white", command=add_action).pack(side=tk.LEFT, padx=5)
        tk.Button(bf, text="Отмена", font=FONT_NORMAL,
                  bg="#CCCCCC", command=self.show_catalog_window).pack(side=tk.LEFT, padx=5)

    def add_to_cart_dialog_with_subcategory(self, product, price):
        mods = self.db.fetch_all(
            """SELECT pm.id AS modification_id, pm.value AS modification_value,
                      COALESCE(SUM(s.quantity), 0) AS qty
               FROM product_modification pm
               LEFT JOIN stock_items s ON s.product_modification_id = pm.id
               WHERE pm.product_model_id = %s
               GROUP BY pm.id, pm.value ORDER BY pm.value""",
            (product["id"],))

        if not mods:
            self.add_to_cart_simple(product, price)
            return

        dlg = tk.Toplevel(self.root)
        dlg.title("Выберите подкатегорию")
        dlg.geometry("420x360")
        dlg.resizable(False, False)
        dlg.transient(self.root)
        dlg.grab_set()

        fr = tk.Frame(dlg, bg=self.color_main)
        fr.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        tk.Label(fr, text=product["name"], font=FONT_LARGE_BOLD, bg=self.color_main).pack(pady=(0, 6))
        tk.Label(fr, text="Доступные подкатегории:", font=FONT_NORMAL, bg=self.color_main).pack(anchor="w")

        lb = tk.Listbox(fr, font=FONT_NORMAL, height=8, activestyle="none")
        lb.pack(fill=tk.BOTH, expand=True, pady=6)
        mod_ids = []
        for m in mods:
            lb.insert(tk.END, f"{m['modification_value']}  (в наличии: {int(m['qty'])})")
            mod_ids.append(m["modification_id"])

        qf = tk.Frame(fr, bg=self.color_main)
        qf.pack(fill=tk.X, pady=(6, 0))
        tk.Label(qf, text="Количество:", font=FONT_NORMAL, bg=self.color_main).pack(side=tk.LEFT)
        qty_var = tk.StringVar(value="1")
        qe = tk.Entry(qf, textvariable=qty_var, font=FONT_LARGE_BOLD, width=6, bd=1, relief="groove")
        qe.pack(side=tk.LEFT, padx=6)

        def validate_qty():
            v = qty_var.get()
            if v and not v.isdigit():
                qty_var.set("".join(c for c in v if c.isdigit()))

        qe.bind("<KeyRelease>", lambda e: validate_qty())

        def confirm():
            sel = lb.curselection()
            if not sel:
                messagebox.showwarning("Внимание", "Выберите подкатегорию из списка.")
                return
            qty = int(qty_var.get() or 1)
            self.add_to_cart_with_modification(product, {"id": mod_ids[sel[0]]}, price, qty)
            dlg.destroy()

        br = tk.Frame(fr, bg=self.color_main)
        br.pack(fill=tk.X, pady=(10, 0))
        tk.Button(br, text="Добавить", font=FONT_NORMAL,
                  bg=self.color_accent, fg="white", command=confirm).pack(side=tk.RIGHT, padx=5)
        tk.Button(br, text="Отмена", font=FONT_NORMAL,
                  bg="#CCCCCC", command=dlg.destroy).pack(side=tk.RIGHT, padx=5)

    def add_to_cart_simple(self, product, price):
        for item in self.cart:
            if item.get("product_id") == product["id"] and not item.get("modification_id"):
                item["quantity"] += 1
                self.update_cart_button()
                messagebox.showinfo("Добавлено", f"Товар «{product['name']}» добавлен в корзину.")
                return
        self.cart.append({"product_id": product["id"], "product_name": product["name"],
                          "production": product["production"], "modification_id": None,
                          "price": price, "quantity": 1})
        self.update_cart_button()
        messagebox.showinfo("Добавлено", f"Товар «{product['name']}» добавлен в корзину.")

    def add_to_cart_with_modification(self, product, modification, price, quantity=1):
        for item in self.cart:
            if (item.get("product_id") == product["id"]
                    and item.get("modification_id") == modification["id"]):
                item["quantity"] += quantity
                self.update_cart_button()
                messagebox.showinfo("Добавлено", f"Товар «{product['name']}» добавлен в корзину.")
                return
        self.cart.append({"product_id": product["id"], "product_name": product["name"],
                          "production": product["production"], "modification_id": modification["id"],
                          "price": price, "quantity": quantity})
        self.update_cart_button()
        messagebox.showinfo("Добавлено", f"Товар «{product['name']}» добавлен в корзину.")

    def update_cart_button(self):
        if hasattr(self, "cart_btn"):
            self.cart_btn.config(text=f"Корзина ({len(self.cart)})")

    def show_cart_window(self):
        self.clear_window()
        self.root.geometry("900x600")
        self.root.title("ТехноСфера — Корзина")
        self.root.configure(bg=self.color_main)

        show_orders_btn = bool(self.current_user and self.current_user.get("role") in ("admin", "manager"))
        self.create_header("Корзина", show_back=True, show_orders=show_orders_btn)

        mf = tk.Frame(self.root, bg=self.color_main)
        mf.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        if not self.cart:
            tk.Label(mf, text="Корзина пуста. Добавьте товары из каталога.",
                     font=(self.font_name, 14), bg=self.color_main).pack(pady=50)
            return

        cols = ("name", "modification", "quantity", "price", "total")
        tree = ttk.Treeview(mf, columns=cols, show="headings", height=15)
        for c, t, w in [("name", "Товар", 330), ("modification", "Подкатегория", 150),
                        ("quantity", "Кол-во", 90), ("price", "Цена за ед.", 100),
                        ("total", "Сумма", 110)]:
            tree.heading(c, text=t)
            tree.column(c, width=w, anchor="e" if c in ("price", "total") else "center")
        tree.pack(fill=tk.BOTH, expand=True)

        total_sum = 0.0
        for i, item in enumerate(self.cart):
            item_total = item["quantity"] * item["price"]
            total_sum += item_total
            mod_val = ""
            if item.get("modification_id"):
                md = self.db.fetch_one("SELECT value FROM product_modification WHERE id = %s",
                                       (item["modification_id"],))
                mod_val = md["value"] if md else "—"
            tree.insert("", tk.END, iid=str(i), values=(
                f"{item.get('production', '')} | {item.get('product_name', '')}",
                mod_val, item["quantity"], int(item["price"]), int(item_total)))

        tf = tk.Frame(mf, bg=self.color_main)
        tf.pack(fill=tk.X, pady=10)
        tk.Label(tf, text=f"Итого: {int(total_sum)} ₽", font=(self.font_name, 16, "bold"),
                 bg=self.color_main, fg=self.color_accent).pack(side=tk.RIGHT, padx=20)

        bf = tk.Frame(mf, bg=self.color_main)
        bf.pack(fill=tk.X, pady=10)

        def change_qty(delta):
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Внимание", "Выберите позицию.")
                return
            idx = int(sel[0])
            new_q = self.cart[idx]["quantity"] + delta
            if new_q < 1:
                return
            self.cart[idx]["quantity"] = new_q
            self.show_cart_window()

        def remove_selected():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Внимание", "Выберите позицию для удаления.")
                return
            if messagebox.askyesno("Подтверждение", "Удалить выбранную позицию из корзины?"):
                self.cart.pop(int(sel[0]))
                self.show_cart_window()

        def clear_cart():
            if self.cart and messagebox.askyesno("Подтверждение", "Очистить корзину?"):
                self.cart.clear()
                self.show_cart_window()

        tk.Button(bf, text="−", font=FONT_LARGE_BOLD, bg=self.color_accent, fg="white",
                  command=lambda: change_qty(-1)).pack(side=tk.LEFT, padx=5)
        tk.Button(bf, text="+", font=FONT_LARGE_BOLD, bg=self.color_accent, fg="white",
                  command=lambda: change_qty(1)).pack(side=tk.LEFT, padx=5)
        tk.Button(bf, text="Удалить позицию", font=FONT_NORMAL, bg="#FF6666", fg="white",
                  command=remove_selected).pack(side=tk.LEFT, padx=5)
        tk.Button(bf, text="Очистить корзину", font=FONT_NORMAL, bg="#FF9999",
                  command=clear_cart).pack(side=tk.LEFT, padx=5)

        if self.current_user:
            def confirm_order():
                if messagebox.askyesno("Подтверждение заказа",
                                       f"Оформить заказ на сумму {int(total_sum)} ₽?"):
                    self._place_order()
            tk.Button(bf, text="Оформить заказ", font=FONT_LARGE_BOLD,
                      bg=self.color_accent, fg="white", command=confirm_order).pack(side=tk.RIGHT, padx=5)
        else:
            tk.Label(bf, text="Для оформления заказа войдите в систему.",
                     font=FONT_NORMAL, bg=self.color_main, fg="#DC3545").pack(side=tk.RIGHT, padx=5)

        tk.Button(bf, text="Продолжить покупки", font=FONT_NORMAL,
                  command=self.show_catalog_window).pack(side=tk.RIGHT, padx=5)

    def _place_order(self):
        if not self.current_user:
            messagebox.showerror("Ошибка", "Необходимо войти в систему.")
            self.show_login_window()
            return
        try:
            mr = self.db.fetch_one("SELECT MAX(order_number) AS max_num FROM orders")
            if mr and mr["max_num"]:
                next_num = int(mr["max_num"].split('-')[-1]) + 1
            else:
                next_num = 1
            onum = f"ORD-{datetime.now().strftime('%Y%m%d')}-{next_num:04d}"
            total = sum(it["quantity"] * it["price"] for it in self.cart)

            oid = self.db.execute(
                """INSERT INTO orders (order_number, order_date, clients_last_name, clients_first_name,
                   client_middle_name, client_login, total_amount, status)
                   VALUES (%s, CURDATE(), %s, %s, %s, %s, %s, %s)""",
                (onum, self.current_user["last_name"], self.current_user["first_name"],
                 self.current_user["middle_name"], self.current_user["login"], total, "Новый"))
            if not oid:
                raise Error("Не удалось создать заказ.")

            for item in self.cart:
                mod_id = item.get("modification_id")
                if mod_id is None:
                    sd = self.db.fetch_one(
                        "SELECT id FROM stock_items WHERE product_model_id = %s AND product_modification_id IS NULL",
                        (item["product_id"],))
                else:
                    sd = self.db.fetch_one(
                        "SELECT id FROM stock_items WHERE product_model_id = %s AND product_modification_id = %s",
                        (item["product_id"], mod_id))
                if not sd:
                    raise Error(f"Складская позиция не найдена для товара {item['product_id']}.")

                self.db.execute(
                    """INSERT INTO order_items (order_id, product_model_id, product_modification_id, quantity, price)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (oid, item["product_id"], mod_id, item["quantity"], item["price"]))
                self.db.execute("UPDATE stock_items SET quantity = quantity - %s WHERE id = %s",
                                (item["quantity"], sd["id"]))

            self.cart.clear()
            self.update_cart_button()
            messagebox.showinfo("Заказ оформлен", f"Заказ №{onum} оформлен.")
            self.show_catalog_window()
        except Error as e:
            messagebox.showerror("Ошибка оформления", f"Не удалось оформить заказ:\n{e}")

    def show_orders_window(self):
        if not self.current_user or self.current_user.get("role") not in ("admin", "manager"):
            messagebox.showerror("Ошибка", "Раздел доступен только менеджеру и администратору.")
            self.show_catalog_window()
            return

        self.clear_window()
        self.root.geometry("1000x700")
        self.root.title("ТехноСфера — Заказы")
        self.root.configure(bg=self.color_main)
        self.create_header("Заказы", show_back=True, show_orders=True)

        mf = tk.Frame(self.root, bg=self.color_main)
        mf.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        toolbar = tk.Frame(mf, bg=self.color_main)
        toolbar.pack(fill=tk.X, pady=(0, 6))

        is_admin = self.current_user["role"] == "admin"

        tk.Button(toolbar, text="Добавить заказ", font=FONT_NORMAL,
                  bg=self.color_accent, fg="white",
                  command=self.add_order_window).pack(side=tk.LEFT, padx=5)
        tk.Button(toolbar, text="Удалить заказ", font=FONT_NORMAL,
                  bg="#FF6666", fg="white",
                  command=self.delete_selected_order).pack(side=tk.LEFT, padx=5)
        if is_admin:
            tk.Button(toolbar, text="Редактировать дату", font=FONT_NORMAL,
                      bg="#FFB347", fg="white",
                      command=self.edit_order_date_window).pack(side=tk.LEFT, padx=5)
            tk.Button(toolbar, text="Удалить позицию из состава", font=FONT_NORMAL,
                      bg="#FF8C8C", fg="white",
                      command=self.remove_order_item_window).pack(side=tk.LEFT, padx=5)

        cols = ("num", "date", "client", "total", "status")
        self.orders_tree = ttk.Treeview(mf, columns=cols, show="headings", height=18)
        for c, t, w in [("num", "№ заказа", 160), ("date", "Дата", 110),
                        ("client", "Клиент", 280), ("total", "Сумма", 110),
                        ("status", "Статус", 120)]:
            self.orders_tree.heading(c, text=t)
            self.orders_tree.column(c, width=w,
                                    anchor="e" if c == "total" else "w")
        self.orders_tree.pack(fill=tk.BOTH, expand=True)

        self.orders_tree.bind("<Double-1>", lambda e: self.show_order_detail_window())

        self.refresh_orders_list()

    def refresh_orders_list(self):
        for i in self.orders_tree.get_children():
            self.orders_tree.delete(i)

        rows = self.db.fetch_all(
            """SELECT o.id, o.order_number, o.order_date, o.total_amount, o.status,
                      CONCAT(o.clients_last_name, ' ', o.clients_first_name, ' ', o.client_middle_name) AS client
               FROM orders o ORDER BY o.order_date DESC, o.id DESC""")
        for r in rows:
            self.orders_tree.insert("", tk.END, iid=str(r["id"]), values=(
                r["order_number"], r["order_date"].strftime("%Y-%m-%d") if hasattr(r["order_date"], "strftime") else str(r["order_date"]),
                r["client"], int(r["total_amount"]), r["status"]))

    def get_selected_order_id(self):
        sel = self.orders_tree.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Выберите заказ из списка.")
            return None
        return int(sel[0])

    def show_order_detail_window(self):
        oid = self.get_selected_order_id()
        if oid is None:
            return

        win = tk.Toplevel(self.root)
        win.title(f"Состав заказа #{oid}")
        win.geometry("820x520")
        win.transient(self.root)

        tf = ttk.Treeview(win, columns=("prod", "mod", "qty", "price", "total"),
                          show="headings", height=16)
        for c, t, w in [("prod", "Товар", 300), ("mod", "Подкатегория", 150),
                        ("qty", "Кол-во", 80), ("price", "Цена", 90),
                        ("total", "Сумма", 100)]:
            tf.heading(c, text=t)
            tf.column(c, width=w, anchor="e" if c in ("price", "total", "qty") else "w")
        tf.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        items = self.db.fetch_all(
            """SELECT oi.id AS item_id, pm.name AS prod, pm.production,
                      pm2.value AS mod, oi.quantity, oi.price
               FROM order_items oi
               JOIN product_model pm ON oi.product_model_id = pm.id
               LEFT JOIN product_modification pm2 ON oi.product_modification_id = pm2.id
               WHERE oi.order_id = %s""", (oid,))
        total = 0
        for it in items:
            it_total = it["quantity"] * it["price"]
            total += it_total
            tf.insert("", tk.END, values=(
                f"{it['production']} | {it['prod']}",
                it["mod"] or "—", it["quantity"], int(it["price"]), int(it_total)))

        tk.Label(win, text=f"Итого: {int(total)} ₽", font=(self.font_name, 13, "bold"),
                 bg=self.color_main).pack(pady=(0, 8))

    def add_order_window(self):
        win = tk.Toplevel(self.root)
        win.title("Новый заказ")
        win.geometry("760x560")
        win.transient(self.root)

        tk.Label(win, text="Логин клиента:", font=FONT_NORMAL).pack(padx=10, pady=(10, 0), anchor="w")
        login_var = tk.StringVar()
        tk.Entry(win, textvariable=login_var, font=FONT_NORMAL, width=30).pack(padx=10, anchor="w")

        cols = ("prod", "mod", "qty", "price")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=12)
        for c, t, w in [("prod", "Товар", 300), ("mod", "Подкатегория", 150),
                        ("qty", "Кол-во", 80), ("price", "Цена", 90)]:
            tree.heading(c, text=t)
            tree.column(c, width=w, anchor="e" if c in ("qty", "price") else "w")
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

        sel_frame = tk.Frame(win)
        sel_frame.pack(fill=tk.X, padx=10, pady=4)

        products = self.db.fetch_all("SELECT id, name, production, price FROM product_model ORDER BY name")
        prod_map = {f"{p['production']} | {p['name']} ({int(p['price'])} ₽)": p for p in products}
        prod_var = tk.StringVar()
        tk.Label(sel_frame, text="Товар:").grid(row=0, column=0, sticky="w")
        prod_cb = ttk.Combobox(sel_frame, textvariable=prod_var, values=list(prod_map.keys()),
                               state="readonly", width=40)
        prod_cb.grid(row=0, column=1, sticky="w", padx=4)

        mod_var = tk.StringVar()
        tk.Label(sel_frame, text="Подкатегория:").grid(row=1, column=0, sticky="w", pady=4)
        mod_cb = ttk.Combobox(sel_frame, textvariable=mod_var, state="readonly", width=40)
        mod_cb.grid(row=1, column=1, sticky="w", padx=4)

        def load_mods():
            name = prod_var.get()
            if not name:
                return
            pid = prod_map[name]["id"]
            mods = self.db.fetch_all(
                "SELECT id, value FROM product_modification WHERE product_model_id = %s ORDER BY value",
                (pid,))
            mod_cb["values"] = [m["value"] for m in mods]
            mod_cb.set(mods[0]["value"] if mods else "")

        prod_cb.bind("<<ComboboxSelected>>", lambda e: load_mods())

        qty_var = tk.StringVar(value="1")
        tk.Label(sel_frame, text="Количество:").grid(row=2, column=0, sticky="w", pady=4)
        tk.Entry(sel_frame, textvariable=qty_var, width=8).grid(row=2, column=1, sticky="w", padx=4)

        order_items = []

        def add_item_to_order():
            name = prod_var.get()
            if not name:
                messagebox.showwarning("Внимание", "Выберите товар.")
                return
            p = prod_map[name]
            mod_val = mod_var.get()
            mod_id = None
            if mod_val:
                md = self.db.fetch_one("SELECT id FROM product_modification WHERE product_model_id = %s AND value = %s",
                                       (p["id"], mod_val))
                mod_id = md["id"] if md else None
            try:
                qty = int(qty_var.get() or 1)
            except ValueError:
                qty = 1
            if qty < 1:
                qty = 1
            order_items.append({"product_id": p["id"], "modification_id": mod_id,
                                "price": p["price"], "quantity": qty})
            tree.insert("", tk.END, values=(f"{p['production']} | {p['name']}",
                                            mod_val or "—", qty, int(p["price"])))

        tk.Button(sel_frame, text="Добавить позицию", font=FONT_NORMAL,
                  bg=self.color_accent, fg="white", command=add_item_to_order).grid(row=3, column=1, sticky="w", padx=4, pady=6)

        def save_order():
            login = login_var.get().strip()
            if not login:
                messagebox.showwarning("Внимание", "Укажите логин клиента.")
                return
            if not order_items:
                messagebox.showwarning("Внимание", "Добавьте хотя бы одну позицию.")
                return
            user = self.db.fetch_one("SELECT * FROM users WHERE login = %s", (login,))
            if not user:
                messagebox.showerror("Ошибка", f"Пользователь «{login}» не найден.")
                return
            try:
                mr = self.db.fetch_one("SELECT MAX(order_number) AS max_num FROM orders")
                next_num = int(mr["max_num"].split('-')[-1]) + 1 if (mr and mr["max_num"]) else 1
                onum = f"ORD-{datetime.now().strftime('%Y%m%d')}-{next_num:04d}"
                total = sum(it["price"] * it["quantity"] for it in order_items)

                oid = self.db.execute(
                    """INSERT INTO orders (order_number, order_date, clients_last_name, clients_first_name,
                       client_middle_name, client_login, total_amount, status)
                       VALUES (%s, CURDATE(), %s, %s, %s, %s, %s, %s)""",
                    (onum, user["last_name"], user["first_name"], user["middle_name"],
                     user["login"], total, "Новый"))
                if not oid:
                    raise Error("Не удалось создать заказ.")

                for it in order_items:
                    if it["modification_id"] is None:
                        sd = self.db.fetch_one(
                            "SELECT id FROM stock_items WHERE product_model_id = %s AND product_modification_id IS NULL",
                            (it["product_id"],))
                    else:
                        sd = self.db.fetch_one(
                            "SELECT id FROM stock_items WHERE product_model_id = %s AND product_modification_id = %s",
                            (it["product_id"], it["modification_id"]))
                    if not sd:
                        raise Error(f"Складская позиция не найдена для товара {it['product_id']}.")

                    self.db.execute(
                        """INSERT INTO order_items (order_id, product_model_id, product_modification_id, quantity, price)
                           VALUES (%s, %s, %s, %s, %s)""",
                        (oid, it["product_id"], it["modification_id"], it["quantity"], it["price"]))
                    self.db.execute("UPDATE stock_items SET quantity = quantity - %s WHERE id = %s",
                                    (it["quantity"], sd["id"]))

                messagebox.showinfo("Готово", f"Заказ №{onum} создан.")
                win.destroy()
                self.refresh_orders_list()
            except Error as e:
                messagebox.showerror("Ошибка", f"Не удалось создать заказ:\n{e}")

        tk.Button(win, text="Создать заказ", font=FONT_LARGE_BOLD,
                  bg=self.color_accent, fg="white", command=save_order).pack(pady=8)

    def delete_selected_order(self):
        oid = self.get_selected_order_id()
        if oid is None:
            return
        if not messagebox.askyesno("Подтверждение", "Удалить выбранный заказ и вернуть остатки на склад?"):
            return
        try:
            items = self.db.fetch_all(
                "SELECT product_model_id, product_modification_id, quantity FROM order_items WHERE order_id = %s",
                (oid,))
            for it in items:
                if it["product_modification_id"] is None:
                    self.db.execute(
                        "UPDATE stock_items SET quantity = quantity + %s WHERE product_model_id = %s AND product_modification_id IS NULL",
                        (it["quantity"], it["product_model_id"]))
                else:
                    self.db.execute(
                        "UPDATE stock_items SET quantity = quantity + %s WHERE product_modification_id = %s",
                        (it["quantity"], it["product_modification_id"]))
            self.db.execute("DELETE FROM order_items WHERE order_id = %s", (oid,))
            self.db.execute("DELETE FROM orders WHERE id = %s", (oid,))
            self.refresh_orders_list()
            messagebox.showinfo("Готово", "Заказ удалён, остатки возвращены на склад.")
        except Error as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить заказ:\n{e}")

    def edit_order_date_window(self):
        oid = self.get_selected_order_id()
        if oid is None:
            return

        win = tk.Toplevel(self.root)
        win.title("Изменить дату заказа")
        win.geometry("340x160")
        win.transient(self.root)

        tk.Label(win, text="Новая дата (ГГГГ-ММ-ДД):", font=FONT_NORMAL).pack(padx=10, pady=(12, 4))
        date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        tk.Entry(win, textvariable=date_var, font=FONT_NORMAL, width=18).pack(padx=10)

        def save():
            d = date_var.get().strip()
            try:
                datetime.strptime(d, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Внимание", "Дата должна быть в формате ГГГГ-ММ-ДД.")
                return
            self.db.execute("UPDATE orders SET order_date = %s WHERE id = %s", (d, oid))
            win.destroy()
            self.refresh_orders_list()
            messagebox.showinfo("Готово", "Дата заказа изменена.")

        tk.Button(win, text="Сохранить", font=FONT_NORMAL,
                  bg=self.color_accent, fg="white", command=save).pack(pady=10)

    def remove_order_item_window(self):
        oid = self.get_selected_order_id()
        if oid is None:
            return

        items = self.db.fetch_all(
            """SELECT oi.id AS item_id, pm.name AS prod, pm2.value AS mod, oi.quantity
               FROM order_items oi
               JOIN product_model pm ON oi.product_model_id = pm.id
               LEFT JOIN product_modification pm2 ON oi.product_modification_id = pm2.id
               WHERE oi.order_id = %s""", (oid,))
        if not items:
            messagebox.showinfo("Состав пуст", "В этом заказе нет позиций.")
            return

        win = tk.Toplevel(self.root)
        win.title("Удалить позицию из заказа")
        win.geometry("520x360")
        win.transient(self.root)

        tree = ttk.Treeview(win, columns=("prod", "mod", "qty"), show="headings", height=12)
        for c, t, w in [("prod", "Товар", 280), ("mod", "Подкатегория", 130), ("qty", "Кол-во", 70)]:
            tree.heading(c, text=t)
            tree.column(c, width=w, anchor="e" if c == "qty" else "w")
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        item_ids = []
        for it in items:
            tree.insert("", tk.END, values=(it["prod"], it["mod"] or "—", it["quantity"]))
            item_ids.append(it["item_id"])

        def remove_selected():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Внимание", "Выберите позицию.")
                return
            idx = tree.index(sel[0])
            item_id = item_ids[idx]
            if not messagebox.askyesno("Подтверждение", "Удалить выбранную позицию из состава заказа?\nОстаток вернётся на склад."):
                return
            it = items[idx]
            if it.get("mod") is None:
                self.db.execute(
                    "UPDATE stock_items SET quantity = quantity + %s WHERE product_model_id = (SELECT product_model_id FROM order_items WHERE id = %s) AND product_modification_id IS NULL",
                    (it["quantity"], item_id))
            else:
                self.db.execute(
                    "UPDATE stock_items SET quantity = quantity + %s WHERE product_modification_id = (SELECT product_modification_id FROM order_items WHERE id = %s)",
                    (it["quantity"], item_id))
            self.db.execute("DELETE FROM order_items WHERE id = %s", (item_id,))
            self.db.execute(
                "UPDATE orders SET total_amount = (SELECT SUM(quantity * price) FROM order_items WHERE order_id = %s) WHERE id = %s",
                (oid, oid))
            win.destroy()
            self.refresh_orders_list()
            messagebox.showinfo("Готово", "Позиция удалена из состава заказа, остаток возвращён.")

        tk.Button(win, text="Удалить выбранную позицию", font=FONT_NORMAL,
                  bg="#FF6666", fg="white", command=remove_selected).pack(pady=8)

if __name__ == "__main__":
    root = tk.Tk()
    app = ShopApp(root)
    root.mainloop()