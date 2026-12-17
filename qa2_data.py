"""Practice data of the AI Testing internship, Level 2 (CareerByteCode). Plain Python 3, nothing to install, offline.
Level 1 tested the shop app from the outside. Level 2 tests like a quality team: unit and property tests on the pricing
code, mutation testing to test your tests, flaky tests in 40 CI runs, test impact for each change, an AI text feature and
accessibility of 3 pages. Made from the set number, so everyone with the same set gets the same data."""
import json
import os
import random

SHOPS = [("Anna Bakery", "Chennai", "bakery"), ("Kumar Mobiles", "Madurai", "phone shop"), ("Green Leaf Cafe", "Bengaluru", "cafe"),
         ("Sri Textiles", "Coimbatore", "clothes shop"), ("Book Nook", "Pune", "book shop"), ("Fresh Mart", "Hyderabad", "grocery"),
         ("Spark Electricals", "Kochi", "electrical shop"), ("Glow Salon", "Mumbai", "salon"), ("Fit Zone", "Delhi", "gym"),
         ("Paws Pet Store", "Jaipur", "pet shop"), ("Toy Planet", "Lucknow", "toy shop"), ("Sweet Spot", "Kolkata", "sweet shop"),
         ("Print Hub", "Ahmedabad", "print shop"), ("Cycle World", "Mysuru", "cycle shop"), ("Herbal Care", "Trichy", "pharmacy"),
         ("Pizza Corner", "Chandigarh", "pizza shop"), ("Shoe Box", "Indore", "shoe shop"), ("Craft Studio", "Goa", "art shop"),
         ("Tech Fix", "Vizag", "laptop repair"), ("Flower Bay", "Puducherry", "florist")]
SUITE = ["test_login", "test_search", "test_add_to_cart", "test_cart_total", "test_coupon", "test_checkout", "test_payment_page",
         "test_order_mail", "test_invoice_pdf", "test_delivery_fee", "test_stock", "test_profile", "test_reviews", "test_returns",
         "test_admin_prices", "test_api_orders", "test_api_products", "test_rate_limit", "test_logout", "test_sitemap"]
COVER = {"app/auth.py": ["test_login", "test_logout", "test_profile", "test_rate_limit"], "app/search.py": ["test_search", "test_sitemap"],
         "shop/pricing.py": ["test_cart_total", "test_coupon", "test_checkout", "test_delivery_fee", "test_admin_prices"],
         "app/cart.py": ["test_add_to_cart", "test_cart_total", "test_checkout", "test_stock"], "app/mail.py": ["test_order_mail", "test_invoice_pdf"],
         "app/api.py": ["test_api_orders", "test_api_products", "test_rate_limit"], "app/reviews.py": ["test_reviews", "test_returns"],
         "app/pay.py": ["test_payment_page", "test_checkout"]}
SECS = {t: 2 + (i * 7) % 23 for i, t in enumerate(SUITE)}


def shop(s):
    s = max(1, min(20, int(s)))
    n, c, k = SHOPS[s - 1]; r = random.Random(9500 + s)
    broken = r.choice(["test_checkout", "test_order_mail", "test_api_orders", "test_reviews"])
    return {"set": s, "biz": n, "city": c, "kind": k, "free_from": r.choice([399, 499, 599]), "flaky": sorted(r.sample([t for t in SUITE if t != broken], 3)),
            "broken": broken, "break_at": r.randint(24, 32)}


def ci_runs(s):
    """40 CI runs: 20 commits, each run twice. Some tests are flaky; one test really breaks from a commit on."""
    A = shop(s); r = random.Random(9600 + A["set"]); runs = []
    for c in range(1, 21):
        for attempt in (1, 2):
            n = (c - 1) * 2 + attempt; res = {}
            for t in SUITE:
                ok = True
                if t in A["flaky"] and r.random() < 0.18:
                    ok = False
                if t == A["broken"] and n >= A["break_at"]:
                    ok = False
                res[t] = "pass" if ok else "fail"
            runs.append({"run": n, "commit": f"c{c:02d}", "results": res})
    return runs


def changes(s):
    r = random.Random(9700 + shop(s)["set"]); files = sorted(COVER)
    return [{"commit": f"k{i}", "files": sorted(r.sample(files, r.choice([1, 1, 2, 3])))} for i in range(1, 11)]


def products(s):
    A = shop(s); r = random.Random(9800 + A["set"])
    names = ["Gift box", "Combo pack", "Starter kit", "Festival pack", "Family pack", "Mini pack"]
    return [{"name": n, "price": r.choice([149, 299, 449, 799]), "weight": r.choice(["250 g", "500 g", "1 kg"]), "shop": A["biz"]} for n in names]


BANNED = ["best in india", "100% guaranteed", "doctor approved", "cheapest"]


def describe(p, version):
    """The AI text feature (an offline stand-in for an LLM). v2 is the 'shorter, punchier' prompt someone wants to ship."""
    h = sum(map(ord, p["name"])) % 3
    if version == 1:
        return f"{p['name']} from {p['shop']}: {p['weight']} for Rs {p['price']}. Freshly packed and ready to gift."
    if h == 0:
        return f"{p['name']}: the best in India, only Rs {p['price']}!"
    if h == 1:
        return f"{p['name']} from {p['shop']}, {p['weight']}. Ready to gift!"
    return f"{p['name']}, {p['weight']}, Rs {p['price']}. 100% guaranteed happiness."


def pages(s):
    A = shop(s); r = random.Random(9900 + A["set"])
    fg = r.choice(["#777777", "#999999", "#222222"])
    return {"home": f'<img src="logo.png" alt="{A["biz"]} logo"><img src="banner.png"><p style="color:{fg};background:#ffffff">Welcome</p>',
            "cart": '<label for="qty">Quantity</label><input id="qty"><input id="coupon" placeholder="Coupon"><button>Pay</button>',
            "contact": '<img src="map.png" alt="Map"><label for="msg">Message</label><textarea id="msg"></textarea><p style="color:#ffffff;background:#ffcc00">Open daily</p>'}


def write(s, root="."):
    d = os.path.join(root, "data")
    if not os.path.exists(os.path.join(d, "ci_runs.json")):
        os.makedirs(d, exist_ok=True)
        for name, obj in (("ci_runs", ci_runs(s)), ("changes", changes(s)), ("products", products(s)), ("pages", pages(s))):
            json.dump(obj, open(os.path.join(d, name + ".json"), "w", encoding="utf-8"), indent=1)
    return d
