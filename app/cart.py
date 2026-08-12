"""Session-based cart.

The cart itself is just {product_id (as str): quantity} stored in the
Flask session - no login required to shop, matching how most demo/guest
checkout flows work. Kept as plain functions (not a class) since the
"cart" is really just a thin wrapper around session state.
"""

from flask import session

from app.models import Product

CART_SESSION_KEY = "cart"


def _get_raw_cart() -> dict:
    return session.setdefault(CART_SESSION_KEY, {})


def add_to_cart(product_id: int, quantity: int = 1) -> None:
    cart = _get_raw_cart()
    key = str(product_id)
    cart[key] = cart.get(key, 0) + quantity
    session.modified = True


def set_quantity(product_id: int, quantity: int) -> None:
    cart = _get_raw_cart()
    key = str(product_id)
    if quantity <= 0:
        cart.pop(key, None)
    else:
        cart[key] = quantity
    session.modified = True


def remove_from_cart(product_id: int) -> None:
    cart = _get_raw_cart()
    cart.pop(str(product_id), None)
    session.modified = True


def clear_cart() -> None:
    session[CART_SESSION_KEY] = {}
    session.modified = True


def cart_item_count() -> int:
    return sum(_get_raw_cart().values())


def cart_contents() -> list[dict]:
    """Resolve the raw {id: qty} session cart into full product info + line totals.

    Silently drops any product id that no longer exists (e.g. an admin
    deleted it while it was sitting in someone's cart) rather than
    crashing the cart page.
    """
    cart = _get_raw_cart()
    if not cart:
        return []

    ids = [int(pid) for pid in cart.keys()]
    products = {p.id: p for p in Product.query.filter(Product.id.in_(ids)).all()}

    contents = []
    for pid_str, qty in cart.items():
        product = products.get(int(pid_str))
        if product is None:
            continue
        contents.append(
            {
                "product": product,
                "quantity": qty,
                "line_total": product.price * qty,
            }
        )
    return contents


def cart_total() -> float:
    return sum(item["line_total"] for item in cart_contents())
