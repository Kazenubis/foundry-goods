from tests.conftest import login_admin

from app.models import Product


def test_dashboard_redirects_when_not_logged_in(client, seeded):
    response = client.get("/admin/", follow_redirects=True)
    assert b"log in" in response.data.lower()


def test_login_with_wrong_password_fails(client, seeded):
    response = client.post(
        "/admin/login", data={"username": "admin", "password": "wrong"}, follow_redirects=True
    )
    assert b"invalid" in response.data.lower()


def test_login_with_correct_password_succeeds(client, seeded):
    response = login_admin(client)
    assert response.status_code == 200
    assert b"Products" in response.data  # dashboard heading


def test_logout_clears_session(client, seeded):
    login_admin(client)
    client.post("/admin/logout")
    response = client.get("/admin/", follow_redirects=True)
    assert b"log in" in response.data.lower()


def test_create_product(client, seeded, app):
    login_admin(client)
    response = client.post(
        "/admin/products/new",
        data={
            "name": "Test Widget",
            "category_id": seeded["home_category"].id,
            "price": "9.99",
            "stock": "5",
            "description": "A test product.",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Test Widget" in response.data

    with app.app_context():
        product = Product.query.filter_by(name="Test Widget").first()
        assert product is not None
        assert product.price_cents == 999


def test_create_product_requires_login(client, seeded):
    response = client.post(
        "/admin/products/new",
        data={"name": "Sneaky Widget", "category_id": seeded["home_category"].id, "price": "1.00"},
        follow_redirects=True,
    )
    assert b"log in" in response.data.lower()


def test_edit_product_updates_fields(client, seeded, app):
    login_admin(client)
    client.post(
        f"/admin/products/{seeded['mug'].id}/edit",
        data={
            "name": "Stoneware Mug (Large)",
            "category_id": seeded["home_category"].id,
            "price": "18.00",
            "stock": "8",
            "description": "Updated description.",
        },
    )

    with app.app_context():
        mug = Product.query.get(seeded["mug"].id)
        assert mug.name == "Stoneware Mug (Large)"
        assert mug.price == 18.00


def test_delete_product_removes_it(client, seeded, app):
    login_admin(client)
    client.post(f"/admin/products/{seeded['mallet'].id}/delete")

    with app.app_context():
        assert Product.query.get(seeded["mallet"].id) is None


def test_orders_page_requires_login(client, seeded):
    response = client.get("/admin/orders", follow_redirects=True)
    assert b"log in" in response.data.lower()
