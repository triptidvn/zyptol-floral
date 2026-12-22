"""Browser tests for the Zyptol Home website.

Run:  python tests/test_site.py              (starts the Flask app itself)
      python tests/test_site.py --static     (checks the plain files made by freeze.py)
      python tests/test_site.py https://...  (checks a live deployment)
Uses the Microsoft Edge already installed on Windows. For other browsers, run
`python -m playwright install firefox webkit` once and add --firefox or --webkit.
"""
import re
import sys
import tempfile
import threading
from datetime import datetime, timedelta, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlparse

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import config  # noqa: E402
import content  # noqa: E402

BROWSER = next((b for b in ("firefox", "webkit") if f"--{b}" in sys.argv), "edge")
SHOTS = ROOT / "tests/screenshots" / BROWSER
SIZES = {"mobile-360": (360, 740), "mobile-390": (390, 844), "tablet-768": (768, 1024),
         "tablet-1024": (1024, 768), "laptop-1440": (1440, 900), "desktop-1920": (1920, 1080)}
PATHS = (["", "shop", "shop/need/glass", "combos", "combos?set=home", "refills", "cart", "about", "business", "advertising", "contact"]
         + [f"shop/{r['slug']}" for r in content.ROOMS] + [f"product/{p['slug']}" for p in content.PRODUCTS])
# Browser remarks that are not faults of this website
NOTES = ("Permissions-Policy",        # a header WhatsApp sends; this website does not
         "bounce tracker",            # Firefox, after the forms move on to WhatsApp many times
         "2152398850",                # Firefox: download stopped because the test opened the next page
         "preloaded with link preload")  # Firefox: font was already in memory from the page before
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{'  -> ' + str(detail) if detail and not ok else ''}", flush=True)


def wa_text(href):
    """The message inside a WhatsApp link, or None when the number or address is wrong."""
    u = urlparse(href or "")
    return parse_qs(u.query)["text"][0] if u.netloc == "wa.me" and u.path == f"/{config.WHATSAPP_NUMBER}" else None


def timer(page, box=".ticker"):
    return page.evaluate("b => [...document.querySelectorAll(b + ' [data-unit]')].map(e => +e.textContent)", box)


class StaticHost(SimpleHTTPRequestHandler):
    """Behaves like a static host: /shop opens shop.html, anything unknown gives 404.html."""
    def send_head(self):
        path, root = self.path.split("?")[0].strip("/"), Path(self.directory)
        if path and not (root / path).is_file():
            found = (root / f"{path}.html").is_file()
            if not found:
                body = (root / "404.html").read_bytes()
                self.send_response(404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                import io
                return io.BytesIO(body)
            self.path = f"/{path}.html"
        return super().send_head()

    def log_message(self, *_):
        pass


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        url = args[0].rstrip("/") + "/"
    elif "--static" in sys.argv:
        import freeze
        dist = Path(tempfile.mkdtemp()) / "dist"
        freeze.main(dist)
        server = ThreadingHTTPServer(("127.0.0.1", 0), lambda *a: StaticHost(*a, directory=str(dist)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/"
    else:
        from werkzeug.serving import make_server
        import logging
        from app import app
        logging.getLogger("werkzeug").setLevel(logging.ERROR)
        server = make_server("127.0.0.1", 0, app, threaded=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.port}/"
    SHOTS.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge") if BROWSER == "edge" else getattr(p, BROWSER).launch()
        errors = []

        def new_page(size=(1440, 900), **kw):
            page = browser.new_context(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce", **kw).new_page()
            page.set_default_timeout(20000)
            ours = lambda link: urlparse(link or url).netloc == urlparse(url).netloc  # noqa: E731  (WhatsApp's own pages are not ours to judge)
            page.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") and ours(m.location.get("url")) and ours(page.url)
                    and not any(note in m.text for note in NOTES) else None)
            page.on("pageerror", lambda e: errors.append(str(e)) if ours(page.url) else None)
            page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 and ours(r.url) else None)
            return page

        # ---- every page: opens, head, links
        page = new_page()
        links, titles, descs, bad, badlinks = set(), {}, {}, [], []
        for path in PATHS:
            r = page.goto(url + path, wait_until="domcontentloaded")
            s = page.evaluate("""() => ({title: document.title, desc: document.querySelector('meta[name=description]').content,
                h1: document.querySelectorAll('h1').length, lang: document.documentElement.lang,
                og: document.querySelector('meta[property="og:image"]').content,
                alt: [...document.images].every(i => i.hasAttribute('alt')),
                unnamed: [...document.querySelectorAll('input,select,textarea')].filter(i => !i.labels.length).length,
                nav: !!document.querySelector('header #menu') && !!document.querySelector('footer'),
                heads: [...document.querySelectorAll('h1,h2,h3')].filter(h => h.offsetParent).map(h => +h.tagName[1]),
                links: [...document.querySelectorAll('a[href]')].map(a => a.href)})""")
            ok = (r.status == 200 and s["h1"] == 1 and s["lang"] and s["alt"] and s["nav"] and not s["unnamed"]
                  and all(b - a <= 1 for a, b in zip(s["heads"], s["heads"][1:])))
            if not ok:
                bad.append((path, r.status, s["h1"], s["alt"], s["unnamed"], s["heads"]))
            if "?" not in path and "/need/" not in path:
                titles[path], descs[path] = s["title"], s["desc"]
            for href in s["links"]:
                if "wa.me" in href:
                    if not wa_text(href):
                        badlinks.append(href)
                else:
                    links.add(href)
            links.add(urljoin(url, urlparse(s["og"]).path))
        check(f"All {len(PATHS)} pages open, with one main heading, menu, footer, image texts and field labels", not bad, bad)
        check("Every page has its own title (max 65) and description (70 to 165 characters)",
              len(set(titles.values())) == len(titles) and len(set(descs.values())) >= len(descs) - 1
              and all(len(t) <= 65 for t in titles.values()) and all(70 <= len(d) <= 165 for k, d in descs.items() if k != "cart"),
              [(k, len(titles[k]), len(d)) for k, d in descs.items() if len(titles[k]) > 65 or not 70 <= len(d) <= 165])
        broken = []
        for href in sorted(links):
            u = urlparse(href)
            if u.netloc != urlparse(url).netloc:
                broken.append(href)
                continue
            r = page.request.get(href)
            if not r.ok or (u.fragment and f'id="{u.fragment}"' not in r.text()):
                broken.append(href)
        check(f"None of {len(links)} internal links and sharing pictures is broken", not broken, broken)
        check("Every WhatsApp link uses the official number", not badlinks, badlinks)
        check("robots.txt and sitemap.xml list the pages", page.request.get(url + "robots.txt").ok
              and len(re.findall("<loc>", page.request.get(url + "sitemap.xml").text())) == 16)
        check("Unknown page, product and room return 404",
              all(page.request.get(url + x).status == 404 for x in ("nope", "product/nope", "shop/nope", "enquiry/nope")))

        # ---- shop, filters and sorting
        names = lambda: page.locator(".shop-grid .card-name, main > .grid .card-name").all_inner_texts()  # noqa: E731
        page.goto(url + "shop")
        check("Shop shows exactly the five launch products", names() == content.PRODUCT_NAMES, names())
        check("Every card has size, price status and an add button", page.locator(".shop-grid .card").evaluate_all(
            "c => c.every(x => x.textContent.includes('500 ml') && x.textContent.includes('Price at launch') && x.querySelector('[data-add]'))"))
        page.locator("#sort").select_option("name")
        check("Sort by name", names() == sorted(content.PRODUCT_NAMES), names())
        wrong = []
        for n in content.NEEDS:
            page.goto(url + "shop")
            page.locator(".filters").get_by_role("link", name=n["name"]).click()
            page.wait_for_url(f"**/need/{n['key']}")
            if names() != [content.BY_SLUG[i]["name"] for i in n["items"]]:
                wrong.append((n["key"], names()))
        for r in content.ROOMS:
            page.goto(url + "shop")
            page.locator(".filters").get_by_role("link", name=r["name"], exact=True).click()
            page.wait_for_url(f"**/shop/{r['slug']}")
            if names() != [content.BY_SLUG[i]["name"] for i in r["items"]]:
                wrong.append((r["slug"], names()))
        check("All five need filters and three room pages show the right products", not wrong, wrong)

        # ---- menu on a computer
        page.goto(url)
        page.locator(".has-sub > a").hover()
        page.locator(".sub").get_by_role("link", name="Natural Glass Cleaner").click()
        page.wait_for_url("**/product/glass-cleaner")
        for label, path in (("Combos", "combos"), ("Refills", "refills"), ("Our story", "about"), ("Business", "business"), ("Advertise", "advertising"), ("Contact", "contact")):
            page.locator("#menu").get_by_role("link", name=label, exact=True).click()
            page.wait_for_url(f"**/{path}")
        check("Main menu opens every page, and the Shop panel opens products", True)

        # ---- product pages
        wrong = []
        for item in content.PRODUCTS:
            page.goto(f"{url}product/{item['slug']}")
            for _ in range(2):
                page.locator(".buy [data-inc]").click()
            page.locator(".buy [data-dec]").click()
            text = wa_text(page.locator(".wa-now").get_attribute("href")) or ""
            if not (page.locator("h1").inner_text() == item["name"] and page.locator(".gallery img").count() == 3
                    and f"1. {item['name']}, 500 ml x 2" in text and "Total: 2 bottles" in text and page.locator(".rail .card").count() == 3):
                wrong.append((item["slug"], text))
            page.locator(".buy [data-add]").click()
            page.locator("#cart-drawer").wait_for(state="visible")
            page.keyboard.press("Escape")
            page.wait_for_load_state("networkidle")  # do not leave while pictures are still arriving
        check("Five product pages: pictures, quantity, WhatsApp message and related products", not wrong, wrong)
        check("Cart holds all five after adding two of each", page.locator(".cart-link b").inner_text() == "10")

        # ---- cart
        page.locator(".cart-link").click()
        drawer = page.locator("#cart-drawer")
        line = drawer.locator(".line-item")
        check("Cart panel lists five lines", line.count() == 5 and drawer.locator("[data-cart-total]").inner_text() == "10 bottles")
        line.nth(0).get_by_role("button", name="One more").click()
        line.nth(1).get_by_role("button", name="One less").click()
        counts = [line.nth(i).locator("output").inner_text() for i in range(5)]
        check("Quantity goes up and down, and never below one", counts == ["3", "1", "2", "2", "2"]
              and line.nth(1).get_by_role("button", name="One less").is_disabled(), counts)
        line.nth(4).get_by_role("button", name=re.compile("^Remove")).click()
        check("Remove takes the product out", line.count() == 4 and drawer.locator("[data-cart-total]").inner_text() == "8 bottles")
        drawer.get_by_role("link", name="Review and pre-book").click()
        page.wait_for_url("**/cart")
        page.reload()
        check("Cart is still there after opening another page and reloading", page.locator(".cart-page .line-item").count() == 4)
        page.locator("#c-name").fill("Asha & Ravi")
        page.locator("#c-city").fill("Pune 411001")
        page.locator("#c-note").fill("Is delivery possible before 10 January?")
        text = wa_text(page.locator("[data-cart-wa]").get_attribute("href"))
        want = "\n".join(["Hello Zyptol Home! I would like to pre-book:", "", "1. Natural Floor Cleaner, 500 ml x 3", "2. Natural Toilet Cleaner, 500 ml x 1",
                          "3. Natural Dishwash Liquid, 500 ml x 2", "4. Natural Glass Cleaner, 500 ml x 2", "", "Total: 8 bottles", "Name: Asha & Ravi",
                          "City / PIN: Pune 411001", "Note: Is delivery possible before 10 January?", "", "Please confirm the price, availability and delivery."])
        check("Cart message has products, quantities, size, total, name, city and note", text == want, text)
        with page.context.expect_page() as popup:
            page.locator("[data-cart-wa]").click()
        popup.value.wait_for_load_state("domcontentloaded")
        check("Continue on WhatsApp opens WhatsApp in a new tab", "whatsapp.com" in popup.value.url or "wa.me" in popup.value.url, popup.value.url)
        popup.value.close()
        for _ in range(4):
            page.locator(".cart-page .line-item").first.get_by_role("button", name=re.compile("^Remove")).click()
        check("Empty cart shows a way back to the shop and hides pre-booking",
              page.locator(".cart-page .empty a").count() == 2 and not page.locator("[data-cart-wa]").is_visible())
        page.evaluate("localStorage.setItem('zyptol-cart', '[{\"slug\":\"old\",\"qty\":3},{\"slug\":\"hand-wash\",\"qty\":\"<b>\"},5]')")
        page.reload()
        check("A damaged saved cart is repaired, not shown broken", page.locator(".cart-page [data-cart-total]").inner_text() == "1 bottle")
        page.evaluate("localStorage.clear()")

        # ---- combos
        page.goto(url + "combos")
        pick = lambda slug: page.locator(f"[data-pick={slug}]")  # noqa: E731
        addc = page.locator(".crate-side [data-add-combo]")
        start_off = addc.is_disabled()
        pick("hand-wash").locator("[data-inc]").click()
        one_off = addc.is_disabled()
        pick("hand-wash").locator("[data-inc]").click()
        pick("floor-cleaner").locator("[data-inc]").click()
        check("Combo needs two bottles before it can be added", start_off and one_off and addc.is_enabled())
        check("Crate picture and list match the choice", page.locator(".crate-in img").count() == 3
              and page.locator("[data-crate-list] li span").all_inner_texts() == ["1 × Natural Floor Cleaner", "2 × Natural Hand Wash"])
        text = wa_text(page.locator("[data-combo-wa]").get_attribute("href")) or ""
        check("Combo WhatsApp message lists the mix", "1. Combo of 3 x 1\n   - Natural Floor Cleaner, 500 ml x 1\n   - Natural Hand Wash, 500 ml x 2" in text, text)
        page.locator("[data-crate-list]").get_by_role("button", name="Remove Natural Hand Wash").click()
        check("Remove works inside the combo", page.locator(".crate-in img").count() == 1 and addc.is_disabled())
        page.locator("[data-set=home]").click()
        while pick("dishwash-liquid").locator("[data-inc]").is_enabled():
            pick("dishwash-liquid").locator("[data-inc]").click()
        check("All-five set loads, and the crate stops at twelve", page.locator(".crate-in img").count() == 12
              and page.locator(".crate-side [data-crate-count]").inner_text() == "12 bottles")
        page.locator("[data-set=kitchen]").click()
        addc.click()
        drawer.locator(".line-item").get_by_role("button", name="One more").click()
        check("Combo goes to the cart and its quantity can change", drawer.locator("h3").all_inner_texts() == ["Combo of 3"]
              and drawer.locator("[data-cart-total]").inner_text() == "6 bottles")
        page.goto(url + "shop/bathroom")
        page.locator("[data-add-set]").click()
        check("A room page adds its whole set", drawer.locator("[data-cart-total]").inner_text() == "9 bottles")
        page.context.close()

        # ---- enquiry forms
        page = new_page()
        for kind, data in (("business", {"name": "Meera", "company": "Hotel & Co", "type": "Hotels", "city": "Agra", "message": "50 bottles a month"}),
                           ("advertising", {"name": "Meera", "brand": "Tile House", "message": "A small logo"}),
                           ("contact", {"name": "Meera", "topic": "A product", "message": "When is delivery?"}), ("refills", {})):
            page.goto(url + kind)
            form = page.locator("form#form")
            form.locator("button[type=submit]").click()
            required = sum(1 for f in content.FORMS[kind]["fields"] if f[3])
            blocked = page.url.endswith(kind) and form.locator(".err:visible").count() == required
            for name, value in data.items():
                f = form.locator(f"[name={name}]")
                f.select_option(value) if name in ("type", "topic") else f.fill(value)
            if form.locator("input[type=checkbox]").count():
                form.get_by_label("Natural Glass Cleaner").check()
            page.route("https://wa.me/**", lambda route: route.fulfill(body="<title>ok</title>", content_type="text/html"))
            form.locator("button[type=submit]").click()
            page.wait_for_url("https://wa.me/**")
            text = wa_text(page.url) or ""
            check(f"{kind} form: stops when empty, then writes every answer into WhatsApp",
                  blocked and text.startswith(content.FORMS[kind]["greeting"]) and all(v in text for v in data.values())
                  and (kind == "contact" or "Natural Glass Cleaner" in text), (blocked, text))
            page.unroute("https://wa.me/**")
        from app import app
        client = app.test_client()
        r = client.post("/enquiry/business", data={"name": "Only <b>name</b>", "type": "Hacked", "message": "x" * 900})
        good = client.post("/enquiry/contact", data={"name": "Meera", "topic": "A product", "message": "Hello & thanks"})
        check("Flask form check (used without JavaScript): rejects wrong answers, escapes text, accepts good ones",
              r.status_code == 400 and "Choose one from the list." in r.text and "under 600" in r.text and "<b>name" not in r.text
              and good.status_code == 303 and "Your message: Hello & thanks" in (wa_text(good.location) or ""))
        page.context.close()

        # ---- countdown
        launch = datetime.fromisoformat(config.LAUNCH_AT)
        page = new_page()
        page.goto(url)
        if launch - datetime.now(timezone.utc) > timedelta(seconds=5):
            span = lambda v: timedelta(days=v[0], hours=v[1], minutes=v[2], seconds=v[3])  # noqa: E731
            shown, left = span(timer(page)), launch - datetime.now(timezone.utc)
            check("Countdown equals the real time left to 4 January 2027, 00:00 IST", abs(shown - left) < timedelta(seconds=3), (shown, left))
            page.wait_for_timeout(2100)
            check("Countdown ticks every second", 1 <= (shown - span(timer(page))).total_seconds() <= 4)
        page.context.close()
        fixed, zones = launch - timedelta(days=2, hours=3, minutes=4, seconds=5), {}
        for zone in ("Asia/Kolkata", "America/Los_Angeles", "Pacific/Auckland"):
            z = new_page(timezone_id=zone)
            z.clock.install(time=fixed - timedelta(minutes=1))
            z.clock.pause_at(fixed)
            z.goto(url)
            zones[zone] = timer(z) + timer(z, ".count")
            z.context.close()
        check("Same countdown in India, Los Angeles and Auckland", all(v == [2, 3, 4, 5] * 2 for v in zones.values()), zones)
        z = new_page()
        z.clock.install(time=launch - timedelta(minutes=1))
        z.clock.pause_at(launch - timedelta(seconds=3))
        z.goto(url)
        seen = [timer(z)[3]]
        for _ in range(6):
            z.clock.run_for(1000)
            seen.append(timer(z)[3])
        check("Countdown reaches zero, never goes negative, then says We're live!", min(seen) >= 0 and seen[:3] == [3, 2, 1]
              and z.locator(".count-label").all_inner_texts() == ["We're live!"] * 2 and not z.locator(".count dl").is_visible(), seen)
        z.context.close()

        # ---- every page at every size
        for name, size in SIZES.items():
            s = new_page(size, has_touch=size[0] < 1100)
            faults = []
            for path in PATHS:
                s.goto(url + path, wait_until="load")
                s.evaluate("document.fonts.ready")
                s.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager')")
                try:  # give a slow host time to deliver every picture; missing ones are reported below
                    s.wait_for_function("() => [...document.images].every(i => i.complete && i.naturalWidth)", timeout=15000)
                except Exception:
                    pass
                info = s.evaluate("""() => {
                  const seen = e => e.offsetParent && getComputedStyle(e).visibility === 'visible';
                  const text = e => e.textContent.trim().slice(0, 30);
                  return {over: document.documentElement.scrollWidth > document.documentElement.clientWidth ? ['sideways scroll'] : [],
                    imgs: [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src),
                    small: [...document.querySelectorAll('.btn, .chips a, .chips button, .step button, .tabs a, .burger, .cart-link, summary')].filter(e => seen(e) && e.getBoundingClientRect().height < 43.5).map(text),
                    tiny: [...document.querySelectorAll('p,li,dd,dt,a,span,label')].filter(e => seen(e) && parseFloat(getComputedStyle(e).fontSize) < 13).map(text),
                    clip: [...document.querySelectorAll('h1,h2,h3,p,dd,.btn')].filter(e => seen(e) && !e.closest('.sr') && e.scrollWidth > e.clientWidth + 2 && !getComputedStyle(e).display.startsWith('inline') && !e.matches('.sr')).map(text)}}""")
                faults += [(path or "home", k, v[:3]) for k, v in info.items() if v]
                if "?" not in path:
                    s.screenshot(path=SHOTS / f"{name}-{(path or 'home').replace('/', '-')}.png")
            check(f"{name}: {len(PATHS)} pages without sideways scroll, missing pictures, small buttons or cut-off text", not faults, faults[:6])
            if size[0] <= 1000:
                s.goto(url)
                menu = s.locator("#menu")
                s.locator(".burger").click()
                menu.wait_for(state="visible")
                s.screenshot(path=SHOTS / f"{name}-menu.png")
                s.keyboard.press("Escape")
                menu.wait_for(state="hidden")
                s.locator(".burger").click()
                menu.get_by_role("link", name="Natural Hand Wash").click()
                s.wait_for_url("**/product/hand-wash")
                s.locator(".buybar [data-inc]").click()
                s.locator(".buybar [data-add]").click()
                check(f"{name}: menu opens, closes and navigates; bottom bar adds to cart", s.locator("#cart-drawer [data-cart-total]").inner_text() == "2 bottles")
                s.screenshot(path=SHOTS / f"{name}-cart-panel.png")
            s.context.close()

        n = new_page((390, 844), java_script_enabled=False)
        n.goto(url + "shop")
        check("Without JavaScript: products, launch date and WhatsApp links still work", n.locator(".shop-grid .card").count() == 5
              and "4 January 2027" in n.locator(".ticker").inner_text() and n.locator(".shop-grid .card a[href*='wa.me']:visible").count() == 5)
        check("No console errors, warnings or failed requests", not errors, errors[:5])
        browser.close()

    print(f"\n{sum(results)} of {len(results)} checks passed in {BROWSER}")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
