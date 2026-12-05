import csv
import io
from datetime import date, datetime
from flask import Flask, Response, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///expenses.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "dev-secret-key-change-in-production"

db = SQLAlchemy(app)

CATEGORIES = [
    "Food",
    "Transport",
    "Shopping",
    "Bills",
    "Entertainment",
    "Health",
    "Other",
]


class Expense(db.Model):
    """SQLite model for storing individual expense records."""

    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(150), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)

    def __repr__(self) -> str:
        return f"<Expense {self.id}: {self.description} - {self.amount}>"


with app.app_context():
    db.create_all()


def get_filtered_expenses():
    """Return filtered Expense query results along with active filter values."""
    start_date_str = request.args.get("start_date", "").strip()
    end_date_str = request.args.get("end_date", "").strip()
    selected_category = request.args.get("category", "").strip()

    query = Expense.query

    if start_date_str:
        try:
            start_dt = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            query = query.filter(Expense.date >= start_dt)
        except ValueError:
            flash("Invalid start date format.", "error")

    if end_date_str:
        try:
            end_dt = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            query = query.filter(Expense.date <= end_dt)
        except ValueError:
            flash("Invalid end date format.", "error")

    if selected_category and selected_category != "All":
        query = query.filter(Expense.category == selected_category)

    expenses = query.order_by(Expense.date.desc(), Expense.id.desc()).all()
    return expenses, start_date_str, end_date_str, selected_category


@app.route("/", methods=["GET"])
def index():
    expenses, start_date, end_date, selected_category = get_filtered_expenses()

    total_expenses = sum(exp.amount for exp in expenses)
    expense_count = len(expenses)

    # Category totals for Chart.js
    category_totals: dict[str, float] = {}
    daily_totals: dict[str, float] = {}

    for exp in expenses:
        category_totals[exp.category] = category_totals.get(exp.category, 0.0) + exp.amount
        day_key = exp.date.strftime("%Y-%m-%d")
        daily_totals[day_key] = daily_totals.get(day_key, 0.0) + exp.amount

    sorted_days = sorted(daily_totals.keys())
    daily_labels = sorted_days
    daily_values = [round(daily_totals[d], 2) for d in sorted_days]

    cat_labels = list(category_totals.keys())
    cat_values = [round(v, 2) for v in category_totals.values()]

    top_category = (
        max(category_totals.items(), key=lambda x: x[1])[0]
        if category_totals
        else "N/A"
    )

    return render_template(
        "index.html",
        expenses=expenses,
        categories=CATEGORIES,
        total_expenses=total_expenses,
        expense_count=expense_count,
        top_category=top_category,
        start_date=start_date,
        end_date=end_date,
        selected_category=selected_category,
        today=date.today().strftime("%Y-%m-%d"),
        cat_labels=cat_labels,
        cat_values=cat_values,
        daily_labels=daily_labels,
        daily_values=daily_values,
    )


@app.route("/add", methods=["POST"])
def add_expense():
    description = request.form.get("description", "").strip()
    amount_str = request.form.get("amount", "").strip()
    category = request.form.get("category", "").strip()
    date_str = request.form.get("date", "").strip()

    if not description or not amount_str or not category or not date_str:
        flash("All fields are required.", "error")
        return redirect(url_for("index"))

    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError("Amount must be positive.")
    except ValueError:
        flash("Please enter a valid positive amount.", "error")
        return redirect(url_for("index"))

    try:
        exp_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        flash("Invalid date format.", "error")
        return redirect(url_for("index"))

    new_expense = Expense(
        description=description,
        amount=amount,
        category=category,
        date=exp_date,
    )
    db.session.add(new_expense)
    db.session.commit()
    flash("Expense added successfully!", "success")
    return redirect(url_for("index"))


@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id: int):
    expense = Expense.query.get_or_404(expense_id)

    if request.method == "POST":
        description = request.form.get("description", "").strip()
        amount_str = request.form.get("amount", "").strip()
        category = request.form.get("category", "").strip()
        date_str = request.form.get("date", "").strip()

        if not description or not amount_str or not category or not date_str:
            flash("All fields are required.", "error")
            return redirect(url_for("edit_expense", expense_id=expense_id))

        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash("Please enter a valid positive amount.", "error")
            return redirect(url_for("edit_expense", expense_id=expense_id))

        try:
            exp_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            flash("Invalid date format.", "error")
            return redirect(url_for("edit_expense", expense_id=expense_id))

        expense.description = description
        expense.amount = amount
        expense.category = category
        expense.date = exp_date
        db.session.commit()
        flash("Expense updated successfully!", "success")
        return redirect(url_for("index"))

    return render_template("edit.html", expense=expense, categories=CATEGORIES)


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id: int):
    expense = Expense.query.get_or_404(expense_id)
    db.session.delete(expense)
    db.session.commit()
    flash("Expense deleted.", "success")
    return redirect(url_for("index"))


@app.route("/export", methods=["GET"])
def export_csv():
    expenses, _, _, _ = get_filtered_expenses()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Date", "Category", "Description", "Amount"])
    for exp in expenses:
        writer.writerow([exp.id, exp.date.strftime("%Y-%m-%d"), exp.category, exp.description, f"{exp.amount:.2f}"])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=expenses.csv"},
    )


if __name__ == "__main__":
    app.run(debug=True)
