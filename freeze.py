"""Export the whole site as plain files in dist/, for static hosting (no server needed).

Usage:  python freeze.py
Render runs this on every push, because the live service is a Static Site.
"""
import shutil
from pathlib import Path

import config
import content
from app import app

DIST = Path(__file__).resolve().parent / "dist"


def pages() -> list[str]:
    names = ["shop", "combos", "refills", "cart", "about", "business", "advertising", "contact"]
    return (names + [f"shop/{r['slug']}" for r in content.ROOMS] + [f"shop/need/{n['key']}" for n in content.NEEDS]
            + [f"product/{p['slug']}" for p in content.PRODUCTS])


def main(dist: Path = DIST) -> None:
    if not config.SITE_URL:
        print("WARNING: SITE_URL is not set. Sharing pictures and the sitemap will point to localhost.")
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir(parents=True)
    client = app.test_client()

    def write(path: str, *names: str, status: int = 200) -> None:
        response = client.get(path)
        if response.status_code != status:
            raise SystemExit(f"{path} returned {response.status_code}, expected {status}")
        for name in names:
            target = dist / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(response.data)

    write("/", "index.html")
    for name in pages():  # both forms, so /shop and /shop/ open on any host
        write(f"/{name}", f"{name}.html", f"{name}/index.html")
    write("/robots.txt", "robots.txt")
    write("/sitemap.xml", "sitemap.xml")
    write("/page-that-does-not-exist", "404.html", status=404)
    shutil.copytree(Path(app.static_folder), dist / "static")
    print(f"Exported {len(pages()) + 1} pages to {dist}")


if __name__ == "__main__":
    main()
