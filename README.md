# Woodlands Gutter Pros

Static site hosted on its existing Cloudflare Worker. Pushes to main deploy through `.github/workflows/deploy.yml`. Vercel remains available for rollback.

## Editorial source

Edit `seo/content.json`, then run `python3 scripts/build_seo.py` (requires the version of Beautiful Soup in `scripts/requirements.txt`). `seo/original` preserves the source used to retain the original design and consolidate old service content. Generated output is safe to rebuild.

- 29 canonical pages, including three service guides, three detailed locations with nine nested service pages, and three blog articles.
- Old service and area URLs have explicit permanent redirects in `policy.json`.
- Both call and `/booking` paths remain available. The booking page is owned by the existing scheduler Worker.
- `seo/keyword-map.md` records page intents and redirects; `seo/REPORT.md` records live validation.
- `seo`, `scripts`, private business setup material and provider metadata are excluded from public assets.

The dates of these changed pages are December 1, 2026. Photo source and license records are in `seo/photo-sources.md`; sourced photos are not represented as completed business projects.
