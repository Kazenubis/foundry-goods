# Foundry Goods

A full-stack e-commerce demo store built with Flask and SQLAlchemy — a
complete shopping flow from product catalog through checkout, plus an
admin panel for managing inventory, wrapped in a distinctive
workshop/ledger visual identity instead of a generic CRUD scaffold.

![Foundry Goods product grid](assets/demo.png)

## Features

- **Product catalog** browsable by category, with a dedicated detail page
  per item
- **Session-based cart** with server-side stock enforcement — an
  out-of-stock item can't be added, and quantity is capped at what's
  actually available
- **Checkout** that re-validates stock at the moment of purchase, creates
  a real `Order` record, and decrements inventory on success
- **Admin panel** — session-based login gating full product CRUD (create,
  edit, delete) and an order log
- **A real visual identity** — every product card is styled as a torn-off
  inventory ticket (punch-hole, dashed tear line, rotated ink-stamp
  price), not a default Bootstrap-style card

## Tech Stack

Python · Flask · Flask-SQLAlchemy · SQLite · Jinja2 · pytest — no
frontend framework, server-rendered templates throughout.

## Getting Started

```bash
git clone https://github.com/Kazenubis/foundry-goods.git
cd foundry-goods

python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt

cp .env.example .env

python seed.py                  # creates the database, demo products, and the admin login
python run.py
```

Then open **http://127.0.0.1:5000**.

**Admin login:** `admin` / `changeme123` (seeded by `seed.py` — change
this before deploying anywhere real). Reach it via the "Admin" link in
the site footer, or go directly to `/admin/login`.

### Running the tests

```bash
pytest
```

23 tests across three files — model behavior, cart/checkout flow
(including stock enforcement and capping), and the admin auth gate — all
run against an in-memory database, so the suite is fast and never touches
the real `store.db`.

## What I Learned

Writing tests for the cart and checkout flow surfaced a real bug before
it shipped: the initial cart logic let you add an out-of-stock item, and
checkout never re-checked stock at the moment of purchase or decremented
inventory afterward. Both are the kind of gap that's easy to miss by eye
but obvious once you write a test that expects correct behavior — it
changed how I think about "done": passing routes aren't the same as
correct business logic, and writing the test first (or at least before
calling something finished) catches that gap while it's still cheap to
fix.

## Project Structure

```
app/
├── __init__.py       - app factory
├── models.py          - Category, Product, Admin, Order, OrderItem
├── cart.py             - session-based cart logic
├── routes/
│   ├── shop.py          - public routes: browse, cart, checkout
│   └── admin.py           - admin login + product/order management
├── static/
│   ├── css/style.css       - design tokens + all component styles
│   └── img/                 - generated line-art product icons (SVG)
└── templates/                - Jinja2 templates, admin/ subfolder for the admin UI

tests/
├── conftest.py            - shared fixtures (app, client, seeded data)
├── test_models.py
├── test_shop_routes.py
└── test_admin_routes.py

seed.py       - populates categories, products, and the admin account
run.py         - app entry point
config.py       - environment-driven config (dev + test)
```

## Known Limitations (deliberate scope choices for a portfolio build)

- **No payment integration.** Checkout captures shipping info and creates
  a real order record, but doesn't process any actual payment.
- **No image upload in the admin panel.** New products created through
  `/admin/products/new` get a generic placeholder image.
- **Single admin account, no roles.**
- **SQLite.** Swap `DATABASE_URL` in `.env` for a Postgres connection
  string to run this against a real production database with no code
  changes, since SQLAlchemy handles that abstraction.
- **Product images are a hybrid.** Most products use generated line-art
  icons matching the shop's identity. A few (Cast Iron Skillet, Stoneware
  Mug, Fountain Pen, Wooden Mallet) use real photographs sourced from
  Wikimedia Commons — see Image Attribution below. Freely-licensed,
  topically-accurate photos aren't available for every product in this
  catalog, which is why this stays a hybrid rather than 100% real
  photography.

## Image Attribution

The following product photos are used under their original Wikimedia
Commons licenses (CC BY-SA / CC BY, both require attribution):

- **Cast Iron Skillet** — "Griswold cast iron skillet.jpg," CC BY-SA 4.0
- **Stoneware Mug** — "Wally's Still Handmade Mug by Sunset Hill
  Stoneware.webp"
- **Refillable Fountain Pen** — "Antique vintage fountain pens from a
  personal collection," photographed by Yogabrata Chakraborty
- **Wooden Mallet** — "Wooden mallet.jpg"

All via Wikimedia Commons. All other product images are original line-art
generated for this project.
