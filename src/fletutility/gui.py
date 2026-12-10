import flet as ft

from . import style_colors as stl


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
