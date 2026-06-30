#!/usr/bin/env python3
"""SEYID ALLIY AMIR SERVICES LIMITED local full-stack server (stdlib only)."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pathlib import Path
import hashlib, hmac, json, secrets, sqlite3, time

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "company.db"
ADMIN_KEY = "seyid-admin"

SEED_PRODUCTS = [
    ("X-Pression Ultra Braid 3X", "X-Pression", "Braids", 45000, 248, 3, "Premium pre-stretched braiding hair; soft, tangle-free and heat resistant.", "https://images.unsplash.com/photo-1605980776566-0486c3ac7617?auto=format&fit=crop&w=900&q=82", 1),
    ("Darling Pre-Stretched Braids", "Darling", "Braids", 38000, 156, 2, "Lightweight pre-stretched extensions for smooth, quick braiding.", "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?auto=format&fit=crop&w=900&q=82", 1),
    ("Lush Braiding Hair", "Lush", "Braids", 42000, 42, 2, "Silky braiding fibre with a natural finish and long-lasting colour.", "https://images.unsplash.com/photo-1562322140-8baeececf3df?auto=format&fit=crop&w=900&q=82", 1),
    ("Boho 52-inch Braids", "Boho", "Braids", 35000, 91, 1, "Extra-long bohemian braiding hair with a soft, flowing texture.", "https://images.unsplash.com/photo-1580618672591-eb180b1a973f?auto=format&fit=crop&w=900&q=82", 1),
    ("Ceres Silky Straight Weave", "Ceres", "Weaves", 58500, 67, 1, "Salon-grade straight weave with natural sheen and minimal shedding.", "https://images.unsplash.com/photo-1595476108010-b4d1f102b1b1?auto=format&fit=crop&w=900&q=82", 0),
    ("Kinky Curly Crochet", "SEYID ALLIY AMIR SERVICES LIMITED", "Crochet", 29500, 130, 2, "Defined, lightweight curls made for protective crochet styles.", "https://images.unsplash.com/photo-1616683693504-3ea7e9ad6fec?auto=format&fit=crop&w=900&q=82", 1),
    ("Darling One Million Braid", "Darling", "Hair Attachments", 18500, 320, 3, "Lightweight braiding attachment with a smooth finish and rich colour.", "https://images.unsplash.com/photo-1605980776566-0486c3ac7617?auto=format&fit=crop&w=900&q=82", 1),
    ("X-Pression Rich Braid", "X-Pression", "Hair Attachments", 22500, 280, 3, "Long, durable braiding attachment for classic and modern protective styles.", "https://images.unsplash.com/photo-1580618672591-eb180b1a973f?auto=format&fit=crop&w=900&q=82", 1),
    ("Lush Super Braid", "Lush", "Hair Attachments", 20500, 245, 3, "Soft-touch attachment designed for comfortable, long-lasting braids.", "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?auto=format&fit=crop&w=900&q=82", 1),
    ("Premium Long Grain Rice 25kg", "Royal Stallion", "Rice & Grains", 48500, 180, 1, "Clean premium long-grain rice for homes, restaurants and retail resale.", "https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=900&q=82", 1),
    ("Golden Penny Semovita 10kg", "Golden Penny", "Flour & Staples", 14200, 210, 2, "Fortified wheat-based semovita in a family and retail-friendly size.", "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=900&q=82", 0),
    ("Premium Garri Ijebu 10kg", "Seyid Select", "Flour & Staples", 16750, 145, 2, "Crisp, carefully processed Ijebu garri packed for freshness.", "https://images.unsplash.com/photo-1515543904379-3d757afe72e4?auto=format&fit=crop&w=900&q=82", 0),
    ("Vegetable Cooking Oil 5L", "Power Oil", "Cooking Oil", 18900, 195, 2, "Refined vegetable oil suitable for homes and commercial kitchens.", "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?auto=format&fit=crop&w=900&q=82", 1),
    ("Peak Full Cream Milk 900g", "Peak", "Beverages", 11800, 260, 3, "Full-cream powdered milk for retail, catering and family use.", "https://images.unsplash.com/photo-1550583724-b2692b85b150?auto=format&fit=crop&w=900&q=82", 0),
    ("Milo Chocolate Drink 800g", "Milo", "Beverages", 10200, 230, 3, "Chocolate malt beverage in a resale-ready family pack.", "https://images.unsplash.com/photo-1544787219-7f47ccb76574?auto=format&fit=crop&w=900&q=82", 0),
    ("Indomie Chicken Noodles Carton", "Indomie", "Noodles & Pasta", 12900, 340, 2, "Popular chicken-flavour instant noodles supplied by the carton.", "https://images.unsplash.com/photo-1612929633738-8fe44f7ec841?auto=format&fit=crop&w=900&q=82", 1),
    ("Golden Penny Spaghetti Carton", "Golden Penny", "Noodles & Pasta", 21750, 160, 2, "Durum wheat spaghetti packed for wholesale and food-service buyers.", "https://images.unsplash.com/photo-1551462147-ff29053bfc14?auto=format&fit=crop&w=900&q=82", 0),
    ("Dangote Granulated Sugar 10kg", "Dangote", "Flour & Staples", 17600, 175, 2, "Refined granulated sugar for retail and commercial use.", "https://images.unsplash.com/photo-1581441363689-1f3c3c414635?auto=format&fit=crop&w=900&q=82", 0),
]
ATTACHMENT_SKUS = [
 ("X-Pression Ultra Braid 3X","X-Pression","Braids",45000),("X-Pression Rich Braid","X-Pression","Braids",22500),("X-Pression Pre-Stretched Braid","X-Pression","Braids",28500),("X-Pression Kingky Braid","X-Pression","Braids",24000),("X-Pression Springy Afro Twist","X-Pression","Twists",26500),("X-Pression Water Wave","X-Pression","Crochet",31000),("X-Pression African Collection Braid","X-Pression","Braids",29500),("X-Pression French Curl","X-Pression","Curls",33500),
 ("Darling Super Star","Darling","Braids",19500),("Darling Passion Twist","Darling","Crochet",24500),("Darling Empress Curly Braid","Darling","Curls",32000),("Darling Empress Loose Braid","Darling","Braids",30500),("Darling One Million Braid","Darling","Braids",18500),("Darling Soft Kinky","Darling","Twists",22500),("Darling Natural Twist","Darling","Twists",23500),("Darling Marley Kinky","Darling","Crochet",21500),
 ("Lush Super Braid","Lush","Braids",20500),("Lush Classic Braid","Lush","Braids",18500),("Lush Wow Braid","Lush","Braids",22500),("Lush Kinky Royale","Lush","Twists",27500),("Lush Nina Locs","Lush","Locs",29500),("Lush French Curl","Lush","Curls",32500),("Lush Bohemian Curl","Lush","Curls",34500),("Lush Water Wave","Lush","Crochet",28500)
]

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT NOT NULL, brand TEXT NOT NULL, category TEXT NOT NULL, price INTEGER NOT NULL CHECK(price>=0), stock INTEGER NOT NULL DEFAULT 0 CHECK(stock>=0), min_order INTEGER NOT NULL DEFAULT 1, description TEXT NOT NULL DEFAULT '', image TEXT NOT NULL DEFAULT '', featured INTEGER NOT NULL DEFAULT 0, active INTEGER NOT NULL DEFAULT 1, created_at INTEGER NOT NULL DEFAULT (unixepoch()));
        CREATE TABLE IF NOT EXISTS dealers(id INTEGER PRIMARY KEY, business_name TEXT NOT NULL, owner_name TEXT NOT NULL, email TEXT NOT NULL UNIQUE COLLATE NOCASE, phone TEXT NOT NULL, state TEXT NOT NULL, cac TEXT DEFAULT '', password_hash TEXT NOT NULL, salt TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', created_at INTEGER NOT NULL DEFAULT (unixepoch()));
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, dealer_id INTEGER NOT NULL REFERENCES dealers(id) ON DELETE CASCADE, expires_at INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, reference TEXT NOT NULL UNIQUE, dealer_id INTEGER REFERENCES dealers(id), customer_name TEXT NOT NULL, email TEXT NOT NULL, phone TEXT NOT NULL, address TEXT NOT NULL, state TEXT NOT NULL, delivery_method TEXT NOT NULL DEFAULT 'standard', payment_method TEXT NOT NULL DEFAULT 'bank_transfer', subtotal INTEGER NOT NULL, delivery_fee INTEGER NOT NULL DEFAULT 0, total INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'received', created_at INTEGER NOT NULL DEFAULT (unixepoch()));
        CREATE TABLE IF NOT EXISTS order_items(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE, product_id INTEGER NOT NULL REFERENCES products(id), name TEXT NOT NULL, price INTEGER NOT NULL, quantity INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL, phone TEXT DEFAULT '', subject TEXT DEFAULT '', message TEXT NOT NULL, created_at INTEGER NOT NULL DEFAULT (unixepoch()));
        """)
        columns={r[1] for r in c.execute("PRAGMA table_info(products)")}
        for name,definition in {"compare_price":"INTEGER NOT NULL DEFAULT 0","rating":"REAL NOT NULL DEFAULT 0","review_count":"INTEGER NOT NULL DEFAULT 0","specs":"TEXT NOT NULL DEFAULT '{}'"}.items():
            if name not in columns: c.execute(f"ALTER TABLE products ADD COLUMN {name} {definition}")
        existing={r[0] for r in c.execute("SELECT name FROM products")}
        c.executemany("INSERT INTO products(name,brand,category,price,stock,min_order,description,image,featured) VALUES(?,?,?,?,?,?,?,?,?)", [p for p in SEED_PRODUCTS if p[0] not in existing])
        existing={r[0] for r in c.execute("SELECT name FROM products")}
        lifestyle=["https://images.unsplash.com/photo-1605980776566-0486c3ac7617?auto=format&fit=crop&w=900&q=82","https://images.unsplash.com/photo-1529139574466-a303027c1d8b?auto=format&fit=crop&w=900&q=82","https://images.unsplash.com/photo-1562322140-8baeececf3df?auto=format&fit=crop&w=900&q=82"]
        for i,(name,brand,category,price) in enumerate(ATTACHMENT_SKUS):
            if name not in existing: c.execute("INSERT INTO products(name,brand,category,price,stock,min_order,description,image,featured) VALUES(?,?,?,?,?,?,?,?,?)",(name,brand,category,price,90+(i*17)%230,3,f"Authentic {brand} {category.lower()} attachment for salons, retailers and stylists.",lifestyle[i%3],int(i<12)))
        c.execute("UPDATE products SET compare_price=0, review_count=0, rating=0")
        c.execute("UPDATE products SET active=0 WHERE brand NOT IN ('Darling','X-Pression','Lush')")

def rowdict(row): return dict(row) if row else None
def password_hash(password, salt): return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 180000).hex()

class App(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs): super().__init__(*args, directory=str(ROOT), **kwargs)
    def log_message(self, fmt, *args): print("[SEYID ALLIY AMIR SERVICES LIMITED]", fmt % args)
    def send_json(self, data, status=200):
        raw = json.dumps(data, separators=(",", ":")).encode()
        self.send_response(status); self.send_header("Content-Type", "application/json; charset=utf-8"); self.send_header("Content-Length", str(len(raw))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(raw)
    def body(self):
        try: return json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except (ValueError, json.JSONDecodeError): return None
    def fail(self, message, status=400): self.send_json({"error": message}, status)
    def admin(self): return hmac.compare_digest(self.headers.get("X-Admin-Key", ""), ADMIN_KEY)
    def dealer_id(self, c):
        auth=self.headers.get("Authorization","")
        if not auth.startswith("Bearer "): return None
        row=c.execute("SELECT dealer_id FROM sessions WHERE token=? AND expires_at>?",(auth[7:],int(time.time()))).fetchone()
        return row[0] if row else None
    def route(self): return urlparse(self.path)

    def do_GET(self):
        p = self.route(); path = p.path.rstrip("/") or "/"
        if not path.startswith("/api"): return super().do_GET()
        try:
            with db() as c:
                if path == "/api/health": return self.send_json({"ok": True, "brand": "SEYID ALLIY AMIR SERVICES LIMITED", "database": "sqlite"})
                if path == "/api/products":
                    q = parse_qs(p.query); where=["active=1"]; vals=[]
                    if q.get("featured") == ["1"]: where.append("featured=1")
                    if q.get("search"): where.append("(name LIKE ? OR brand LIKE ? OR category LIKE ?)"); term=f"%{q['search'][0]}%"; vals += [term,term,term]
                    if q.get("category"): where.append("category=?"); vals.append(q["category"][0])
                    if q.get("brand"): where.append("brand=?"); vals.append(q["brand"][0])
                    if q.get("in_stock") == ["1"]: where.append("stock>0")
                    order = {"price-low":"price ASC","price-high":"price DESC","name":"name ASC"}.get(q.get("sort",[""])[0], "featured DESC,id ASC")
                    rows=c.execute(f"SELECT * FROM products WHERE {' AND '.join(where)} ORDER BY {order}", vals).fetchall()
                    return self.send_json({"products":[rowdict(x) for x in rows]})
                if path.startswith("/api/products/"):
                    try: pid=int(path.split("/")[-1])
                    except ValueError: return self.fail("Invalid product",404)
                    item=rowdict(c.execute("SELECT * FROM products WHERE id=? AND active=1",(pid,)).fetchone())
                    return self.send_json({"product":item}) if item else self.fail("Product not found",404)
                if path.startswith("/api/orders/"):
                    ref=path.split("/")[-1].upper(); order=rowdict(c.execute("SELECT reference,customer_name,state,total,status,created_at FROM orders WHERE reference=?",(ref,)).fetchone())
                    return self.send_json({"order":order}) if order else self.fail("Order not found",404)
                if path == "/api/client/dashboard":
                    did=self.dealer_id(c)
                    if not did: return self.fail("Please sign in to view your dashboard",401)
                    dealer=rowdict(c.execute("SELECT id,business_name,owner_name,email,phone,state,status,created_at FROM dealers WHERE id=?",(did,)).fetchone())
                    orders=[rowdict(r) for r in c.execute("SELECT reference,total,status,created_at FROM orders WHERE dealer_id=? ORDER BY created_at DESC LIMIT 20",(did,)).fetchall()]
                    return self.send_json({"dealer":dealer,"orders":orders,"total_spend":sum(o["total"] for o in orders)})
                if path == "/api/admin/summary":
                    if not self.admin(): return self.fail("Admin access required",401)
                    recent=[rowdict(r) for r in c.execute("SELECT reference,customer_name,total,status,created_at FROM orders ORDER BY created_at DESC LIMIT 8").fetchall()]
                    summary={"products":c.execute("SELECT COUNT(*) FROM products WHERE active=1").fetchone()[0],"stock":c.execute("SELECT COALESCE(SUM(stock),0) FROM products WHERE active=1").fetchone()[0],"low_stock":c.execute("SELECT COUNT(*) FROM products WHERE active=1 AND stock<50").fetchone()[0],"orders":c.execute("SELECT COUNT(*) FROM orders").fetchone()[0],"pending_orders":c.execute("SELECT COUNT(*) FROM orders WHERE status IN ('received','processing')").fetchone()[0],"revenue":c.execute("SELECT COALESCE(SUM(total),0) FROM orders").fetchone()[0],"dealers":c.execute("SELECT COUNT(*) FROM dealers").fetchone()[0],"recent_orders":recent}
                    return self.send_json(summary)
                return self.fail("API endpoint not found",404)
        except sqlite3.Error as e: return self.fail("Database error",500)

    def do_POST(self):
        p=self.route(); path=p.path.rstrip("/"); data=self.body()
        if data is None: return self.fail("Invalid JSON")
        try:
            with db() as c:
                if path == "/api/dealers/register":
                    required=("business_name","owner_name","email","phone","state","password")
                    if any(not str(data.get(k,"")).strip() for k in required): return self.fail("Complete all required fields")
                    if len(data["password"]) < 8: return self.fail("Password must be at least 8 characters")
                    salt=secrets.token_hex(16)
                    try:
                        cur=c.execute("INSERT INTO dealers(business_name,owner_name,email,phone,state,cac,password_hash,salt) VALUES(?,?,?,?,?,?,?,?)",(data["business_name"].strip(),data["owner_name"].strip(),data["email"].strip().lower(),data["phone"].strip(),data["state"].strip(),data.get("cac","").strip(),password_hash(data["password"],salt),salt))
                    except sqlite3.IntegrityError: return self.fail("An account already exists for this email",409)
                    return self.send_json({"dealer_id":cur.lastrowid,"status":"pending","message":"Application received"},201)
                if path == "/api/dealers/login":
                    user=c.execute("SELECT * FROM dealers WHERE email=?",(str(data.get("email","")).lower().strip(),)).fetchone()
                    if not user or not hmac.compare_digest(user["password_hash"],password_hash(str(data.get("password","")),user["salt"])): return self.fail("Invalid email or password",401)
                    token=secrets.token_urlsafe(32); c.execute("INSERT INTO sessions VALUES(?,?,?)",(token,user["id"],int(time.time())+604800))
                    return self.send_json({"token":token,"dealer":{"id":user["id"],"business_name":user["business_name"],"status":user["status"]}})
                if path == "/api/orders":
                    customer=data.get("customer",{}); items=data.get("items",[])
                    required=("name","email","phone","address","state")
                    if any(not str(customer.get(k,"")).strip() for k in required): return self.fail("Complete all delivery details")
                    if not isinstance(items,list) or not items: return self.fail("Your cart is empty")
                    ids=[]
                    for x in items:
                        try: ids.append(int(x["product_id"]))
                        except (KeyError,TypeError,ValueError): return self.fail("Invalid cart item")
                    products={r["id"]:r for r in c.execute(f"SELECT * FROM products WHERE active=1 AND id IN ({','.join('?'*len(ids))})",ids)}
                    subtotal=0; normalized=[]
                    for x in items:
                        pid=int(x["product_id"]); qty=max(1,int(x.get("quantity",1))); product=products.get(pid)
                        if not product: return self.fail(f"Product {pid} is unavailable")
                        if qty < product["min_order"]: return self.fail(f"Minimum order for {product['name']} is {product['min_order']}")
                        if qty > product["stock"]: return self.fail(f"Only {product['stock']} units of {product['name']} remain")
                        subtotal += product["price"]*qty; normalized.append((product,qty))
                    delivery_method=data.get("delivery_method","standard"); fee=12500 if delivery_method=="express" else (0 if subtotal>=500000 else 7500); total=subtotal+fee
                    reference=f"HA-{time.strftime('%y%m%d')}-{secrets.token_hex(2).upper()}"
                    did=self.dealer_id(c)
                    cur=c.execute("INSERT INTO orders(reference,dealer_id,customer_name,email,phone,address,state,delivery_method,payment_method,subtotal,delivery_fee,total) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",(reference,did,customer["name"].strip(),customer["email"].strip().lower(),customer["phone"].strip(),customer["address"].strip(),customer["state"].strip(),delivery_method,data.get("payment_method","bank_transfer"),subtotal,fee,total))
                    for product,qty in normalized:
                        c.execute("INSERT INTO order_items(order_id,product_id,name,price,quantity) VALUES(?,?,?,?,?)",(cur.lastrowid,product["id"],product["name"],product["price"],qty)); c.execute("UPDATE products SET stock=stock-? WHERE id=?",(qty,product["id"]))
                    return self.send_json({"reference":reference,"subtotal":subtotal,"delivery_fee":fee,"total":total,"status":"received"},201)
                if path == "/api/messages":
                    if not data.get("name") or not data.get("email") or not data.get("message"): return self.fail("Name, email and message are required")
                    cur=c.execute("INSERT INTO messages(name,email,phone,subject,message) VALUES(?,?,?,?,?)",(data["name"].strip(),data["email"].strip(),data.get("phone","").strip(),data.get("subject","").strip(),data["message"].strip()))
                    return self.send_json({"id":cur.lastrowid,"message":"Message received"},201)
                if path == "/api/admin/products":
                    if not self.admin(): return self.fail("Admin access required",401)
                    required=("name","brand","category","price","stock")
                    if any(data.get(k) in (None,"") for k in required): return self.fail("Complete all product fields")
                    cur=c.execute("INSERT INTO products(name,brand,category,price,stock,min_order,description,image,featured) VALUES(?,?,?,?,?,?,?,?,?)",(data["name"],data["brand"],data["category"],int(data["price"]),int(data["stock"]),int(data.get("min_order",1)),data.get("description",""),data.get("image",""),int(bool(data.get("featured")))))
                    return self.send_json({"id":cur.lastrowid},201)
                return self.fail("API endpoint not found",404)
        except (sqlite3.Error,ValueError,TypeError): return self.fail("Could not process request",500)

    def do_PATCH(self):
        path=self.route().path.rstrip("/"); data=self.body()
        if not self.admin(): return self.fail("Admin access required",401)
        if not path.startswith("/api/admin/products/") or data is None: return self.fail("API endpoint not found",404)
        try: pid=int(path.split("/")[-1])
        except ValueError: return self.fail("Invalid product")
        allowed={"name","brand","category","price","stock","min_order","description","image","featured","active"}; fields=[k for k in data if k in allowed]
        if not fields: return self.fail("Nothing to update")
        with db() as c:
            c.execute(f"UPDATE products SET {','.join(f'{k}=?' for k in fields)} WHERE id=?",[data[k] for k in fields]+[pid])
        return self.send_json({"updated":True})

    def do_DELETE(self):
        path=self.route().path.rstrip("/")
        if not self.admin(): return self.fail("Admin access required",401)
        if not path.startswith("/api/admin/products/"): return self.fail("API endpoint not found",404)
        try: pid=int(path.split("/")[-1])
        except ValueError: return self.fail("Invalid product")
        with db() as c: c.execute("UPDATE products SET active=0 WHERE id=?",(pid,))
        return self.send_json({"deleted":True})

if __name__ == "__main__":
    init_db()
    server=ThreadingHTTPServer(("127.0.0.1",8000),App)
    print("SEYID ALLIY AMIR SERVICES LIMITED is running at http://127.0.0.1:8000")
    print("Admin API key:",ADMIN_KEY)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
