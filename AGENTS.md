# AGENTS.md — orientation for agents working in this repo

Good Default ([gooddefault.com](https://gooddefault.com)) is a Hugo site: a
searchable catalog of better household defaults and safer swaps, plus article
guides migrated from a former Substack (`/p/...` slugs preserved). Fully
static when built.

## Build / test / deploy

- Hugo Extended **0.163.0** (pinned in `.github/workflows/pages.yml`), Python 3
  for the helper scripts.
- Build + check before pushing:
  ```sh
  python3 scripts/sync-catalog-resources.py
  hugo --cleanDestinationDir --minify
  CHECK_ROOT=public python3 scripts/check-internal-links.py
  python3 scripts/check_affiliate_links.py
  ```
- Deploy: push to `main` → Actions syncs catalog resources, builds
  (`hugo --cleanDestinationDir --minify`), runs the link check, and uploads
  `public/` to GitHub Pages (artifact-style). A separate workflow
  (`link-check.yml`) re-checks links on a schedule.
- Custom domain via `static/CNAME`; `www.` and `blog.` 301 to the apex.

## Directory map

- `content/p/` — articles at former Substack slugs.
- `content/catalog/`, `content/compare/` — catalog and comparison pages.
- `data/products.csv`, `data/pfas-free-products.csv` — catalog seed data;
  `data/product-images.json` maps rows to images in `assets/products/`.
- `scripts/sync-catalog-resources.py` — mirrors catalog data into
  `assets/catalog/` for templates (runs in CI before build).
- `scripts/check-internal-links.py` — checks links, anchors, assets, product
  images in the generated output.
- `scripts/check_affiliate_links.py` — checks source content: every Amazon
  product link must carry `tag=gooddefault-20`, and no `amzn.to` shortlinks
  anywhere in content/layouts/data (image CDN URLs exempt). Runs standalone;
  `check-internal-links.py` also invokes it during the build+check pass.
- `layouts/` — templates incl. robots + 404; `static/llms.txt` — machine
  summary; `static/CNAME` — domain; `dark-mode.css`, `styles.css`,
  `scripts/` (site JS) — frontend.

## Conventions and gotchas

- The catalog renders client-side from the CSVs + JSON — product names are not
  in served HTML (accepted SEO tradeoff). Edit data in `data/`, not templates.
- Affiliate links: `rel="noopener sponsored"` is added by a render-link hook in
  `layouts/`; affiliate posts must include the disclosure shortcode. No
  sponsored catalog placements, ever (that's a stated site promise).
- `enableGitInfo` drives sitemap `lastmod`; a rebuild after content commits
  refreshes the sitemap automatically.
- Tailwind via `cdn.tailwindcss.com` (console warning only). og image is
  `assets/gooddefault.jpg` (compressed jpg — keep it small).
- Apex is Cloudflare-proxied. Cloudflare Always Use HTTPS is on, so
  `http://gooddefault.com` 301s to `https://gooddefault.com` — known and
  intended, not a defect to fix.

## Sitekeeper handoff notes (2026-12-09)

- Every affiliate link in the repo carries tag=gooddefault-20 (~167 occurrences across 156 lines, 48 of them in content/*.md,
  spot-verified live 2026-12-09); the render-link hook adds rel="noopener sponsored"
  automatically, so never hardcode rel on Amazon links.
- The old og banner PNG (assets/gooddefault.png, 2.4MB) was removed 2026-12-07 because
  it 404'd live; compressed assets/gooddefault.jpg is the referenced replacement. Caveat:
  the removed PNG may have been the repo's GitHub social preview — if the repo card
  renders blank, re-upload via repo Settings > Social preview.
- The 2026-12-06 repeat audit was clean. Sitemap lastmod is enableGitInfo-driven, so
  stale lastmod means a stale build, not a data bug.
