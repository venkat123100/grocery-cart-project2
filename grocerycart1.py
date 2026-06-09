import json, os
from datetime import datetime
FILE = "store.json"
GST = 0.05
# ---------------- PRODUCT ---------------- #
class Product:
    def __init__(self, pid, name, category, price, stock):
        self.pid = pid
        self.name = name
        self.category = category
        self.price = price
        self.stock = stock

    def to_dict(self):
        return self.__dict__
# ---------------- CUSTOMER ---------------- #
class Customer:
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.points = 0
        self.history = []
    def to_dict(self):
        return {
            "username": self.username,
            "password": self.password,
            "points": self.points,
            "history": self.history
        }
# ---------------- STORE ---------------- #
class Store:
    def __init__(self):
        self.products = {}
        self.customers = {}
        self.orders = []
        self.load()
    # ---------- SAVE / LOAD ---------- #
    def save(self):
        data = {
            "products": [p.to_dict() for p in self.products.values()],
            "customers": [c.to_dict() for c in self.customers.values()],
            "orders": self.orders
        }
        with open(FILE, "w") as f:
            json.dump(data, f, indent=2)
    def load(self):
        if not os.path.exists(FILE):
            self.seed()
            return
        with open(FILE, "r") as f:
            data = json.load(f)
        for p in data.get("products", []):
            self.products[p["pid"]] = Product(
                p["pid"],
                p["name"],
                p["category"],
                p["price"],
                p["stock"]
            )
        for c in data.get("customers", []):
            cust = Customer(c["username"], c["password"])
            cust.points = c["points"]
            cust.history = c["history"]
            self.customers[cust.username] = cust
        self.orders = data.get("orders", [])
    def seed(self):
        items = [
            (1, "Rice", "Grains", 80, 50),
            (2, "Oil", "Grocery", 150, 30),
            (3, "Milk", "Dairy", 30, 100),
            (4, "Eggs", "Dairy", 90, 60),
            (5, "Apple", "Fruits", 180, 20)
        ]
        for i in items:
            self.products[i[0]] = Product(*i)

        self.save()
    # ---------- PRODUCTS ---------- #
    def show_products(self):
        print("\nID  Name        Category   Price  Stock")
        print("-" * 45)
        for p in self.products.values():
            print(f"{p.pid:<3} {p.name:<10} {p.category:<10} ₹{p.price:<6} {p.stock}")
    def add_product(self):
        pid = max(self.products.keys()) + 1
        name = input("Product Name : ")
        cat = input("Category     : ")
        price = float(input("Price        : "))
        stock = int(input("Stock        : "))
        self.products[pid] = Product(pid, name, cat, price, stock)
        self.save()
        print("Product Added Successfully!")
    # ---------- ADMIN ---------- #
    def admin_panel(self):
        while True:
            print("""
====== ADMIN PANEL ======

1.View Products
2.Add Product
3.View Orders
0.Logout
""")
            ch = input("Choice : ")
            if ch == "1":
                self.show_products()
            elif ch == "2":
                self.add_product()
            elif ch == "3":
                print("\n------ ALL ORDERS ------")
                for o in self.orders:
                    print(o)
            elif ch == "0":
                break
            else:
                print("Invalid Choice")
    # ---------- CUSTOMER ---------- #
    def register(self):
        username = input("Username : ")
        if username in self.customers:
            print("User already exists")
            return None
        password = input("Password : ")
        cust = Customer(username, password)
        self.customers[username] = cust
        self.save()
        print("Registration Successful!")
        return cust
    def login(self):
        username = input("Username : ")
        password = input("Password : ")
        cust = self.customers.get(username)
        if cust and cust.password == password:
            print("Login Successful!")
            return cust
        print("Invalid Login")
        return None
    # ---------- PAYMENT ---------- #
    def payment(self, total):
        print("\n====== PAYMENT ======")
        print("1. Cash")
        print("2. UPI")
        print("3. Card")
        choice = input("Select Payment Method : ")
        if choice == "1":
            print("Cash Payment Successful!")
        elif choice == "2":
            upi = input("Enter UPI ID : ")
            print(f"Payment Successful via {upi}")
        elif choice == "3":
            card = input("Enter Last 4 Digits of Card : ")
            print(f"Card Payment Successful : XXXX{card}")
        else:
            print("Invalid Payment Option")
            return False
        print(f"Paid Amount : ₹{round(total,2)}")
        return True

    # ---------- CUSTOMER PANEL ---------- #
    def customer_panel(self, cust):
        cart = []
        while True:
            print(f"""
====== CUSTOMER PANEL ======
Welcome : {cust.username}
Points  : {cust.points}
1.Browse Products
2.Add To Cart
3.View Cart
4.Pay Bill / Checkout
5.Order History
0.Logout
""")
            ch = input("Choice : ")
            # Browse
            if ch == "1":
                self.show_products()
            # Add to cart
            elif ch == "2":
                pid = int(input("Enter Product ID : "))
                qty = int(input("Enter Quantity   : "))
                p = self.products.get(pid)
                if not p:
                    print("Invalid Product")
                    continue
                if qty > p.stock:
                    print("Insufficient Stock")
                    continue
                cart.append((p, qty))
                print("Added To Cart")
            # View cart
            elif ch == "3":
                if not cart:
                    print("Cart Empty")
                    continue
                total = 0
                print("\n------ CART ------")
                for p, q in cart:
                    sub = p.price * q
                    total += sub
                    print(f"{p.name} x{q} = ₹{sub}")
                print("------------------")
                print("Total :", total)
            # Checkout / Pay Bill
            elif ch == "4":
                if not cart:
                    print("Cart Empty")
                    continue
                subtotal = sum(p.price * q for p, q in cart)
                gst = subtotal * GST
                total = subtotal + gst
                print("\n====== BILL ======")
                for p, q in cart:
                    print(f"{p.name} x{q} = ₹{p.price*q}")
                print("------------------")
                print("Subtotal :", subtotal)
                print("GST      :", round(gst, 2))
                print("Total    :", round(total, 2))
                success = self.payment(total)
                if success:
                    for p, q in cart:
                        p.stock -= q
                    cust.points += int(total / 100)
                    order = {
                        "customer": cust.username,
                        "total": round(total, 2),
                        "date": str(datetime.now())
                    }
                    cust.history.append(order)
                    self.orders.append(order)
                    self.save()
                    print("\nOrder Placed Successfully!")
                    print("Reward Points Earned :", int(total / 100))
                    cart.clear()
            # History
            elif ch == "5":
                print("\n------ ORDER HISTORY ------")
                if not cust.history:
                    print("No Orders Found")
                for h in cust.history:
                    print(h)
            # Logout
            elif ch == "0":
                break
            else:
                print("Invalid Choice")
# ---------------- MAIN ---------------- #
def main():
    store = Store()
    while True:
        print("""
====== GROCERY STORE ======
              
1.Admin Login
2.Customer Login
3.Customer Register
0.Exit
""")
        choice = input("Choice : ")
        # Admin
        if choice == "1":
            user = input("Admin Username : ")
            pwd = input("Admin Password : ")

            if user == "admin" and pwd == "admin123":
                store.admin_panel()

            else:
                print("Invalid Admin Login")

        # Customer Login
        elif choice == "2":
            cust = store.login()
            if cust:
                store.customer_panel(cust)
        # Register
        elif choice == "3":
            cust = store.register()
            if cust:
                store.customer_panel(cust)
        # Exit
        elif choice == "0":
            print("Thank You For Visiting!")
            break
        else:
            print("Invalid Choice")
# ---------------- START ---------------- #

if __name__ == "__main__":
    main()