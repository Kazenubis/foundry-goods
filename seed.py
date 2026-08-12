"""Populate the database with demo categories, products, and an admin login.

Run with: python seed.py
Safe to re-run - it clears existing data first rather than duplicating it.
"""

from app import create_app
from app.models import Admin, Category, Product, db

CATEGORIES = [
    ("Home & Kitchen", "home-kitchen"),
    ("Stationery & Desk", "stationery-desk"),
    ("Outdoor & Garden", "outdoor-garden"),
    ("Workshop & Tools", "workshop-tools"),
]

PRODUCTS = [
    # (category_slug, name, slug, price, stock, image_filename, description)
    ("home-kitchen", "Pour-Over Coffee Set", "pour-over-coffee-set", 42.00, 18, "pour-over-coffee-set.svg",
     "A ceramic pour-over dripper and matching carafe, sized for two cups at a time. Sits directly on most standard mugs."),
    ("home-kitchen", "Cast Iron Skillet", "cast-iron-skillet", 38.50, 24,
     "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f7/Griswold_cast_iron_skillet.jpg/960px-Griswold_cast_iron_skillet.jpg",
     "A 10-inch pre-seasoned cast iron skillet. Gets better with every use; goes from stovetop to oven without a second thought."),
    ("home-kitchen", "Linen Table Runner", "linen-table-runner", 29.00, 12, "linen-table-runner.svg",
     "Stonewashed European linen, pre-shrunk and softened. 14 x 90 inches, machine washable."),
    ("home-kitchen", "Stoneware Mug", "stoneware-mug", 16.00, 40,
     "https://upload.wikimedia.org/wikipedia/commons/6/6d/Wally%27s_Still_Handmade_Mug_by_Sunset_Hill_Stoneware.webp",
     "Hand-thrown stoneware with a matte reactive glaze - no two are quite identical. Holds 12oz."),
    ("stationery-desk", "Brass Letter Opener", "brass-letter-opener", 22.00, 15, "brass-letter-opener.svg",
     "Solid brass, weighted for balance, develops a natural patina over time. Comes with a small felt sleeve."),
    ("stationery-desk", "Refillable Fountain Pen", "fountain-pen", 34.00, 20,
     "https://upload.wikimedia.org/wikipedia/commons/thumb/7/75/Antique_vintage_fountain_pens_from_a_personal_collection%2C_photographed_by_Yogabrata_Chakraborty.jpg/960px-Antique_vintage_fountain_pens_from_a_personal_collection%2C_photographed_by_Yogabrata_Chakraborty.jpg",
     "A steel-nib fountain pen with a converter for bottled ink or standard cartridges. Medium nib."),
    ("stationery-desk", "Leather Desk Pad", "leather-desk-pad", 58.00, 9, "leather-desk-pad.svg",
     "Full-grain leather desk pad, 24 x 14 inches, with a fitted felt underside so it stays put."),
    ("stationery-desk", "Pocket Notebook Trio", "notebook-trio", 14.00, 0, "notebook-trio.svg",
     "Three 64-page pocket notebooks with dot-grid pages and a stitched spine. Currently sold out - back in stock soon."),
    ("outdoor-garden", "Folding Camp Stool", "camp-stool", 27.00, 16, "camp-stool.svg",
     "Powder-coated steel frame with a canvas seat, folds flat for the trunk. Rated to 300lbs."),
    ("outdoor-garden", "Enamel Camp Mug", "enamel-camp-mug", 12.00, 35, "enamel-camp-mug.svg",
     "Classic speckled enamelware, rolled rim so it won't chip at the edge. 14oz."),
    ("outdoor-garden", "Canvas Tool Apron", "canvas-tool-apron", 32.00, 11, "canvas-tool-apron.svg",
     "Heavyweight waxed canvas apron with four pockets and a leather neck strap, adjustable at the waist."),
    ("outdoor-garden", "Garden Trowel Set", "garden-trowel-set", 24.00, 0, "garden-trowel-set.svg",
     "A hand trowel and transplanter in forged carbon steel with ash handles. Currently sold out."),
    ("workshop-tools", "Wooden Mallet", "wooden-mallet", 19.00, 22,
     "https://upload.wikimedia.org/wikipedia/commons/a/ae/Wooden_mallet.jpg",
     "Beechwood mallet head on a hickory handle, good for chisel work without marring the tool."),
    ("workshop-tools", "Combination Wrench Set", "wrench-set", 48.00, 14, "wrench-set.svg",
     "8-piece chrome vanadium set, SAE sizing, in a canvas roll for storage."),
    ("workshop-tools", "Marking Gauge", "marking-gauge", 21.00, 17, "marking-gauge.svg",
     "A traditional pin-style marking gauge in maple with a brass thumbscrew."),
    ("workshop-tools", "Waxed Canvas Tool Roll", "canvas-tool-roll", 26.00, 13, "canvas-tool-roll.svg",
     "Ten-pocket waxed canvas roll that ties closed - keeps hand tools organized in a drawer or a bag."),
]
def seed():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        categories_by_slug = {}
        for name, slug in CATEGORIES:
            category = Category(name=name, slug=slug)
            db.session.add(category)
            categories_by_slug[slug] = category
        db.session.flush()  # so categories get IDs before products reference them

        for cat_slug, name, slug, price, stock, image, description in PRODUCTS:
            product = Product(
                name=name,
                slug=slug,
                description=description,
                price_cents=round(price * 100),
                stock=stock,
                image_filename=image,
                category_id=categories_by_slug[cat_slug].id,
            )
            db.session.add(product)

        admin = Admin(username="admin")
        admin.set_password("changeme123")
        db.session.add(admin)

        db.session.commit()
        print(f"Seeded {len(CATEGORIES)} categories and {len(PRODUCTS)} products.")
        print("Admin login -> username: admin / password: changeme123")
        print("Change this password before deploying anywhere real.")


if __name__ == "__main__":
    seed()
