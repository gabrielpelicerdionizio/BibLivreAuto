import flet as ft

from fletutility import gui, user_settings
from fletutility import style_colors as stl

from . import configuration as configs


def main(page: ft.Page):
    # Global Variables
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

    show_more_button = ft.TextButton(
        ft.Text("Mostrar mais", size=14, color=stl.lead_color)
    )
    show_less_button = ft.TextButton(
        ft.Text("Mostrar menos", size=14, color=stl.lead_color),
        visible=False,
    )
    additional_info = ft.Column(
        [
            ft.Text(
                "ISBN resulta numa pesquisa mais rápida, mas menos precisa. A foto usa IA para retirar as informações, o que pode bater no limite de uso de tokens dependendo da sua assinatura do gemini API.",
                color=stl.secondary_text_color,
                size=14,
            ),
            ft.Text(
                "Você pode mandar várias fotos de uma vez só (sem poder indicar ISBN), e caso o livro não tiver o ISBN na ficha, pode adicionar uma foto + o ISBN (a pesquisa será realizada por IA e o ISBN cadastrado diretamente)",
                color=stl.secondary_text_color,
                size=14,
            ),
            ft.Text(
                "Ao finalizar, Empacote as informações para cadastrar depois. Repita quantas vezes quiser.",
                color=stl.secondary_text_color,
                size=14,
            ),
            show_less_button,
        ],
        visible=False,
        spacing=0,
    )

    # Visual elements
    header = ft.Column(
        [
            ft.Text(
                "Informações", color=stl.lead_color, weight=ft.FontWeight.BOLD, size=30
            ),
            ft.Row(
                [
                    ft.Text(
                        "Coloque o ISBN do livro ou/e mande uma foto da ficha catalográfica.",
                        color=stl.secondary_text_color,
                        size=14,
                        expand=True,
                    ),
                    show_more_button,
                ],
                spacing=0,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            additional_info,
            ft.Divider(color=stl.lead_color),
        ]
    )

    add_X_button = gui.fButton("Adicionar X")
    isbn_textfield = gui.fTextField("ISBN", keyboardtype=ft.KeyboardType.NUMBER)

    isbnandaddxbutton = ft.Row([isbn_textfield, add_X_button])

    image_col = ft.Column(ft.Image(src="BookExample.jpg"))  # type: ignore

    add_image_button = gui.fButton("Adicionar Imagem", icon=ft.Icons.IMAGE)

    pack_info_button = gui.fButton("Empacotar Informações", icon=ft.Icons.SEND_OUTLINED)
    pack_info_button.align = ft.Alignment.BOTTOM_RIGHT
    pack_info_button.bgcolor = "green"

    book_info_column = ft.Column(
        [header, isbnandaddxbutton, image_col, add_image_button, pack_info_button]
    )
    pack = gui.fField(content=book_info_column)

    class PackedInfo(gui.fField):
        def __init__(self, isbn: str | None = None, image_path: str | None = None):
            self.isbn = isbn
            self.image_path = image_path
            self.selected = False

            final_isbn_edit_checkbox_row = ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            )
            infos_column = ft.Column([final_isbn_edit_checkbox_row])

            selected_checkbox = gui.fCheckBox()

            if self.isbn:
                final_isbn_edit_checkbox_row.controls.append(
                    ft.Text(
                        self.isbn,
                        color=stl.text_color,
                        size=15,
                        weight=ft.FontWeight.BOLD,
                    )
                )
            if self.image_path:
                infos_column.controls.append(ft.Image(self.image_path))

                final_isbn_edit_checkbox_row.controls.append(selected_checkbox)

            super().__init__(infos_column, widt=500)

            def update_selection(_):
                self.selected = bool(selected_checkbox.value)
                border_width = 2 if self.selected else 1
                border_color = stl.lead_color if self.selected else stl.text_color
                self.border = ft.Border.all(border_width, border_color)
                self.update()

            selected_checkbox.on_change = update_selection

    # NavigationBar locations columns
    pack_column = ft.Column(
        [pack, PackedInfo("123456789", "BookExample.jpg")],
    )
    register_column = ft.Column([])
    logs_column = ft.Column([])

    # Functions
    def Log(
        title: str,
        text,
        is_error: bool = False,
        is_warning: bool = False,
        col=logs_column,
    ):
        log_color = stl.lead_color
        if is_error:
            log_color = stl.attention_color
        if is_warning:
            log_color = "orange"
        log_title = ft.Text(title, size=16, color=log_color, weight=ft.FontWeight.BOLD)
        log_text = ft.Text(text, color=stl.text_color)

        log_dispense = gui.fButton("Dispensar")
        log_dispense.align = ft.Alignment.BOTTOM_RIGHT

        log_field = gui.fField(ft.Column([log_title, log_text, log_dispense]), widt=500)

        def _dispense():
            col.controls.remove(log_field)

        log_dispense.on_click = _dispense
        col.controls.append(log_field)

    def AddXToATextFieldAlsoKnowAsTheMostElaboratedcommaUsefullAndDescriptiveFuncitonToEverExists(
        TheTextFieldToInsertAXOn,
    ):
        TheTextFieldToInsertAXOn.value += "X"

    def HandleConfigButton(_):
        page.clean()
        page.add(
            user_settings.SettingsView(
                page,
                on_back=LoadGUI,
                expandable_sections=[configs.ConfigurationView(page)],
            )
        )

    def LoadGUI():
        page.appbar = appbar
        page.navigation_bar = navbar
        page.clean()
        match navbar.selected_index:
            case 0:
                page.add(pack_column)
            case 1:
                page.add(register_column)
            case 2:
                page.add(logs_column)

    def ShowMoreInfo(_):
        additional_info.visible = True
        show_more_button.visible = False
        show_less_button.visible = True
        page.update()

    def ShowLessInfo(_):
        additional_info.visible = False
        show_more_button.visible = True
        show_less_button.visible = False
        page.update()

    # Functions assignment
    conifg_button.on_click = HandleConfigButton

    add_X_button.on_click = lambda _: (
        AddXToATextFieldAlsoKnowAsTheMostElaboratedcommaUsefullAndDescriptiveFuncitonToEverExists(
            isbn_textfield
        )
    )
    show_more_button.on_click = ShowMoreInfo
    show_less_button.on_click = ShowLessInfo

    navbar.on_change = LoadGUI

    # Page configs
    page.navigation_bar = navbar
    page.appbar = appbar
    page.scroll = ft.ScrollMode.AUTO
    page.bgcolor = stl.background_color
    page.theme_mode = ft.ThemeMode.SYSTEM
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # The rest
    page.add(pack_column)


if __name__ == "__main__":
    ft.run(main)
