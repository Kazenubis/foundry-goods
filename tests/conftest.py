import pytest

from app import create_app
from app.models import Admin, Category, Product, db


@pytest.fixture
def app():
    app = create_app("config.TestConfig")
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def seeded(app):
    """Minimal but realistic data set: two categories, three products (one out of stock), one admin.

    Relies on the `app` fixture's app_context staying open for the whole
    test (it yields from inside `with app.app_context()`), so these
    objects stay attached to a live session for the duration of the test
    instead of detaching the moment this fixture function returns.
    """
    home = Category(name="Home & Kitchen", slug="home-kitchen")
    tools = Category(name="Workshop & Tools", slug="workshop-tools")
    db.session.add_all([home, tools])
    db.session.flush()

    mug = Product(
        name="Stoneware Mug", slug="stoneware-mug", description="A mug.",
        price_cents=1600, stock=10, category_id=home.id,
    )
    skillet = Product(
        name="Cast Iron Skillet", slug="cast-iron-skillet", description="A skillet.",
        price_cents=3850, stock=5, category_id=home.id,
    )
    mallet = Product(
        name="Wooden Mallet", slug="wooden-mallet", description="Out of stock item.",
        price_cents=1900, stock=0, category_id=tools.id,
    )
    db.session.add_all([mug, skillet, mallet])

    admin = Admin(username="admin")
    admin.set_password("testpass123")
    db.session.add(admin)

    db.session.commit()

    return {
        "home_category": home,
        "tools_category": tools,
        "mug": mug,
        "skillet": skillet,
        "mallet": mallet,
    }


def login_admin(client):
    return client.post("/admin/login", data={"username": "admin", "password": "testpass123"}, follow_redirects=True)
