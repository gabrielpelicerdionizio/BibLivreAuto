import json
import os

_COLOR_DEFAULTS = {
    "lead_color": "#6967C3",
    "app_bar_color": "#DFEEF5",
    "field_color": "#211134",
    "text_color": "#FFFFFF",
    "background_color": "#000041",
    "attention_color": "#DD0000",
    "confirmation_color": "#4CAF50",
    "secondary_attention_color": "#FFA500",
    "overlay_color": "#E6D9F0",
    "button_text_color": "#FFFFFF",
    "secondary_text_color": "#CCCCCC",
}

DEFAULT_COLORS = _COLOR_DEFAULTS.copy()

lead_color: str = _COLOR_DEFAULTS["lead_color"]
app_bar_color: str = _COLOR_DEFAULTS["app_bar_color"]
field_color: str = _COLOR_DEFAULTS["field_color"]
text_color: str = _COLOR_DEFAULTS["text_color"]
background_color: str = _COLOR_DEFAULTS["background_color"]
attention_color: str = _COLOR_DEFAULTS["attention_color"]
confirmation_color: str = _COLOR_DEFAULTS["confirmation_color"]
secondary_attention_color: str = _COLOR_DEFAULTS["secondary_attention_color"]
overlay_color: str = _COLOR_DEFAULTS["overlay_color"]
button_text_color: str = _COLOR_DEFAULTS["button_text_color"]
secondary_text_color: str = _COLOR_DEFAULTS["secondary_text_color"]
warning_color: str = _COLOR_DEFAULTS["attention_color"]


def _load_style_colors() -> dict[str, str]:
    """Loads the shared color palette from the simple style configuration."""
    style_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "style_simple.json",
    )
    with open(style_path, "r", encoding="utf-8") as style_file:
        colors = json.load(style_file)
    if "attention_color" not in colors and "warning_color" in colors:
        colors["attention_color"] = colors["warning_color"]
    return {key: colors.get(key, default) for key, default in _COLOR_DEFAULTS.items()}


def update_colors(colors: dict[str, str]) -> None:
    """Update the in-memory palette after saving the style configuration."""
    globals().update(colors)
    if "attention_color" in colors:
        globals()["warning_color"] = colors["attention_color"]


update_colors(_load_style_colors())
