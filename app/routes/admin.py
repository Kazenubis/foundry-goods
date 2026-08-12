from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.models import Admin, Category, Order, Product, db

admin_bp = Blueprint("admin", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_id"):
            flash("Please log in to access the admin area.", "error")
            return redirect(url_for("admin.login"))
        return view(*args, **kwargs)

    return wrapped


def _slugify(value: str) -> str:
    return "-".join(value.lower().split())


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.check_password(password):
            session["admin_id"] = admin.id
            flash("Logged in.", "success")
            return redirect(url_for("admin.dashboard"))

        flash("Invalid username or password.", "error")

    return render_template("admin/login.html")


@admin_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("admin_id", None)
    flash("Logged out.", "success")
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@login_required
def dashboard():
    products = Product.query.order_by(Product.name).all()
    return render_template("admin/dashboard.html", products=products)


@admin_bp.route("/products/new", methods=["GET", "POST"])
@login_required
def new_product():
    categories = Category.query.order_by(Category.name).all()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        price = request.form.get("price", type=float)
        stock = request.form.get("stock", type=int, default=0)
        description = request.form.get("description", "").strip()
        category_id = request.form.get("category_id", type=int)

        errors = []
        if not name:
            errors.append("Name is required.")
        if price is None or price < 0:
            errors.append("A valid, non-negative price is required.")
        if not category_id:
            errors.append("Category is required.")

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("admin/product_form.html", categories=categories, product=None)

        product = Product(
            name=name,
            slug=_slugify(name),
            description=description,
            price_cents=round(price * 100),
            stock=stock or 0,
            category_id=category_id,
        )
        db.session.add(product)
        db.session.commit()
        flash(f"Created {product.name}.", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("admin/product_form.html", categories=categories, product=None)


@admin_bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    categories = Category.query.order_by(Category.name).all()

    if request.method == "POST":
        product.name = request.form.get("name", "").strip()
        product.description = request.form.get("description", "").strip()
        price = request.form.get("price", type=float)
        product.price_cents = round(price * 100) if price is not None else product.price_cents
        product.stock = request.form.get("stock", type=int, default=product.stock)
        product.category_id = request.form.get("category_id", type=int)
        db.session.commit()
        flash(f"Updated {product.name}.", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("admin/product_form.html", categories=categories, product=product)


@admin_bp.route("/products/<int:product_id>/delete", methods=["POST"])
@login_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash(f"Deleted {product.name}.", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/orders")
@login_required
def orders():
    all_orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template("admin/orders.html", orders=all_orders)
