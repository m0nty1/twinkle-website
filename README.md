# Twinkle Perfume — website

Fast static website for twinkle-eg.com. The shop (cart + checkout) stays on EasyOrder at shop.twinkle-eg.com; this repo is the rest of the site.

- Arabic at `/` (RTL), English at `/en/`
- Same URL paths as the old EasyOrder site (`/products/<slug>`, `/collections/<slug>`), so links and Google rankings carry over
- Buy buttons go to `<shop>/products/<slug>`
- No framework, no dependencies: `build.py` (Python 3 stdlib) turns `catalog.json` into plain HTML

## Build
```
python3 build.py catalog.json out --img local --shop https://shop.twinkle-eg.com
```
Flags: `--prototype` shows the design switcher, `--root /twinkle-website` for the GitHub Pages preview, `--noindex` keeps a preview out of Google.

Refresh products from EasyOrder: fetch the product JSONs (read-only), then `python3 normalize.py <raw_dir> catalog.json`.

## Files
- `src/` styles, script, self-hosted fonts
- `static/` images, logos and product thumbnails (copied into the build)
- `PLAN.md` the plan (Arabic)
- Preview builds live on the `gh-pages` branch
