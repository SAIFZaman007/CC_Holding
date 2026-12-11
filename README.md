# Curry Crafted — holding page

A single-page "coming soon" site for Curry Crafted. React 19 + TypeScript (strict) + Vite, served by unprivileged nginx in a small Docker image. No third-party requests at runtime: fonts are self-hosted, there are no analytics, trackers or CDNs.

## Run it

```bash
npm ci
npm run dev        # http://localhost:5173
npm run check      # typecheck + lint + tests
npm run build      # production build into dist/
npm run preview    # serve the build locally
```

Node 20 or newer.

## Settings (build time)

| Variable        | Default         | What it does                                                                                  |
| --------------- | --------------- | --------------------------------------------------------------------------------------------- |
| `VITE_SITE_URL` | _(empty)_       | Public URL, no trailing slash. Fills the canonical link, `og:url`, the Open Graph/Twitter image URLs and the structured data. **Set it for production**: social networks need absolute URLs, so without it link previews will not show the image. If empty, the canonical, `og:url` and structured data are left out and the build warns. |
| `VITE_ROBOTS`   | `index, follow` | Robots meta tag. Use `noindex, nofollow` on a staging domain.                                  |

They are baked in at build time (Vite), so changing one means rebuilding.

## Deploy on Coolify

1. Push this folder to a new Git repository.
2. In Coolify: **New resource → Application →** your repository, branch `main`.
3. **Build pack:** `Dockerfile` (root `Dockerfile`).
4. **Ports Exposes:** `8080`.
5. **Build arguments** (Environment variables, tick *Build Variable*): `VITE_SITE_URL=https://your-domain.com`, and `VITE_ROBOTS` if you need it.
6. **Domains:** your domain with `https://`. Coolify's proxy issues the certificate.
7. **Health check:** the image already ships one (`GET /healthz` → `ok`); Coolify can use it as is.
8. Deploy. Turn on *Auto Deploy* if you want every push to `main` to go live.

When the real site is ready, point the domain at the new application (or replace this one). Nothing here needs cleaning up.

## What is in the box

- `src/content.ts` — all visible copy. Change wording here only.
- `src/components/` — `Backdrop`, `Brand`, `Headline`, `ComingSoon`, `Features`, plus a stylesheet each.
- `src/styles/tokens.css` — colours and font stacks.
- `deploy/nginx.conf`, `deploy/security-headers.conf` — server config and headers (CSP with no inline script or style, `nosniff`, frame denial, referrer and permissions policies, HSTS).
- `Dockerfile` — multi-stage: Node build → `nginxinc/nginx-unprivileged` (non-root, port 8080, health check).
- `.github/workflows/ci.yml` — typecheck, lint, tests, build and image build on every push.
- `tools/extract_assets.py` — how the image layers in `src/assets/art/` were cut from the design posters (see below).

## How the layout works

The design is drawn at 1672×941 (desktop) and 900×1600 (mobile). Every size is `calc(var(--u) * N)`, where `--u` is the viewport scale, so the whole composition scales as one piece and stays faithful to the design at any size. Small text has a minimum pixel size so it stays readable. Wide screens (aspect ratio 1.15 or wider, at least 640px) get the desktop composition; everything else gets the mobile one. Photography is anchored to the screen edges, so it always reaches them. On screens taller than the design, vertical spacing stretches by up to 25% (`--uy`) so the page fills the screen the way the design fills its canvas, while type and artwork keep their proportions. On screens wider than 16:9 the text stays centred and the bowl grows (`--slack` in `Layout.css` / `Backdrop.css`) so it keeps the design's distance from the text; at exactly 16:9 the page is identical to the design.

## Replacing the photography

The three feature icons (leaf, mortar & pestle, chilli) are vector outlines traced from the poster by `tools/trace_icons.py` into `src/components/iconPaths.ts`, so they are the design's own artwork and stay sharp at any size. The supplied designs are flattened images, so the leaves, steam, bowl and spice-bowl layers were cut out of them. Where the poster's lettering crossed the photography it was painted out (the page draws its own). The bowl layers (`d-right`, `m-bowl`) and the spice-bowl corners (`d-floor`, `m-corner`) are stored at 2x using EDSR super-resolution so the rim stays sharp when the bowl is shown larger; to regenerate them, download `EDSR_x2.pb` (github.com/Saafke/EDSR_Tensorflow, 38 MB, not committed) and run `SR_MODEL=/path/EDSR_x2.pb python3 tools/extract_assets.py` (needs `opencv-contrib-python`). Other layers are at poster resolution and are softer on very large or high-density screens. To use the original photography, export it **without text** and save it over the files in `src/assets/art/` under the same names (WebP with a soft/transparent edge on the sides that meet the page: `d-leaves`, `d-right`, `d-floor`, `d-cloth` (a seamless strip of the cloth that is tiled sideways on very wide screens), `m-leaves`, `m-trunk`, `m-steam`, `m-bowl`, `m-corner`). Nothing else changes. `emblem-m.webp` and `emblem-d.webp` are the logo mark as drawn in each poster (keyed out of the dark background); the favicons in `public/` are generated from the storefront logo in `tools/logo-source.png`.

## Fonts

Self-hosted through Fontsource (no Google Fonts requests): Cormorant Garamond (headline, wordmark) and Jost (small tracked text). The supplied designs do not name their fonts, so these are the closest matches; stem widths and letter widths were measured against the posters. The brush-script line "It's almost here!" and its underline are not a font: they are vector outlines traced from each poster (`src/components/scriptPaths.ts`, made by `tools/trace_script.py`), so they match the design exactly and stay sharp at any size. The words remain in the page for screen readers and search engines.

Colours are sampled from the posters, one palette per layout (`src/styles/tokens.css`), because the mobile design is rendered dimmer than the desktop one.
