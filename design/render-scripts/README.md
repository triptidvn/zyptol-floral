# Image source scripts

These scripts made every product and room picture with Blender 5.3.1 (Cycles). They are only needed to make new mock-ups, not to run the website.

Working folder: `r3d/` (zy, labels, shop, rooms), `assets/` (made by `download_assets.py`), `logo_t.png` (a copy of `static/images/logo/zyptol-homes.png`), and empty `r3d/labels/`, `out/` and `final/` folders.

1. With Python 3.13: `pip install bpy==5.3.1 pillow --extra-index-url https://download.blender.org/pypi/`
2. `python download_assets.py` (CC0 models and textures from Poly Haven, and the Archivo font)
3. `python r3d/labels.py` draws the labels. Product colours and label words are at the top of this file.
4. `python r3d/shop.py st_floor 0.9 48` or `python r3d/rooms.py kitchen 1 72` (scene, size, quality). Move results from `out/` to `final/`.
   - `shop.py`: `st_`, `det_`, `cut_` + floor, toilet, dish, glass or hand; `line`, `line_m`, `crate`, `pouch`, `bulk`, `advert`
   - `rooms.py`: `kitchen`, `bathroom`, `interior`, and `p_` + product
5. `python make_masters.py PATH-TO/design/masters`, then `scripts/optimise_images.py` in the project.
