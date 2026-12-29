from collections.abc import Callable

import flet as ft

from . import style_colors as stl
from .language import translate

# f stands for fast


def fAppBar(
    title: str,
    content_left=None,
    content_right: list | None = None,
) -> ft.AppBar:
    """Creates a appbar on the app. Renember that content_left can't have more than 1 control."""

    appbar = ft.AppBar(
        title=ft.Text(translate(title), weight=ft.FontWeight.BOLD),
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
    def __init__(self, content, widt: int = 700, heigt: int | None = None):
        super().__init__(
            height=heigt,
            width=widt,
            bgcolor=stl.field_color,
            border=ft.Border.all(1, stl.text_color),
            content=content,
            border_radius=5,
            padding=15,
        )


def fTextField(label: str, multiline: bool = False, keyboardtype=ft.KeyboardType.TEXT):
    return ft.TextField(
        color=stl.text_color,
        multiline=multiline,
        cursor_color=stl.lead_color,
        label=translate(label),
        keyboard_type=keyboardtype,
        label_style=ft.TextStyle(color=stl.secondary_text_color),
        border={
            ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                border_radius=10,
                side=ft.BorderSide(color=stl.lead_color),
            ),
            ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                border_radius=10,
                side=ft.BorderSide(color=stl.lead_color),
            ),
        },
    )


def fButton(text: str, icon=None):
    content = ft.Text(
        translate(text),
        weight=ft.FontWeight.BOLD,
        color=stl.button_text_color,
    )
    return ft.Button(
        bgcolor=stl.lead_color,
        content=content,
        icon=ft.Icon(icon, color=stl.button_text_color) if icon else None,
    )


def fSwitch(label):
    return ft.Switch(
        label=translate(label),
        label_text_style=ft.TextStyle(color=stl.secondary_text_color),
        active_color=stl.lead_color,
    )


def fCheckBox():
    return ft.Checkbox(
        check_color=stl.button_text_color,
        fill_color={
            ft.ControlState.DISABLED: stl.secondary_text_color,
            ft.ControlState.SELECTED: stl.lead_color,
        },
    )


def fSnackBar(page: ft.Page, message: str, content, is_warning: bool = False):
    snack_bar = ft.SnackBar(
        bgcolor=stl.attention_color if is_warning else stl.confirmation_color,
        content=ft.Row(
            [content, ft.Text(translate(message), color=stl.button_text_color)]
        ),
        duration=3500,
    )
    page.show_dialog(snack_bar)


def fAlertDialog(
    page: ft.Page,
    title: str,
    controls: list[ft.Control],
    actions: dict[ft.Button, Callable[..., object]] | None = None,
    max_width: int | float = 600,
) -> ft.AlertDialog:
    if actions is None:
        def close_dialog(_):
            page.pop_dialog()

        close_button = ft.Button(
            translate("Close"),
            bgcolor=stl.attention_color,
            color=stl.button_text_color,
        )
        actions = {close_button: close_dialog}

    for button, on_click in actions.items():
        button.on_click = on_click

    dialog = ft.AlertDialog(
        modal=True,
        bgcolor=stl.background_color,
        title=ft.Text(
            translate(title),
            color=stl.lead_color,
            weight=ft.FontWeight.BOLD,
        ),
        content=ft.Container(
            width=max_width,
            content=ft.Column(controls=controls, tight=True),
        ),
        actions=list(actions),
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.show_dialog(dialog)
    return dialog


def fLoadingControl(message: str) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            [
                ft.ProgressRing(color=stl.lead_color),
                ft.Text(translate(message), color=stl.secondary_text_color),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=16,
        ),
        alignment=ft.Alignment.CENTER,
        expand=True,
    )


def show_loading_screen(
    page: ft.Page, message: str
) -> tuple[ft.AppBar | None, ft.Control | None, list[ft.Control]]:
    state = (page.appbar, page.navigation_bar, list(page.controls))
    page.appbar = None
    page.navigation_bar = None
    page.clean()
    page.add(fLoadingControl(message))
    page.update()
    return state


def restore_loading_screen(
    page: ft.Page,
    state: tuple[ft.AppBar | None, ft.Control | None, list[ft.Control]],
) -> None:
    page.appbar, page.navigation_bar, controls = state
    page.clean()
    if controls:
        page.add(*controls)
    page.update()
