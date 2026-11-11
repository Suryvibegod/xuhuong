"""Build the demo database: a made-up Vietnamese electronics retail chain (SQLite).

    uv run --locked python demo/build_retail_db.py            # writes demo/retail_vn.sqlite

All data is synthetic and generated from a fixed seed, so the file is identical on every machine. Two kinds
of mess are put in on purpose, because they are what makes real databases hard for Text-to-SQL:
  * `customers.city` was "typed by hand": Ho Chi Minh City appears under three spellings;
  * a few products have a much higher return rate than the rest.
"""
from __future__ import annotations

import random
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "retail_vn.sqlite"
SEED = 2026
FIRST_DAY, LAST_DAY = date(2025, 1, 1), date(2026, 10, 31)

SCHEMA = """
CREATE TABLE stores (
    store_id INTEGER PRIMARY KEY,
    store_name TEXT NOT NULL,
    city TEXT NOT NULL,
    region TEXT NOT NULL,
    opened_date TEXT NOT NULL
);
CREATE TABLE employees (
    emp_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    store_id INTEGER NOT NULL REFERENCES stores(store_id),
    role TEXT NOT NULL,
    hired_date TEXT NOT NULL
);
CREATE TABLE customers (
    cust_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    gender TEXT NOT NULL,
    birth_year INTEGER NOT NULL,
    city TEXT NOT NULL,
    tier TEXT NOT NULL,
    joined_date TEXT NOT NULL
);
CREATE TABLE categories (
    cat_id INTEGER PRIMARY KEY,
    cat_name TEXT NOT NULL
);
CREATE TABLE products (
    prod_id INTEGER PRIMARY KEY,
    prod_name TEXT NOT NULL,
    cat_id INTEGER NOT NULL REFERENCES categories(cat_id),
    brand TEXT NOT NULL,
    list_price INTEGER NOT NULL,
    cost_price INTEGER NOT NULL,
    warranty_months INTEGER NOT NULL
);
CREATE TABLE promotions (
    promo_id INTEGER PRIMARY KEY,
    promo_name TEXT NOT NULL,
    discount_pct REAL NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    cust_id INTEGER NOT NULL REFERENCES customers(cust_id),
    store_id INTEGER NOT NULL REFERENCES stores(store_id),
    emp_id INTEGER NOT NULL REFERENCES employees(emp_id),
    order_date TEXT NOT NULL,
    status TEXT NOT NULL,
    channel TEXT NOT NULL,
    promo_id INTEGER REFERENCES promotions(promo_id)
);
CREATE TABLE order_items (
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    prod_id INTEGER NOT NULL REFERENCES products(prod_id),
    qty INTEGER NOT NULL,
    unit_price INTEGER NOT NULL,
    PRIMARY KEY (order_id, prod_id)
);
CREATE TABLE returns (
    return_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    prod_id INTEGER NOT NULL REFERENCES products(prod_id),
    qty INTEGER NOT NULL,
    return_date TEXT NOT NULL,
    reason TEXT NOT NULL,
    refund_amount INTEGER NOT NULL
);
"""

# Column notes shown to the model, in the style of the BIRD database descriptions.
DESCRIPTIONS = {
    "stores": {"store_id": "mã cửa hàng", "store_name": "tên cửa hàng", "city": "thành phố đặt cửa hàng",
               "region": "vùng miền: Miền Bắc, Miền Trung, Miền Nam", "opened_date": "ngày khai trương, dạng YYYY-MM-DD"},
    "employees": {"emp_id": "mã nhân viên", "full_name": "họ tên nhân viên", "store_id": "cửa hàng nơi làm việc",
                  "role": "chức danh", "hired_date": "ngày vào làm, dạng YYYY-MM-DD"},
    "customers": {"cust_id": "mã khách hàng", "full_name": "họ tên khách hàng", "gender": "giới tính", "birth_year": "năm sinh",
                  "city": "thành phố nơi ở, do nhân viên nhập tay", "tier": "hạng thành viên",
                  "joined_date": "ngày đăng ký thành viên, dạng YYYY-MM-DD"},
    "categories": {"cat_id": "mã danh mục", "cat_name": "tên danh mục sản phẩm"},
    "products": {"prod_id": "mã sản phẩm", "prod_name": "tên sản phẩm", "cat_id": "danh mục", "brand": "thương hiệu",
                 "list_price": "giá niêm yết (VND)", "cost_price": "giá vốn (VND)", "warranty_months": "số tháng bảo hành"},
    "promotions": {"promo_id": "mã chương trình khuyến mãi", "promo_name": "tên chương trình",
                   "discount_pct": "phần trăm giảm giá, ví dụ 10.0 nghĩa là giảm 10%", "start_date": "ngày bắt đầu",
                   "end_date": "ngày kết thúc"},
    "orders": {"order_id": "mã đơn hàng", "cust_id": "khách đặt hàng", "store_id": "cửa hàng bán",
               "emp_id": "nhân viên bán hàng phụ trách", "order_date": "ngày đặt hàng, dạng YYYY-MM-DD",
               "status": "trạng thái đơn", "channel": "kênh bán", "promo_id": "khuyến mãi áp dụng, NULL nếu không có"},
    "order_items": {"order_id": "đơn hàng", "prod_id": "sản phẩm", "qty": "số lượng mua",
                    "unit_price": "đơn giá thực bán sau giảm giá (VND)"},
    "returns": {"return_id": "mã lần trả hàng", "order_id": "đơn hàng gốc", "prod_id": "sản phẩm bị trả", "qty": "số lượng trả",
                "return_date": "ngày trả, dạng YYYY-MM-DD", "reason": "lý do trả hàng", "refund_amount": "số tiền hoàn lại (VND)"},
}

STORES = [
    ("Điện Máy Sao Việt Quận 1", "TP. Hồ Chí Minh", "Miền Nam"), ("Điện Máy Sao Việt Thủ Đức", "TP. Hồ Chí Minh", "Miền Nam"),
    ("Điện Máy Sao Việt Tân Bình", "TP. Hồ Chí Minh", "Miền Nam"), ("Điện Máy Sao Việt Cầu Giấy", "Hà Nội", "Miền Bắc"),
    ("Điện Máy Sao Việt Hoàn Kiếm", "Hà Nội", "Miền Bắc"), ("Điện Máy Sao Việt Hải Châu", "Đà Nẵng", "Miền Trung"),
    ("Điện Máy Sao Việt Ninh Kiều", "Cần Thơ", "Miền Nam"), ("Điện Máy Sao Việt Lê Chân", "Hải Phòng", "Miền Bắc"),
    ("Điện Máy Sao Việt Biên Hòa", "Biên Hòa", "Miền Nam"), ("Điện Máy Sao Việt Nha Trang", "Nha Trang", "Miền Trung"),
]
CATEGORIES = {
    "Điện thoại": (["Samsung", "Apple", "Xiaomi", "OPPO"], (4_000_000, 34_000_000), [12, 12, 18, 24]),
    "Laptop": (["Dell", "ASUS", "Apple", "Lenovo", "HP"], (12_000_000, 52_000_000), [12, 24, 24, 36]),
    "Tivi": (["Samsung", "LG", "Sony", "TCL"], (6_000_000, 45_000_000), [24, 24, 36]),
    "Tủ lạnh": (["Samsung", "LG", "Panasonic", "Toshiba"], (5_500_000, 38_000_000), [24, 24, 36]),
    "Máy giặt": (["LG", "Electrolux", "Panasonic", "Toshiba"], (5_000_000, 26_000_000), [24, 24, 36]),
    "Điều hòa": (["Daikin", "Panasonic", "LG", "Casper"], (6_500_000, 30_000_000), [12, 24, 36]),
    "Phụ kiện": (["Anker", "Sony", "JBL", "Xiaomi", "Logitech"], (150_000, 4_500_000), [6, 12, 12]),
    "Gia dụng": (["Sunhouse", "Philips", "Kangaroo", "Panasonic"], (350_000, 7_500_000), [12, 12, 24]),
}
PRODUCTS_PER_CATEGORY = 15
SURNAMES = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ", "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý"]
MIDDLE = {"Nam": ["Văn", "Hữu", "Đức", "Minh", "Quốc", "Thanh", "Gia"], "Nữ": ["Thị", "Ngọc", "Thu", "Mỹ", "Kim", "Thanh", "Bảo"]}
GIVEN = {"Nam": ["An", "Bình", "Cường", "Dũng", "Hải", "Hùng", "Khoa", "Long", "Nam", "Phúc", "Quân", "Sơn", "Tuấn", "Vinh", "Khang", "Tâm"],
         "Nữ": ["Anh", "Chi", "Dung", "Hà", "Hạnh", "Hương", "Lan", "Linh", "Mai", "My", "Ngân", "Nhung", "Thảo", "Trang", "Vy", "Yến"]}
CUSTOMER_CITIES = [("TP. Hồ Chí Minh", 30), ("Hà Nội", 22), ("Đà Nẵng", 9), ("Cần Thơ", 7), ("Hải Phòng", 7), ("Biên Hòa", 7),
                   ("Nha Trang", 6), ("Huế", 4), ("Vũng Tàu", 4), ("Thủ Dầu Một", 4)]
HCMC_SPELLINGS = [("TP. Hồ Chí Minh", 62), ("TP.HCM", 24), ("Hồ Chí Minh", 14)]
TIERS = [("Thường", 58), ("Bạc", 25), ("Vàng", 13), ("Kim cương", 4)]
PROMOTIONS = [
    ("Tết Sum Vầy 2025", 10.0, "2025-01-10", "2025-02-05"), ("Hè Rực Rỡ 2025", 8.0, "2025-06-01", "2025-06-30"),
    ("Tựu Trường 2025", 12.0, "2025-08-15", "2025-09-10"), ("Sale 11.11 2025", 15.0, "2025-11-08", "2025-11-12"),
    ("Black Friday 2025", 18.0, "2025-11-24", "2025-11-30"), ("Tết Sum Vầy 2026", 10.0, "2026-01-28", "2026-02-22"),
    ("Hè Rực Rỡ 2026", 8.0, "2026-06-01", "2026-06-30"), ("Tựu Trường 2026", 12.0, "2026-08-15", "2026-09-10"),
    ("Sinh Nhật Sao Việt", 20.0, "2026-10-01", "2026-10-07"),
]
RETURN_REASONS = [("Lỗi kỹ thuật", 45), ("Không đúng mô tả", 20), ("Đổi ý", 25), ("Giao nhầm hàng", 10)]
N_CUSTOMERS, N_ORDERS = 2400, 14000
LEMON_PRODUCTS = 4          # products with an unusually high return rate
BASE_RETURN_RATE, LEMON_RETURN_RATE = 0.035, 0.22


def weighted(rng: random.Random, pairs):
    return rng.choices([p[0] for p in pairs], weights=[p[1] for p in pairs])[0]


def person(rng: random.Random) -> tuple[str, str]:
    gender = rng.choice(["Nam", "Nữ"])
    return f"{rng.choice(SURNAMES)} {rng.choice(MIDDLE[gender])} {rng.choice(GIVEN[gender])}", gender


def day_between(rng: random.Random, start: date, end: date) -> date:
    return start + timedelta(days=rng.randrange((end - start).days + 1))


def build(path: Path = DB_PATH) -> Path:
    rng = random.Random(SEED)
    path.unlink(missing_ok=True)
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)

    stores = [(i, name, city, region, day_between(rng, date(2015, 1, 1), date(2023, 12, 31)).isoformat())
              for i, (name, city, region) in enumerate(STORES, 1)]
    con.executemany("INSERT INTO stores VALUES (?,?,?,?,?)", stores)

    employees, sellers = [], {}
    for store_id, *_ in stores:
        roles = ["Quản lý"] + ["Bán hàng"] * rng.randint(4, 6) + ["Thu ngân"] * rng.randint(1, 2) + ["Kỹ thuật"]
        for role in roles:
            emp_id = len(employees) + 1
            employees.append((emp_id, person(rng)[0], store_id, role, day_between(rng, date(2016, 1, 1), date(2025, 6, 30)).isoformat()))
            if role == "Bán hàng":
                sellers.setdefault(store_id, []).append((emp_id, rng.uniform(0.5, 2.0)))  # uneven sales talent
    con.executemany("INSERT INTO employees VALUES (?,?,?,?,?)", employees)

    customers = []
    for cust_id in range(1, N_CUSTOMERS + 1):
        name, gender = person(rng)
        city = weighted(rng, CUSTOMER_CITIES)
        if city == "TP. Hồ Chí Minh":
            city = weighted(rng, HCMC_SPELLINGS)
        customers.append((cust_id, name, gender, rng.randint(1958, 2006), city, weighted(rng, TIERS),
                          day_between(rng, date(2019, 1, 1), date(2026, 9, 30)).isoformat()))
    con.executemany("INSERT INTO customers VALUES (?,?,?,?,?,?,?)", customers)

    con.executemany("INSERT INTO categories VALUES (?,?)", [(i, n) for i, n in enumerate(CATEGORIES, 1)])
    products = []
    for cat_id, (cat_name, (brands, (low, high), warranties)) in enumerate(CATEGORIES.items(), 1):
        for n in range(1, PRODUCTS_PER_CATEGORY + 1):
            prod_id = len(products) + 1
            brand = rng.choice(brands)
            price = round(rng.uniform(low, high) / 10_000) * 10_000 + prod_id * 1_000  # distinct prices
            cost = round(price * rng.uniform(0.62, 0.86) / 1_000) * 1_000
            products.append((prod_id, f"{cat_name} {brand} {rng.choice('ABCDEFGHKMNPRSTX')}{rng.randint(10, 99)}{n:02d}", cat_id, brand,
                             price, cost, rng.choice(warranties)))
    con.executemany("INSERT INTO products VALUES (?,?,?,?,?,?,?)", products)
    popularity = [rng.uniform(0.3, 3.0) * (2.2 if p[2] in (1, 7) else 1.0) for p in products]  # phones and accessories sell more
    lemons = set(rng.sample(range(1, len(products) + 1), LEMON_PRODUCTS))

    promos = [(i, *p) for i, p in enumerate(PROMOTIONS, 1)]
    con.executemany("INSERT INTO promotions VALUES (?,?,?,?,?)", promos)

    store_weights = [rng.uniform(0.6, 1.8) for _ in stores]
    customer_weights = [rng.paretovariate(1.6) for _ in customers]
    total_days = (LAST_DAY - FIRST_DAY).days
    orders, items, returns = [], [], []
    order_days = sorted(FIRST_DAY + timedelta(days=min(total_days, int(rng.betavariate(1.25, 1.0) * (total_days + 1))))
                        for _ in range(N_ORDERS))  # business grows over time
    for order_id, day in enumerate(order_days, 1):
        store_id = rng.choices(range(1, len(stores) + 1), weights=store_weights)[0]
        emp_id = rng.choices([s[0] for s in sellers[store_id]], weights=[s[1] for s in sellers[store_id]])[0]
        cust_id = rng.choices(range(1, N_CUSTOMERS + 1), weights=customer_weights)[0]
        if (LAST_DAY - day).days <= 6 and rng.random() < 0.6:
            status = "Đang giao"
        else:
            status = "Đã hủy" if rng.random() < 0.09 else "Hoàn thành"
        channel = "Online" if rng.random() < 0.36 else "Tại cửa hàng"
        active = [p for p in promos if p[3] <= day.isoformat() <= p[4]]
        promo = rng.choice(active) if active and rng.random() < 0.55 else None
        orders.append((order_id, cust_id, store_id, emp_id, day.isoformat(), status, channel, promo[0] if promo else None))
        chosen = set()
        for _ in range(rng.choices([1, 2, 3, 4], weights=[55, 28, 12, 5])[0]):
            chosen.add(rng.choices(range(1, len(products) + 1), weights=popularity)[0])
        for prod_id in sorted(chosen):
            product = products[prod_id - 1]
            qty = rng.choices([1, 2, 3, 4], weights=[40, 35, 18, 7])[0] if product[2] == 7 else rng.choices([1, 2], weights=[88, 12])[0]
            unit_price = round(product[4] * (1 - (promo[2] / 100 if promo else 0)) / 1_000) * 1_000
            items.append((order_id, prod_id, qty, unit_price))
            rate = LEMON_RETURN_RATE if prod_id in lemons else BASE_RETURN_RATE
            if channel == "Online":
                rate *= 1.6
            if status == "Hoàn thành" and rng.random() < rate:
                back = rng.randint(1, qty)
                return_day = day + timedelta(days=rng.randint(1, 14))
                if return_day <= LAST_DAY:
                    returns.append((len(returns) + 1, order_id, prod_id, back, return_day.isoformat(),
                                    weighted(rng, RETURN_REASONS), back * unit_price))
    con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?)", orders)
    con.executemany("INSERT INTO order_items VALUES (?,?,?,?)", items)
    con.executemany("INSERT INTO returns VALUES (?,?,?,?,?,?,?)", returns)
    con.commit()
    con.execute("VACUUM")
    con.close()
    return path


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    target = build()
    con = sqlite3.connect(target)
    for table in DESCRIPTIONS:
        print(f"{table:<12} {con.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]:>7} rows")
    con.close()
    print("wrote", target)
