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

    header = ft.Column(
        [
            ft.Text(
                "Informações", color=stl.lead_color, weight=ft.FontWeight.BOLD, size=30
            ),
            ft.Text(
                "Coloque o ISBN do livro ou/e mande uma foto da ficha catalográfica.\n"
                "ISBN resulta numa pesquisa mais rápida, mas menos precisa. A foto usa IA para retirar as informações, o que pode bater no limite de uso de tokens dependendo da sua assinatura do gemini API.\n"
                "Você pode mandar várias fotos de uma vez só (sem poder indicar ISBN), e caso o livro não tiver o ISBN na ficha, pode adicionar uma foto + o ISBN (a pesquisa será realizada por IA e o ISBN cadastrado diretamente)\n"
                "Ao finalizar, Empacote as informações para cadastrar depois. Repita quantas vezes quiser.",
                color=stl.secondary_text_color,
                size=14,
            ),
            ft.Divider(color=stl.lead_color),
        ]
    )

    add_X_button = gui.fButton("Adicionar X")
    isbn_textfield = gui.fTextField("ISBN", keyboardtype=ft.KeyboardType.NUMBER)

    isbnandaddxbutton = ft.Row([isbn_textfield, add_X_button])

    image_col = ft.Column()

    add_image_button = gui.fButton("Adicionar Imagem", icon=ft.Icons.IMAGE)

    pack_info_button = gui.fButton("Empacotar Informações", icon=ft.Icons.SEND_OUTLINED)
    pack_info_button.align = ft.Alignment.BOTTOM_RIGHT
    pack_info_button.bgcolor = "green"

    book_info_column = ft.Column(
        [header, isbnandaddxbutton, image_col, add_image_button, pack_info_button]
    )
    pack = gui.fField(content=book_info_column)

    pack_column = ft.Column([pack])

    register_column = ft.Column([])

    logs_column = ft.Column([])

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

    def HandleConfigButton():
        page.clean()
        page.add(user_settings.SettingsView(page, on_back=LoadGUI))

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

    conifg_button.on_click = HandleConfigButton

    add_X_button.on_click = lambda _: (
        AddXToATextFieldAlsoKnowAsTheMostElaboratedcommaUsefullAndDescriptiveFuncitonToEverExists(
            isbn_textfield
        )
    )

    navbar.on_change = LoadGUI
    page.navigation_bar = navbar
    page.appbar = appbar
    page.scroll = ft.ScrollMode.AUTO
    page.bgcolor = stl.background_color
    page.theme_mode = ft.ThemeMode.SYSTEM
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    page.add(pack_column)


if __name__ == "__main__":
    ft.run(main)
