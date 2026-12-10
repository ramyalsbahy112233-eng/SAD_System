import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "car_workshop.db"


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class DatabaseManager:
    def __init__(self, db_path: str = DB_NAME):
        self.db_path = db_path
        self.init_db()

    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db(self):
        conn = self.connect()
        cur = conn.cursor()

        cur.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('Owner', 'Employee'))
            );

            CREATE TABLE IF NOT EXISTS mechanics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialty TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'متاح'
            );

            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                plate_number TEXT UNIQUE NOT NULL,
                make_model TEXT NOT NULL,
                year TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS repair_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id INTEGER NOT NULL,
                mechanic_id INTEGER,
                complaint TEXT NOT NULL,
                inspection_notes TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'تم الاستلام',
                estimated_cost REAL DEFAULT 0.0,
                labor_cost REAL DEFAULT 0.0,
                parts_cost REAL DEFAULT 0.0,
                total_cost REAL DEFAULT 0.0,
                paid_amount REAL DEFAULT 0.0,
                balance_due REAL DEFAULT 0.0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE,
                FOREIGN KEY (mechanic_id) REFERENCES mechanics(id)
            );

            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT NOT NULL,
                timestamp TEXT NOT NULL
            );
        """)

        if cur.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            cur.executemany(
                "INSERT INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
                [
                    ("owner", hash_password("owner123"), "صاحب الورشة (المدير)", "Owner"),
                    ("employee", hash_password("emp123"), "موظف الاستقبال", "Employee"),
                ],
            )

        if cur.execute("SELECT COUNT(*) FROM mechanics").fetchone()[0] == 0:
            cur.executemany(
                "INSERT INTO mechanics (name, specialty, status) VALUES (?, ?, ?)",
                [
                    ("أحمد حسن", "ميكانيكا وموتور", "متاح"),
                    ("محمود علي", "كهرباء وفحص كمبيوتر", "متاح"),
                    ("طارق سمير", "عفشة وفرامل", "مشغول"),
                ],
            )

        if cur.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            cur.execute("INSERT INTO customers (name, phone, created_at) VALUES (?, ?, ?)", ("عمر خالد", "01012345678", now))
            c1 = cur.lastrowid
            cur.execute("INSERT INTO customers (name, phone, created_at) VALUES (?, ?, ?)", ("كريم نبيل", "01198765432", now))
            c2 = cur.lastrowid

            cur.execute("INSERT INTO vehicles (customer_id, plate_number, make_model, year) VALUES (?, ?, ?, ?)", (c1, "أ ب ج 1234", "تويوتا كورولا", "2020"))
            v1 = cur.lastrowid
            cur.execute("INSERT INTO vehicles (customer_id, plate_number, make_model, year) VALUES (?, ?, ?, ?)", (c2, "س ص ع 9876", "هيونداي إلنترا", "2019"))
            v2 = cur.lastrowid

            cur.execute("""
                INSERT INTO repair_orders
                (vehicle_id, mechanic_id, complaint, inspection_notes, status, estimated_cost, labor_cost, parts_cost, total_cost, paid_amount, balance_due, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (v1, 3, "صفارة ورجة في الفرامل", "تآكل تيل الفرامل الأمامي ويحتاج تغيير", "قيد الإصلاح", 1800.0, 500.0, 1250.0, 1750.0, 1000.0, 750.0, now, now))

            cur.execute("""
                INSERT INTO repair_orders
                (vehicle_id, mechanic_id, complaint, inspection_notes, status, estimated_cost, labor_cost, parts_cost, total_cost, paid_amount, balance_due, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (v2, 1, "سخونة الموتور في الزحمة", "تغيير ثرموستات وتنظيف دورة التبريد", "تم الإصلاح", 2200.0, 700.0, 1400.0, 2100.0, 2100.0, 0.0, now, now))

            cur.execute(
                "INSERT INTO audit_logs (username, action, details, timestamp) VALUES (?, ?, ?, ?)",
                ("system", "تهيئة النظام", "تم إنشاء قاعدة البيانات المحلية وإضافة البيانات التجريبية", now),
            )

        conn.commit()
        conn.close()

    def log_audit(self, username: str, action: str, details: str):
        conn = self.connect()
        conn.execute(
            "INSERT INTO audit_logs (username, action, details, timestamp) VALUES (?, ?, ?, ?)",
            (username, action, details, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()
        conn.close()