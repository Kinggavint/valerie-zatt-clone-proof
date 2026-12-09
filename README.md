# Valerie Zatt proof site

Proof preview build. Not for indexing: every page carries a noindex meta tag and robots.txt disallows all crawlers.

- Source: `src/content.json` (page content) and `src/build.py` (static builder).
- Build: `python3 src/build.py` writes HTML into the repo root.
- Hosting: GitHub Pages via the deploy-pages workflow (`.github/workflows/deploy-pages.yml`), which publishes only the built site files (HTML pages, `assets/`, `robots.txt`, `404.html`, `sitemap/`, `.nojekyll`). `src/` and `README.md` are not published.
