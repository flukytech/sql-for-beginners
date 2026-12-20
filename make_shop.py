"""Practice data for the SQL course: the made-up shop Pipalnook Tea. Same seed = same shop every time."""
import random, sqlite3, pathlib, datetime as dt
here = pathlib.Path(__file__).parent; db = here / "shop.db"; db.unlink(missing_ok=True)
rnd = random.Random(20261220)
products = [(1,"Masala Chai","Tea",180),(2,"Darjeeling Tea","Tea",420),(3,"Green Tea","Tea",260),(4,"Green Cardamom","Spice",340),
            (5,"Dried Ginger","Spice",120),(6,"Clay Cups","Kitchen",150),(7,"Steel Tea Strainer","Kitchen",90),(8,"Brass Kettle","Kitchen",1450)]
first = "Asha Rohan Meena Kabir Leela Arjun Nisha Dev Tara Imran Sara Vikram Anu Joseph Pooja Farhan Ritu Manoj Divya Samuel".split()
cities = ["Jaipur","Pune","Kochi","Delhi","Mysuru"]
customers = [(i+1, n, None if i in (6,15) else rnd.choice(cities)) for i, n in enumerate(first)]
weight = [30,9,14,10,12,11,8,2]; orders = []; day = dt.date(2025,1,1)
while day.year == 2025:
    for _ in range(rnd.choice([0,1,1,2,2,3]) + (1 if day.month in (11,12) else 0)):
        p = rnd.choices(products, weight)[0]
        orders.append((len(orders)+1, day.isoformat(), rnd.randint(1,19), p[0], 1 if p[0]==8 else rnd.choice([1,1,1,2,2,3])))
    day += dt.timedelta(days=1)
c = sqlite3.connect(db); c.execute("PRAGMA foreign_keys=ON")
c.executescript("""CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, price INTEGER NOT NULL);
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, order_date TEXT NOT NULL, customer_id INTEGER NOT NULL REFERENCES customers(id), product_id INTEGER NOT NULL REFERENCES products(id), quantity INTEGER NOT NULL);""")
c.executemany("INSERT INTO products VALUES (?,?,?,?)", products); c.executemany("INSERT INTO customers VALUES (?,?,?)", customers)
c.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", orders); c.commit()
(here/"shop.sql").write_text("\n".join(c.iterdump())+"\n"); print(len(products),"products,",len(customers),"customers,",len(orders),"orders")
