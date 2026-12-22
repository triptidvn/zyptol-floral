"""Turn the master pictures in design/masters into small responsive WebP files.

Usage:  python scripts/optimise_images.py
To replace a picture, save the new one under the same file name and run this again.
  <slug>-studio / -detail / -home .jpg   product pictures, shape 4:5
  <slug>-cut.png                         the bottle alone on a transparent background
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MASTERS, OUT = ROOT / "design/masters", ROOT / "static/images"
WIDTHS = (360, 540, 800, 1200, 1600, 2400)
SLUGS = ("floor-cleaner", "toilet-cleaner", "dishwash-liquid", "glass-cleaner", "hand-wash")

TARGETS = {"line": "hero/line", "line-mobile": "hero/line-mobile", "kitchen": "rooms/kitchen", "bathroom": "rooms/bathroom",
           "living-space": "rooms/living-space", "crate": "combos/crate", "pouch": "refills/pouch",
           "bulk": "business/bulk", "advert": "partnerships/advert"}
TARGETS |= {f"{s}-{kind}": f"products/{s}-{kind}" for s in SLUGS for kind in ("studio", "detail", "home")}

# Pictures shown when a page is shared on WhatsApp or Instagram (1200 x 630)
SHARES = {"line": "og-image.jpg", "crate": "combos/share.jpg", "bulk": "business/share.jpg", "advert": "partnerships/share.jpg"}
SHARES |= {f"{s}-studio": f"products/{s}-share.jpg" for s in SLUGS}


def open_master(name: str, suffix: str = ".jpg") -> Image.Image:
    path = MASTERS / f"{name}{suffix}"
    if not path.exists():
        raise SystemExit(f"Missing master picture: {path}")
    return Image.open(path)


def main() -> None:
    manifest = {}
    for master, target in TARGETS.items():
        im = open_master(master).convert("RGB")
        dest = OUT / target
        dest.parent.mkdir(parents=True, exist_ok=True)
        for old in dest.parent.glob(f"{dest.name}-[0-9]*.webp"):
            old.unlink()
        widths = [w for w in WIDTHS if w < im.width * .95] + [im.width]
        for w in widths:
            im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(
                dest.parent / f"{dest.name}-{w}.webp", quality=80, method=6)
        manifest[target] = {"w": im.width, "h": im.height, "widths": widths}

    # Bottles without background. All share one top and bottom edge, so their sizes stay true to each other.
    cuts = {s: open_master(f"{s}-cut", ".png").convert("RGBA") for s in SLUGS}
    boxes = {s: im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox() for s, im in cuts.items()}
    top, bottom = min(b[1] for b in boxes.values()), max(b[3] for b in boxes.values())
    for s, im in cuts.items():
        im = im.crop((boxes[s][0], top, boxes[s][2], bottom))
        im = im.resize((round(im.width * 520 / im.height), 520), Image.LANCZOS)
        im.save(OUT / f"products/{s}-cut.webp", quality=84, method=6)
        manifest[f"products/{s}-cut"] = {"w": im.width, "h": im.height}

    for master, name in SHARES.items():
        im = open_master(master).convert("RGB")
        if im.width / im.height < 1.2:  # upright picture: centre it on its own background colour
            im = im.resize((504, 630), Image.LANCZOS)
            card = Image.new("RGB", (1200, 630))
            card.paste(im.crop((0, 0, 4, 630)).resize((352, 630)), (0, 0))
            card.paste(im.crop((500, 0, 504, 630)).resize((352, 630)), (848, 0))
            card.paste(im, (348, 0))
        else:
            scale = max(1200 / im.width, 630 / im.height)
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
            x, y = (im.width - 1200) // 2, round((im.height - 630) * .6)
            card = im.crop((x, y, x + 1200, y + 630))
        card.save(OUT / name, quality=86)

    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"{len(manifest)} pictures optimised")


if __name__ == "__main__":
    main()
