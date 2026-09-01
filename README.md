# Ascra Theme

A token-driven Frappe theme for ERP deployments — custom desk shell, branded login, customer portal, and live theme controls. Built for manufacturing and finance workloads on Frappe v15 / ERPNext.

## Features

- **Desk shell** — Fixed dark sidebar, parchment workspace, collapsible navigation, workspace-aware routing
- **Branded login** — Split-layout sign-in page with configurable logo, headlines, and capability highlights
- **Theme Settings** — Single DocType for app title, colors, fonts, logos, login copy, and workspace nav order
- **Theme Studio** — Vue frontend to preview and edit tokens without touching code
- **Portal** — Styled customer dashboard at `/dashboard`
- **Workspace icons** — Iconify `line-md` animated icons via a Workspace custom field

All visual tokens flow from **Ascra Theme Settings** into Desk through `boot_session`. Saving settings publishes `ascra_theme_updated` for live reload.

## Requirements

- Frappe v15 (bench)
- ERPNext or any Frappe app using standard Desk / website routes
- Node.js 18+ (only if building Theme Studio frontend)

## Installation

Run from your **bench root**, not from inside this app folder.

```bash
cd /path/to/frappe-bench

# Register the app
bench get-app https://github.com/souravs72/ascra_theme
# — or, if the folder already exists under apps/:
./env/bin/pip install -e apps/ascra_theme
grep -qxF ascra_theme sites/apps.txt || echo ascra_theme >> sites/apps.txt

bench --site <your-site> install-app ascra_theme
bench build --app ascra_theme
bench --site <your-site> clear-cache
```

If Python cannot import `ascra_theme`, run `pip install -e apps/ascra_theme` from the bench root first.

> **Note:** Only one desk-shell theme app should be active per site. Ascra Theme replaces the default desk layout via `www/app.html`.

## Configuration

Open **Ascra Theme Settings** in Desk (System Manager).

| Section | Controls |
|---|---|
| **Branding** | App title, tagline, sidebar logo, favicon |
| **Color tokens** | Primary, accent, background, surface, ink — with contrast validation |
| **Login page** | Logo, hero headline/subtext, form heading/subtitle, highlights, panel badge |
| **Workspace nav** | Sidebar workspace order and labels |
| **Fonts** | UI, display, and mono stacks (Manrope + Fraunces by default) |

After changing settings, reload Desk to apply CSS variables everywhere.

### Self-hosted fonts (optional)

Bundled WOFF2 files ship with the app. To refresh or use on air-gapped sites:

```bash
mkdir -p apps/ascra_theme/ascra_theme/public/fonts
curl -fsSL -o apps/ascra_theme/ascra_theme/public/fonts/manrope-latin.woff2 \
  "https://cdn.jsdelivr.net/fontsource/fonts/manrope@latest/latin-400-normal.woff2"
curl -fsSL -o apps/ascra_theme/ascra_theme/public/fonts/fraunces-latin.woff2 \
  "https://cdn.jsdelivr.net/fontsource/fonts/fraunces@latest/latin-600-normal.woff2"
bench build --app ascra_theme
```

Without font files, the theme falls back to system UI fonts.

## Routes

| URL | Purpose |
|---|---|
| `/app` | Desk (themed shell) |
| `/login` | Branded sign-in |
| `/dashboard` | Customer portal |
| `/theme-studio` | Token editor UI |

## Theme Studio (frontend)

```bash
cd apps/ascra_theme/frontend
yarn
yarn build          # writes to ascra_theme/public/frontend/
```

Development: `yarn dev` (proxies `/api` to port 8000).

Verify build artifacts match source:

```bash
cd apps/ascra_theme/frontend && yarn build
git diff --exit-code ../ascra_theme/public/frontend/
```

## Tests

```bash
bench --site <your-site> set-config allow_tests true   # once per site
bench --site <your-site> run-tests --app ascra_theme
```

## Design reference

Color, typography, and layout rules are documented in [DESIGN.md](DESIGN.md) (Ink & Ember palette: navy sidebar, parchment content, ember accent).

## License

MIT — see [LICENSE](license.txt).
