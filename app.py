"""Zyptol Home: pre-launch shop (Flask). Products and text live in content.py, settings in config.py."""
import json
from pathlib import Path
from urllib.parse import quote

from flask import Flask, Response, abort, redirect, render_template, request, url_for

import config
import content

BASE = Path(__file__).resolve().parent
MAX_TEXT = {"text": 80, "textarea": 600}


def whatsapp_link(message: str) -> str:
    """A WhatsApp click-to-chat link with the message already written."""
    return f"https://wa.me/{config.WHATSAPP_NUMBER}?text={quote(message, safe='')}"


def price_label(product: dict) -> str:
    return content.PRICE_PENDING if product["price"] is None else f"₹{product['price']}"


def read_form(kind: str, data) -> tuple[dict, dict, str]:
    """Check an enquiry. Returns the cleaned values, the errors and the WhatsApp message."""
    spec, values, errors = content.FORMS[kind], {}, {}
    lines = [spec["greeting"], ""]
    for name, label, kind_, required, options in spec["fields"]:
        if kind_ == "checks":
            value = [v for v in data.getlist(name) if v in options]
        else:
            value = data.get(name, "").strip()
            if kind_ == "select" and value not in options:
                value = ""
            elif kind_ in MAX_TEXT and len(value) > MAX_TEXT[kind_]:
                errors[name] = f"Please keep this under {MAX_TEXT[kind_]} characters."
        values[name] = value
        if required and not value:
            errors[name] = {"checks": "Choose at least one.", "select": "Choose one from the list."}.get(
                kind_, "Please fill this in.")
        if value:
            lines.append(f"{label.rstrip('?')}: {', '.join(value) if isinstance(value, list) else value}")
    return values, errors, "\n".join(lines)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 60 * 60 * 24 * 30
    app.config["MAX_CONTENT_LENGTH"] = 32 * 1024
    app.jinja_env.policies["json.dumps_kwargs"] = {"sort_keys": False}  # keep the product order of content.py
    app.jinja_env.trim_blocks = app.jinja_env.lstrip_blocks = True
    images = json.loads((BASE / "static/images/manifest.json").read_text(encoding="utf-8"))

    def asset(path: str) -> str:
        """Static address with a version stamp, so browsers fetch a file again after it changes."""
        return url_for("static", filename=path, v=int((BASE / "static" / path).stat().st_mtime))

    def site_url() -> str:
        return config.SITE_URL or request.url_root.rstrip("/")

    def catalogue() -> dict:
        """What the cart and combo builder need to know, as JSON in the page."""
        return {
            "phone": config.WHATSAPP_NUMBER,
            "products": {p["slug"]: {"name": p["name"], "short": p["short"], "colour": p["colour"], "size": p["size"],
                                     "price": p["price"], "priceLabel": price_label(p),
                                     "url": url_for("product", slug=p["slug"]),
                                     "cut": asset(f"images/products/{p['slug']}-cut.webp")}
                         for p in content.PRODUCTS},
            "sets": {s["key"]: s["items"] for s in content.SETS},
        }

    @app.context_processor
    def shared():
        return {"cfg": config, "content": content, "images": images, "asset": asset, "site_url": site_url(),
                "catalogue": catalogue, "price_label": price_label,
                "wa_general": whatsapp_link(content.MESSAGES["general"]),
                "wa_product": lambda p: whatsapp_link(content.MESSAGES["product"].format(**p))}

    # ---- shop
    @app.get("/")
    def home():
        return render_template("index.html")

    @app.get("/shop")
    @app.get("/shop/need/<key>")
    def shop(key=None):
        need = next((n for n in content.NEEDS if n["key"] == key), None)
        if key and not need:
            abort(404)
        return render_template("shop.html", need=need,
                               items=[p for p in content.PRODUCTS if not need or p["slug"] in need["items"]])

    @app.get("/shop/<slug>")
    def room(slug):
        found = content.ROOM_BY_SLUG.get(slug) or abort(404)
        return render_template("room.html", room=found)

    @app.get("/product/<slug>")
    def product(slug):
        found = content.BY_SLUG.get(slug) or abort(404)
        return render_template("product_detail.html", p=found)

    @app.get("/combos")
    def combos():
        return render_template("combos.html")

    @app.get("/cart")
    def cart():
        return render_template("cart.html")

    # ---- pages with an enquiry form
    def form_page(kind: str, values=None, errors=None):
        return render_template(f"{content.FORMS[kind]['page']}.html", form=content.FORMS[kind], kind=kind,
                               values=values or {}, errors=errors or {}, limits=MAX_TEXT)

    @app.get("/refills")
    def refills():
        return form_page("refills")

    @app.get("/business")
    def business():
        return form_page("business")

    @app.get("/advertising")
    def advertising():
        return form_page("advertising")

    @app.get("/contact")
    def contact():
        return form_page("contact")

    @app.post("/enquiry/<kind>")
    def enquiry(kind):
        """Used when JavaScript is off: turn the form into a WhatsApp message. Nothing is saved here."""
        if kind not in content.FORMS:
            abort(404)
        values, errors, message = read_form(kind, request.form)
        if errors:
            return form_page(kind, values, errors), 400
        return redirect(whatsapp_link(message), 303)

    @app.get("/enquiry/<kind>")
    def enquiry_reload(kind):
        if kind not in content.FORMS:
            abort(404)
        return redirect(url_for(content.FORMS[kind]["page"]))

    @app.get("/about")
    def about():
        return render_template("about.html")

    # ---- search engines
    def all_paths() -> list[str]:
        pages = [url_for(n) for n in ("home", "shop", "combos", "refills", "about", "business", "advertising", "contact")]
        return (pages + [url_for("room", slug=r["slug"]) for r in content.ROOMS]
                + [url_for("product", slug=p["slug"]) for p in content.PRODUCTS])

    @app.get("/robots.txt")
    def robots():
        return Response(f"User-agent: *\nAllow: /\nDisallow: /cart\nSitemap: {site_url()}/sitemap.xml\n", mimetype="text/plain")

    @app.get("/sitemap.xml")
    def sitemap():
        urls = "".join(f"<url><loc>{site_url()}{path}</loc></url>" for path in all_paths())
        return Response('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                        f"{urls}</urlset>\n", mimetype="application/xml")

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        return response

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=False, port=5000)
