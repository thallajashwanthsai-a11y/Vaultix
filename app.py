
import sqlite3
import webbrowser
import threading
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "vaultix-secret-key"

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "vaultix.db"
DB_PATH.parent.mkdir(exist_ok=True)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            expense_date TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def index():
    conn = get_db()
    search = request.args.get("search", "")
    category = request.args.get("category", "")

    query = "SELECT * FROM expenses WHERE title LIKE ?"
    params = [f"%{search}%"]

    if category:
        query += " AND category = ?"
        params.append(category)

    query += " ORDER BY expense_date DESC, id DESC"
    expenses = conn.execute(query, params).fetchall()

    total = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM expenses"
    ).fetchone()[0]

    count = conn.execute(
        "SELECT COUNT(*) FROM expenses"
    ).fetchone()[0]

    categories = conn.execute(
        "SELECT category, SUM(amount) AS total FROM expenses GROUP BY category"
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        expenses=expenses,
        total=total,
        count=count,
        categories=categories,
        search=search,
        selected_category=category
    )


@app.route("/add", methods=["GET", "POST"])
def add_expense():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "")
        amount = request.form.get("amount", "")
        expense_date = request.form.get("expense_date", "")

        try:
            amount = float(amount)
            if not title or not category or amount <= 0 or not expense_date:
                raise ValueError
        except ValueError:
            flash("Please enter valid expense details.", "error")
            return redirect(url_for("add_expense"))

        conn = get_db()
        conn.execute(
            "INSERT INTO expenses (title, category, amount, expense_date) VALUES (?, ?, ?, ?)",
            (title, category, amount, expense_date)
        )
        conn.commit()
        conn.close()

        flash("Expense added successfully!", "success")
        return redirect(url_for("index"))

    return render_template("add_expense.html")


@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):
    conn = get_db()
    expense = conn.execute(
        "SELECT * FROM expenses WHERE id = ?", (expense_id,)
    ).fetchone()

    if expense is None:
        conn.close()
        return redirect(url_for("index"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "")
        amount = request.form.get("amount", "")
        expense_date = request.form.get("expense_date", "")

        try:
            amount = float(amount)
            if not title or not category or amount <= 0 or not expense_date:
                raise ValueError
        except ValueError:
            conn.close()
            flash("Please enter valid expense details.", "error")
            return redirect(url_for("edit_expense", expense_id=expense_id))

        conn.execute(
            """UPDATE expenses
               SET title=?, category=?, amount=?, expense_date=?
               WHERE id=?""",
            (title, category, amount, expense_date, expense_id)
        )
        conn.commit()
        conn.close()

        flash("Expense updated successfully!", "success")
        return redirect(url_for("index"))

    conn.close()
    return render_template("edit_expense.html", expense=expense)


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    conn = get_db()
    conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()

    flash("Expense deleted successfully!", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    threading.Timer(
        1.2, lambda: webbrowser.open("http://127.0.0.1:5000")
    ).start()
    app.run(debug=False, use_reloader=False)
