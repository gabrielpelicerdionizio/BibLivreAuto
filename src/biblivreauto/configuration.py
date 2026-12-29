import asyncio
import json
import re
from pathlib import Path
from typing import TypedDict

import flet as ft

from fletutility import gui
from fletutility.language import translate
from fletutility import style_colors as stl


class Configuration(TypedDict):
    gemini_api: str
    auto_register: bool
    headless: bool
    concurrent_browsers: int
    biblivre_url: str
    biblivre_user: str
    biblivre_password: str


CONFIGURATION_PATH = Path(__file__).with_name("configuration.json")
DEFAULT_CONFIGURATION: Configuration = {
    "gemini_api": "",
    "auto_register": False,
    "headless": False,
    "concurrent_browsers": 2,
    "biblivre_url": "",
    "biblivre_user": "",
    "biblivre_password": "",
}


def read_configuration() -> Configuration:
    try:
        with CONFIGURATION_PATH.open(encoding="utf-8") as configuration_file:
            data = json.load(configuration_file)
    except FileNotFoundError:
        return DEFAULT_CONFIGURATION.copy()

    if not isinstance(data, dict):
        raise TypeError(translate("Configuration file must contain a JSON object."))

    gemini_api = data.get("gemini_api", DEFAULT_CONFIGURATION["gemini_api"])
    auto_register = data.get("auto_register", DEFAULT_CONFIGURATION["auto_register"])
    headless = data.get("headless", DEFAULT_CONFIGURATION["headless"])
    concurrent_browsers = data.get(
        "concurrent_browsers", DEFAULT_CONFIGURATION["concurrent_browsers"]
    )
    biblivre_url = data.get("biblivre_url", DEFAULT_CONFIGURATION["biblivre_url"])
    biblivre_user = data.get("biblivre_user", DEFAULT_CONFIGURATION["biblivre_user"])
    biblivre_password = data.get(
        "biblivre_password", DEFAULT_CONFIGURATION["biblivre_password"]
    )
    if not isinstance(gemini_api, str):
        raise TypeError(translate("'gemini_api' must be a string."))
    if not isinstance(auto_register, bool):
        raise TypeError(translate("'auto_register' must be a boolean."))
    if not isinstance(headless, bool):
        raise TypeError(translate("'headless' must be a boolean."))
    if type(concurrent_browsers) is not int or concurrent_browsers < 1:
        raise ValueError(
            translate("'concurrent_browsers' must be a positive integer.")
        )
    if not isinstance(biblivre_url, str):
        raise TypeError(translate("'biblivre_url' must be a string."))
    if not isinstance(biblivre_user, str):
        raise TypeError(translate("'biblivre_user' must be a string."))
    if not isinstance(biblivre_password, str):
        raise TypeError(translate("'biblivre_password' must be a string."))

    return {
        "gemini_api": gemini_api,
        "auto_register": auto_register,
        "headless": headless,
        "concurrent_browsers": concurrent_browsers,
        "biblivre_url": biblivre_url,
        "biblivre_user": biblivre_user,
        "biblivre_password": biblivre_password,
    }


def get_configurations() -> Configuration:
    return read_configuration()


def is_auto_register_enabled() -> bool:
    return get_configurations()["auto_register"]


def write_configuration(configuration: Configuration) -> None:
    with CONFIGURATION_PATH.open("w", encoding="utf-8") as configuration_file:
        json.dump(configuration, configuration_file, indent=4)
        configuration_file.write("\n")


def ConfigurationView(page: ft.Page) -> ft.Container:
    from . import biblivreregister

    configuration = read_configuration()
    gemini_api_field = gui.fTextField("Gemini API key", True)
    gemini_api_field.expand = True
    gemini_api_field.value = configuration["gemini_api"]

    biblivre_url_field = gui.fTextField("BibLivre URL")
    biblivre_url_field.value = configuration["biblivre_url"]
    biblivre_user_field = gui.fTextField("Username")
    biblivre_user_field.value = configuration["biblivre_user"]
    biblivre_user_field.expand = True
    biblivre_password_field = gui.fTextField("Password")
    biblivre_password_field.value = configuration["biblivre_password"]
    biblivre_password_field.password = True
    biblivre_password_field.can_reveal_password = True
    biblivre_password_field.expand = True

    auto_register_switch = gui.fSwitch("Automatic registration")
    auto_register_switch.value = configuration["auto_register"]
    headless_switch = gui.fSwitch("Headless")
    headless_switch.value = configuration["headless"]
    headless_switch.tooltip = ft.Tooltip(
        message=translate(
            "Runs the browser invisibly without opening a window."
        )
    )
    concurrent_browsers_field = gui.fTextField(
        "Concurrent browsers",
        keyboardtype=ft.KeyboardType.NUMBER,
    )
    concurrent_browsers_field.value = str(configuration["concurrent_browsers"])
    concurrent_browsers_field.width = 180

    save_button = gui.fButton("Save settings")
    inspect_fields_button = gui.fButton("Inspect BibLivre form")
    save_mapping_button = gui.fButton("Save field mapping")
    save_mapping_button.visible = False
    mapping_dropdowns: dict[str, ft.Dropdown] = {}
    mapping_rows = ft.Column(height=380, spacing=8, scroll=ft.ScrollMode.AUTO)
    mapping_panel = ft.Container(
        content=mapping_rows,
        border=ft.Border.all(1, stl.lead_color),
        border_radius=5,
        padding=10,
        visible=False,
    )

    def show_message(message: str, is_error: bool = False) -> None:
        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(translate(message), color=stl.button_text_color),
                bgcolor=stl.attention_color if is_error else stl.lead_color,
            )
        )
        page.update()

    def display_detected_fields(fields: list[tuple[str, str]]) -> None:
        current_mapping = biblivreregister.read_field_mapping()
        options = [
            ft.DropdownOption(
                key=json.dumps([group_name, subfield], ensure_ascii=False),
                text=f"{group_name} · ${subfield}",
            )
            for group_name, subfield in fields
        ]
        mapping_dropdowns.clear()
        mapping_rows.controls.clear()

        for label, default_target in biblivreregister.MARC_SUBFIELDS.items():
            saved_target = current_mapping.get(label)
            has_saved_target = label in current_mapping
            target = saved_target if has_saved_target else None
            if not has_saved_target:
                target = next(
                    (
                        option
                        for option in fields
                        if option[1] == default_target[1]
                        and re.search(default_target[0], option[0], re.IGNORECASE)
                    ),
                    None,
                )
            selected_value = (
                json.dumps(target, ensure_ascii=False)
                if target in fields
                else "__not_mapped__"
            )
            dropdown = ft.Dropdown(
                text_style=ft.TextStyle(color=stl.button_text_color),
                label=translate("BibLivre field"),
                options=[
                    ft.DropdownOption(
                        key="__not_mapped__",
                        text=translate("Do not map"),
                    ),
                    *options,
                ],
                value=selected_value,
                expand=True,
            )
            mapping_dropdowns[label] = dropdown
            mapping_rows.controls.append(
                ft.Row(
                    [
                        ft.Text(translate(label), width=180, color=stl.text_color),
                        dropdown,
                    ],
                    spacing=10,
                )
            )

        mapping_panel.visible = True
        save_mapping_button.visible = True

    async def inspect_biblivre_fields(_):
        inspect_fields_button.disabled = True
        page.update()
        try:
            loading_state = gui.show_loading_screen(
                page,
                "Inspecting BibLivre form...",
            )
            inspection_error: Exception | None = None
            fields: list[tuple[str, str]] = []
            try:
                fields = await asyncio.to_thread(
                    biblivreregister.inspect_registration_fields,
                    biblivre_url_field.value or "",
                    biblivre_user_field.value or "",
                    biblivre_password_field.value or "",
                )
            except Exception as error:
                inspection_error = error
            finally:
                gui.restore_loading_screen(page, loading_state)

            if inspection_error is not None:
                show_message(
                    translate(
                        "Could not inspect the form: {error}",
                        error=inspection_error,
                    ),
                    True,
                )
            else:
                display_detected_fields(fields)
                show_message(
                    translate(
                        "{count} fields detected. Review the mappings and save.",
                        count=len(fields),
                    )
                )
        finally:
            inspect_fields_button.disabled = False
            page.update()

    def collect_field_mapping() -> biblivreregister.FieldMapping:
        mapping: biblivreregister.FieldMapping = {}
        for label, dropdown in mapping_dropdowns.items():
            value = dropdown.value or "__not_mapped__"
            if value == "__not_mapped__":
                mapping[label] = None
            else:
                selected = json.loads(value)
                if (
                    not isinstance(selected, list)
                    or len(selected) != 2
                    or not all(isinstance(part, str) for part in selected)
                ):
                    raise ValueError(
                        translate("Invalid mapping for {label}.", label=label)
                    )
                mapping[label] = (selected[0], selected[1])
        return mapping

    def save_field_mapping(_):
        try:
            biblivreregister.write_field_mapping(collect_field_mapping())
        except (OSError, TypeError, ValueError, json.JSONDecodeError) as error:
            show_message(
                translate("Could not save field mappings: {error}", error=error),
                True,
            )
        else:
            show_message(translate("Field mappings saved."))

    inspect_fields_button.on_click = inspect_biblivre_fields
    save_mapping_button.on_click = save_field_mapping

    def save_configuration_view(_):
        try:
            concurrent_browsers = int(
                (concurrent_browsers_field.value or "").strip()
            )
        except ValueError:
            show_message(
                translate("The number of browsers must be a positive integer."),
                True,
            )
            return
        if concurrent_browsers < 1:
            show_message(
                translate("The number of browsers must be a positive integer."),
                True,
            )
            return

        updated_configuration: Configuration = {
            "gemini_api": gemini_api_field.value or "",
            "auto_register": auto_register_switch.value is True,
            "headless": headless_switch.value is True,
            "concurrent_browsers": concurrent_browsers,
            "biblivre_url": (biblivre_url_field.value or "").strip(),
            "biblivre_user": biblivre_user_field.value or "",
            "biblivre_password": biblivre_password_field.value or "",
        }

        try:
            if mapping_dropdowns:
                biblivreregister.write_field_mapping(collect_field_mapping())
            write_configuration(updated_configuration)
        except OSError as error:
            message = translate("Could not save settings: {error}", error=error)
            message_color = stl.attention_color
        except (TypeError, ValueError, json.JSONDecodeError) as error:
            message = translate("Could not save field mappings: {error}", error=error)
            message_color = stl.attention_color
        else:
            message = translate(
                "Settings and form mappings saved."
                if mapping_dropdowns
                else "Settings saved."
            )
            message_color = stl.lead_color

        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(translate(message), color=stl.button_text_color),
                bgcolor=message_color,
            )
        )
        page.update()

    save_button.on_click = save_configuration_view

    return ft.Container(
        content=ft.ExpansionTile(
            title=ft.Text(
                translate("Settings"),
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
                            gemini_api_field,
                            biblivre_url_field,
                            ft.Row(
                                [biblivre_user_field, biblivre_password_field],
                                spacing=12,
                            ),
                            auto_register_switch,
                            headless_switch,
                            concurrent_browsers_field,
                            ft.Text(
                                translate("Form mapping"),
                                color=stl.secondary_text_color,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Text(
                                translate(
                                    "Inspect the registration page to map information "
                                    "to its MARC tags and subfields."
                                ),
                                color=stl.secondary_text_color,
                            ),
                            ft.Row(
                                [inspect_fields_button, save_mapping_button],
                                wrap=True,
                                alignment=ft.MainAxisAlignment.CENTER,
                            ),
                            mapping_panel,
                            ft.Row(
                                [save_button],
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
