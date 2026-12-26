"""Color token helpers. Keep hex parsing here so Desk CSS and APIs share one source."""

from __future__ import annotations

import re

HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")

DEFAULT_TOKENS = {
	"primary": "#243056",
	"primary_hover": "#1A2342",
	"accent": "#C45C26",
	"accent_hover": "#A84B1C",
	"background": "#F6F1E8",
	"surface": "#FFFCF7",
	"ink": "#1B2436",
	"muted": "#6B6F7C",
	"border": "#E4DDD2",
	"success": "#2F6B4F",
	"warning": "#C4892A",
	"danger": "#B5473A",
	"info": "#3A5F8A",
}

TOKEN_KEYS = tuple(DEFAULT_TOKENS.keys())


def normalize_hex(value: str | None, fallback: str) -> str:
	if not value:
		return fallback
	value = value.strip()
	if not HEX_RE.match(value):
		return fallback
	if len(value) == 4:
		return "#" + "".join(ch * 2 for ch in value[1:])
	return value.upper() if value.startswith("#") else f"#{value.upper()}"


def hex_to_rgb(value: str) -> tuple[int, int, int]:
	hex_value = normalize_hex(value, "#000000").lstrip("#")
	return int(hex_value[0:2], 16), int(hex_value[2:4], 16), int(hex_value[4:6], 16)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
	def channel(component: int) -> float:
		srgb = component / 255.0
		return srgb / 12.92 if srgb <= 0.04045 else ((srgb + 0.055) / 1.055) ** 2.4

	red, green, blue = (channel(c) for c in rgb)
	return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(foreground: str, background: str) -> float:
	lighter, darker = sorted(
		(relative_luminance(hex_to_rgb(foreground)), relative_luminance(hex_to_rgb(background))),
		reverse=True,
	)
	return (lighter + 0.05) / (darker + 0.05)


def is_valid_hex(value: str | None) -> bool:
	return bool(value and HEX_RE.match(value.strip()))


def tokens_to_css_vars(tokens: dict) -> dict[str, str]:
	css = {}
	for key, value in tokens.items():
		css[f"--ascra-{key.replace('_', '-')}"] = value
		if key in {"primary", "accent", "ink"}:
			red, green, blue = hex_to_rgb(value)
			css[f"--ascra-{key.replace('_', '-')}-rgb"] = f"{red}, {green}, {blue}"
	css["--primary"] = tokens["primary"]
	css["--primary-color"] = tokens["primary"]
	css["--primary-hover"] = tokens["primary_hover"]
	if "background" in tokens:
		css["--bg-color"] = tokens["background"]
	if "surface" in tokens:
		css["--fg-color"] = tokens["surface"]
		css["--card-bg"] = tokens["surface"]
		css["--surface-color"] = tokens["surface"]
	if "border" in tokens:
		css["--border-color"] = tokens["border"]
	return css
