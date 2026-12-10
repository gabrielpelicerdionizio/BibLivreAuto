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

    page.appbar = appbar

    hello = ft.Text("Hello World!")

    def HandleConfigButton():
        page.clean()
        page.add(user_settings.SettingsView(page, on_back=LoadGUI))

    def LoadGUI():
        page.appbar = appbar
        page.clean()

    conifg_button.on_click = HandleConfigButton

    page.scroll = ft.ScrollMode.AUTO
    page.add(hello)


if __name__ == "__main__":
    ft.run(main)
