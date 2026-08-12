from flask import Flask

from app.models import db


def create_app(config_object="config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)

    from app.routes.shop import shop_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(shop_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    from app.cart import cart_item_count

    @app.context_processor
    def inject_cart_count():
        return {"cart_item_count": cart_item_count()}

    with app.app_context():
        db.create_all()

    return app
