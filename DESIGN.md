# Ascra Theme — DESIGN.md

Source of truth for the Ink & Ember system. Desk CSS, portal CSS, login, and Theme Studio all read these tokens.

## Memorable thing

Quiet ink, a single ember. Serious ERP chrome with one warm action color. Not a teal tax-firm lockup.

## Aesthetic

Dark navy sidebar, warm paper content, terracotta actions. Optical serif for the wordmark only. UI is geometric sans.

## Color

| Token | Hex | Use |
|---|---|---|
| Ink | `#1B2436` | Sidebar, display text |
| Primary | `#243056` | Frappe `--primary`, links on parchment |
| Ember | `#C45C26` | Buttons, active nav, focus ring |
| Parchment | `#F6F1E8` | Page background |
| Surface | `#FFFCF7` | Cards, inputs, navbar |
| Muted | `#6B6F7C` | Secondary labels |
| Border | `#E4DDD2` | Hairlines |
| Success | `#2F6B4F` | Done / paid |
| Warning | `#C4892A` | Pending |
| Danger | `#B5473A` | Failed / overdue |

Contrast floors: primary on surface and ember on parchment must stay at least 3:1. Enforced in `ascra_theme.utils.colors` and Theme Settings `validate`.

## Type

- UI: **Manrope** 400/500/600/700
- Display / wordmark: **Fraunces** 600/700
- Do not use Outfit, Inter, Roboto, or Cormorant Garamond here. Those belong to Naidapa.

## Layout

- Sidebar 15.5rem, fixed, dark. Collapse is full hide, not a semi-nav strip.
- Content is parchment. Cards 12px radius, light shadow.
- Login is a split poster: ink left, form right. Stacks under 860px.
- Theme Studio follows Frappe CRM shell: sidebar + main, tokens grid, desk mock.

## Motion

200ms ease. No decorative blobs, no purple gradients, no bounce.

## Status colors

Match Frappe UI Patterns: green success, yellow pending, red blocked, blue info, gray draft.
