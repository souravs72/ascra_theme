# Ascra Theme

Ink & Ember desk, login, and portal theme for Frappe v15. Same job as `naidapa_theme` (custom desk shell, branded login, customer portal, workspace icons) with a different visual system and a thinner architecture.

**Memorable line:** Quiet ink. A single ember.

## What changed from Naidapa

| Surface | Naidapa / TaxMate | Ascra |
|---|---|---|
| Primary | Teal `#0f626a` | Ink navy `#243056` |
| Accent | Gold `#b08d57` | Ember `#C45C26` |
| Page background | Mint `#f5fbfb` | Parchment `#F6F1E8` |
| Sidebar | Light | Dark ink, ember active state |
| Type | Outfit + Cormorant | Manrope + Fraunces |
| Login | Centered card, teal waves | Split: ink panel + parchment form |
| Vendor CSS | 40k-line KI Admin bundle | Token CSS owned by this app |

Colors live in `Ascra Theme Settings` and are pushed to Desk through `boot_session`. Saving settings publishes `ascra_theme_updated`.

## Install

```bash
cd /path/to/frappe-bench
bench get-app /home/ascra/Desktop/old-bench/apps/ascra_theme
# or copy this folder into apps/ascra_theme
bench --site <site> install-app ascra_theme
bench build --app ascra_theme
bench --site <site> clear-cache
```

Do not install next to `naidapa_theme` on the same site. Both override `www/app.html`.

## Use

- Desk chrome: `/app`
- Login: `/login`
- Portal: `/dashboard` (Customer role)
- Theme Studio: `/theme-studio`
- Settings: **Ascra Theme Settings**

Workspace icons: set **Ascra Animated Icon** on a Workspace (Iconify `line-md` name).

## Theme Studio frontend

```bash
cd apps/ascra_theme/frontend
yarn
yarn build
```

Dev server: `yarn dev` (proxies `/api` to port 8000).

## Tests

```bash
bench --site <site> run-tests --app ascra_theme
```

## License

MIT. Ascra Technologies.
