from app.models import Order, Product


def test_index_shows_seeded_products(client, seeded):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Stoneware Mug" in response.data
    assert b"Cast Iron Skillet" in response.data


def test_index_filters_by_category(client, seeded):
    response = client.get(f"/?category={seeded['tools_category'].slug}")
    assert response.status_code == 200
    assert b"Wooden Mallet" in response.data
    assert b"Stoneware Mug" not in response.data


def test_product_detail_page(client, seeded):
    response = client.get(f"/product/{seeded['mug'].slug}")
    assert response.status_code == 200
    assert b"Stoneware Mug" in response.data


def test_product_detail_404_for_unknown_slug(client, seeded):
    response = client.get("/product/does-not-exist")
    assert response.status_code == 404


def test_add_to_cart_increases_item_count(client, seeded):
    client.post(f"/cart/add/{seeded['mug'].id}", data={"quantity": 2})
    response = client.get("/cart")
    assert response.status_code == 200
    assert b"Stoneware Mug" in response.data


def test_cannot_add_out_of_stock_product(client, seeded):
    response = client.post(f"/cart/add/{seeded['mallet'].id}", data={"quantity": 1}, follow_redirects=True)
    assert b"sold out" in response.data.lower()

    cart_response = client.get("/cart")
    assert b"Wooden Mallet" not in cart_response.data


def test_add_to_cart_caps_at_available_stock(client, seeded):
    # skillet has 5 in stock - requesting 10 should only add 5
    client.post(f"/cart/add/{seeded['skillet'].id}", data={"quantity": 10})
    response = client.get("/cart")
    assert b"5" in response.data  # quantity field should show 5, not 10


def test_checkout_requires_valid_fields(client, seeded):
    client.post(f"/cart/add/{seeded['mug'].id}", data={"quantity": 1})
    response = client.post("/checkout", data={"name": "", "email": "not-an-email", "address": ""})
    assert response.status_code == 200
    assert b"required" in response.data.lower() or b"valid email" in response.data.lower()


def test_successful_checkout_creates_order_and_clears_cart(client, seeded, app):
    client.post(f"/cart/add/{seeded['mug'].id}", data={"quantity": 2})

    response = client.post(
        "/checkout",
        data={"name": "Jane Doe", "email": "jane@example.com", "address": "123 Main St"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Order confirmed" in response.data

    with app.app_context():
        order = Order.query.filter_by(customer_email="jane@example.com").first()
        assert order is not None
        assert order.total == 32.00  # 2 x $16.00
        assert len(order.items) == 1

    # cart should now be empty
    cart_response = client.get("/cart")
    assert b"Your cart is empty" in cart_response.data


def test_checkout_decrements_stock(client, seeded, app):
    client.post(f"/cart/add/{seeded['mug'].id}", data={"quantity": 3})
    client.post(
        "/checkout",
        data={"name": "Jane Doe", "email": "jane@example.com", "address": "123 Main St"},
    )

    with app.app_context():
        mug = Product.query.filter_by(slug="stoneware-mug").first()
        assert mug.stock == 7  # started at 10, sold 3


def test_checkout_blocked_when_cart_is_empty(client, seeded):
    response = client.get("/checkout", follow_redirects=True)
    assert b"empty" in response.data.lower()
