from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)


# =========================
# MySQL Database Connection
# =========================

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="smart_grocery_db"
)


# =========================
# Home Page
# =========================

@app.route("/")
def home():
    return render_template("index.html")


# =========================
# Dashboard
# =========================

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

# =========================
# Grocery Items
# =========================

@app.route("/grocery-items", methods=["GET", "POST"])
def grocery_items():

    if request.method == "POST":

        item_name = request.form["item_name"]
        category = request.form["category"]
        quantity = request.form["quantity"]
        unit = request.form["unit"]

        cursor = db.cursor()

        query = """
        INSERT INTO grocery_items
        (item_name, category, quantity, unit)
        VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (item_name, category, quantity, unit)
        )

        db.commit()
        cursor.close()

    cursor = db.cursor()

    cursor.execute(
        "SELECT * FROM grocery_items"
    )

    items = cursor.fetchall()

    cursor.close()

    return render_template(
        "grocery_items.html",
        items=items
    )

# =========================
# Edit Grocery Item
# =========================

@app.route("/edit-grocery/<int:id>", methods=["GET", "POST"])
def edit_grocery(id):

    cursor = db.cursor()

    if request.method == "POST":

        item_name = request.form["item_name"]
        category = request.form["category"]
        quantity = request.form["quantity"]
        unit = request.form["unit"]

        cursor.execute("""
            UPDATE grocery_items
            SET item_name = %s,
                category = %s,
                quantity = %s,
                unit = %s
            WHERE id = %s
        """, (
            item_name,
            category,
            quantity,
            unit,
            id
        ))

        db.commit()
        cursor.close()

        return redirect(url_for("grocery_items"))

    cursor.execute("""
        SELECT * FROM grocery_items
        WHERE id = %s
    """, (id,))

    item = cursor.fetchone()

    cursor.close()

    return render_template(
        "edit_grocery.html",
        item=item
    )


# =========================
# Delete Grocery Item
# =========================

@app.route("/delete-grocery/<int:id>")
def delete_grocery(id):

    cursor = db.cursor()

    cursor.execute("""
        DELETE FROM grocery_items
        WHERE id = %s
    """, (id,))

    db.commit()
    cursor.close()

    return redirect(url_for("grocery_items"))

# =========================
# Price Comparison
# =========================

@app.route("/price-comparison", methods=["GET", "POST"])
def price_comparison():

    if request.method == "POST":

        item_name = request.form["item_name"]
        store_name = request.form["store_name"]
        new_price = float(request.form["price"])
        price_date = request.form["price_date"]

        cursor = db.cursor()

        # Find previous price of same item from same store
        cursor.execute(
            """
            SELECT price
            FROM store_prices
            WHERE item_name = %s
            AND store_name = %s
            ORDER BY price_date DESC, id DESC
            LIMIT 1
            """,
            (item_name, store_name)
        )

        result = cursor.fetchone()

        if result:
            previous_price = result[0]
        else:
            previous_price = None

        # Insert new price
        query = """
        INSERT INTO store_prices
        (item_name, store_name, price, previous_price, price_date)
        VALUES (%s, %s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                item_name,
                store_name,
                new_price,
                previous_price,
                price_date
            )
        )

        db.commit()
        cursor.close()
    cursor = db.cursor()

    cursor.execute(
        "SELECT * FROM store_prices"
    )

    prices = cursor.fetchall()

    cursor.close()

    # Find Lowest Price
    lowest_price = None

    if prices:
        lowest_price = min(
            prices,
            key=lambda x: float(x[3])
        )

    return render_template(
        "price_comparison.html",
        prices=prices,
        lowest_price=lowest_price
    )

# =========================
# Edit Price
# =========================

@app.route("/edit-price/<int:id>", methods=["GET", "POST"])
def edit_price(id):

    cursor = db.cursor()

    if request.method == "POST":

        item_name = request.form["item_name"]
        store_name = request.form["store_name"]
        price = request.form["price"]
        price_date = request.form["price_date"]

        cursor.execute("""
            UPDATE store_prices
            SET item_name = %s,
                store_name = %s,
                price = %s,
                price_date = %s
            WHERE id = %s
        """, (
            item_name,
            store_name,
            price,
            price_date,
            id
        ))

        db.commit()
        cursor.close()

        return redirect(url_for("price_comparison"))

    cursor.execute("""
        SELECT * FROM store_prices
        WHERE id = %s
    """, (id,))

    price = cursor.fetchone()

    cursor.close()

    return render_template(
        "edit_price.html",
        price=price
    )


# =========================
# Delete Price
# =========================

@app.route("/delete-price/<int:id>")
def delete_price(id):

    cursor = db.cursor()

    cursor.execute("""
        DELETE FROM store_prices
        WHERE id = %s
    """, (id,))

    db.commit()
    cursor.close()

    return redirect(url_for("price_comparison"))

# =========================
# Price History
# =========================

@app.route("/price-history")
def price_history():

    cursor = db.cursor()

    cursor.execute("""
        SELECT * FROM store_prices
        ORDER BY price_date DESC
    """)

    history = cursor.fetchall()

    cursor.close()

    return render_template(
        "price_history.html",
        history=history
    )

# =========================
# Purchase Tracking
# =========================

@app.route("/purchase-tracking", methods=["GET", "POST"])
def purchase_tracking():

    if request.method == "POST":

        item_name = request.form["item_name"]
        quantity = request.form["quantity"]
        unit = request.form["unit"]
        price = request.form["price"]
        category = request.form["category"]
        purchase_date = request.form["purchase_date"]

        cursor = db.cursor()

        query = """
        INSERT INTO purchases
        (item_name, quantity, unit, price, category, purchase_date)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                item_name,
                quantity,
                unit,
                price,
                category,
                purchase_date
            )
        ) 
        db.commit()
        cursor.close()

    cursor = db.cursor()

    cursor.execute("""
        SELECT * FROM purchases
        ORDER BY purchase_date DESC, id DESC
    """)

    purchases = cursor.fetchall()

    cursor.close()

    return render_template(
        "purchase_tracking.html",
        purchases=purchases
    )

# =========================
# Edit Purchase
# =========================

@app.route("/edit-purchase/<int:id>", methods=["GET", "POST"])
def edit_purchase(id):

    cursor = db.cursor()

    if request.method == "POST":

        item_name = request.form["item_name"]
        quantity = request.form["quantity"]
        price = request.form["price"]
        category = request.form["category"]
        purchase_date = request.form["purchase_date"]

        cursor.execute("""
            UPDATE purchases
            SET item_name = %s,
                quantity = %s,
                price = %s,
                category = %s,
                purchase_date = %s
            WHERE id = %s
        """, (
            item_name,
            quantity,
            price,
            category,
            purchase_date,
            id
        ))

        db.commit()
        cursor.close()

        return redirect(url_for("purchase_tracking"))

    cursor.execute("""
        SELECT * FROM purchases
        WHERE id = %s
    """, (id,))

    purchase = cursor.fetchone()

    cursor.close()

    return render_template(
        "edit_purchase.html",
        purchase=purchase
    )


# =========================
# Delete Purchase
# =========================

@app.route("/delete-purchase/<int:id>")
def delete_purchase(id):

    cursor = db.cursor()

    cursor.execute("""
        DELETE FROM purchases
        WHERE id = %s
    """, (id,))

    db.commit()
    cursor.close()

    return redirect(url_for("purchase_tracking"))


# =========================
# Budget Management
# =========================

@app.route("/budget-management", methods=["GET", "POST"])
def budget_management():

    if request.method == "POST":

        monthly_budget = request.form["monthly_budget"]
        category = request.form["category"]
        budget_date = request.form["budget_date"]

        cursor = db.cursor()

        query = """
        INSERT INTO budgets
        (monthly_budget, category, budget_date)
        VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (
                monthly_budget,
                category,
                budget_date
            )
        )

        db.commit()
        cursor.close()

    cursor = db.cursor()

    # Latest Budget
    cursor.execute("""
        SELECT * FROM budgets
        ORDER BY budget_date DESC, id DESC
        LIMIT 1
    """)

    budget = cursor.fetchone()

    # All Budget History
    cursor.execute("""
        SELECT * FROM budgets
        ORDER BY budget_date DESC, id DESC
    """)

    budgets = cursor.fetchall()

    # Total Purchase Expense
    cursor.execute("""
        SELECT COALESCE(SUM(price), 0)
        FROM purchases
    """)

    total_expense = cursor.fetchone()[0]

    cursor.close()

    # Calculate Remaining Budget
    if budget:
        remaining_budget = float(budget[1]) - float(total_expense)
    else:
        remaining_budget = 0

    return render_template(
        "budget_management.html",
        budget=budget,
        budgets=budgets,
        total_expense=total_expense,
        remaining_budget=remaining_budget
    )

# =========================
# Edit Budget
# =========================

@app.route("/edit-budget/<int:id>", methods=["GET", "POST"])
def edit_budget(id):

    cursor = db.cursor()

    if request.method == "POST":

        monthly_budget = request.form["monthly_budget"]
        category = request.form["category"]
        budget_date = request.form["budget_date"]

        cursor.execute("""
            UPDATE budgets
            SET monthly_budget = %s,
                category = %s,
                budget_date = %s
            WHERE id = %s
        """, (
            monthly_budget,
            category,
            budget_date,
            id
        ))

        db.commit()
        cursor.close()

        return redirect(url_for("budget_management"))

    cursor.execute("""
        SELECT * FROM budgets
        WHERE id = %s
    """, (id,))

    budget = cursor.fetchone()

    cursor.close()

    return render_template(
        "edit_budget.html",
        budget=budget
    )


# =========================
# Delete Budget
# =========================

@app.route("/delete-budget/<int:id>")
def delete_budget(id):

    cursor = db.cursor()

    cursor.execute("""
        DELETE FROM budgets
        WHERE id = %s
    """, (id,))

    db.commit()
    cursor.close()

    return redirect(url_for("budget_management"))


# =========================
# Expense Analysis
# =========================

@app.route("/expense-analysis")
def expense_analysis():

    cursor = db.cursor()

    # Item-wise expense
    cursor.execute("""
        SELECT item_name, SUM(price)
        FROM purchases
        GROUP BY item_name
        ORDER BY SUM(price) DESC
    """)

    item_expenses = cursor.fetchall()

    # Category-wise expense
    cursor.execute("""
        SELECT category, SUM(price)
        FROM purchases
        GROUP BY category
        ORDER BY SUM(price) DESC
    """)

    category_expenses = cursor.fetchall()

    cursor.close()

    # Highest spending item
    if item_expenses:
        highest_item = item_expenses[0][0]
        highest_expense = float(item_expenses[0][1])
        max_item_expense = highest_expense
    else:
        highest_item = "No Purchases"
        highest_expense = 0
        max_item_expense = 0

    return render_template(
        "expense_analysis.html",
        item_expenses=item_expenses,
        category_expenses=category_expenses,
        highest_item=highest_item,
        highest_expense=highest_expense,
        max_item_expense=max_item_expense
    )

# =========================
# Smart Suggestions
# =========================

@app.route("/smart-suggestions")
def smart_suggestions():

    cursor = db.cursor()

    # Latest Budget
    cursor.execute("""
        SELECT monthly_budget
        FROM budgets
        ORDER BY budget_date DESC, id DESC
        LIMIT 1
    """)

    budget_result = cursor.fetchone()

    if budget_result:
        total_budget = float(budget_result[0])
    else:
        total_budget = 0

    # Total Expense
    cursor.execute("""
        SELECT COALESCE(SUM(price), 0)
        FROM purchases
    """)

    expense_result = cursor.fetchone()
    total_expense = float(expense_result[0])

    # Category-wise Expense
    cursor.execute("""
        SELECT category, SUM(price)
        FROM purchases
        GROUP BY category
        ORDER BY SUM(price) DESC
    """)

    category_expenses = cursor.fetchall()

    # Price Changes
    cursor.execute("""
        SELECT item_name, store_name, price, previous_price
        FROM store_prices
        WHERE previous_price IS NOT NULL
        ORDER BY price_date DESC, id DESC
    """)

    price_changes = cursor.fetchall()

    cursor.close()

    # Budget usage
    if total_budget > 0:
        budget_usage = (total_expense / total_budget) * 100
    else:
        budget_usage = 0

    # Remaining budget
    remaining_budget = total_budget - total_expense

    suggestions = []

    # Budget suggestion
    if total_budget == 0:
        suggestions.append(
            "💰 Set a monthly grocery budget to control your spending."
        )

    elif budget_usage >= 80:
        suggestions.append(
            "⚠️ You have used more than 80% of your budget. "
            "Try to reduce unnecessary grocery purchases."
        )

    elif budget_usage >= 50:
        suggestions.append(
            "📊 More than half of your budget is used. "
            "Monitor your upcoming grocery expenses."
        )

    else:
        suggestions.append(
            "✅ Your spending is currently within a comfortable budget range."
        )

    # Remaining budget suggestion
    if remaining_budget > 0:
        suggestions.append(
            f"💵 You have ₹{remaining_budget:.2f} remaining in your budget. "
            "Plan your next purchases carefully."
        )
    elif total_budget > 0:
        suggestions.append(
            "🚨 Your expenses have reached or exceeded your budget."
        )

    # Price change suggestion
    price_increased = False

    for item in price_changes:
        current_price = float(item[2])
        previous_price = float(item[3])

        if current_price > previous_price:
            price_increased = True
            suggestions.append(
                f"📈 Price of {item[0]} at {item[1]} increased "
                f"from ₹{previous_price:.2f} to ₹{current_price:.2f}. "
                "Check other stores before purchasing."
            )

    if not price_increased:
        suggestions.append(
            "🛒 No recent price increase was detected in your price history."
        )

    # Category suggestion
    if category_expenses:
        highest_category = category_expenses[0]

        suggestions.append(
            f"📌 Your highest spending category is "
            f"{highest_category[0]} with ₹{float(highest_category[1]):.2f}. "
            "Keep an eye on this category."
        )

    return render_template(
        "smart_suggestions.html",
        suggestions=suggestions,
        total_budget=total_budget,
        total_expense=total_expense,
        budget_usage=budget_usage
    )

# =========================
# Reports & Charts
# =========================

@app.route("/reports-charts")
def reports_charts():

    import calendar

    cursor = db.cursor()

    # Latest monthly budget
    cursor.execute("""
        SELECT monthly_budget
        FROM budgets
        ORDER BY budget_date DESC, id DESC
        LIMIT 1
    """)

    budget_result = cursor.fetchone()
    total_budget = float(budget_result[0]) if budget_result else 0

    # Total expense
    cursor.execute("""
        SELECT COALESCE(SUM(price), 0)
        FROM purchases
    """)

    expense_result = cursor.fetchone()
    total_expense = float(expense_result[0])

    # Total purchases
    cursor.execute("""
        SELECT COUNT(*)
        FROM purchases
    """)

    purchase_result = cursor.fetchone()
    total_purchases = purchase_result[0]

    # Monthly expense report
    cursor.execute("""
        SELECT
            YEAR(purchase_date),
            MONTH(purchase_date),
            SUM(price)
        FROM purchases
        GROUP BY YEAR(purchase_date), MONTH(purchase_date)
        ORDER BY YEAR(purchase_date), MONTH(purchase_date)
    """)

    monthly_expenses = []

    for row in cursor.fetchall():
        month_name = calendar.month_name[int(row[1])]
        month_label = f"{month_name} {row[0]}"
        monthly_expenses.append(
            (month_label, float(row[2] or 0))
        )

    # Recent purchase records
    cursor.execute("""
        SELECT id, item_name, quantity, unit, price, category, purchase_date
        FROM purchases
        ORDER BY purchase_date DESC, id DESC
        LIMIT 10
    """)

    recent_purchases = cursor.fetchall()

    cursor.close()

    # Budget calculation
    remaining_budget = total_budget - total_expense

    if total_budget > 0:
        budget_usage = (total_expense / total_budget) * 100
    else:
        budget_usage = 0

    # Monthly chart calculation
    max_monthly_expense = max(
        (month[1] for month in monthly_expenses),
        default=0
    )

    monthly_chart_data = []

    for month in monthly_expenses:
        if max_monthly_expense > 0:
            percentage = (month[1] / max_monthly_expense) * 100
        else:
            percentage = 0

        monthly_chart_data.append(
            (month[0], month[1], percentage)
        )

    return render_template(
        "reports_charts.html",
        total_budget=total_budget,
        total_expense=total_expense,
        remaining_budget=remaining_budget,
        total_purchases=total_purchases,
        budget_usage=budget_usage,
        monthly_chart_data=monthly_chart_data,
        recent_purchases=recent_purchases
    )


# =========================
# Register
# =========================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        cursor = db.cursor()

        query = """
        INSERT INTO users
        (name, email, password)
        VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (name, email, password)
        )

        db.commit()

        cursor.close()

        return "Registration Successful!"

    return render_template("register.html")


# =========================
# Login
# =========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        cursor = db.cursor()

        query = """
        SELECT * FROM users
        WHERE email = %s AND password = %s
        """

        cursor.execute(
            query,
            (email, password)
        )

        user = cursor.fetchone()

        cursor.close()

        if user:

            return render_template(
                "dashboard.html"
            )

        else:

            return "Invalid Email or Password!"

    return render_template("login.html")


# =========================
# Run Application
# =========================

if __name__ == "__main__":
    app.run(debug=True)