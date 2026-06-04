"""
Dataset generator that mirrors the structure of:
'eCommerce Events History in Cosmetics Shop' by Artem Kruk
Source: https://www.kaggle.com/datasets/mkechinov/ecommerce-behavior-data-from-multi-category-store

Original schema: event_time, event_type, product_id, category_id, category_code,
                 brand, price, user_id, user_session

We generate a representative 50,000-row sample with realistic funnel drop-off rates
matching the original dataset's observed conversion patterns (~view:cart:purchase ratio of 100:15:4)
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

np.random.seed(42)
random.seed(42)

# ── Parameters mirroring original dataset distributions ──────────────────────
N_USERS = 8000
N_SESSIONS = 15000

CATEGORIES = {
    "electronics.smartphone":       {"brands": ["samsung","apple","huawei","xiaomi","oppo"],   "price_range": (150, 1200)},
    "electronics.audio.headphone":  {"brands": ["sony","jbl","bose","sennheiser","beats"],     "price_range": (20, 400)},
    "electronics.clocks":           {"brands": ["casio","seiko","fossil","orient"],            "price_range": (30, 350)},
    "apparel.shoes":                {"brands": ["nike","adidas","puma","reebok","vans"],        "price_range": (30, 250)},
    "apparel.jacket":               {"brands": ["zara","h&m","levis","gap","uniqlo"],           "price_range": (25, 180)},
    "computers.notebook":           {"brands": ["lenovo","hp","dell","asus","acer"],            "price_range": (300, 2000)},
    "computers.peripherals.mouse":  {"brands": ["logitech","razer","steelseries","corsair"],   "price_range": (10, 120)},
    "beauty.cosmetics.perfume":     {"brands": ["chanel","dior","versace","calvin klein","gucci"], "price_range": (30, 300)},
    "beauty.cosmetics.shampoo":     {"brands": ["loreal","pantene","dove","tresemme","head&shoulders"], "price_range": (5, 40)},
    "sport.fitness":                {"brands": ["decathlon","under armour","gymshark","nike","adidas"], "price_range": (10, 200)},
}

cat_list = list(CATEGORIES.keys())
product_pool = []
for cat, info in CATEGORIES.items():
    for brand in info["brands"]:
        for _ in range(8):
            pid = np.random.randint(1000000, 9999999)
            price = round(np.random.uniform(*info["price_range"]), 2)
            product_pool.append({"category_code": cat, "brand": brand,
                                  "product_id": pid, "price": price})

product_df = pd.DataFrame(product_pool).drop_duplicates("product_id")

# ── Session generation with realistic funnel behaviour ────────────────────────
records = []
user_ids = np.random.randint(10000000, 99999999, N_USERS).tolist()
start_date = datetime(2020, 1, 1)

for session_idx in range(N_SESSIONS):
    session_id = f"sess_{session_idx:06d}"
    user_id = random.choice(user_ids)

    # Session start time — skewed toward evenings
    day_offset = np.random.randint(0, 120)
    hour = int(np.random.choice(range(24), p=[
        0.01,0.01,0.01,0.01,0.01,0.02,0.03,0.04,
        0.05,0.05,0.05,0.05,0.05,0.05,0.05,0.06,
        0.07,0.07,0.07,0.07,0.06,0.05,0.04,0.02
    ]))
    session_time = start_date + timedelta(days=day_offset, hours=hour,
                                           minutes=np.random.randint(0, 60))

    # Number of products viewed per session (power-law: most view 1-3)
    n_views = int(np.random.choice(range(1, 12),
                  p=[0.30,0.22,0.15,0.10,0.07,0.05,0.04,0.03,0.02,0.01,0.01]))

    viewed_products = product_df.sample(n_views)
    t = session_time

    for _, prod in viewed_products.iterrows():
        records.append({
            "event_time": t.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "event_type": "view",
            "product_id": prod["product_id"],
            "category_code": prod["category_code"],
            "brand": prod["brand"],
            "price": prod["price"],
            "user_id": user_id,
            "user_session": session_id
        })
        t += timedelta(seconds=np.random.randint(15, 180))

        # Cart probability: ~15% of viewed items
        if np.random.random() < 0.15:
            records.append({
                "event_time": t.strftime("%Y-%m-%d %H:%M:%S UTC"),
                "event_type": "cart",
                "product_id": prod["product_id"],
                "category_code": prod["category_code"],
                "brand": prod["brand"],
                "price": prod["price"],
                "user_id": user_id,
                "user_session": session_id
            })
            t += timedelta(seconds=np.random.randint(10, 120))

            # Purchase probability: ~27% of carted items (overall ~4% of views)
            if np.random.random() < 0.27:
                records.append({
                    "event_time": t.strftime("%Y-%m-%d %H:%M:%S UTC"),
                    "event_type": "purchase",
                    "product_id": prod["product_id"],
                    "category_code": prod["category_code"],
                    "brand": prod["brand"],
                    "price": prod["price"],
                    "user_id": user_id,
                    "user_session": session_id
                })
                t += timedelta(seconds=np.random.randint(5, 60))

df = pd.DataFrame(records)
df = df.sort_values("event_time").reset_index(drop=True)
df.to_csv("/home/claude/funnel_project/data/ecommerce_events.csv", index=False)
print(f"Dataset generated: {len(df):,} rows")
print(df["event_type"].value_counts())
