"""Everything the website says about products, rooms, combos and enquiries.

A value of None means "not confirmed by Zyptol yet". The pages then show an honest
placeholder. Type the confirmed value here and every page updates.
"""

PRICE_PENDING = "Price at launch"

PRODUCTS = [
    {
        "slug": "floor-cleaner",
        "name": "Natural Floor Cleaner",
        "short": "Floor",
        "colour": "floor",
        "line": "For every room you walk through",
        "intro": "School shoes, spilled chai, bare feet on a Sunday morning. Floors see all of it. This is the bottle for the daily mop and the quick wipe in between.",
        "where": ["Living room and bedrooms", "Kitchen floor", "Hallways and entrances"],
        "goes_with": ["glass-cleaner", "dishwash-liquid", "hand-wash"],
        "size": "500 ml",
        "price": None,        # for example 199
        "directions": None,   # text from the approved label
        "ingredients": None,  # text from the approved label
        "refill": None,       # True once a refill pack is confirmed
    },
    {
        "slug": "toilet-cleaner",
        "name": "Natural Toilet Cleaner",
        "short": "Toilet",
        "colour": "toilet",
        "line": "For the job nobody loves",
        "intro": "Nobody's favourite chore, and every home has it. Keep the blue bottle in the bathroom and it is there when cleaning day comes round.",
        "where": ["Toilet bowl", "Home and guest bathrooms"],
        "goes_with": ["hand-wash", "glass-cleaner", "floor-cleaner"],
        "size": "500 ml",
        "price": None,
        "directions": None,
        "ingredients": None,
        "refill": None,
    },
    {
        "slug": "dishwash-liquid",
        "name": "Natural Dishwash Liquid",
        "short": "Dish",
        "colour": "dish",
        "line": "For plates, pans and tiffins",
        "intro": "Breakfast plates, the kadhai from dinner, tomorrow's tiffin. This one lives beside the sink, ready after every meal.",
        "where": ["Plates, bowls and glasses", "Pans and cooking vessels", "Tiffins and bottles"],
        "goes_with": ["hand-wash", "floor-cleaner", "glass-cleaner"],
        "size": "500 ml",
        "price": None,
        "directions": None,
        "ingredients": None,
        "refill": None,
    },
    {
        "slug": "glass-cleaner",
        "name": "Natural Glass Cleaner",
        "short": "Glass",
        "colour": "glass",
        "line": "For mirrors, windows and table tops",
        "intro": "Small fingerprints on the balcony door, splashes on the bathroom mirror. For the surfaces that are supposed to let the light in.",
        "where": ["Windows and balcony doors", "Mirrors", "Glass table tops"],
        "goes_with": ["floor-cleaner", "toilet-cleaner", "hand-wash"],
        "size": "500 ml",
        "price": None,
        "directions": None,
        "ingredients": None,
        "refill": None,
    },
    {
        "slug": "hand-wash",
        "name": "Natural Hand Wash",
        "short": "Hands",
        "colour": "hand",
        "line": "For every basin at home",
        "intro": "Before meals, after play, and the minute you walk in. Keep one at the kitchen sink and one by the basin.",
        "where": ["Bathroom basin", "Kitchen sink", "Guest washroom"],
        "goes_with": ["dishwash-liquid", "toilet-cleaner", "floor-cleaner"],
        "size": "500 ml",
        "price": None,
        "directions": None,
        "ingredients": None,
        "refill": None,
    },
]
BY_SLUG = {p["slug"]: p for p in PRODUCTS}

ROOMS = [
    {
        "slug": "kitchen",
        "name": "Kitchen",
        "title": "The kitchen",
        "intro": "The sink, the counter crowd and the floor under it all.",
        "image": "rooms/kitchen",
        "alt": "Kitchen with navy cupboards, the lime dishwash bottle and the pink hand wash beside the sink",
        "items": {"dishwash-liquid": "Beside the sink, for after every meal", "hand-wash": "For before and after cooking", "floor-cleaner": "For the floor where everything lands"},
    },
    {
        "slug": "bathroom",
        "name": "Bathroom",
        "title": "The bathroom",
        "intro": "Three bottles for the smallest, busiest room in the house.",
        "image": "rooms/bathroom",
        "alt": "Bathroom with pink tiles and a round mirror, the pink hand wash and blue toilet cleaner beside the basin",
        "items": {"toilet-cleaner": "For the toilet, on cleaning day", "hand-wash": "For the basin, all day", "glass-cleaner": "For the mirror above it"},
    },
    {
        "slug": "living-space",
        "name": "Living space",
        "title": "Living space",
        "intro": "Floors and glass, in the rooms where people actually sit down.",
        "image": "rooms/living-space",
        "alt": "Sunlit living room with the orange floor cleaner and blue glass cleaner on a low wooden bench",
        "items": {"floor-cleaner": "For living room, bedroom and hallway floors", "glass-cleaner": "For windows, mirrors and table tops"},
    },
]
ROOM_BY_SLUG = {r["slug"]: r for r in ROOMS}

NEEDS = [
    {"key": "dishes", "name": "Dishes in the sink", "items": ["dishwash-liquid"]},
    {"key": "floors", "name": "Footprints on the floor", "items": ["floor-cleaner"]},
    {"key": "glass", "name": "Smudges on glass", "items": ["glass-cleaner"]},
    {"key": "toilet", "name": "Toilet cleaning day", "items": ["toilet-cleaner"]},
    {"key": "hands", "name": "Hands before dinner", "items": ["hand-wash"]},
]

# Starting points for the combo builder. They carry no price or discount.
SETS = [
    {"key": "kitchen", "name": "Kitchen trio", "items": ["dishwash-liquid", "hand-wash", "floor-cleaner"]},
    {"key": "bathroom", "name": "Bathroom trio", "items": ["toilet-cleaner", "glass-cleaner", "hand-wash"]},
    {"key": "home", "name": "All five", "items": [p["slug"] for p in PRODUCTS]},
]

REASONS = [
    ("One bottle, one job", "Five clear names. Nothing to decode under the sink."),
    ("Colour does the sorting", "Orange is floors, blue is the toilet. Anyone at home can fetch the right one."),
    ("Nature sets the direction", "Our range is nature-inspired, and it shapes what we choose to make."),
    ("We say only what is confirmed", "Prices, ingredients and directions appear here when they are final."),
]

VALUES = [
    ("Cleanliness", "A clean home is where comfort starts. It is why each product exists."),
    ("Responsibility", "We think about the choices behind a product, and talk about them plainly."),
    ("Convenience", "Each bottle has one job and a name that says so."),
    ("Nature-inspired living", "Nature guides our direction and how we want a home to feel."),
    ("Customer satisfaction", "Ask us anything on WhatsApp, then decide in your own time."),
    ("Modern home care", "Practical products for the way homes work today."),
]

SEGMENTS = [
    ("Offices", "Desks, pantries and washrooms"),
    ("Hotels", "Guest rooms and housekeeping"),
    ("Restaurants", "Kitchens, dining areas and basins"),
    ("Institutions", "Schools, clinics and public buildings"),
    ("Shops and studios", "Glass fronts and busy floors"),
]

# Enquiry forms. Each answer is written into a WhatsApp message; nothing is stored on the website.
# Field: name, label, type, required, options (for select and checks)
PRODUCT_NAMES = [p["name"] for p in PRODUCTS]
FORMS = {
    "business": {
        "page": "business",
        "greeting": "Hello Zyptol Home! I have a bulk / commercial enquiry.",
        "button": "Continue on WhatsApp",
        "fields": [
            ("name", "Your name", "text", True, None),
            ("company", "Business name", "text", True, None),
            ("type", "Type of place", "select", True, [s[0] for s in SEGMENTS] + ["Distributor or retailer", "Something else"]),
            ("city", "City", "text", True, None),
            ("products", "Products you need", "checks", False, PRODUCT_NAMES),
            ("message", "Quantity and anything else we should know", "textarea", True, None),
        ],
    },
    "advertising": {
        "page": "advertising",
        "greeting": "Hello Zyptol Home! I am interested in advertising on your product labels.",
        "button": "Continue on WhatsApp",
        "fields": [
            ("name", "Your name", "text", True, None),
            ("brand", "Brand name", "text", True, None),
            ("website", "Website or Instagram", "text", False, None),
            ("products", "Bottles that would suit your brand", "checks", False, PRODUCT_NAMES),
            ("message", "What would you like people to see?", "textarea", True, None),
        ],
    },
    "contact": {
        "page": "contact",
        "greeting": "Hello Zyptol Home! I have a question.",
        "button": "Continue on WhatsApp",
        "fields": [
            ("name", "Your name", "text", True, None),
            ("topic", "What is it about?", "select", True, ["A product", "My pre-booking", "Combos or refills", "Business supply", "Advertising", "Something else"]),
            ("message", "Your message", "textarea", True, None),
        ],
    },
    "refills": {
        "page": "refills",
        "greeting": "Hello Zyptol Home! Please tell me when refills are confirmed.",
        "button": "Tell me on WhatsApp",
        "fields": [
            ("products", "Which bottles would you refill?", "checks", True, PRODUCT_NAMES),
            ("name", "Your name", "text", False, None),
        ],
    },
}

MESSAGES = {
    "product": "Hello Zyptol Home! I would like to pre-book:\n\n1. {name}, {size} x 1\n\nPlease confirm the price, availability and delivery.",
    "general": "Hello Zyptol Home! I have a question about your products.",
}
