from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = "SECRET123"


def init_db():
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS User (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        loyalty_points INTEGER,
        role TEXT CHECK(role IN ('customer', 'producer', 'admin')) NOT NULL
    );
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS Producer (
        producer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        farm_name TEXT,
        FOREIGN KEY (user_id) REFERENCES User(user_id)
    );
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS Product (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        producer_id INTEGER,
        product_name TEXT NOT NULL,
        product_price FLOAT,      
        product_description TEXT,
        product_image TEXT,
        quantity INTEGER,
        category TEXT,
        farm_name TEXT,
        FOREIGN KEY (producer_id) REFERENCES Producer(producer_id)
    );
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS Orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        address_id INTEGER,
        total_price REAL,
        status TEXT,
        delivery_type TEXT,
        delivery_address TEXT,
        date_created DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES User(user_id),
        FOREIGN KEY (address_id) REFERENCES Address(address_id)
    );
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS Order_Item (
        order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        status TEXT DEFAULT 'pending',
        FOREIGN KEY (order_id) REFERENCES Orders(order_id),
        FOREIGN KEY (product_id) REFERENCES Product(product_id)
    );
    """)



    c.execute("""
        CREATE TABLE IF NOT EXISTS information (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        summary TEXT,
        image TEXT,
        content TEXT
    );
    """)



    existing = c.execute("SELECT COUNT(*) FROM information").fetchone()[0]

    if existing == 0:
        c.execute("""
            INSERT INTO information (title, summary, image, content)
            VALUES (?, ?, ?, ?)
        """, (
            "Who are GlH?",
            "GLH is a company dedicated to connecting customers with high-quality products sourced directly from local farmers, supporting communities, promoting sustainability, and ensuring fresh, ethically produced goods reach consumers efficiently.",
            "https://placehold.co/600x400/EEE/31343C",
            ""
        ))

        c.execute("""
            INSERT INTO information (title, summary, image, content)
            VALUES (?, ?, ?, ?)
        """, (
            "What's our mission?",
            "Our mission is to support local farmers by providing a platform to sell their products, promote sustainability, strengthen communities, and deliver fresh, high-quality, ethically sourced goods directly to customers.",
            "https://placehold.co/600x400/EEE/31343C",
            ""
        ))

        c.execute("""
            INSERT INTO information (title, summary, image, content)
            VALUES (?, ?, ?, ?)
        """, (
            "Johns farm",
            "John’s Farm provides fresh, seasonal vegetables grown using traditional methods. Committed to quality and sustainability, John supplies locally grown produce that supports healthy eating and strengthens connections within the community.",
            "https://placehold.co/600x400/EEE/31343C",
            ""
        ))

        c.execute("""
            INSERT INTO information (title, summary, image, content)
            VALUES (?, ?, ?, ?)
        """, (
            "Daves farm",
            "Dave’s Farm specialises in high-quality dairy products, including fresh milk and cheese. With a focus on animal welfare and natural farming, Dave ensures every product is rich, nutritious, and responsibly produced.",
            "https://placehold.co/600x400/EEE/31343C",
            ""
        ))

        c.execute("""
            INSERT INTO information (title, summary, image, content)
            VALUES (?, ?, ?, ?)
        """, (
            "Ryans farm",
            "Ryan’s Farm delivers premium free-range meats raised with care and ethical practices. Dedicated to sustainability, Ryan ensures animals are well-treated while producing flavourful, high-quality meat for local customers.",
            "https://placehold.co/600x400/EEE/31343C",
            ""
        ))

        c.execute("""
            INSERT INTO information (title, summary, image, content)
            VALUES (?, ?, ?, ?)
        """, (
            "Robs farm",
            "Rob’s Farm focuses on organic fruit production, offering fresh, naturally grown produce. By avoiding chemicals and prioritising soil health, Rob delivers delicious fruit that’s both environmentally friendly and full of flavour.",
            "https://placehold.co/600x400/EEE/31343C",
            ""
        ))

        c.execute("""
            INSERT INTO information (title, summary, image, content)
            VALUES (?, ?, ?, ?)
        """, (
            "Toms farm",
            "Tom’s Farm produces fresh eggs and poultry using free-range methods. With a strong commitment to animal welfare and quality, Tom supplies nutritious, locally sourced products you can trust every time.",
            "https://placehold.co/600x400/EEE/31343C",
            ""
        ))

        c.execute("""
            INSERT INTO information (title, summary, image, content)
            VALUES (?, ?, ?, ?)
        """, (
            "Sams farm",
            "Sam’s Farm specialises in artisan crops and seasonal goods, grown with care and passion. Supporting sustainable agriculture, Sam provides unique, high-quality produce that celebrates local farming and community values.",
            "https://placehold.co/600x400/EEE/31343C",
            ""
        ))

    print("Information inserted")


    conn.commit()
    conn.close()






BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(BASE_DIR, "database.db")

def get_db():
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn






def require_role(role):
    if "role" not in session or session["role"] != role:
        return False
    return True






#Home Page Route

@app.route("/")
def home():
    db = get_db()

    products = db.execute("""
        SELECT * FROM Product
        ORDER BY RANDOM()
    """).fetchall()

    return render_template("home.html", products=products)






#Register Route

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])
        role = request.form["role"]

        if role not in ["customer", "producer", "admin"]:
            role = "customer"

        db = sqlite3.connect("database.db")
        cursor = db.cursor()

        try:
            cursor.execute(
                "INSERT INTO User (username, password, role) VALUES (?, ?, ?)",
                (username, password, role)
            )
            db.commit()

            user_id = cursor.lastrowid


            if role == "producer":
                cursor.execute("""
                    INSERT INTO Producer (user_id, farm_name)
                    VALUES (?, ?)
                """, (user_id, username + "'s Farm"))
            db.commit()


        except sqlite3.IntegrityError:
            return "Username already exists"

        except Exception as e:
            return f"Error: {e}"

        return redirect("/login")

    return render_template("register.html")






#Login Route

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = sqlite3.connect("database.db")
        cursor = db.cursor()

        cursor.execute("SELECT * FROM User WHERE username=?", (username,))
        user = cursor.fetchone()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            session["role"] = user[4]
            session["username"] = user[1]

            return redirect("/")
        else:
            return "Invalid login"

    return render_template("login.html")






#Logout Route

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")






#Information Page Route

@app.route("/Info_page")
def Info_page():
    db = get_db()
    db.row_factory = sqlite3.Row
    c = db.cursor()

    articles = c.execute("""
        SELECT * FROM information
    """).fetchall()
    db.close() 
    return render_template("information&education.html", articles=articles)






#Products For Customers Route

@app.route("/products")
def products():
    db = get_db()

    category = request.args.getlist("category")
    farm = request.args.getlist("farm")

    farms = db.execute("SELECT * FROM Producer").fetchall()

    query = """
        SELECT Product.*, Producer.farm_name
        FROM Product
        JOIN Producer ON Product.producer_id = Producer.producer_id
        WHERE 1=1
    """
    params = []

    if category:
        query += " AND Product.category IN ({})".format(",".join(["?"] * len(category)))
        params.extend(category)

    if farm:
        query += " AND Product.producer_id IN ({})".format(",".join(["?"] * len(farm)))
        params.extend(farm)

    products = db.execute(query, params).fetchall()

    return render_template("products.html", products=products, farms=farms)






#Add Products Route

@app.route("/producer/add_product", methods=["GET", "POST"])
def add_product():
    if not require_role("producer"):
        return redirect("/")

    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        description = request.form["description"]
        image = request.form["image"]
        category = request.form["category"]
        quantity = request.form["quantity"]

        db = get_db()

        producer = db.execute("""
        SELECT producer_id FROM Producer WHERE user_id=?
        """, (session["user_id"],)).fetchone()

        producer_id = producer["producer_id"]

        db.execute("""
            INSERT INTO Product (producer_id, product_name, product_price, product_description, product_image, category, quantity, farm_name)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (producer_id, name, price, description, image, category, quantity, producer_id))

        db.commit()

        return redirect("/my_products")

    return render_template("add_product.html")






#Edit Products Route

@app.route("/edit_product/<int:product_id>", methods=["GET", "POST"])
def edit_product(product_id):
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    user = db.execute(
        "SELECT * FROM User WHERE user_id=?",
        (session["user_id"],)
    ).fetchone()

    product = db.execute(
        "SELECT * FROM Product WHERE product_id=?",
        (product_id,)
    ).fetchone()

    if not product:
        return "Product not found"

    if user["role"] == "producer":
        producer = db.execute(
            "SELECT * FROM Producer WHERE user_id=?",
            (session["user_id"],)
        ).fetchone()

        if product["producer_id"] != producer["producer_id"]:
            return "Unauthorized"


    if request.method == "POST":
        db.execute("""
            UPDATE Product
            SET product_name=?, product_price=?, product_description=?, product_image=?, category=?, quantity=?
            WHERE product_id=?
        """, (
            request.form["name"],
            request.form["price"],
            request.form["description"],
            request.form["image"],
            request.form["category"],
            request.form["quantity"],
            product_id
        ))
        db.commit()

        return redirect("/my_products")

    return render_template("edit_product.html", product=product)






#Delete Products Route

@app.route("/delete_product/<int:product_id>")
def delete_product(product_id):
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    user = db.execute(
        "SELECT * FROM User WHERE user_id=?",
        (session["user_id"],)
    ).fetchone()

    product = db.execute(
        "SELECT * FROM Product WHERE product_id=?",
        (product_id,)
    ).fetchone()

    if not product:
        return "Not found"

    if user["role"] == "producer":
        producer = db.execute(
            "SELECT * FROM Producer WHERE user_id=?",
            (session["user_id"],)
        ).fetchone()

        if product["producer_id"] != producer["producer_id"]:
            return "Unauthorized"


    db.execute("DELETE FROM Product WHERE product_id=?", (product_id,))
    db.commit()

    return redirect("/my_products")






#My Products Route

@app.route("/my_products")
def my_products():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    user = db.execute(
        "SELECT * FROM User WHERE user_id=?",
        (session["user_id"],)
    ).fetchone()

    if user["role"] == "admin":
        products = db.execute("""
            SELECT Product.*, Producer.farm_name
            FROM Product
            JOIN Producer ON Product.producer_id = Producer.producer_id
        """).fetchall()
    
    elif user["role"] == "producer":
        producer = db.execute(
            "SELECT * FROM Producer WHERE user_id=?",
            (session["user_id"],)
        ).fetchone()

        products = db.execute(
            "SELECT * FROM Product WHERE producer_id=?",
            (producer["producer_id"],)
        ).fetchall()
    else:
        return redirect("/")

    return render_template("my_products.html", products=products)






#Cart Route

@app.route("/cart")
def cart():
    db = get_db()
    cart = session.get("cart", {})

    items = []
    total = 0

    for pid, qty in cart.items():
        product = db.execute(
            "SELECT * FROM Product WHERE product_id=?",
            (pid,)
        ).fetchone()

        if product:
            subtotal = qty * product["product_price"]  
            total += subtotal

            items.append({
                "product": product,
                "quantity": qty,
                "subtotal": subtotal
            })

    return render_template("order.html", cart=items, total=total)






#Add To Cart Route

@app.route("/add_to_cart", methods=["POST"])
def add_to_cart():
    db = get_db()

    product_id = int(request.form["product_id"])

    product = db.execute(
        "SELECT * FROM Product WHERE product_id=?",
        (product_id,)
    ).fetchone()


    if "cart" not in session:
        session["cart"] = {}

    cart = session["cart"]


    if product["quantity"] <= 0:
        return "Out of stock"

    if str(product_id) in cart:
        cart[str(product_id)] += 1
    else:
        cart[str(product_id)] = 1

    session["cart"] = cart
    session.modified = True

    return redirect("/products")






#Checkout Route

@app.route("/checkout", methods=["POST"])
def checkout():
    if "user_id" not in session:
        return redirect("/login")

    cart = session.get("cart", {})
    db = get_db()
    cursor = db.cursor()

    delivery_type = request.form.get("delivery_type")
    delivery_address = request.form.get("delivery_address")

    if delivery_type == "collection":
        delivery_address = None

    total_price = 0
    order_items = []

    cursor.execute("""
        INSERT INTO Orders (user_id, total_price, status, delivery_type, delivery_address)
        VALUES (?, ?, ?, ?, ?)
    """, (session["user_id"], 0, "pending", delivery_type, delivery_address))

    order_id = cursor.lastrowid

    for pid, qty in cart.items():
        product = db.execute(
            "SELECT * FROM Product WHERE product_id=?",
            (pid,)
        ).fetchone()

        if product:
            subtotal = product["product_price"] * qty
            total_price += subtotal

            cursor.execute("""
                INSERT INTO Order_Item (order_id, product_id, quantity)
                VALUES (?, ?, ?)
            """, (order_id, pid, qty))

            cursor.execute("""
                UPDATE Product
                SET quantity = quantity - ?
                WHERE product_id = ?
            """, (qty, pid))

            order_items.append({
                "product_name": product["product_name"],
                "price": product["product_price"],
                "quantity": qty,
                "subtotal": subtotal
            })

    cursor.execute("""
        UPDATE Orders
        SET total_price = ?
        WHERE order_id = ?
    """, (total_price, order_id))

    points_earned = int(total_price * 10)

    cursor.execute("""
        UPDATE User
        SET loyalty_points = COALESCE(loyalty_points, 0) + ?
        WHERE user_id = ?
    """, (points_earned, session["user_id"]))

    db.commit()

    session["order_items"] = order_items
    session["order_total"] = total_price  
    session["cart"] = {}

    return redirect(url_for("order_complete", order_id=order_id))





@app.route("/order_complete/<int:order_id>")
def order_complete(order_id):

    db = get_db()

    order_items = db.execute("""
        SELECT Product.product_name, Product.product_price AS price, Order_Item.quantity
        FROM Order_Item
        JOIN Product ON Order_Item.product_id = Product.product_id
        WHERE Order_Item.order_id = ?
    """, (order_id,)).fetchall()

    return render_template("order_complete.html", order_items=order_items)






#Increase The Amount Of Products In Cart Route

@app.route("/increase/<int:product_id>")
def increase(product_id):
    cart = session.get("cart", {})

    if str(product_id) in cart:
        cart[str(product_id)] += 1

    session["cart"] = cart
    session.modified = True

    return redirect("/cart")






#Decrease The Amount Of Products In Cart Route

@app.route("/decrease/<int:product_id>")
def decrease(product_id):
    cart = session.get("cart", {})

    if str(product_id) in cart:
        cart[str(product_id)] -= 1

        if cart[str(product_id)] <= 0:
            del cart[str(product_id)]

    session["cart"] = cart
    session.modified = True

    return redirect("/cart")






#Remove The Products In Cart Route

@app.route("/remove/<int:product_id>")
def remove(product_id):
    cart = session.get("cart", {})

    if str(product_id) in cart:
        del cart[str(product_id)]

    session["cart"] = cart
    session.modified = True

    return redirect("/cart")






@app.route("/account")
def account():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    user = db.execute(
        "SELECT loyalty_points FROM User WHERE user_id=?",
        (session["user_id"],)
    ).fetchone()

    points = user["loyalty_points"] if user and user["loyalty_points"] is not None else 0    

    rewards = []
    if points >= 100:
        rewards.append("£5 discount")
    if points >= 250:
        rewards.append("£15 discount")
    if points >= 500:
        rewards.append("£40 discount")

    orders = db.execute("""
        SELECT * FROM Orders
        WHERE user_id = ?
        ORDER BY order_id DESC
    """, (session["user_id"],)).fetchall()

    full_orders = []

    for order in orders:
        items = db.execute("""
            SELECT Product.product_name, Product.product_price,
                   Order_Item.quantity, Order_Item.status
            FROM Order_Item
            JOIN Product ON Order_Item.product_id = Product.product_id
            WHERE Order_Item.order_id = ?
        """, (order["order_id"],)).fetchall()

        full_orders.append({
            "order": order,
            "items": items
        })

    return render_template(
        "account.html",
        points=points,
        rewards=rewards,
        orders=full_orders
    )






@app.route("/producer_dashboard")
def producer_dashboard():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()

    orders = db.execute("""
        SELECT 
            oi.order_item_id,
            oi.order_id,
            oi.quantity,
            oi.status AS item_status,
            p.product_name,
            o.delivery_type,
            o.delivery_address
        FROM Order_Item oi
        JOIN Product p ON oi.product_id = p.product_id
        JOIN Orders o ON oi.order_id = o.order_id
        ORDER BY oi.order_id DESC
    """).fetchall()

    return render_template("producer_dashboard.html", orders=orders)






@app.route("/update_item_status/<int:item_id>", methods=["POST"])
def update_item_status(item_id):
    if not require_role("producer"):
        return redirect("/")

    new_status = request.form["status"]
    db = get_db()

    db.execute("""
        UPDATE Order_Item
        SET status = ?
        WHERE order_item_id = ?
    """, (new_status, item_id))

    db.commit()

    order_id = db.execute("""
        SELECT order_id FROM Order_Item WHERE order_item_id=?
    """, (item_id,)).fetchone()["order_id"]

    statuses = db.execute("""
        SELECT status FROM Order_Item WHERE order_id=?
    """, (order_id,)).fetchall()

    unique_statuses = set([s["status"] for s in statuses])

    if len(unique_statuses) == 1:
        db.execute("""
            UPDATE Orders
            SET status = ?
            WHERE order_id = ?
        """, (unique_statuses.pop(), order_id))
        db.commit()

    return redirect("/producer_dashboard")





init_db()

if __name__ == "__main__":
    app.run(debug=True)
