# Redesign: diagnosis and plan

Date: 20 December 2026. Written before the new pages were built.

## 1. What was wrong

| Problem | Effect |
|---|---|
| One long homepage. Every menu link only scrolled down. | No real shop, nothing to browse, no link to share for one product |
| No product pages | A customer could not look closely at a product before asking for it |
| No cart, quantities or combos | Every product needed its own WhatsApp chat |
| No shopping by room or by cleaning need | Visitors had to know the product name first |
| Refills were not mentioned | A company requirement was missing |
| Business and advertising were short sections with a button | No place to explain the offer or collect details |
| Everything was sage green and beige, with small bottles in room scenes | Looked like a template. The bottles did not stand out and looked alike |
| Same section pattern repeated down the page | Felt static and generated |

## 2. What we keep

- Flask, Jinja, plain CSS and JavaScript, and the Render setup, including `freeze.py`, which the live Static Site needs
- `config.py` and `content.py` as the single place for settings and text
- The WhatsApp number +91 89790 60374, which was supplied together with the logo
- The countdown logic (correct in every time zone, stops at zero)
- The image optimiser, browser tests and security headers
- The rule that nothing unconfirmed is stated as fact

## 3. What we learned from the reference websites

Viewed on 20 December 2026 at 1440 px wide. Koparo, BECO and DedCool were also viewed at 390 px.

| Website | What works there | How we adapt it | What we leave out |
|---|---|---|---|
| **Koparo** (home, kits, product page) | Category shortcuts right under the menu. "Which mess matters?" shopping by problem. Product page with size, quantity and cart close together. Fixed bottom bar on mobile. | Shop by room and shop by need, as real pages and filters. Size, quantity and cart in one block. Mobile bottom bar. | Ratings, discounts, very long homepage |
| **BECO** (home, bundle page, kitchen, product page) | Same card layout everywhere, so products are quick to compare. "Build your own bundle" with a box that fills up beside the products. Clear B2B link. | One product card used across the site. Combo builder with a crate that fills up as you add bottles. | Sale banners, offer stickers, neon on black |
| **Myni** (home) | Each bottle has its own strong colour but the set still looks like one brand. Refills and starter sets are in the main menu. | Every product owns one colour and one pattern. Combos and Refills are in the main menu. | Newsletter pop-up, hand-drawn underlines |
| **DedCool** (home, bundle page, refills, sample pack) | Very large type, confident empty space, products shown big. Few words. | Large headlines, short copy, product pictures at full width. | Monochrome look, very small text |
| **Purivo** | See the note below. | Even spacing between cards and one clear focus per section. | |

**Notes**

- `myni.in` did not open. The brand's working website is `myni.ca`, a Canadian company, so that one was studied.
- The Purivo concept on Dribbble could not be opened because Dribbble blocked the automated browser, and a web search did not find it. The search found a Framer template with the same name, for cleaning services. We only used the general points written in the brief.
- Nothing was copied: no layout, text, picture or logo.

## 4. Design idea

**Every job has its own colour.** Five bottles, five colours, five patterns. The colour on the bottle is also the colour of its card, its page and its row in the menu. A customer who has seen the orange bottle on Instagram can find the orange page at once.

### Colours

| Name | Value | Used for |
|---|---|---|
| Ink | `#141c33` | Text, main buttons, dark panels, bottle caps |
| Paper | `#f7f1e5` | Page background |
| Lime | `#cdf24b` | Main accent, buttons on dark panels, combos |
| Floor orange | `#ff6a3d` | Floor Cleaner, launch band |
| Toilet cobalt | `#3046d9` | Toilet Cleaner, links and focus |
| Dish lime | `#b7e02c` | Dishwash Liquid |
| Glass sky | `#62bdf0` | Glass Cleaner |
| Hand pink | `#f286a6` | Hand Wash |

Text on every colour is Ink, except on Ink and cobalt, where it is Paper.

### Type

One family, Archivo (open licence), hosted on our own site.

- Headlines: extra bold and slightly wide, 34 to 112 px, tight line spacing
- Text: regular, 17 px, line height 1.5
- Labels and buttons: semi-bold, 15 to 16 px

### Shapes and spacing

- Spacing steps: 8, 16, 24, 40, 64, 104 px
- Corners: 8 px on buttons and fields, 14 px on pictures and panels
- No shadows on cards. Depth comes from the real shadows in the product pictures.
- Movement only when it explains something: the cart sliding in, a bottle dropping into the crate

## 5. Sitemap

```
/                      Home
/shop                  All five products, filter by room or need, sort
  /shop/kitchen  /shop/bathroom  /shop/living-space
/product/<name>        Five product pages
/combos                Combo builder
/refills               Refill plans and interest form
/cart                  Cart and WhatsApp pre-booking
/about                 Story, mission, vision, values
/business              Bulk and commercial enquiry
/advertising           Bottle-label advertising enquiry
/contact               WhatsApp and enquiry form
```

Menu: Shop (opens products and rooms), Combos, Refills, About, Business, Advertise, Contact, Cart.

## 6. Homepage wireframe

```
+----------------------------------------------------------+
| Launching 4 January 2027          14d 06h 12m 33s        |
| LOGO   Shop v  Combos  Refills  About  Business ...  Cart |
+----------------------------------------------------------+
| Clean comes in                        short intro        |
| five colours.                         [Shop] [Combo]     |
+----------+-----------+-----------+-----------+-----------+
|  orange  |  cobalt   |   lime    |    sky    |   pink    |
|  bottle  |  bottle   |  bottle   |  bottle   |  bottle   |  each column is a link
+----------+-----------+-----------+-----------+-----------+
| The launch five: five product cards, add to cart         |
+-------------------------------+--------------------------+
| Kitchen (large picture)       | Bathroom                 |
|                               | Living space             |
+-------------------------------+--------------------------+
| What needs cleaning?   | Dishes in the sink        ->    |
|                        | Footprints on the floor   ->    |
+------------------------+---------------------------------+
| Crate picture          | Build a combo, ready sets       |
+------------------------+---------------------------------+
| Refills (picture + short honest note)                    |
| Brand story, large text      | Why Zyptol Home, 4 points |
| LAUNCH COUNTDOWN, large numbers                          |
| Business panel               | Advertising panel         |
| Footer                                                   |
+----------------------------------------------------------+
```

## 7. Product card

```
+------------------+
|  studio picture  |  product colour as background, 4:5
|                  |
+------------------+
  Natural Floor Cleaner        name, links to the product page
  For every room you walk      one line
  500 ml · Price at launch     size and price status
  [ Add to cart ]              full width, at least 48 px high
```

## 8. Mobile

Most visitors will come from Instagram and QR codes, so the phone layout is designed first.

- Bottom bar within thumb reach: Home, Shop, Combos, WhatsApp, Cart
- On product pages the bottom bar becomes quantity and "Add to cart"
- Product pictures swipe sideways. Cards are two per row.
- No pop-ups on arrival. All pages work before JavaScript has loaded, except the cart and combo builder.
- Each product has a short address, which suits QR codes on bottles and posters

## 9. Build order

1. New bottle colours, labels and pictures
2. Product data, page addresses and shared layout
3. Shop, product pages, cart
4. Combo builder, refills, enquiry forms
5. Home and brand pages
6. Tests in three browsers at phone, tablet and desktop sizes
7. Documentation, then release

## 10. Information needed from Zyptol

Final packaging pictures, prices, ingredients, directions for use, refill plans, delivery areas, advertising terms, official email, address and social links. Until then the site says "Price at launch" or "to be confirmed", and each value has its own field in `content.py`.
