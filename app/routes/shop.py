import random
import string

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import cart as cart_utils
from app.models import Category, Order, OrderItem, Product, db

shop_bp = Blueprint("shop", __name__)


def _generate_order_number() -> str:
    return "ORD-" + "".join(random.choices(string.digits, k=8))


@shop_bp.route("/")
def index():
    category_slug = request.args.get("category")
    categories = Category.query.order_by(Category.name).all()

    query = Product.query
    active_category = None
    if category_slug:
        active_category = Category.query.filter_by(slug=category_slug).first_or_404()
        query = query.filter_by(category_id=active_category.id)

    products = query.order_by(Product.name).all()
    return render_template(
        "index.html",
        products=products,
        categories=categories,
        active_category=active_category,
    )


@shop_bp.route("/product/<slug>")
def product_detail(slug):
    product = Product.query.filter_by(slug=slug).first_or_404()
    return render_template("product_detail.html", product=product)


@shop_bp.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    requested_qty = max(1, request.form.get("quantity", 1, type=int))

    if not product.in_stock:
        flash(f"{product.name} is currently sold out.", "error")
        return redirect(request.referrer or url_for("shop.index"))

    already_in_cart = next(
        (item["quantity"] for item in cart_utils.cart_contents() if item["product"].id == product.id), 0
    )
    allowed_qty = max(0, product.stock - already_in_cart)
    quantity_to_add = min(requested_qty, allowed_qty)

    if quantity_to_add <= 0:
        flash(f"You already have all {product.stock} available units of {product.name} in your cart.", "error")
        return redirect(request.referrer or url_for("shop.index"))

    cart_utils.add_to_cart(product.id, quantity_to_add)
    if quantity_to_add < requested_qty:
        flash(f"Only {quantity_to_add} more {product.name} available - added what's in stock.", "info")
    else:
        flash(f"Added {product.name} to your cart.", "success")
    return redirect(request.referrer or url_for("shop.index"))


@shop_bp.route("/cart/update/<int:product_id>", methods=["POST"])
def update_cart(product_id):
    product = Product.query.get_or_404(product_id)
    quantity = request.form.get("quantity", 1, type=int)
    quantity = max(0, min(quantity, product.stock))
    cart_utils.set_quantity(product_id, quantity)
    return redirect(url_for("shop.view_cart"))


@shop_bp.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart_utils.remove_from_cart(product_id)
    return redirect(url_for("shop.view_cart"))


@shop_bp.route("/cart")
def view_cart():
    contents = cart_utils.cart_contents()
    total = cart_utils.cart_total()
    return render_template("cart.html", contents=contents, total=total)


@shop_bp.route("/checkout", methods=["GET", "POST"])
def checkout():
    contents = cart_utils.cart_contents()
    if not contents:
        flash("Your cart is empty.", "info")
        return redirect(url_for("shop.index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        address = request.form.get("address", "").strip()

        errors = []
        if not name:
            errors.append("Name is required.")
        if not email or "@" not in email:
            errors.append("A valid email is required.")
        if not address:
            errors.append("Shipping address is required.")

        # Re-check stock at the moment of purchase - it may have changed since items
        # were added to the cart (another "customer" buying it, or an admin edit).
        for item in contents:
            if item["quantity"] > item["product"].stock:
                errors.append(
                    f"Only {item['product'].stock} of {item['product'].name} left - "
                    "please update the quantity in your cart."
                )

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("checkout.html", contents=contents, total=cart_utils.cart_total())

        total_cents = sum(item["product"].price_cents * item["quantity"] for item in contents)
        order = Order(
            order_number=_generate_order_number(),
            customer_name=name,
            customer_email=email,
            shipping_address=address,
            total_cents=total_cents,
        )
        for item in contents:
            order.items.append(
                OrderItem(
                    product_id=item["product"].id,
                    product_name=item["product"].name,
                    unit_price_cents=item["product"].price_cents,
                    quantity=item["quantity"],
                )
            )
            item["product"].stock -= item["quantity"]  # decrement inventory on sale
        db.session.add(order)
        db.session.commit()

        cart_utils.clear_cart()
        return redirect(url_for("shop.order_confirmation", order_number=order.order_number))

    return render_template("checkout.html", contents=contents, total=cart_utils.cart_total())


@shop_bp.route("/order/<order_number>")
def order_confirmation(order_number):
    order = Order.query.filter_by(order_number=order_number).first()
    if order is None:
        abort(404)
    return render_template("order_confirmation.html", order=order)
