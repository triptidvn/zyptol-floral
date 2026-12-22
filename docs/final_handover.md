# Handover guide for Zyptol Home

## What you are receiving

- The complete source code with its Git history
- All pictures, their full-size masters and the scripts that made them (`design/`)
- Setup and maintenance steps (`README.md`), the redesign plan, research and testing report (`docs/`)

The site has no customer accounts, payments, cookies or paid plugins. The cart is saved only in the visitor's own browser. Forms are turned into a WhatsApp message and are not stored.

## How a pre-booking works

1. The visitor adds bottles or a combo to the cart, or fills in an enquiry form.
2. The website writes the message and opens WhatsApp.
3. The visitor presses send. Until then you receive nothing.
4. You reply with price, stock and delivery. **Only your reply confirms an order.**

Someone must watch the WhatsApp number from the day the link is shared.

## Please confirm

| Item | What the site says now | Where to change it |
|---|---|---|
| WhatsApp number | +91 89790 60374, on every page. Send one test message to confirm it reaches you. | `config.py` |
| Prices | "Price at launch" | `price` in `content.py` |
| Directions and ingredients | "To be confirmed" | `directions`, `ingredients` in `content.py` |
| Refills | "Not on sale yet", with an interest form. The pouch is marked as a concept. | `refill` in `content.py`, `templates/refills.html` |
| Packaging | Bottles, colours and labels are our design mock-ups, and the footer says so | Pictures: see README, "Replace a picture" |
| Bottle size | 500 ml for all five, as requested in your feedback | `size` in `content.py` |
| Combo rules | 2 to 12 bottles, no discount shown | `COMBO_MIN`, `COMBO_MAX` in `static/js/script.js` |
| Delivery areas | Not stated | |
| Advertising space | Described as an idea. Terms "agreed directly". | `templates/advertising.html` |
| Bulk sizes and minimum order | "Not published yet" | `templates/business.html` |
| Mission, vision, values | Written from the brief. Please approve the wording. | `templates/about.html`, `content.py` |
| Brand name | The logo reads "Zyptol **Homes**", the brief says "Zyptol **Home**". Text follows the brief. | `config.py`, templates |
| Logo file | Cut out of a 1600 x 533 picture. Please send the original SVG, AI or PDF. | `static/images/logo/` |
| Email, address, social media | None supplied, so none shown | `SOCIAL_LINKS` in `config.py` |

## On launch day

At 12:00 AM IST on 4 January 2027 the countdown changes to "We're live!" by itself. Then update the words that still say "launching" or "price at launch": search for `LAUNCH_LABEL` in `templates/` and add the prices in `content.py`.

## Transferring ownership

The website must not stay on the intern's accounts.

1. **GitHub.** Zyptol creates a GitHub organisation. The intern opens the repository's *Settings > General > Danger Zone > Transfer ownership* and enters its name. An owner there accepts.
2. **Hosting.** Zyptol creates its own Render account, connects it to the transferred repository and deploys it (README, "Put it online"). The live service is a Static Site: build command `pip install -r requirements.txt && python freeze.py`, publish folder `dist`.
3. **Domain.** Buy the domain in Zyptol's name. Add it in Render under *Settings > Custom Domains*, follow the DNS steps, then set `SITE_URL` to the new address.
4. **Remove access.** Once the new site works, delete the intern's Render service and remove the intern from the organisation.

Sign-off:

- [ ] Repository belongs to Zyptol
- [ ] Hosting runs on Zyptol's account
- [ ] Domain, if bought, is registered to Zyptol
- [ ] A test WhatsApp message was received
- [ ] Intern access removed

## Adding online payment later

1. Add confirmed prices, then stock, for each product.
2. Move products and orders into a database.
3. Host the Flask web service from `render.yaml` instead of the Static Site.
4. Add a payment provider. Work out the total on the server, never in the browser.
5. Add the policy pages a shop needs: shipping, returns, privacy and terms.

The cart, product addresses and product data are already in place for this.

## Picture sources and licences

- Product, room and packaging pictures were generated for this project with Blender 5.3.1. Scripts are in `design/render-scripts/`.
- Plants, furniture, vases and surface textures come from Poly Haven (CC0, free for commercial use).
- The Archivo typeface uses the SIL Open Font License (`static/fonts/Archivo-OFL.txt`).
- The WhatsApp symbol belongs to WhatsApp and is used only to mark WhatsApp links.
