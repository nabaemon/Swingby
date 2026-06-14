# Tour de Fukushima 2026 Swingby Site

Single-file offline/Codex Sites/GitHub Pages build for the Tour de Fukushima 2026 Swingby support pages.

## Repository Layout

- `outputs/`: maintained source HTML outputs and supporting generated data.
- `work/`: build scripts plus source assets/data needed to regenerate the maintained outputs.
- `dist/site.html`: self-contained single HTML bundle for offline use and deployment.
- `dist/build_report.json`: bundle size and dependency report.

The public GitHub Pages branch is `gh-pages`. It is generated from `dist/site.html` and intentionally contains only the deploy payload.

## Build

```powershell
python work\build_site_bundle.py
```

## Verify

```powershell
node work\verify_site_bundle.mjs
node work\verify_site_bundle.mjs https://nabaemon.github.io/Swingby/site.html
```

## Deploy

```powershell
powershell -ExecutionPolicy Bypass -File .\work\deploy_github_pages.ps1 -Owner nabaemon -Repo Swingby
```

Published entry:

- https://nabaemon.github.io/Swingby/site.html#/main

## Offline Notes

`dist/site.html` is self-contained: CSS, JavaScript, local images, map tiles, and the 3D intro are inlined. External URLs such as Google Maps directions, RideWithGPS, Discord, and official PDF/source links remain normal links and require network access when opened.
