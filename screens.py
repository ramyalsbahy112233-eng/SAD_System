import os
import shutil
import sqlite3
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox, filedialog
import customtkinter as ctk

from database import DB_NAME, hash_password
from theme import PALETTE, PrimaryButton, DarkButton, SectionCard

# Clean, natural non-bold Arabic font & bold English brand display font
ARABIC_FONT = ("Tahoma", 13)
ARABIC_FONT_SM = ("Tahoma", 12)
ARABIC_FONT_LG = ("Tahoma", 17)
BRAND_FONT = ("Arial Black", 22, "bold")
BRAND_FONT_SM = ("Arial Black", 15, "bold")


def draw_brand_logo(parent, bg_color: str, compact: bool = False):
    """Draws a crisp 'WE CAN FIX IT' geometric hexagon + wrench emblem and brand typography."""
    wrapper = ctk.CTkFrame(parent, fg_color=bg_color, corner_radius=0)

    size = 44 if compact else 64
    canvas = tk.Canvas(wrapper, width=size, height=size, bg=bg_color, highlightthickness=0)

    if compact:
        pts = [22, 2, 40, 12, 40, 32, 22, 42, 4, 32, 4, 12]
        canvas.create_polygon(pts, fill=PALETTE["yellow"], outline=PALETTE["white"], width=1.5)
        canvas.create_line(14, 30, 30, 14, fill=PALETTE["bg_dark"], width=4, capstyle="round")
        canvas.create_oval(25, 9, 35, 19, fill=PALETTE["bg_dark"], outline="")
        canvas.create_oval(28, 12, 33, 17, fill=PALETTE["yellow"], outline="")
        canvas.create_oval(9, 25, 19, 35, fill=PALETTE["bg_dark"], outline="")
    else:
        pts = [32, 3, 58, 18, 58, 46, 32, 61, 6, 46, 6, 18]
        canvas.create_polygon(pts, fill=PALETTE["yellow"], outline=PALETTE["white"], width=2)
        canvas.create_line(20, 44, 44, 20, fill=PALETTE["bg_dark"], width=6, capstyle="round")
        canvas.create_oval(37, 13, 51, 27, fill=PALETTE["bg_dark"], outline="")
        canvas.create_oval(41, 17, 48, 24, fill=PALETTE["yellow"], outline="")
        canvas.create_oval(13, 37, 27, 51, fill=PALETTE["bg_dark"], outline="")

    if compact:
        canvas.pack(side="right", padx=(10, 0))
        txt_box = ctk.CTkFrame(wrapper, fg_color="transparent")
        txt_box.pack(side="right")
        ctk.CTkLabel(txt_box, text="WE CAN FIX IT", text_color=PALETTE["yellow"], font=BRAND_FONT_SM).pack(anchor="e")
        ctk.CTkLabel(txt_box, text="لصيانة وإصلاح السيارات", text_color="#D4D4D8", font=ARABIC_FONT_SM).pack(anchor="e")
    else:
        canvas.pack(pady=(0, 8))
        ctk.CTkLabel(wrapper, text="WE CAN FIX IT", text_color=PALETTE["yellow"], font=BRAND_FONT).pack()
        ctk.CTkLabel(wrapper, text="مركز صيانة وإصلاح السيارات", text_color="#E4E4E7", font=ARABIC_FONT).pack(pady=(2, 0))

    return wrapper


def style_treeview():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Modern.Treeview",
        background=PALETTE["white"],
        foreground=PALETTE["text_dark"],
        fieldbackground=PALETTE["white"],
        rowheight=34,
        font=("Tahoma", 11),
        borderwidth=0,
    )
    style.configure(
        "Modern.Treeview.Heading",
        background=PALETTE["bg_dark"],
        foreground=PALETTE["yellow"],
        font=("Tahoma", 11),
        relief="flat",
        padding=6,
    )
    style.map(
        "Modern.Treeview",
        background=[("selected", PALETTE["yellow_soft"])],
        foreground=[("selected", PALETTE["text_dark"])],
    )


class LoginView(ctk.CTkFrame):
    def __init__(self, master, db, on_success):
        super().__init__(master, fg_color=PALETTE["bg_dark"], corner_radius=0)
        self.db = db
        self.on_success = on_success

        card = ctk.CTkFrame(
            self,
            fg_color=PALETTE["bg_card_dark"],
            corner_radius=16,
            border_width=2,
            border_color=PALETTE["yellow"],
            width=430,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=40, pady=34)

        logo = draw_brand_logo(inner, PALETTE["bg_card_dark"], compact=False)
        logo.pack(pady=(0, 18))

        ctk.CTkFrame(inner, fg_color="#3F3F46", height=1, width=310).pack(pady=(0, 18))

        ctk.CTkLabel(inner, text="اسم المستخدم", text_color=PALETTE["text_light"], font=ARABIC_FONT).pack(anchor="e")
        self.user_entry = ctk.CTkEntry(inner, placeholder_text="اسم المستخدم", width=310, height=40, corner_radius=8, font=ARABIC_FONT, justify="right")
        self.user_entry.pack(pady=(4, 14))
        self.user_entry.insert(0, "owner")

        ctk.CTkLabel(inner, text="كلمة المرور", text_color=PALETTE["text_light"], font=ARABIC_FONT).pack(anchor="e")
        self.pass_entry = ctk.CTkEntry(inner, placeholder_text="كلمة المرور", show="*", width=310, height=40, corner_radius=8, font=ARABIC_FONT, justify="right")
        self.pass_entry.pack(pady=(4, 22))
        self.pass_entry.insert(0, "owner123")
        self.pass_entry.bind("<Return>", lambda _e: self.attempt_login())

        PrimaryButton(inner, text="تسجيل الدخول", command=self.attempt_login, width=310, height=42, font=ARABIC_FONT).pack()

        ctk.CTkLabel(
            inner,
            text="بيانات التجربة:\nالمدير: owner / owner123   |   الموظف: employee / emp123",
            text_color="#A1A1AA",
            font=ARABIC_FONT_SM,
        ).pack(pady=(18, 0))

    def attempt_login(self):
        try:
            u = self.user_entry.get().strip()
            p = self.pass_entry.get().strip()
            if not u or not p:
                messagebox.showwarning("بيانات ناقصة", "من فضلك أدخل اسم المستخدم وكلمة المرور.")
                return

            conn = self.db.connect()
            row = conn.execute(
                "SELECT * FROM users WHERE username = ? AND password_hash = ?",
                (u, hash_password(p)),
            ).fetchone()
            conn.close()

            if row:
                user_data = dict(row)
                self.db.log_audit(u, "تسجيل دخول", f"دخول بصلاحية: {user_data['full_name']}")
                self.on_success(user_data)
            else:
                messagebox.showerror("خطأ في الدخول", "اسم المستخدم أو كلمة المرور غير صحيحة.")
        except Exception as exc:
            messagebox.showerror("خطأ في النظام", f"حدث خطأ أثناء تسجيل الدخول:\n{exc}")


class MainWorkspace(ctk.CTkFrame):
    def __init__(self, master, db, user: dict, on_logout):
        super().__init__(master, fg_color=PALETTE["bg_main"], corner_radius=0)
        self.db = db
        self.user = user
        self.on_logout = on_logout
        self.is_owner = (user["role"] == "Owner")
        self.page_scroll = None
        style_treeview()

        # Top Yellow Accent Bar
        ctk.CTkFrame(self, fg_color=PALETTE["yellow"], height=5, corner_radius=0).pack(fill="x", side="top")

        # Right-side Fixed Navigation Sidebar
        sidebar = ctk.CTkFrame(self, fg_color=PALETTE["bg_dark"], width=265, corner_radius=0)
        sidebar.pack(fill="y", side="right")
        sidebar.pack_propagate(False)

        brand_header = draw_brand_logo(sidebar, PALETTE["bg_dark"], compact=True)
        brand_header.pack(fill="x", padx=16, pady=(20, 12))

        user_pill = ctk.CTkFrame(sidebar, fg_color="#27272A", corner_radius=8)
        user_pill.pack(fill="x", padx=16, pady=(0, 16))
        ctk.CTkLabel(
            user_pill,
            text=f"المستخدم: {user['full_name']}",
            text_color=PALETTE["yellow"],
            font=ARABIC_FONT_SM,
        ).pack(anchor="e", padx=12, pady=8)

        ctk.CTkFrame(sidebar, fg_color="#2E2E34", height=1).pack(fill="x", padx=18, pady=(0, 14))

        self.nav_btns = {}
        tabs = [
            ("dashboard", "لوحة المتابعة العامة", self.is_owner),
            ("customers", "العملاء والسيارات", True),
            ("orders", "أوامر الإصلاح والفحص الذكي", True),
            ("billing", "الفواتير والمدفوعات", True),
            ("owner", "إدارة المدير والتقارير", self.is_owner),
        ]

        for key, title, allowed in tabs:
            if not allowed:
                continue
            btn = ctk.CTkButton(
                sidebar,
                text=f"{title}  ",
                anchor="e",
                height=42,
                corner_radius=8,
                fg_color="transparent",
                hover_color="#27272A",
                text_color=PALETTE["text_light"],
                font=ARABIC_FONT,
                command=lambda k=key: self.show_page(k),
            )
            btn.pack(fill="x", padx=14, pady=4)
            self.nav_btns[key] = btn

        ctk.CTkButton(
            sidebar,
            text="تسجيل الخروج",
            height=38,
            corner_radius=8,
            fg_color="#27272A",
            hover_color=PALETTE["danger"],
            text_color=PALETTE["yellow"],
            font=ARABIC_FONT,
            command=self.on_logout,
        ).pack(side="bottom", fill="x", padx=16, pady=20)

        # Left Main Workspace Container
        self.page_container = ctk.CTkFrame(self, fg_color=PALETTE["bg_main"], corner_radius=0)
        self.page_container.pack(fill="both", expand=True, side="left")

        default_tab = "dashboard" if self.is_owner else "customers"
        self.show_page(default_tab)

    def _clear_scroll_area(self):
        if self.page_scroll is not None:
            for child in self.page_scroll.winfo_children():
                child.destroy()

    def show_page(self, key: str):
        if key in ("dashboard", "owner") and not self.is_owner:
            messagebox.showwarning("صلاحية مقيدة", "هذه الشاشة متاحة لصاحب الورشة فقط.")
            return

        for k, btn in self.nav_btns.items():
            if k == key:
                btn.configure(fg_color=PALETTE["yellow"], text_color=PALETTE["text_dark"], hover_color=PALETTE["yellow_hover"])
            else:
                btn.configure(fg_color="transparent", text_color=PALETTE["text_light"], hover_color="#27272A")

        for child in self.page_container.winfo_children():
            child.destroy()

        self.page_scroll = ctk.CTkScrollableFrame(
            self.page_container,
            fg_color=PALETTE["bg_main"],
            corner_radius=0,
            scrollbar_button_color="#A1A1AA",
            scrollbar_button_hover_color=PALETTE["yellow_hover"],
        )
        self.page_scroll.pack(fill="both", expand=True)

        pages = {
            "dashboard": self.build_dashboard,
            "customers": self.build_customers_vehicles,
            "orders": self.build_repair_orders,
            "billing": self.build_billing,
            "owner": self.build_owner_admin,
        }
        pages[key]()

    def _header(self, title: str, subtitle: str):
        hdr = ctk.CTkFrame(self.page_scroll, fg_color=PALETTE["white"], corner_radius=12, border_width=1, border_color=PALETTE["border"])
        hdr.pack(fill="x", padx=20, pady=(16, 12))
        ctk.CTkLabel(hdr, text=title, text_color=PALETTE["text_dark"], font=ARABIC_FONT_LG).pack(anchor="e", padx=22, pady=(12, 0))
        ctk.CTkLabel(hdr, text=subtitle, text_color=PALETTE["text_muted"], font=ARABIC_FONT_SM).pack(anchor="e", padx=22, pady=(2, 12))

    # -------------------------------------------------------------------------
    # 1. DASHBOARD (OWNER ONLY)
    # -------------------------------------------------------------------------
    def build_dashboard(self):
        self._clear_scroll_area()
        self._header("لوحة المتابعة العامة - WE CAN FIX IT", "متابعة سير العمل بالورشة، التكاليف، الإيرادات، والمبالغ المتبقية")

        conn = self.db.connect()
        c_cnt = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        active_cnt = conn.execute("SELECT COUNT(*) FROM repair_orders WHERE status NOT IN ('تم الإصلاح', 'تم التسليم')").fetchone()[0]
        done_cnt = conn.execute("SELECT COUNT(*) FROM repair_orders WHERE status IN ('تم الإصلاح', 'تم التسليم')").fetchone()[0]
        rev, bal = conn.execute("SELECT COALESCE(SUM(total_cost),0), COALESCE(SUM(balance_due),0) FROM repair_orders").fetchone()
        conn.close()

        kpi_row = ctk.CTkFrame(self.page_scroll, fg_color="transparent")
        kpi_row.pack(fill="x", padx=14, pady=(0, 14))

        kpis = [
            ("إجمالي العملاء", str(c_cnt), PALETTE["bg_dark"], PALETTE["yellow"]),
            ("سيارات قيد الإصلاح", str(active_cnt), PALETTE["yellow"], PALETTE["text_dark"]),
            ("أوامر مكتملة", str(done_cnt), PALETTE["bg_dark"], PALETTE["white"]),
            ("إجمالي الفواتير (ج.م)", f"{rev:,.2f}", PALETTE["bg_dark"], PALETTE["yellow"]),
            ("المبالغ المتبقية (ج.م)", f"{bal:,.2f}", PALETTE["white"], PALETTE["danger"]),
        ]

        for idx, (label, value, bg, fg) in enumerate(kpis):
            card = ctk.CTkFrame(kpi_row, fg_color=bg, corner_radius=12, border_width=1, border_color=PALETTE["border"])
            card.grid(row=0, column=idx, padx=6, sticky="nsew")
            kpi_row.columnconfigure(idx, weight=1)
            ctk.CTkLabel(card, text=label, text_color=fg if bg != PALETTE["white"] else PALETTE["text_muted"], font=ARABIC_FONT_SM).pack(anchor="e", padx=16, pady=(14, 2))
            ctk.CTkLabel(card, text=value, text_color=fg, font=("Segoe UI", 19, "bold")).pack(anchor="e", padx=16, pady=(0, 14))

        table_card = SectionCard(self.page_scroll)
        table_card.pack(fill="x", padx=20, pady=(0, 24))
        ctk.CTkLabel(table_card, text="جميع أوامر الإصلاح في الورشة", text_color=PALETTE["text_dark"], font=ARABIC_FONT).pack(anchor="e", padx=18, pady=(14, 8))

        cols = ("المتبقي", "الإجمالي", "الحالة", "الفني المسؤول", "الشكوى", "السيارة", "العميل", "رقم الأمر")
        tree = ttk.Treeview(table_card, columns=cols, show="headings", style="Modern.Treeview", height=12)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=105 if c not in ("الشكوى", "العميل", "السيارة") else 165, anchor="center")

        conn = self.db.connect()
        rows = conn.execute("""
            SELECT r.balance_due, r.total_cost, r.status, COALESCE(m.name, 'غير محدد'),
                   r.complaint, v.plate_number || ' - ' || v.make_model, c.name, r.id
            FROM repair_orders r
            JOIN vehicles v ON r.vehicle_id = v.id
            JOIN customers c ON v.customer_id = c.id
            LEFT JOIN mechanics m ON r.mechanic_id = m.id
            ORDER BY r.id DESC
        """).fetchall()
        conn.close()

        for r in rows:
            tree.insert("", "end", values=(f"{r[0]:.2f}", f"{r[1]:.2f}", r[2], r[3], r[4], r[5], r[6], r[7]))
        tree.pack(fill="x", padx=16, pady=(0, 16))

    # -------------------------------------------------------------------------
    # 2. CUSTOMERS & VEHICLES (IN-PLACE RESET & REFRESH — NO DUPLICATION)
    # -------------------------------------------------------------------------
    def build_customers_vehicles(self):
        self._clear_scroll_area()
        self._header("العملاء والسيارات", "تسجيل بيانات العملاء، ربط السيارات بأصحابها، والبحث وتحديث القائمة")

        body = ctk.CTkFrame(self.page_scroll, fg_color="transparent")
        body.pack(fill="x", padx=20, pady=(0, 24))

        right_forms = ctk.CTkFrame(body, fg_color="transparent", width=350)
        right_forms.pack(side="right", fill="y", padx=(16, 0))

        # Card 1: Add Customer
        c_card = SectionCard(right_forms)
        c_card.pack(fill="x", pady=(0, 14))
        ctk.CTkLabel(c_card, text="1. تسجيل عميل جديد", text_color=PALETTE["text_dark"], font=ARABIC_FONT).pack(anchor="e", padx=16, pady=(14, 8))

        c_name = ctk.CTkEntry(c_card, placeholder_text="اسم العميل بالكامل *", height=36, justify="right", font=ARABIC_FONT)
        c_name.pack(fill="x", padx=16, pady=(0, 10))
        c_phone = ctk.CTkEntry(c_card, placeholder_text="رقم الهاتف *", height=36, justify="right", font=ARABIC_FONT)
        c_phone.pack(fill="x", padx=16, pady=(0, 12))

        # Card 2: Register Vehicle
        v_card = SectionCard(right_forms)
        v_card.pack(fill="x")
        ctk.CTkLabel(v_card, text="2. تسجيل سيارة وربطها بالعميل", text_color=PALETTE["text_dark"], font=ARABIC_FONT).pack(anchor="e", padx=16, pady=(14, 8))

        cust_map = {}

        def load_customers_dropdown():
            nonlocal cust_map
            conn = self.db.connect()
            customers = conn.execute("SELECT id, name, phone FROM customers ORDER BY id DESC").fetchall()
            conn.close()
            cust_map = {f"{c['name']} ({c['phone']}) - كود {c['id']}": c["id"] for c in customers}
            vals = list(cust_map.keys()) or ["لا يوجد عملاء مسجلين"]
            owner_menu.configure(values=vals)
            owner_menu.set(vals[0])

        ctk.CTkLabel(v_card, text="اختر صاحب السيارة *", text_color=PALETTE["text_muted"], font=ARABIC_FONT_SM).pack(anchor="e", padx=16)
        owner_menu = ctk.CTkOptionMenu(
            v_card,
            values=["جاري التحميل..."],
            height=36,
            fg_color="#F4F4F5",
            text_color=PALETTE["text_dark"],
            button_color=PALETTE["yellow"],
            button_hover_color=PALETTE["yellow_hover"],
            font=ARABIC_FONT_SM,
        )
        owner_menu.pack(fill="x", padx=16, pady=(2, 10))
        load_customers_dropdown()

        plate_ent = ctk.CTkEntry(v_card, placeholder_text="رقم اللوحة (مثال: أ ب ج 1234) *", height=36, justify="right", font=ARABIC_FONT)
        plate_ent.pack(fill="x", padx=16, pady=(0, 10))

        model_ent = ctk.CTkEntry(v_card, placeholder_text="نوع وموديل السيارة (مثال: كيا سيراتو) *", height=36, justify="right", font=ARABIC_FONT)
        model_ent.pack(fill="x", padx=16, pady=(0, 10))

        year_ent = ctk.CTkEntry(v_card, placeholder_text="سنة الصنع (مثال: 2021)", height=36, justify="right", font=ARABIC_FONT)
        year_ent.pack(fill="x", padx=16, pady=(0, 12))

        # Left Column: Directory Table + Refresh Button
        left_table = SectionCard(body)
        left_table.pack(side="left", fill="both", expand=True)

        top_bar = ctk.CTkFrame(left_table, fg_color="transparent")
        top_bar.pack(fill="x", padx=16, pady=(14, 10))
        ctk.CTkLabel(top_bar, text="سجل العملاء والسيارات", text_color=PALETTE["text_dark"], font=ARABIC_FONT).pack(side="right")

        search_var = ctk.StringVar()
        search_ent = ctk.CTkEntry(top_bar, textvariable=search_var, placeholder_text="بحث بالاسم أو الهاتف أو اللوحة...", width=230, height=34, justify="right", font=ARABIC_FONT_SM)
        search_ent.pack(side="left", padx=(0, 8))

        cols = ("سنة الصنع", "نوع السيارة", "رقم اللوحة", "رقم الهاتف", "اسم العميل", "الكود")
        tree = ttk.Treeview(left_table, columns=cols, show="headings", style="Modern.Treeview", height=14)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=105, anchor="center")

        def refresh_table(*_):
            tree.delete(*tree.get_children())
            q = f"%{search_var.get().strip()}%"
            conn = self.db.connect()
            rows = conn.execute("""
                SELECT COALESCE(v.year, '-'), COALESCE(v.make_model, '-'), COALESCE(v.plate_number, 'بدون سيارة'),
                       c.phone, c.name, c.id
                FROM customers c LEFT JOIN vehicles v ON c.id = v.customer_id
                WHERE c.name LIKE ? OR c.phone LIKE ? OR COALESCE(v.plate_number, '') LIKE ?
                ORDER BY c.id DESC
            """, (q, q, q)).fetchall()
            conn.close()
            for r in rows:
                tree.insert("", "end", values=tuple(r))

        def manual_refresh():
            search_var.set("")
            load_customers_dropdown()
            refresh_table()

        def add_customer():
            name, phone = c_name.get().strip(), c_phone.get().strip()
            if not name or not phone:
                messagebox.showwarning("بيانات ناقصة", "يرجى إدخال اسم العميل ورقم الهاتف.")
                return
            conn = self.db.connect()
            conn.execute("INSERT INTO customers (name, phone, created_at) VALUES (?, ?, ?)", (name, phone, datetime.now().strftime("%Y-%m-%d %H:%M")))
            conn.commit()
            conn.close()
            self.db.log_audit(self.user["username"], "إضافة عميل", f"تم تسجيل العميل {name} ({phone})")

            # Clear same input fields & refresh dropdown + table in-place
            c_name.delete(0, "end")
            c_phone.delete(0, "end")
            load_customers_dropdown()
            refresh_table()
            messagebox.showinfo("تم الحفظ", f"تم تسجيل العميل ({name}) بنجاح.")

        def add_vehicle():
            if owner_menu.get() not in cust_map or not plate_ent.get().strip() or not model_ent.get().strip():
                messagebox.showwarning("بيانات ناقصة", "يجب اختيار العميل وإدخال رقم اللوحة ونوع السيارة.")
                return
            try:
                conn = self.db.connect()
                conn.execute(
                    "INSERT INTO vehicles (customer_id, plate_number, make_model, year) VALUES (?, ?, ?, ?)",
                    (cust_map[owner_menu.get()], plate_ent.get().strip().upper(), model_ent.get().strip(), year_ent.get().strip()),
                )
                conn.commit()
                conn.close()
                self.db.log_audit(self.user["username"], "إضافة سيارة", f"تم تسجيل السيارة {plate_ent.get().strip()}")

                # Clear same vehicle fields & refresh table in-place
                plate_ent.delete(0, "end")
                model_ent.delete(0, "end")
                year_ent.delete(0, "end")
                refresh_table()
                messagebox.showinfo("تم الحفظ", "تم ربط السيارة بالعميل بنجاح.")
            except sqlite3.IntegrityError:
                messagebox.showerror("رقم مكرر", "رقم اللوحة مسجل بالفعل لسيارة أخرى.")

        PrimaryButton(c_card, text="حفظ بيانات العميل", command=add_customer, height=36, font=ARABIC_FONT).pack(fill="x", padx=16, pady=(0, 16))
        DarkButton(v_card, text="حفظ وربط السيارة", command=add_vehicle, height=36, font=ARABIC_FONT).pack(fill="x", padx=16, pady=(0, 16))
        PrimaryButton(top_bar, text="تحديث القائمة", command=manual_refresh, width=120, height=34, font=ARABIC_FONT_SM).pack(side="left")

        search_var.trace_add("write", refresh_table)
        refresh_table()
        tree.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    # -------------------------------------------------------------------------
    # 3. REPAIR ORDERS & AI (IN-PLACE RESET & REFRESH — NO DUPLICATION)
    # -------------------------------------------------------------------------
    def build_repair_orders(self):
        self._clear_scroll_area()
        self._header("أوامر الإصلاح والفحص الذكي", "تسجيل شكوى العميل، التكلفة التقديرية، خطوات الفحص المقترحة، ومتابعة حالة الصيانة")

        body = ctk.CTkFrame(self.page_scroll, fg_color="transparent")
        body.pack(fill="x", padx=20, pady=(0, 24))

        form = SectionCard(body, width=370)
        form.pack(side="right", fill="y", padx=(16, 0))

        ctk.CTkLabel(form, text="فتح أمر إصلاح جديد", text_color=PALETTE["text_dark"], font=ARABIC_FONT).pack(anchor="e", padx=16, pady=(14, 8))

        conn = self.db.connect()
        vehicles = conn.execute("SELECT v.id, v.plate_number, v.make_model, c.name FROM vehicles v JOIN customers c ON v.customer_id = c.id ORDER BY v.id DESC").fetchall()
        mechanics = conn.execute("SELECT id, name, specialty, status FROM mechanics").fetchall()
        conn.close()

        veh_map = {f"{v['plate_number']} ({v['make_model']}) - {v['name']}": v["id"] for v in vehicles}
        mech_map = {f"{m['name']} [{m['specialty']}]": m["id"] for m in mechanics}

        ctk.CTkLabel(form, text="اختر السيارة *", text_color=PALETTE["text_dark"], font=ARABIC_FONT_SM).pack(anchor="e", padx=16)
        veh_menu = ctk.CTkOptionMenu(form, values=list(veh_map.keys()) or ["لا توجد سيارات"], height=34, fg_color="#F4F4F5", text_color=PALETTE["text_dark"], button_color=PALETTE["yellow"], font=ARABIC_FONT_SM)
        veh_menu.pack(fill="x", padx=16, pady=(2, 8))

        ctk.CTkLabel(form, text="شكوى العميل *", text_color=PALETTE["text_dark"], font=ARABIC_FONT_SM).pack(anchor="e", padx=16)
        comp_box = ctk.CTkTextbox(form, height=65, border_width=1, border_color=PALETTE["border"], font=ARABIC_FONT_SM)
        comp_box.pack(fill="x", padx=16, pady=(2, 8))

        def run_ai_rec():
            txt = comp_box.get("1.0", "end").strip()
            if not txt:
                messagebox.showinfo("مساعد الفحص الذكي", "اكتب شكوى العميل أولاً لاقتراح خطوات الفحص والتكلفة التقديرية.")
                return
            if any(w in txt for w in ["فرامل", "صفارة", "رجة", "تيل", "طنابير"]):
                rec = "خطوات الفحص المقترحة:\n1. قياس سُمك تيل الفرامل الأمامي والخلفي.\n2. فحص استقامة الطنابير.\n3. مراجعة مستوى زيت الباكم والماستر."
                suggested_est = "1500"
            elif any(w in txt for w in ["سخونة", "حرارة", "مياه", "ردياتير", "موتور"]):
                rec = "خطوات الفحص المقترحة:\n1. كبس دورة التبريد للتأكد من عدم وجود تسريب.\n2. اختبار ثرموستات الحرارة ومروحة التبريد.\n3. فحص طرمبة المياه."
                suggested_est = "2000"
            elif any(w in txt for w in ["كهرباء", "بطارية", "مارش", "دينامو", "لمبة"]):
                rec = "خطوات الفحص المقترحة:\n1. فحص كفاءة البطارية وشحن الدينامو.\n2. كشف أعطال بالكمبيوتر (OBD-II).\n3. مراجعة الفيوزات والضفيرة."
                suggested_est = "900"
            else:
                rec = "خطوات الفحص المقترحة:\n1. عمل فحص شامل بالكمبيوتر.\n2. فحص ظاهري للمحرك والعفشة والسوائل.\n3. تجربة السيارة على الطريق لتحديد العطل."
                suggested_est = "1200"

            insp_box.delete("1.0", "end")
            insp_box.insert("1.0", rec)
            if not est_ent.get().strip() or est_ent.get().strip() == "0":
                est_ent.delete(0, "end")
                est_ent.insert(0, suggested_est)

        ctk.CTkButton(
            form,
            text="اقتراح خطوات الفحص والتكلفة بالذكاء الاصطناعي",
            command=run_ai_rec,
            height=34,
            fg_color=PALETTE["yellow_soft"],
            hover_color=PALETTE["yellow"],
            text_color=PALETTE["text_dark"],
            font=ARABIC_FONT_SM,
        ).pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkLabel(form, text="نتائج الفحص المبدئي", text_color=PALETTE["text_dark"], font=ARABIC_FONT_SM).pack(anchor="e", padx=16)
        insp_box = ctk.CTkTextbox(form, height=85, border_width=1, border_color=PALETTE["border"], font=ARABIC_FONT_SM)
        insp_box.pack(fill="x", padx=16, pady=(2, 8))

        ctk.CTkLabel(form, text="التكلفة التقديرية المبدئية (ج.م) *", text_color=PALETTE["text_dark"], font=ARABIC_FONT_SM).pack(anchor="e", padx=16)
        est_ent = ctk.CTkEntry(form, placeholder_text="أدخل التكلفة التقديرية للعميل...", height=36, justify="right", font=ARABIC_FONT)
        est_ent.pack(fill="x", padx=16, pady=(2, 10))

        ctk.CTkLabel(form, text="تعيين الفني المسؤول (صلاحية المدير)", text_color=PALETTE["text_dark"], font=ARABIC_FONT_SM).pack(anchor="e", padx=16)
        mech_menu = ctk.CTkOptionMenu(
            form,
            values=["غير محدد"] + list(mech_map.keys()),
            height=34,
            fg_color="#F4F4F5",
            text_color=PALETTE["text_dark"],
            button_color=PALETTE["yellow"],
            font=ARABIC_FONT_SM,
            state="normal" if self.is_owner else "disabled",
        )
        mech_menu.pack(fill="x", padx=16, pady=(2, 8))

        if self.is_owner:
            def ai_schedule():
                conn = self.db.connect()
                best = conn.execute("""
                    SELECT m.name, m.specialty, COUNT(r.id) as jobs
                    FROM mechanics m LEFT JOIN repair_orders r ON m.id = r.mechanic_id AND r.status NOT IN ('تم الإصلاح', 'تم التسليم')
                    GROUP BY m.id ORDER BY jobs ASC LIMIT 1
                """).fetchone()
                conn.close()
                if best:
                    mech_menu.set(f"{best['name']} [{best['specialty']}]")
                    messagebox.showinfo("الجدولة الذكية", f"الفني الأنسب والأقل انشغالاً: {best['name']} ({best['jobs']} سيارات حالياً)")

            DarkButton(form, text="اختيار أنسب فني بالذكاء الاصطناعي", command=ai_schedule, height=34, font=ARABIC_FONT_SM).pack(fill="x", padx=16, pady=(0, 10))

        right = SectionCard(body)
        right.pack(side="left", fill="both", expand=True)

        bar = ctk.CTkFrame(right, fg_color="transparent")
        bar.pack(fill="x", padx=16, pady=(14, 10))
        ctk.CTkLabel(bar, text="تحديث حالة السيارة:", text_color=PALETTE["text_dark"], font=ARABIC_FONT).pack(side="right")

        st_menu = ctk.CTkOptionMenu(
            bar,
            values=["تم الاستلام", "قيد الفحص", "قيد الإصلاح", "في انتظار قطع غيار", "متأخر", "تم الإصلاح", "تم التسليم"],
            height=34,
            fg_color="#F4F4F5",
            text_color=PALETTE["text_dark"],
            button_color=PALETTE["yellow"],
            font=ARABIC_FONT_SM,
        )
        st_menu.set("قيد الإصلاح")
        st_menu.pack(side="right", padx=10)

        cols = ("التكلفة التقديرية", "الحالة", "الفني", "الشكوى", "العميل", "رقم اللوحة", "رقم الأمر")
        tree = ttk.Treeview(right, columns=cols, show="headings", style="Modern.Treeview", height=16)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=105 if c not in ("الشكوى", "العميل") else 155, anchor="center")

        def refresh_orders_table():
            tree.delete(*tree.get_children())
            conn = self.db.connect()
            rows = conn.execute("""
                SELECT r.estimated_cost, r.status, COALESCE(m.name, 'غير محدد'), r.complaint, c.name, v.plate_number, r.id
                FROM repair_orders r JOIN vehicles v ON r.vehicle_id = v.id JOIN customers c ON v.customer_id = c.id
                LEFT JOIN mechanics m ON r.mechanic_id = m.id ORDER BY r.id DESC
            """).fetchall()
            conn.close()
            for r in rows:
                tree.insert("", "end", values=(f"{r[0]:.2f} ج.م", r[1], r[2], r[3], r[4], r[5], r[6]))

        def submit_order():
            if veh_menu.get() not in veh_map:
                messagebox.showwarning("تنبيه", "يرجى اختيار سيارة مسجلة أولاً.")
                return
            if not comp_box.get("1.0", "end").strip():
                messagebox.showwarning("تنبيه", "يرجى كتابة شكوى العميل.")
                return
            try:
                est = float(est_ent.get().strip() or 0)
            except ValueError:
                messagebox.showerror("خطأ", "التكلفة التقديرية يجب أن تكون رقماً صحيحاً.")
                return

            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            mid = mech_map.get(mech_menu.get())
            conn = self.db.connect()
            conn.execute("""
                INSERT INTO repair_orders (vehicle_id, mechanic_id, complaint, inspection_notes, status, estimated_cost, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'تم الاستلام', ?, ?, ?)
            """, (veh_map[veh_menu.get()], mid, comp_box.get("1.0", "end").strip(), insp_box.get("1.0", "end").strip(), est, now, now))
            conn.commit()
            conn.close()
            self.db.log_audit(self.user["username"], "أمر إصلاح جديد", f"تم فتح أمر إصلاح للسيارة {veh_menu.get()} بتكلفة تقديرية {est} ج.م")

            # Clear the same fields & refresh table in-place
            comp_box.delete("1.0", "end")
            insp_box.delete("1.0", "end")
            est_ent.delete(0, "end")
            mech_menu.set("غير محدد")
            refresh_orders_table()
            messagebox.showinfo("تم الحفظ", "تم فتح أمر الإصلاح بنجاح.")

        def apply_status():
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("اختر أمراً", "اضغط على أمر الإصلاح من الجدول أولاً.")
                return
            oid = tree.item(sel[0])["values"][6]
            conn = self.db.connect()
            conn.execute("UPDATE repair_orders SET status = ?, updated_at = ? WHERE id = ?", (st_menu.get(), datetime.now().strftime("%Y-%m-%d %H:%M"), oid))
            conn.commit()
            conn.close()
            self.db.log_audit(self.user["username"], "تحديث حالة", f"تغيير حالة الأمر #{oid} إلى {st_menu.get()}")
            refresh_orders_table()

        PrimaryButton(form, text="حفظ وفتح أمر الإصلاح", command=submit_order, height=40, font=ARABIC_FONT).pack(fill="x", padx=16, pady=(4, 16))
        PrimaryButton(bar, text="تحديث الحالة", command=apply_status, width=130, height=34, font=ARABIC_FONT_SM).pack(side="right")

        refresh_orders_table()
        tree.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    # -------------------------------------------------------------------------
    # 4. INVOICES & PAYMENTS (IN-PLACE RESET & REFRESH — NO DUPLICATION)
    # -------------------------------------------------------------------------
    def build_billing(self):
        self._clear_scroll_area()
        self._header("الفواتير والمدفوعات", "تسجيل التكلفة الفعلية (المصنعية وقطع الغيار)، إصدار الفاتورة، وحساب المبلغ المتبقي")

        body = ctk.CTkFrame(self.page_scroll, fg_color="transparent")
        body.pack(fill="x", padx=20, pady=(0, 24))

        editor = SectionCard(body, width=340)
        editor.pack(side="right", fill="y", padx=(16, 0))

        ctk.CTkLabel(editor, text="حساب التكلفة وإصدار الفاتورة", text_color=PALETTE["text_dark"], font=ARABIC_FONT).pack(anchor="e", padx=16, pady=(14, 10))

        sel_id = ctk.StringVar(value="اختر أمر إصلاح من الجدول")
        ctk.CTkLabel(editor, textvariable=sel_id, fg_color=PALETTE["yellow_soft"], text_color=PALETTE["text_dark"], corner_radius=6, height=34, font=ARABIC_FONT_SM).pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(editor, text="تكلفة المصنعية الفعلية (ج.م)", text_color=PALETTE["text_dark"], font=ARABIC_FONT_SM).pack(anchor="e", padx=16)
        labor_ent = ctk.CTkEntry(editor, placeholder_text="0.00", height=36, justify="right", font=ARABIC_FONT)
        labor_ent.pack(fill="x", padx=16, pady=(2, 10))

        ctk.CTkLabel(editor, text="تكلفة قطع الغيار الفعلية (ج.م)", text_color=PALETTE["text_dark"], font=ARABIC_FONT_SM).pack(anchor="e", padx=16)
        parts_ent = ctk.CTkEntry(editor, placeholder_text="0.00", height=36, justify="right", font=ARABIC_FONT)
        parts_ent.pack(fill="x", padx=16, pady=(2, 10))

        ctk.CTkLabel(editor, text="المبلغ المدفوع من العميل (ج.م)", text_color=PALETTE["text_dark"], font=ARABIC_FONT_SM).pack(anchor="e", padx=16)
        paid_ent = ctk.CTkEntry(editor, placeholder_text="0.00", height=36, justify="right", font=ARABIC_FONT)
        paid_ent.pack(fill="x", padx=16, pady=(2, 16))

        right = SectionCard(body)
        right.pack(side="left", fill="both", expand=True)

        cols = ("المتبقي", "المدفوع", "الإجمالي", "قطع الغيار", "المصنعية", "التقديري", "اللوحة", "العميل", "رقم الأمر")
        tree = ttk.Treeview(right, columns=cols, show="headings", style="Modern.Treeview", height=14)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=85 if c != "العميل" else 140, anchor="center")

        def refresh_billing_table():
            tree.delete(*tree.get_children())
            conn = self.db.connect()
            rows = conn.execute("""
                SELECT r.balance_due, r.paid_amount, r.total_cost, r.parts_cost, r.labor_cost, r.estimated_cost, v.plate_number, c.name, r.id
                FROM repair_orders r JOIN vehicles v ON r.vehicle_id = v.id JOIN customers c ON v.customer_id = c.id ORDER BY r.id DESC
            """).fetchall()
            conn.close()
            for r in rows:
                tree.insert("", "end", values=(f"{r[0]:.2f}", f"{r[1]:.2f}", f"{r[2]:.2f}", f"{r[3]:.2f}", f"{r[4]:.2f}", f"{r[5]:.2f}", r[6], r[7], r[8]))

        def save_billing():
            if not sel_id.get().isdigit():
                messagebox.showwarning("اختر أمراً", "اضغط على صف من الجدول أولاً.")
                return
            try:
                oid = int(sel_id.get())
                labor = float(labor_ent.get() or 0)
                parts = float(parts_ent.get() or 0)
                paid = float(paid_ent.get() or 0)
            except ValueError:
                messagebox.showerror("خطأ", "يرجى إدخال أرقام صحيحة.")
                return

            total = labor + parts
            balance = max(0.0, total - paid)
            conn = self.db.connect()
            conn.execute("""
                UPDATE repair_orders SET labor_cost=?, parts_cost=?, total_cost=?, paid_amount=?, balance_due=?, updated_at=? WHERE id=?
            """, (labor, parts, total, paid, balance, datetime.now().strftime("%Y-%m-%d %H:%M"), oid))
            conn.commit()
            conn.close()
            self.db.log_audit(self.user["username"], "تحديث فاتورة", f"أمر #{oid}: الإجمالي={total:.2f}، المدفوع={paid:.2f}، المتبقي={balance:.2f}")

            # Reset fields & refresh table in-place
            sel_id.set("اختر أمر إصلاح من الجدول")
            labor_ent.delete(0, "end")
            parts_ent.delete(0, "end")
            paid_ent.delete(0, "end")
            refresh_billing_table()
            messagebox.showinfo("تم حفظ الفاتورة", f"إجمالي الفاتورة: {total:.2f} ج.م\nالمدفوع: {paid:.2f} ج.م\nالمتبقي على العميل: {balance:.2f} ج.م")

        PrimaryButton(editor, text="حفظ الفاتورة والمدفوعات", command=save_billing, height=40, font=ARABIC_FONT).pack(fill="x", padx=16, pady=(0, 16))

        def on_pick(_):
            sel = tree.selection()
            if sel:
                v = tree.item(sel[0])["values"]
                sel_id.set(str(v[8]))
                for ent, idx in [(labor_ent, 4), (parts_ent, 3), (paid_ent, 1)]:
                    ent.delete(0, "end")
                    ent.insert(0, str(v[idx]))

        tree.bind("<<TreeviewSelect>>", on_pick)
        refresh_billing_table()
        tree.pack(fill="both", expand=True, padx=16, pady=16)

    # -------------------------------------------------------------------------
    # 5. OWNER ADMIN
    # -------------------------------------------------------------------------
    def build_owner_admin(self):
        self._clear_scroll_area()
        self._header("إدارة المدير والتقارير", "التقارير المالية، تحليل الأعطال المتكررة، سجل المراقبة، والنسخ الاحتياطي")

        toolbar = SectionCard(self.page_scroll)
        toolbar.pack(fill="x", padx=20, pady=(0, 14))
        btn_row = ctk.CTkFrame(toolbar, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=12)

        def show_report():
            conn = self.db.connect()
            s = conn.execute("""
                SELECT COUNT(*) as cnt, COALESCE(SUM(labor_cost),0) as lab, COALESCE(SUM(parts_cost),0) as prt,
                       COALESCE(SUM(total_cost),0) as tot, COALESCE(SUM(paid_amount),0) as paid, COALESCE(SUM(balance_due),0) as due
                FROM repair_orders
            """).fetchone()
            conn.close()
            console.delete("1.0", "end")
            console.insert("end", f"=== التقرير المالي والتشغيلي - WE CAN FIX IT ===\n\nإجمالي أوامر الإصلاح : {s['cnt']}\nإيرادات المصنعية      : {s['lab']:,.2f} ج.م\nإيرادات قطع الغيار    : {s['prt']:,.2f} ج.م\nإجمالي الفواتير       : {s['tot']:,.2f} ج.م\nالمبالغ المحصلة       : {s['paid']:,.2f} ج.م\nالمبالغ المتبقية      : {s['due']:,.2f} ج.م\n")
            self.db.log_audit(self.user["username"], "تقرير مالي", "تم استخراج التقرير المالي للورشة")

        def show_predictive_ai():
            conn = self.db.connect()
            rows = conn.execute("""
                SELECT v.make_model, r.complaint, COUNT(*) as freq
                FROM repair_orders r JOIN vehicles v ON r.vehicle_id = v.id
                GROUP BY v.make_model, r.complaint ORDER BY freq DESC
            """).fetchall()
            conn.close()
            console.delete("1.0", "end")
            console.insert("end", "=== تحليل الأعطال المتكررة بالذكاء الاصطناعي ===\n\n")
            for r in rows:
                console.insert("end", f"• السيارة: {r['make_model']} | العطل: {r['complaint']} (تكرار: {r['freq']} مرة)\n")
            self.db.log_audit(self.user["username"], "تحليل ذكي", "تشغيل تحليل الأعطال المتكررة")

        def backup_db():
            dest = filedialog.asksaveasfilename(defaultextension=".db", initialfile=f"نسخة_احتياطية_WeCanFixIt_{datetime.now().strftime('%Y%m%d')}.db")
            if dest:
                shutil.copy2(DB_NAME, dest)
                self.db.log_audit(self.user["username"], "نسخ احتياطي", f"حفظ نسخة احتياطية: {os.path.basename(dest)}")
                messagebox.showinfo("تم النسخ", "تم حفظ النسخة الاحتياطية من قاعدة البيانات بنجاح.")

        PrimaryButton(btn_row, text="تقرير الإيرادات والأرباح", command=show_report, width=175, font=ARABIC_FONT_SM).pack(side="right", padx=(8, 0))
        DarkButton(btn_row, text="تحليل الأعطال المتكررة", command=show_predictive_ai, width=175, font=ARABIC_FONT_SM).pack(side="right", padx=(8, 0))
        ctk.CTkButton(btn_row, text="نسخة احتياطية لقاعدة البيانات", command=backup_db, height=38, corner_radius=8, fg_color="#E4E4E7", hover_color="#D4D4D8", text_color=PALETTE["text_dark"], font=ARABIC_FONT_SM).pack(side="right")

        split = ctk.CTkFrame(self.page_scroll, fg_color="transparent")
        split.pack(fill="x", padx=20, pady=(0, 24))

        left_card = SectionCard(split)
        left_card.pack(side="right", fill="both", expand=True, padx=(12, 0))
        ctk.CTkLabel(left_card, text="شاشة التقارير والتحليل", text_color=PALETTE["text_dark"], font=ARABIC_FONT).pack(anchor="e", padx=16, pady=(12, 8))
        console = ctk.CTkTextbox(left_card, height=280, font=ARABIC_FONT, fg_color="#FAFAFA")
        console.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        right_card = SectionCard(split)
        right_card.pack(side="left", fill="both", expand=True)
        ctk.CTkLabel(right_card, text="سجل مراقبة العمليات (Audit Trail)", text_color=PALETTE["text_dark"], font=ARABIC_FONT).pack(anchor="e", padx=16, pady=(12, 8))

        acols = ("التفاصيل", "الإجراء", "المستخدم", "الوقت")
        atree = ttk.Treeview(right_card, columns=acols, show="headings", style="Modern.Treeview", height=12)
        for c in acols:
            atree.heading(c, text=c)
            atree.column(c, width=105 if c != "التفاصيل" else 210, anchor="center")

        conn = self.db.connect()
        for lg in conn.execute("SELECT details, action, username, timestamp FROM audit_logs ORDER BY id DESC LIMIT 40").fetchall():
            atree.insert("", "end", values=tuple(lg))
        conn.close()
        atree.pack(fill="both", expand=True, padx=16, pady=(0, 16))