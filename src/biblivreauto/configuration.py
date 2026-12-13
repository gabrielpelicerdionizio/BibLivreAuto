import json
from pathlib import Path
from typing import TypedDict

import flet as ft

from fletutility import gui
from fletutility import style_colors as stl


class Configuration(TypedDict):
    gemini_api: str
    auto_register: bool


CONFIGURATION_PATH = Path(__file__).with_name("configuration.json")
DEFAULT_CONFIGURATION: Configuration = {
    "gemini_api": "",
    "auto_register": False,
}


def read_configuration() -> Configuration:
    try:
        with CONFIGURATION_PATH.open(encoding="utf-8") as configuration_file:
            data = json.load(configuration_file)
    except FileNotFoundError:
        return DEFAULT_CONFIGURATION.copy()

    if not isinstance(data, dict):
        raise TypeError("Configuration file must contain a JSON object.")

    gemini_api = data.get("gemini_api", DEFAULT_CONFIGURATION["gemini_api"])
    auto_register = data.get("auto_register", DEFAULT_CONFIGURATION["auto_register"])
    if not isinstance(gemini_api, str):
        raise TypeError("'gemini_api' must be a string.")
    if not isinstance(auto_register, bool):
        raise TypeError("'auto_register' must be a boolean.")

    return {
        "gemini_api": gemini_api,
        "auto_register": auto_register,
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
    configuration = read_configuration()
    gemini_api_field = gui.fTextField("Chave da API Gemini", True)
    gemini_api_field.expand = True
    gemini_api_field.value = configuration["gemini_api"]

    auto_register_switch = gui.fSwitch("Cadastro automático")
    auto_register_switch.value = configuration["auto_register"]

    save_button = gui.fButton("Salvar configurações")

    def save_configuration_view(_):
        updated_configuration: Configuration = {
            "gemini_api": gemini_api_field.value or "",
            "auto_register": auto_register_switch.value is True,
        }
        try:
            write_configuration(updated_configuration)
        except OSError as error:
            message = f"Não foi possível salvar as configurações: {error}"
            message_color = stl.attention_color
        else:
            message = "Configurações salvas."
            message_color = stl.lead_color

        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(message, color=stl.button_text_color),
                bgcolor=message_color,
            )
        )
        page.update()

    save_button.on_click = save_configuration_view

    return ft.Container(
        content=ft.ExpansionTile(
            title=ft.Text(
                "Configurações",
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
                            auto_register_switch,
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
