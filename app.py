from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from db_config import get_db_connection

app = Flask(__name__)
app.secret_key = "pennyplan_secret_key"


@app.route("/")
def home():
    return redirect("/login")


# ---------- SIGNUP ----------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, password)
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect("/login")

    return render_template("signup.html")


# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect("/dashboard")

        return "Invalid credentials"

    return render_template("login.html")


# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch budgets
    cursor.execute(
        "SELECT category, monthly_limit FROM budgets WHERE user_id=%s",
        (session["user_id"],)
    )
    budgets = cursor.fetchall()

    alerts = []

    # Budget alerts (CURRENT MONTH ONLY)
    for b in budgets:
        cursor.execute(
            """
            SELECT SUM(amount) AS total
            FROM expenses
            WHERE user_id=%s
              AND category=%s
              AND MONTH(expense_date) = MONTH(CURDATE())
              AND YEAR(expense_date) = YEAR(CURDATE())
            """,
            (session["user_id"], b["category"])
        )
        total_spent = cursor.fetchone()["total"] or 0

        if total_spent > b["monthly_limit"]:
            alerts.append({
                "category": b["category"],
                "spent": total_spent,
                "limit": b["monthly_limit"]
            })

    # Fetch months for dropdown
    cursor.execute(
        """
        SELECT DISTINCT DATE_FORMAT(expense_date, '%Y-%m') AS month
        FROM expenses
        WHERE user_id=%s
        ORDER BY month DESC
        """,
        (session["user_id"],)
    )
    months = [row["month"] for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return render_template(
        "dashboard.html",
        name=session["user_name"],
        alerts=alerts,
        months=months
    )


# ---------- ADD EXPENSE ----------
@app.route("/add-expense", methods=["GET", "POST"])
def add_expense():
    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        category = request.form["category"]
        amount = request.form["amount"]
        description = request.form["description"]
        expense_date = request.form["expense_date"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO expenses (user_id, category, amount, description, expense_date)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (session["user_id"], category, amount, description, expense_date)
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect("/expenses")

    return render_template("add_expense.html")


# ---------- VIEW EXPENSES ----------
@app.route("/expenses")
def expenses():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM expenses WHERE user_id=%s ORDER BY expense_date DESC",
        (session["user_id"],)
    )
    expenses = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("expenses.html", expenses=expenses)


# ---------- SET BUDGET ----------
@app.route("/set-budget", methods=["GET", "POST"])
def set_budget():
    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        category = request.form["category"]
        limit_amount = request.form["limit"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM budgets WHERE user_id=%s AND category=%s",
            (session["user_id"], category)
        )

        cursor.execute(
            "INSERT INTO budgets (user_id, category, monthly_limit) VALUES (%s, %s, %s)",
            (session["user_id"], category, limit_amount)
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect("/dashboard")

    return render_template("set_budget.html")


# ---------- MONTHLY EXPENSES API ----------
@app.route("/api/monthly-expenses")
def monthly_expenses():
    month = request.args.get("month")
    user_id = session.get("user_id")

    if not user_id:
        return {"data": []}

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if month and month != "all":
        cursor.execute(
            """
            SELECT DATE(expense_date) AS month, SUM(amount) AS total
            FROM expenses
            WHERE user_id=%s
              AND DATE_FORMAT(expense_date, '%Y-%m')=%s
            GROUP BY DATE(expense_date)
            """,
            (user_id, month)
        )
    else:
        cursor.execute(
            """
            SELECT DATE_FORMAT(expense_date, '%Y-%m') AS month,
                   SUM(amount) AS total
            FROM expenses
            WHERE user_id=%s
            GROUP BY month
            ORDER BY month
            """,
            (user_id,)
        )

    data = cursor.fetchall()
    cursor.close()
    conn.close()

    return {"data": data}


# ---------- CATEGORY EXPENSES API ----------
@app.route("/api/category-expenses")
def category_expenses():
    month = request.args.get("month")
    user_id = session.get("user_id")

    if not user_id:
        return {"data": []}

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if month and month != "all":
        cursor.execute(
            """
            SELECT category, SUM(amount) AS total
            FROM expenses
            WHERE user_id=%s
              AND DATE_FORMAT(expense_date, '%Y-%m')=%s
            GROUP BY category
            """,
            (user_id, month)
        )
    else:
        cursor.execute(
            """
            SELECT category, SUM(amount) AS total
            FROM expenses
            WHERE user_id=%s
            GROUP BY category
            """,
            (user_id,)
        )

    data = cursor.fetchall()
    cursor.close()
    conn.close()

    return {"data": data}


# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)
