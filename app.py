from flask import Flask, render_template, request, redirect, make_response
import sqlite3
import uuid

app = Flask(__name__)


def get_db():
    return sqlite3.connect("expenses.db")


def get_user_id():
    user_id = request.cookies.get("user_id")
    if not user_id:
        user_id = str(uuid.uuid4())
    return user_id


@app.route("/", methods=["GET", "POST"])
def index():
    db = get_db()
    cursor = db.cursor()
    user_id = get_user_id()

    if request.method == "POST":
        category = request.form["category"]
        if category == "Other":
            category = request.form["other_category"]

        cursor.execute(
            """
            INSERT INTO transactions
            (user_id, date, type, category, amount, note)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                request.form["date"],
                request.form["type"],
                category,
                float(request.form["amount"]),
                request.form["note"],
            ),
        )
        db.commit()
        return redirect("/")

    cursor.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id=? AND type='income'",
        (user_id,),
    )
    income = cursor.fetchone()[0] or 0

    cursor.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id=? AND type='expense'",
        (user_id,),
    )
    expense = cursor.fetchone()[0] or 0

    balance = income - expense

    cursor.execute(
        """
        SELECT DISTINCT date
        FROM transactions
        WHERE user_id=?
        ORDER BY date DESC
        """,
        (user_id,),
    )
    dates = cursor.fetchall()

    response = make_response(
        render_template(
            "index.html",
            balance=balance,
            income=income,
            expense=expense,
            dates=dates,
        )
    )

    response.set_cookie("user_id", user_id, max_age=60 * 60 * 24 * 365)
    return response


@app.route("/day/<date>")
def day_view(date):
    db = get_db()
    cursor = db.cursor()
    user_id = get_user_id()

    search = request.args.get("search", "")
    if search:
        cursor.execute(
            """
            SELECT * FROM transactions
            WHERE user_id=? AND date=? AND (category LIKE ? OR note LIKE ?)
            """,
            (user_id, date, f"%{search}%", f"%{search}%"),
        )
    else:
        cursor.execute(
            """
            SELECT * FROM transactions
            WHERE user_id=? AND date=?
            """,
            (user_id, date),
        )

    transactions = cursor.fetchall()

    cursor.execute(
        """
        SELECT
            SUM(CASE WHEN type='income' THEN amount ELSE 0 END),
            SUM(CASE WHEN type='expense' THEN amount ELSE 0 END)
        FROM transactions
        WHERE user_id=? AND date=?
        """,
        (user_id, date),
    )

    income, expense = cursor.fetchone()
    income = income or 0
    expense = expense or 0

    return render_template(
        "day.html",
        date=date,
        transactions=transactions,
        balance=income - expense,
    )


@app.route("/delete/<int:id>/<date>")
def delete(id, date):
    db = get_db()
    user_id = get_user_id()
    db.execute(
        "DELETE FROM transactions WHERE id=? AND user_id=?",
        (id, user_id),
    )
    db.commit()
    return redirect(f"/day/{date}")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    db = get_db()
    cursor = db.cursor()
    user_id = get_user_id()

    if request.method == "POST":
        cursor.execute(
            """
            UPDATE transactions
            SET date=?, type=?, category=?, amount=?, note=?
            WHERE id=? AND user_id=?
            """,
            (
                request.form["date"],
                request.form["type"],
                request.form["category"],
                float(request.form["amount"]),
                request.form["note"],
                id,
                user_id,
            ),
        )
        db.commit()
        return redirect(f"/day/{request.form['date']}")

    cursor.execute(
        "SELECT * FROM transactions WHERE id=? AND user_id=?",
        (id, user_id),
    )
    transaction = cursor.fetchone()

    return render_template("edit.html", t=transaction)


if __name__ == "__main__":
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            date TEXT,
            type TEXT,
            category TEXT,
            amount REAL,
            note TEXT
        )
        """
    )
    db.close()
    app.run(debug=True)
