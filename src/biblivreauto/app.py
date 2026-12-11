import flet as ft

from fletutility import gui, user_settings
from fletutility import style_colors as stl


def main(page: ft.Page):
    conifg_button = ft.IconButton(
        icon=ft.Icon(ft.Icons.SETTINGS, stl.lead_color),
    )

    appbar = gui.fAppBar(
        "BibLivreAuto",
        content_right=[conifg_button],
    )

    navbar = ft.NavigationBar(
        overlay_color=stl.overlay_color,
        bgcolor=stl.app_bar_color,
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.MENU_BOOK, label="Empacotar"),
            ft.NavigationBarDestination(icon=ft.Icons.SEND, label="Cadastrar"),
            ft.NavigationBarDestination(icon=ft.Icons.LIST, label="Registros"),
        ],
    )

    def HandleConfigButton():
        page.clean()
        page.add(user_settings.SettingsView(page, on_back=LoadGUI))

    def LoadGUI():
        page.appbar = appbar
        page.clean()

    conifg_button.on_click = HandleConfigButton

    page.navigation_bar = navbar
    page.appbar = appbar
    page.scroll = ft.ScrollMode.AUTO
    page.bgcolor = stl.background_color
    page.theme_mode = ft.ThemeMode.SYSTEM


if __name__ == "__main__":
    ft.run(main)
