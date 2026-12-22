
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config["SECRET_KEY"] = "campusfind-development-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///campusfind.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ---------------- DATABASE MODELS ----------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    college = db.Column(db.String(150), nullable=False)


class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(150), nullable=False)
    college = db.Column(db.String(150), nullable=False)
    item_type = db.Column(db.String(20), nullable=False)
    date_reported = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(30), default="Available")


class Claim(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey("item.id"), nullable=False)
    claimant_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    claim_status = db.Column(db.String(30), default="Pending")


# ---------------- HOME ----------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        college = request.form.get("college", "").strip()

        if not all([name, email, password, college]):
            flash("Please fill in all fields.", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))

        if User.query.filter_by(email=email).first():
            flash("This email is already registered.", "error")
            return redirect(url_for("register"))

        user = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            college=college
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):
            session.clear()
            session["user_id"] = user.id
            session["user_name"] = user.name

            flash("Welcome back!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    current_user = db.session.get(User, session["user_id"])

    if current_user is None:
        session.clear()
        flash("Please log in again.", "error")
        return redirect(url_for("login"))

    search = request.args.get("search", "").strip()
    item_type = request.args.get("item_type", "").strip()
    category = request.args.get("category", "").strip()
    college = request.args.get("college", "").strip()

    query = Item.query

    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            db.or_(
                Item.title.ilike(search_filter),
                Item.description.ilike(search_filter)
            )
        )

    if item_type in ["Lost", "Found"]:
        query = query.filter_by(item_type=item_type)

    if category:
        query = query.filter_by(category=category)

    if college:
        query = query.filter_by(college=college)

    items = query.order_by(Item.date_reported.desc()).all()

    colleges = [
        row[0] for row in
        db.session.query(Item.college).distinct().order_by(Item.college).all()
    ]

    # Dashboard statistics: calculated from all reported items.
    total_items = Item.query.count()
    lost_count = Item.query.filter_by(item_type="Lost").count()
    found_count = Item.query.filter_by(item_type="Found").count()
    recovered_count = Item.query.filter_by(status="Recovered").count()

    # Claims submitted for items reported by the logged-in user.
    claim_rows = (
        db.session.query(Claim, Item, User)
        .join(Item, Claim.item_id == Item.id)
        .join(User, Claim.claimant_id == User.id)
        .filter(Item.user_id == current_user.id)
        .order_by(Claim.id.desc())
        .all()
    )

    return render_template(
        "dashboard.html",
        name=current_user.name,
        current_user_id=current_user.id,
        items=items,
        search=search,
        selected_type=item_type,
        selected_category=category,
        selected_college=college,
        colleges=colleges,
        claim_rows=claim_rows,
        total_items=total_items,
        lost_count=lost_count,
        found_count=found_count,
        recovered_count=recovered_count
    )


# ---------------- REPORT ITEM ----------------

@app.route("/report-item", methods=["GET", "POST"])
def report_item():
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        item_type = request.form.get("item_type", "").strip()

        allowed_categories = [
            "Electronics", "Books", "ID Cards",
            "Accessories", "Other"
        ]

        if not all([title, description, category, location, item_type]):
            flash("Please fill in all fields.", "error")
            return redirect(url_for("report_item"))

        if category not in allowed_categories:
            flash("Invalid category.", "error")
            return redirect(url_for("report_item"))

        if item_type not in ["Lost", "Found"]:
            flash("Invalid item type.", "error")
            return redirect(url_for("report_item"))

        user = db.session.get(User, session["user_id"])

        if user is None:
            session.clear()
            flash("Please log in again.", "error")
            return redirect(url_for("login"))

        new_item = Item(
            user_id=user.id,
            title=title,
            description=description,
            category=category,
            location=location,
            college=user.college,
            item_type=item_type
        )

        db.session.add(new_item)
        db.session.commit()

        flash("Your item has been reported successfully.", "success")
        return redirect(url_for("dashboard"))

    return render_template("report_item.html")


# ---------------- SUBMIT CLAIM ----------------

@app.route("/claim/<int:item_id>", methods=["POST"])
def claim_item(item_id):
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    item = db.session.get(Item, item_id)

    if item is None:
        flash("Item not found.", "error")
        return redirect(url_for("dashboard"))

    if item.item_type != "Found":
        flash("You can only claim found items.", "error")
        return redirect(url_for("dashboard"))

    if item.user_id == session["user_id"]:
        flash("You cannot claim your own item.", "error")
        return redirect(url_for("dashboard"))

    if item.status != "Available":
        flash("This item is no longer available for claiming.", "error")
        return redirect(url_for("dashboard"))

    message = request.form.get("message", "").strip()

    if len(message) < 10:
        flash("Please provide at least 10 characters of identifying details.", "error")
        return redirect(url_for("dashboard"))

    if len(message) > 1000:
        flash("Claim details cannot exceed 1000 characters.", "error")
        return redirect(url_for("dashboard"))

    existing_claim = Claim.query.filter_by(
        item_id=item.id,
        claimant_id=session["user_id"]
    ).first()

    if existing_claim:
        flash("You have already submitted a claim for this item.", "error")
        return redirect(url_for("dashboard"))

    new_claim = Claim(
        item_id=item.id,
        claimant_id=session["user_id"],
        message=message,
        claim_status="Pending"
    )

    db.session.add(new_claim)
    db.session.commit()

    flash("Your claim has been submitted successfully.", "success")
    return redirect(url_for("dashboard"))


# ---------------- ACCEPT OR REJECT CLAIM ----------------

@app.route("/claim/<int:claim_id>/decision", methods=["POST"])
def decide_claim(claim_id):
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    claim = db.session.get(Claim, claim_id)

    if claim is None:
        flash("Claim not found.", "error")
        return redirect(url_for("dashboard"))

    item = db.session.get(Item, claim.item_id)

    if item is None:
        flash("Associated item not found.", "error")
        return redirect(url_for("dashboard"))

    if item.user_id != session["user_id"]:
        flash("You are not authorized to manage this claim.", "error")
        return redirect(url_for("dashboard"))

    if claim.claim_status != "Pending":
        flash("This claim has already been processed.", "error")
        return redirect(url_for("dashboard"))

    decision = request.form.get("decision", "").strip()

    if decision not in ["Accepted", "Rejected"]:
        flash("Invalid claim decision.", "error")
        return redirect(url_for("dashboard"))

    if decision == "Accepted":
        if item.status != "Available":
            flash("This item is no longer available.", "error")
            return redirect(url_for("dashboard"))

        claim.claim_status = "Accepted"
        item.status = "Recovered"

        other_claims = Claim.query.filter(
            Claim.item_id == item.id,
            Claim.id != claim.id,
            Claim.claim_status == "Pending"
        ).all()

        for other_claim in other_claims:
            other_claim.claim_status = "Rejected"

        flash("Claim accepted! Item marked as Recovered.", "success")

    else:
        claim.claim_status = "Rejected"
        flash("Claim rejected.", "success")

    db.session.commit()
    return redirect(url_for("dashboard"))


# ---------------- LOGOUT ----------------

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))


# ---------------- DATABASE INITIALIZATION ----------------

with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
