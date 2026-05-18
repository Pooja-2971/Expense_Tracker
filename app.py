from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    make_response
)

from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import db

from models import User, Expense

import pandas as pd


app = Flask(__name__)


# SECRET KEY
app.config["SECRET_KEY"] = "secret123"


# DATABASE
app.config[
    "SQLALCHEMY_DATABASE_URI"
] = "sqlite:///expense_tracker.db"


# INITIALIZE DATABASE
db.init_app(app)


# LOGIN MANAGER
login_manager = LoginManager()

login_manager.init_app(app)

login_manager.login_view = "login"


# CATEGORY ICONS
category_icons = {

    "food": "🍔",
    "travel": "✈️",
    "medicine": "💊",
    "shopping": "🛒",
    "education": "📚",
    "entertainment": "🎬",
    "dairy": "🥛",
    "cosmetics": "💅"

}


# LOAD USER
@login_manager.user_loader
def load_user(user_id):

    return db.session.get(User, int(user_id))


# HOME PAGE
@app.route("/")
@login_required
def home():

    expenses = Expense.query.filter_by(
        user_id=current_user.id
    ).all()

    total_expense = sum(
        expense.amount for expense in expenses
    )

    monthly_expense = total_expense

    highest_expense = None

    if expenses:

        highest_expense = max(
            expenses,
            key=lambda x: x.amount
        )

    budget_limit = 5000

    budget_used = 0

    if budget_limit > 0:

        budget_used = (
            total_expense / budget_limit
        ) * 100

    ai_tip = ""

    if highest_expense:

        ai_tip = (
            f"You spend most on "
            f"{highest_expense.category}. "
            f"Try reducing unnecessary expenses."
        )

    return render_template(

        "index.html",

        username=current_user.username,

        expenses=expenses,

        total_expense=total_expense,

        monthly_expense=monthly_expense,

        highest_expense=highest_expense,

        budget_limit=budget_limit,

        budget_used=budget_used,

        category_icons=category_icons,

        ai_tip=ai_tip
    )


# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]

        email = request.form["email"]

        password = generate_password_hash(
            request.form["password"]
        )

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:

            return "User already exists"

        user = User(
            username=username,
            email=email,
            password=password
        )

        db.session.add(user)

        db.session.commit()

        return redirect(url_for("login"))

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]

        password = request.form["password"]

        user = User.query.filter_by(
            email=email
        ).first()

        if user and check_password_hash(
            user.password,
            password
        ):

            login_user(user)

            return redirect(url_for("home"))

    return render_template("login.html")


# LOGOUT
@app.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect(url_for("login"))


# ADD EXPENSE
@app.route("/add_expense", methods=["POST"])
@login_required
def add_expense():

    category = request.form["category"]

    amount = request.form["amount"]

    expense = Expense(
        category=category,
        amount=float(amount),
        user_id=current_user.id
    )

    db.session.add(expense)

    db.session.commit()

    return redirect(url_for("home"))


# DELETE EXPENSE
@app.route("/delete_expense/<int:id>")
@login_required
def delete_expense(id):

    expense = Expense.query.get_or_404(id)

    if expense.user_id == current_user.id:

        db.session.delete(expense)

        db.session.commit()

    return redirect(url_for("home"))


# EXPORT CSV
@app.route("/export_csv")
@login_required
def export_csv():

    expenses = Expense.query.filter_by(
        user_id=current_user.id
    ).all()

    data = []

    for expense in expenses:

        data.append({

            "Category": expense.category,
            "Amount": expense.amount,
            "Date": expense.date

        })

    df = pd.DataFrame(data)

    response = make_response(
        df.to_csv(index=False)
    )

    response.headers[
        "Content-Disposition"
    ] = "attachment; filename=expenses.csv"

    response.headers[
        "Content-Type"
    ] = "text/csv"

    return response


# MAIN
if __name__ == "__main__":

    with app.app_context():

        db.create_all()

    import os

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port
    )