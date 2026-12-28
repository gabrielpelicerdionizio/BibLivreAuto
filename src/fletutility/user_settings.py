import json
import os
import re

import flet as ft
from flet_color_pickers import HueRingPicker

from . import language
from . import style_colors as stl
from .language import translate


def build_color_tile(
    label: str,
    default_hex: str,
    on_change=None,
    on_pick=None,
    *,
    color_key: str | None = None,
    on_submit=None,
    field_registry: dict[str, ft.TextField] | None = None,
    swatch_registry: dict[str, ft.Container] | None = None,
) -> ft.Container:
    """Build a color selection row with a HEX field and picker button.

    Args:
        label: Label shown beside the HEX field.
        default_hex: Initial HEX color value.
        on_change: Optional callback invoked when the HEX field changes.
        on_pick: Optional callback invoked by the color-picker button.
        color_key: Palette key associated with this field.
        on_submit: Callback invoked with the palette key and validated color.
        field_registry: Optional dictionary populated with the created field.
        swatch_registry: Optional dictionary populated with the created swatch.

    Returns:
        ft.Container: Styled container containing the color controls.
    """
    swatch = ft.Container(
        width=28,
        height=28,
        border_radius=6,
        bgcolor=default_hex,
        border=ft.Border.all(1, stl.text_color),
    )

    def submit_color(_):
        color = (hex_field.value or "").strip()
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
            hex_field.error_text = translate("Enter a HEX color in #RRGGBB format")
            hex_field.update()
            return

        color = color.upper()
        hex_field.value = color
        hex_field.error_text = None
        swatch.bgcolor = color
        swatch.update()
        if on_submit is not None:
            on_submit(color_key, color)

    hex_field = ft.TextField(
        value=default_hex,
        label=translate(label),
        dense=True,
        expand=True,
        label_style=ft.TextStyle(color=stl.text_color, size=12),
        text_style=ft.TextStyle(color=stl.text_color, size=13, font_family="monospace"),
        cursor_color=stl.lead_color,
        border={
            ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                side=ft.BorderSide(color=stl.lead_color),
            ),
            ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                side=ft.BorderSide(width=2, color=stl.lead_color),
            ),
        },
        bgcolor=stl.field_color,
        on_change=on_change,
        on_submit=submit_color,
    )

    if color_key is not None and field_registry is not None:
        field_registry[color_key] = hex_field
    if color_key is not None and swatch_registry is not None:
        swatch_registry[color_key] = swatch

    picker_btn = ft.IconButton(
        icon=ft.Icons.COLOR_LENS_OUTLINED,
        icon_color=stl.lead_color,
        tooltip=translate("Pick color"),
        on_click=on_pick,
    )

    return ft.Container(
        content=ft.Row(
            [swatch, hex_field, picker_btn],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=stl.field_color,
        border_radius=10,
        border=ft.Border.all(1, "grey"),
        padding=10,
        width=230,
    )


def build_app_preview(color_targets=None) -> ft.Container:
    """Build a miniature preview of the application's current visual style.

    Returns:
        ft.Container: Preview UI containing a header and representative card content.
    """

    def track(key, control, attribute):
        if color_targets is not None:
            color_targets.setdefault(key, []).append(
                lambda color, target=control, name=attribute: setattr(
                    target, name, color
                )
            )

    title = ft.Text(
        translate("Cool Title"),
        size=16,
        weight=ft.FontWeight.BOLD,
        color=stl.lead_color,
    )
    body_text = ft.Text(translate("Cool text"), size=13, color=stl.text_color)
    field_description = ft.Text(
        translate("Cool secondary text color"),
        size=12,
        color=stl.secondary_text_color,
    )
    sample_button = ft.Container(
        content=ft.Text(
            translate("Cool Button"),
            size=12,
            color=stl.button_text_color,
            weight=ft.FontWeight.BOLD,
        ),
        bgcolor=stl.lead_color,
        padding=16,
        border_radius=6,
    )
    attention_text = ft.Text(
        translate("Uncool attention message"),
        size=12,
        color=stl.attention_color,
    )
    confirmation_text = ft.Text(
        translate("Confirmation message"),
        size=12,
        color=stl.confirmation_color,
    )
    secondary_attention_text = ft.Text(
        translate("Chamative secondary attention message"),
        size=12,
        color=stl.secondary_attention_color,
    )
    preview_inner_card = ft.Container(
        content=ft.Column(
            [
                title,
                body_text,
                field_description,
                ft.Row(
                    [sample_button, attention_text],
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                confirmation_text,
                secondary_attention_text,
            ],
            spacing=8,
        ),
        bgcolor=stl.field_color,
        border=ft.Border.all(1, stl.text_color),
        border_radius=8,
        padding=12,
    )
    track("lead_color", title, "color")
    track("lead_color", sample_button, "bgcolor")
    track("text_color", body_text, "color")
    track("button_text_color", sample_button.content, "color")
    track("secondary_text_color", field_description, "color")
    track("attention_color", attention_text, "color")
    track("confirmation_color", confirmation_text, "color")
    track("secondary_attention_color", secondary_attention_text, "color")
    track("field_color", preview_inner_card, "bgcolor")
    if color_targets is not None:
        color_targets.setdefault("text_color", []).append(
            lambda color: setattr(preview_inner_card, "border", ft.Border.all(1, color))
        )

    preview_body = ft.Container(
        content=ft.Column(
            [preview_inner_card],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=14,
        bgcolor=stl.background_color,
    )
    track("background_color", preview_body, "bgcolor")

    header_title = ft.Text(
        translate("Cool App"),
        size=15,
        weight=ft.FontWeight.BOLD,
        color=stl.lead_color,
    )
    preview_header = ft.Container(
        content=header_title,
        bgcolor=stl.app_bar_color,
        padding=12,
        width=360,
        border=ft.Border(bottom=ft.BorderSide(1, stl.text_color)),
    )
    track("lead_color", header_title, "color")
    track("app_bar_color", preview_header, "bgcolor")
    if color_targets is not None:
        color_targets.setdefault("text_color", []).append(
            lambda color: setattr(
                preview_header,
                "border",
                ft.Border(bottom=ft.BorderSide(1, color)),
            )
        )

    preview = ft.Container(
        content=ft.Column(
            [preview_header, preview_body],
            spacing=0,
        ),
        width=360,
        border=ft.Border.all(2, stl.text_color),
        border_radius=10,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        align=ft.Alignment.CENTER,
        bgcolor=stl.background_color,
    )
    track("background_color", preview, "bgcolor")
    if color_targets is not None:
        color_targets.setdefault("text_color", []).append(
            lambda color: setattr(preview, "border", ft.Border.all(2, color))
        )
    return preview


def SettingsView(
    page: ft.Page,
    on_back=None,
    on_save=None,
    expandable_sections: list[ft.Control] | None = None,
) -> ft.Column:
    """Build the settings page interface.

    Args:
        page: Flet page receiving the settings app bar.
        on_back: Optional callback invoked by the back button.
        on_save: Optional callback invoked after saving the palette.

    Returns:
        ft.Column: Settings-page column containing expandable sections.
    """
    page.appbar = ft.AppBar(
        leading=ft.IconButton(
            icon=ft.Icons.ARROW_BACK,
            icon_color=stl.lead_color,
            on_click=on_back,
        ),
        title=ft.Text(translate("Settings"), weight=ft.FontWeight.BOLD),
        bgcolor=stl.app_bar_color,
        color=stl.lead_color,
        shadow_color="black",
    )
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.navigation_bar = None

    colors = {
        "lead_color": stl.lead_color,
        "background_color": stl.background_color,
        "text_color": stl.text_color,
        "field_color": stl.field_color,
        "attention_color": stl.attention_color,
        "confirmation_color": stl.confirmation_color,
        "secondary_attention_color": stl.secondary_attention_color,
        "app_bar_color": stl.app_bar_color,
        "overlay_color": stl.overlay_color,
        "button_text_color": stl.button_text_color,
        "secondary_text_color": stl.secondary_text_color,
    }
    color_targets = {}
    color_fields = {}
    color_swatches = {}

    def apply_preview_color(color_key, color):
        colors[color_key] = color
        for update_target in color_targets.get(color_key, []):
            update_target(color)
        page.update()

    preview = build_app_preview(color_targets)

    def save_style(_):
        updated_colors = {}
        valid = True
        for color_key, field in color_fields.items():
            color = (field.value or "").strip()
            if not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
                field.error_text = translate("Enter a HEX color in #RRGGBB format")
                valid = False
                continue
            field.error_text = None
            updated_colors[color_key] = color.upper()

        if not valid:
            page.update()
            return

        style_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "style_simple.json",
        )
        try:
            with open(style_path, "w", encoding="utf-8") as style_file:
                json.dump(updated_colors, style_file, indent=4)
                style_file.write("\n")
        except OSError as error:
            page.show_dialog(
                ft.SnackBar(
                    content=ft.Text(
                        translate("Could not save style: {error}", error=error)
                    ),
                    bgcolor=stl.attention_color,
                )
            )
            return

        colors.update(updated_colors)
        stl.update_colors(updated_colors)
        for color_key, color in updated_colors.items():
            for update_target in color_targets.get(color_key, []):
                update_target(color)

        page.bgcolor = colors["background_color"]
        page.appbar.bgcolor = colors["app_bar_color"]
        page.appbar.color = colors["lead_color"]
        if isinstance(page.appbar.leading, ft.IconButton):
            page.appbar.leading.icon_color = colors["lead_color"]
        if on_save is not None:
            on_save(updated_colors)

        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(
                    translate(
                        "Style saved. Restart the app to refresh existing screens."
                    ),
                    color=stl.button_text_color,
                ),
                bgcolor=colors["lead_color"],
            )
        )
        page.update()

    def reset_style(_):
        reset_colors = stl.DEFAULT_COLORS.copy()
        style_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "style_simple.json",
        )
        try:
            with open(style_path, "w", encoding="utf-8") as style_file:
                json.dump(reset_colors, style_file, indent=4)
                style_file.write("\n")
        except OSError as error:
            page.show_dialog(
                ft.SnackBar(
                    content=ft.Text(
                        translate("Could not reset style: {error}", error=error)
                    ),
                    bgcolor=stl.attention_color,
                )
            )
            return

        colors.update(reset_colors)
        stl.update_colors(reset_colors)
        for color_key, color in reset_colors.items():
            field = color_fields[color_key]
            field.value = color
            field.error_text = None
            color_swatches[color_key].bgcolor = color
            for update_target in color_targets.get(color_key, []):
                update_target(color)

        page.bgcolor = colors["background_color"]
        page.appbar.bgcolor = colors["app_bar_color"]
        page.appbar.color = colors["lead_color"]
        if isinstance(page.appbar.leading, ft.IconButton):
            page.appbar.leading.icon_color = colors["lead_color"]
        if on_save is not None:
            on_save(reset_colors)
        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(
                    translate("Style reset to the original purple palette.")
                ),
                bgcolor=colors["lead_color"],
            )
        )
        page.update()

    def open_color_picker(color_key, _):
        color_field = color_fields[color_key]
        original_color = colors[color_key].upper()
        color = (color_field.value or "").strip()
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
            color = original_color
        color = color.upper()
        new_color = original_color
        dialog_preview_targets = {}
        dialog_preview = build_app_preview(dialog_preview_targets)
        for preview_color_key, preview_color in colors.items():
            for update_target in dialog_preview_targets.get(preview_color_key, []):
                update_target(preview_color)

        def display_color(updated_color):
            updated_color = updated_color.upper()
            for update_target in dialog_preview_targets.get(color_key, []):
                update_target(updated_color)
            apply_preview_color(color_key, updated_color)

        def update_from_picker(event):
            nonlocal new_color
            display_color(event.data)
            new_color = event.data.upper()[0] + event.data.upper()[3:]

        hue_picker = HueRingPicker(
            color=color,
            hue_ring_stroke_width=20,
            picker_area_border_radius=ft.BorderRadius.all(5),
            on_color_change=update_from_picker,
        )

        def cancel_picker(_):
            apply_preview_color(color_key, original_color)
            page.pop_dialog()
            page.update()

        def apply_picker(_):
            nonlocal new_color
            color_field.value = new_color
            color_field.error_text = None
            color_swatches[color_key].bgcolor = new_color
            apply_preview_color(color_key, new_color)
            page.pop_dialog()
            page.update()

        dialog = ft.AlertDialog(
            modal=True,
            bgcolor=stl.field_color,
            title=ft.Text(
                translate(
                    "Pick {color}",
                    color=translate(color_key.replace("_", " ").title()),
                ),
                color=stl.lead_color,
                weight=ft.FontWeight.BOLD,
            ),
            content=ft.Container(
                width=420,
                content=ft.Column(
                    [
                        dialog_preview,
                        hue_picker,
                    ],
                    tight=True,
                    spacing=8,
                ),
            ),
            actions=[
                ft.Button(
                    translate("Cancel"),
                    bgcolor=stl.attention_color,
                    color=stl.button_text_color,
                    on_click=cancel_picker,
                ),
                ft.Button(
                    translate("Apply"),
                    bgcolor=stl.lead_color,
                    color=colors["button_text_color"],
                    on_click=apply_picker,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.show_dialog(dialog)

    color_specs = [
        ("lead_color", "Lead Color"),
        ("background_color", "Background Color"),
        ("text_color", "Text & Borders color"),
        ("field_color", "Fields Color"),
        ("attention_color", "Attention Color"),
        ("confirmation_color", "Confirmation Color"),
        ("secondary_attention_color", "Secondary Attention Color"),
        ("app_bar_color", "AppBar & Footer color"),
        ("overlay_color", "Overlay Color"),
        ("button_text_color", "Button Text Color"),
        ("secondary_text_color", "Secondary Text Color"),
    ]
    simple_colors_container = ft.Container(
        ft.Row(
            [
                build_color_tile(
                    label,
                    colors[color_key],
                    color_key=color_key,
                    on_submit=apply_preview_color,
                    on_pick=lambda event, key=color_key: open_color_picker(key, event),
                    field_registry=color_fields,
                    swatch_registry=color_swatches,
                )
                for color_key, label in color_specs
            ],
            wrap=True,
            spacing=12,
            run_spacing=12,
            alignment=ft.MainAxisAlignment.SPACE_AROUND,
            expand=True,
        ),
        width=720,
        visible=True,
        align=ft.Alignment.CENTER,
    )

    advanced_colors_container = ft.Container(
        content=ft.Text(
            translate("Advanced color options (ready for logic)"),
            size=13,
            color=stl.text_color,
        ),
        bgcolor=stl.field_color,
        border_radius=10,
        border=ft.Border.all(2, "grey"),
        padding=12,
        visible=False,
    )

    reset_default_button = ft.Button(
        content=ft.Text(
            translate("RESET STYLE"),
            color="black",
            weight=ft.FontWeight.BOLD,
            size=12,
        ),
        bgcolor=stl.button_text_color,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=20),
            side=ft.BorderSide(2, "black"),
            padding=15,
        ),
        on_click=reset_style,
    )

    preview_and_reset_row = ft.Row(
        [
            preview,
            reset_default_button,
        ],
        wrap=True,
        spacing=20,
        run_spacing=12,
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    app_style_content = ft.Column(
        [
            preview_and_reset_row,
            ft.Text(
                translate("Colors (HEX)"),
                size=13,
                weight=ft.FontWeight.BOLD,
                color=stl.text_color,
            ),
            simple_colors_container,
            ft.Row(
                [
                    ft.Button(
                        content=ft.Text(translate("Save style")),
                        bgcolor=stl.lead_color,
                        color=stl.button_text_color,
                        on_click=save_style,
                    )
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            advanced_colors_container,
        ],
        spacing=14,
    )

    app_style_section = ft.Container(
        content=ft.ExpansionTile(
            title=ft.Text(
                translate("App Style"),
                size=18,
                weight=ft.FontWeight.BOLD,
                color=stl.lead_color,
            ),
            expand=True,
            icon_color=stl.lead_color,
            collapsed_icon_color=stl.lead_color,
            controls=[
                ft.Container(
                    content=app_style_content,
                    padding=12,
                )
            ],
        ),
        width=760,
        border_radius=13,
        border=ft.Border.all(1, stl.lead_color),
        margin=10,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        expand=True,
    )

    language_dropdown = ft.Dropdown(
        text_style=ft.TextStyle(color=stl.button_text_color),
        label=translate("Language"),
        options=[
            ft.DropdownOption(
                key=language_name,
                text=translate(language_name),
            )
            for language_name in language.LANGUAGES
        ],
        value=language.get_language(),
        expand=True,
    )

    def save_language(_):
        try:
            language.set_language(language_dropdown.value or language.DEFAULT_LANGUAGE)
        except (OSError, TypeError, ValueError) as error:
            message = translate(
                "Could not save the language setting: {error}", error=error
            )
            message_color = stl.attention_color
        else:
            message = translate("Language saved. Restart the app to apply it.")
            message_color = stl.lead_color

        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(message, color=stl.button_text_color),
                bgcolor=message_color,
            )
        )
        page.update()

    language_save_button = ft.Button(
        content=ft.Text(translate("Save language")),
        bgcolor=stl.lead_color,
        color=stl.button_text_color,
        on_click=save_language,
    )
    language_section = ft.Container(
        content=ft.ExpansionTile(
            title=ft.Text(
                translate("Language"),
                size=18,
                weight=ft.FontWeight.BOLD,
                color=stl.lead_color,
            ),
            icon_color=stl.lead_color,
            collapsed_icon_color=stl.lead_color,
            controls=[
                ft.Container(
                    content=ft.Column(
                        [
                            language_dropdown,
                            ft.Row(
                                [language_save_button],
                                alignment=ft.MainAxisAlignment.CENTER,
                            ),
                        ],
                        spacing=12,
                    ),
                    padding=12,
                )
            ],
        ),
        width=760,
        border_radius=13,
        border=ft.Border.all(1, stl.lead_color),
        margin=10,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        expand=True,
    )

    return ft.Column(
        [
            language_section,
            *(expandable_sections or []),
            app_style_section,
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=12,
    )
