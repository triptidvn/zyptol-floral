"""Company settings. These are the only values that need changing for day-to-day maintenance."""
import os

BRAND_NAME = "Zyptol Home"

# Official WhatsApp / pre-order number: country code + number, digits only.
# Every WhatsApp button on the site is built from this one value.
WHATSAPP_NUMBER = os.environ.get("WHATSAPP_NUMBER", "918979060374")
WHATSAPP_DISPLAY = os.environ.get("WHATSAPP_DISPLAY", "+91 89790 60374")

# Launch moment, with the IST offset written out so it is the same instant on every device.
LAUNCH_AT = "2027-01-04T00:00:00+05:30"
LAUNCH_LABEL = "4 January 2027"

# Public address of the live site, e.g. "https://www.example.com" (no trailing slash).
# Used for the canonical link, sitemap and social-sharing image.
SITE_URL = (os.environ.get("SITE_URL") or os.environ.get("RENDER_EXTERNAL_URL") or "").rstrip("/")

# Verified social profiles only, e.g. {"Instagram": "https://www.instagram.com/..."}.
# None were supplied with the assignment, so the footer shows none.
SOCIAL_LINKS = {}
