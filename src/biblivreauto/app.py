import flet as ft

from fletutility import gui, user_settings
from fletutility import style_colors as stl

from . import configuration as configs
from . import infosearch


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
            self.selected_checkbox = gui.fCheckBox()
            self.remove_button = gui.fButton("Remover pacote")
            self.remove_button.bgcolor = stl.attention_color
            self.edit_button = gui.fButton("Editar pacote")

            final_isbn_edit_checkbox_row = ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            )
            infos_column = ft.Column([final_isbn_edit_checkbox_row])

            if self.isbn:
                final_isbn_edit_checkbox_row.controls.append(
                    ft.Text(
                        f"ISBN: {self.isbn}",
                        color=stl.text_color,
                        size=15,
                        weight=ft.FontWeight.BOLD,
                    )
                )
            if self.image_path:
                infos_column.controls.append(ft.Image(self.image_path))

                final_isbn_edit_checkbox_row.controls.append(self.selected_checkbox)

            infos_column.controls.append(
                ft.Row(
                    [self.remove_button, self.edit_button],
                    alignment=ft.MainAxisAlignment.CENTER,
                )
            )

            super().__init__(infos_column, widt=500)

            def handle_click(_):
                self.SetSelected(not self.selected)

            def remove_package(_):
                if self in pack_column.controls:
                    pack_column.controls.remove(self)
                    UpdatePackButtons()

            self.on_click = handle_click
            self.selected_checkbox.on_change = lambda _: self.SetSelected(
                bool(self.selected_checkbox.value)
            )
            self.remove_button.on_click = remove_package

        def SetSelected(self, selected: bool):
            self.selected = selected
            self.selected_checkbox.value = selected
            border_width = 2 if selected else 1
            border_color = stl.lead_color if selected else stl.text_color
            self.border = ft.Border.all(border_width, border_color)
            self.update()

    # NavigationBar locations columns
    select_all_button = gui.fButton("Selecionar Todos")
    send_selected_button = gui.fButton("Enviar Selecionados")
    send_selected_button.bgcolor = "green"
    select_all_button_bottom = gui.fButton("Selecionar Todos")
    send_selected_button_bottom = gui.fButton("Enviar Selecionados")
    send_selected_button_bottom.bgcolor = "green"

    top_pack_buttons = ft.Row(
        [select_all_button, send_selected_button],
        alignment=ft.MainAxisAlignment.CENTER,
        visible=False,
    )
    bottom_pack_buttons = ft.Row(
        [select_all_button_bottom, send_selected_button_bottom],
        alignment=ft.MainAxisAlignment.CENTER,
        visible=False,
    )

    pack_column = ft.Column(
        [
            pack,
            top_pack_buttons,
            PackedInfo("123456789", "BookExample.jpg"),
            bottom_pack_buttons,
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    nothing_title_text = ft.Text(
        "Nada para cadastrar.",
        size=30,
        color=stl.lead_color,
        weight=ft.FontWeight.BOLD,
    )
    nothing_description_text = ft.Text(
        "Empacote as informações do livro na seção Empacotar para cadastrar livros.",
        size=14,
        color=stl.secondary_text_color,
    )
    nothing_message = ft.Column(
        [
            nothing_title_text,
            nothing_description_text,
        ]
    )

    test_search_button = gui.fButton("Clique para iniciar o teste")
    register_column = ft.Column(
        [nothing_message, test_search_button],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        expand=True,
    )
    logs_column = ft.Column([])
    registration_active = False
    test_index = 0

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
            log_color = stl.warning_color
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

    def UpdateNothingText():
        if configs.is_auto_register_enabled():
            nothing_title_text.value = "Cadastro automático está ligado"
            nothing_description_text.value = (
                "Os livros analisados serão cadastrados sem pedir.\n"
                "Se não quiser isso, desative nas configurações."
            )
        else:
            nothing_title_text.value = "Nada para cadastrar."
            nothing_description_text.value = "Empacote as informações do livro na seção Empacotar para cadastrar livros."

    def LoadGUI(_=None):
        page.appbar = appbar
        page.navigation_bar = navbar
        page.vertical_alignment = ft.MainAxisAlignment.START
        page.clean()
        match navbar.selected_index:
            case 0:
                page.add(pack_column)
            case 1:
                UpdateNothingText()
                page.vertical_alignment = (
                    ft.MainAxisAlignment.START
                    if registration_active
                    else ft.MainAxisAlignment.CENTER
                )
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

    def SelectAllPackages(_):
        all_selected = True
        for control in pack_column.controls:
            if isinstance(control, PackedInfo) and control.selected == False:
                all_selected = False
                control.SetSelected(True)
        if all_selected:
            for control in pack_column.controls:
                if isinstance(control, PackedInfo):
                    control.SetSelected(False)
        page.update()

    def UpdatePackButtons():
        packages = [
            control
            for control in pack_column.controls
            if isinstance(control, PackedInfo)
        ]
        top_pack_buttons.visible = bool(packages)
        bottom_pack_buttons.visible = len(packages) > 3
        page.update()

    async def HandleRegistrationDecision(
        result: infosearch.SearchResult,
        rejected: bool,
    ):
        nonlocal test_index
        if rejected:
            Log(
                "Cancelamento",
                f"O pacote {result['pack']} foi rejeitado",
                is_warning=True,
            )
        else:
            Log("Cadastro", f"O pacote {result['pack']} foi cadastrado.")

        test_index += 1
        await LoadNextTest()

    async def LoadNextTest():
        nonlocal registration_active
        if test_index >= infosearch.TEMPORARY_TEST_COUNT:
            registration_active = False
            test_search_button.disabled = False
            register_column.controls = [nothing_message, test_search_button]
            if navbar.selected_index == 1:
                page.vertical_alignment = ft.MainAxisAlignment.CENTER
                page.update()
            return

        page.vertical_alignment = ft.MainAxisAlignment.CENTER
        register_column.controls = [infosearch.loading_control()]
        if navbar.selected_index == 1:
            page.update()

        result = await infosearch.run_temporary_test(test_index)
        register_column.controls = [
            infosearch.registration_view(result, HandleRegistrationDecision)
        ]
        if navbar.selected_index == 1:
            page.update()

    async def RunTemporarySearchTest(_):
        nonlocal registration_active, test_index
        registration_active = True
        test_index = 0
        test_search_button.disabled = True
        await LoadNextTest()

    # Functions assignment
    conifg_button.on_click = HandleConfigButton

    add_X_button.on_click = lambda _: (
        AddXToATextFieldAlsoKnowAsTheMostElaboratedcommaUsefullAndDescriptiveFuncitonToEverExists(
            isbn_textfield
        )
    )
    show_more_button.on_click = ShowMoreInfo
    show_less_button.on_click = ShowLessInfo
    select_all_button.on_click = SelectAllPackages
    select_all_button_bottom.on_click = SelectAllPackages
    test_search_button.on_click = RunTemporarySearchTest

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
    UpdatePackButtons()


if __name__ == "__main__":
    ft.run(main)
