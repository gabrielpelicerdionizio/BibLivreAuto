import flet as ft

from . import style_colors as stl

# f stands for fast


def fAppBar(
    title: str,
    content_left=None,
    content_right: list | None = None,
) -> ft.AppBar:
    """Creates a appbar on the app. Renember that content_left can't have more than 1 control."""

    appbar = ft.AppBar(
        title=ft.Text(title, weight=ft.FontWeight.BOLD),
        bgcolor=stl.app_bar_color,
        color=stl.lead_color,
        leading=content_left,
        actions=content_right,
    )

    return appbar


class fNavBar(ft.Container):
    """Not currentlly working, so do not use lol"""

    def __init__(
        self, contents: list, height: int, page: ft.Page, selected_index: int = 0
    ):
        self.contents = contents
        self.nav_height = height
        self.selected_index = selected_index

        def _build_container(content):
            target_width = page.width / len(contents)  # type:ignore

            container = ft.Container(
                width=target_width,
                height=self.nav_height,
                content=content,
                alignment=ft.Alignment.CENTER,
            )
            return container

        navrail = ft.Container(
            height=self.nav_height,
            bgcolor=stl.app_bar_color,
            content=ft.Row(
                [_build_container(x) for x in self.contents],
            ),
        )

        super().__init__(
            content=navrail,
            expand=True,
            alignment=ft.Alignment.BOTTOM_CENTER,
        )


class fField(ft.Container):
    def __init__(self, content, heigt: int = 700, widt: int | None = None):
        super().__init__(
            height=heigt,
            width=widt,
            bgcolor=stl.field_color,
            border=ft.Border.all(1, stl.text_color),
            content=content,
        )
