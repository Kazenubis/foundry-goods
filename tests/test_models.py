def test_product_price_converts_cents_to_dollars(seeded):
    assert seeded["mug"].price == 16.00


def test_product_in_stock_property(seeded):
    assert seeded["mug"].in_stock is True
    assert seeded["mallet"].in_stock is False


def test_admin_password_is_hashed_not_plaintext(seeded, app):
    from app.models import Admin

    admin = Admin.query.filter_by(username="admin").first()
    assert admin.password_hash != "testpass123"
    assert admin.check_password("testpass123") is True
    assert admin.check_password("wrongpassword") is False
