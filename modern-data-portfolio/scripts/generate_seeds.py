"""Generate deterministic sample retail data (seeded) for the dbt project."""
import csv, random, datetime as dt, pathlib
random.seed(42)
out = pathlib.Path(__file__).resolve().parents[1] / "seeds"
states = ["VIC", "NSW", "QLD", "WA", "SA", "TAS"]
cats = {"Electronics": (80, 900), "Home": (15, 250), "Outdoor": (25, 400), "Books": (8, 60)}
with open(out / "raw_customers.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["customer_id", "full_name", "email", "state", "signup_date"])
    for i in range(1, 301):
        d = dt.date(2024, 1, 1) + dt.timedelta(days=random.randint(0, 600))
        email = f"user{i}@example.com" if i % 37 else ""          # a few missing emails
        w.writerow([i, f"Customer {i}", email, random.choice(states), d.isoformat()])
with open(out / "raw_products.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["product_id", "product_name", "category", "unit_price"])
    for i in range(1, 61):
        c = random.choice(list(cats)); lo, hi = cats[c]
        w.writerow([i, f"{c} item {i}", c, round(random.uniform(lo, hi), 2)])
with open(out / "raw_orders.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["order_id", "customer_id", "product_id", "order_ts", "quantity", "status", "loaded_at"])
    oid = 1000
    for _ in range(4000):
        oid += 1
        ts = dt.datetime(2025, 1, 1) + dt.timedelta(minutes=random.randint(0, 60 * 24 * 540))
        status = random.choices(["completed", "refunded", "cancelled"], [90, 6, 4])[0]
        row = [oid, random.randint(1, 300), random.randint(1, 60), ts.isoformat(sep=" "), random.randint(1, 5), status, ts.isoformat(sep=" ")]
        w.writerow(row)
        if oid % 250 == 0:                                         # late-arriving duplicate to dedupe
            w.writerow(row[:-1] + [(ts + dt.timedelta(hours=6)).isoformat(sep=" ")])
print("seeds written to", out)
