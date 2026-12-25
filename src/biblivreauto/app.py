import asyncio
import json
from pathlib import Path
from typing import Literal, TypedDict

import flet as ft

from fletutility import gui, user_settings
from fletutility import style_colors as stl

from . import configuration as configs
from . import infosearch


class LogEntry(TypedDict):
    title: str
    text: str
    rank: Literal["info", "warning", "error"]


LOGS_PATH = Path(__file__).with_name("logs.json")


def load_logs() -> list[LogEntry]:
    try:
        with LOGS_PATH.open(encoding="utf-8") as logs_file:
            data = json.load(logs_file)
    except FileNotFoundError:
        return []

    if not isinstance(data, list):
        raise TypeError("Log file must contain a JSON array.")

    logs: list[LogEntry] = []
    for entry in data:
        if (
            not isinstance(entry, dict)
            or not isinstance(entry.get("title"), str)
            or not isinstance(entry.get("text"), str)
            or entry.get("rank") not in {"info", "warning", "error"}
        ):
            raise TypeError("Log entries must contain a title, text, and valid rank.")
        logs.append(
            {
                "title": entry["title"],
                "text": entry["text"],
                "rank": entry["rank"],
            }
        )
    return logs


def save_logs(logs: list[LogEntry]) -> None:
    with LOGS_PATH.open("w", encoding="utf-8") as logs_file:
        json.dump(logs, logs_file, indent=4, ensure_ascii=False)
        logs_file.write("\n")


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

    image_col = ft.Column()  # type: ignore
    image_paths: list[str] = []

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
                if self in packed_info_column.controls:
                    packed_info_column.controls.remove(self)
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

    packed_info_column = ft.Column()

    pack_column = ft.Column(
        [
            pack,
            top_pack_buttons,
            packed_info_column,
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
    saved_logs = load_logs()
    registration_active = False
    test_index = 0
    registration_queue: list[infosearch.SearchResult] = []
    registration_queue_index = 0
    registration_auto_register = False

    # Functions
    async def PickImage(_):
        accepted_types = ["jpg", "jpeg", "png", "HEIC", "HEIF"]
        file_picker = ft.FilePicker()

        files = await file_picker.pick_files(
            "Envie imagens de fichas catalográficas",
            allowed_extensions=accepted_types,
            allow_multiple=True,
        )

        if files:
            image_paths[:] = [file.path for file in files if file and file.path]
            image_col.controls = [ft.Image(path) for path in image_paths]
            muliple_images = len(image_paths) > 1
            isbn_textfield.disabled = muliple_images
            isbn_textfield.color = (
                stl.secondary_text_color if muliple_images else stl.text_color
            )
            page.update()

    def Log(
        title: str,
        text,
        is_error: bool = False,
        is_warning: bool = False,
        col=logs_column,
        persist: bool = True,
        entry: LogEntry | None = None,
    ):
        rank: Literal["info", "warning", "error"] = "info"
        if is_error:
            rank = "error"
        if is_warning:
            rank = "warning"

        log_entry: LogEntry = entry or {
            "title": title,
            "text": str(text),
            "rank": rank,
        }
        if persist and col is logs_column:
            saved_logs.append(log_entry)
            try:
                save_logs(saved_logs)
            except OSError as error:
                page.show_dialog(
                    ft.SnackBar(
                        content=ft.Text(
                            f"Não foi possível salvar o registro: {error}",
                            color=stl.button_text_color,
                        ),
                        bgcolor=stl.attention_color,
                    )
                )

        log_color = stl.lead_color
        if log_entry["rank"] == "error":
            log_color = stl.attention_color
        if log_entry["rank"] == "warning":
            log_color = stl.secondary_attention_color
        log_title = ft.Text(
            log_entry["title"], size=16, color=log_color, weight=ft.FontWeight.BOLD
        )
        log_text = ft.Text(log_entry["text"], color=stl.text_color)

        log_dispense = gui.fButton("Dispensar")
        log_dispense.align = ft.Alignment.BOTTOM_RIGHT

        log_field = gui.fField(ft.Column([log_title, log_text, log_dispense]), widt=500)

        def _dispense():
            saved_index = next(
                (
                    index
                    for index, saved_entry in enumerate(saved_logs)
                    if saved_entry is log_entry
                ),
                None,
            )
            if saved_index is not None:
                saved_logs.pop(saved_index)
                try:
                    save_logs(saved_logs)
                except OSError as error:
                    saved_logs.insert(saved_index, log_entry)
                    page.show_dialog(
                        ft.SnackBar(
                            content=ft.Text(
                                f"Não foi possível atualizar os registros: {error}",
                                color=stl.button_text_color,
                            ),
                            bgcolor=stl.attention_color,
                        )
                    )
                    return
            col.controls.remove(log_field)

        log_dispense.on_click = _dispense
        col.controls.append(log_field)

    for saved_entry in saved_logs:
        Log(
            saved_entry["title"],
            saved_entry["text"],
            col=logs_column,
            persist=False,
            entry=saved_entry,
        )

    def AddXToATextFieldAlsoKnowAsTheMostElaboratedcommaUsefullAndDescriptiveFuncitonToEverExists(
        TheTextFieldToInsertAXOn,
    ):
        TheTextFieldToInsertAXOn.value += "X"

    def HandleConfigButton(_):
        page.clean()
        page.vertical_alignment = ft.MainAxisAlignment.START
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
                page.vertical_alignment = ft.MainAxisAlignment.CENTER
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
        for control in packed_info_column.controls:
            if isinstance(control, PackedInfo) and control.selected == False:
                all_selected = False
                control.SetSelected(True)
        if all_selected:
            for control in packed_info_column.controls:
                if isinstance(control, PackedInfo):
                    control.SetSelected(False)
        page.update()

    def UpdatePackButtons():
        packages = [
            control
            for control in packed_info_column.controls
            if isinstance(control, PackedInfo)
        ]
        top_pack_buttons.visible = bool(packages)
        bottom_pack_buttons.visible = len(packages) > 3
        page.update()

    def LogRegistrationDecision(
        result: infosearch.SearchResult,
        rejected: bool,
        values: dict[str, str],
    ):
        if rejected:
            Log(
                "Cancelamento",
                f"O pacote {result['pack']} foi rejeitado",
                is_warning=True,
            )
            return

        registration_log = "\n".join(
            [
                "Livro registrado:",
                f"Nome: {values.get('Título', '')}",
                f"Autor: {values.get('Autor', '')}",
                f"CDD: {values.get('CDD', '')}",
                f"Editora: {values.get('Editora', '')}",
                f"Ano: {values.get('Ano', '')}",
                f"ISBN: {values.get('ISBN', '')}",
            ]
        )
        Log("Cadastro", registration_log)

    async def HandleQueuedRegistrationDecision(
        result: infosearch.SearchResult,
        rejected: bool,
        values: dict[str, str],
    ):
        nonlocal registration_queue_index
        LogRegistrationDecision(result, rejected, values)
        registration_queue_index += 1
        await LoadNextRegistration()

    async def LoadNextRegistration():
        nonlocal registration_active, registration_queue_index
        while registration_queue_index < len(registration_queue):
            result = registration_queue[registration_queue_index]
            if registration_auto_register:
                LogRegistrationDecision(
                    result,
                    rejected=False,
                    values=infosearch.preferred_isbn_fields(result),
                )
                registration_queue_index += 1
                continue

            register_column.controls = [
                infosearch.registration_view(result, HandleQueuedRegistrationDecision)
            ]
            if navbar.selected_index == 1:
                page.update()
            return

        registration_active = False
        register_column.controls = [nothing_message, test_search_button]
        if navbar.selected_index == 1:
            page.update()

    async def SendSelectedPackages(_):
        nonlocal registration_active, registration_auto_register
        nonlocal registration_queue, registration_queue_index

        selected_packages = [
            control
            for control in packed_info_column.controls
            if isinstance(control, PackedInfo) and control.selected
        ]
        if not selected_packages:
            gui.fSnackBar(
                page,
                "Selecione ao menos um pacote para enviar",
                ft.Icon(ft.Icons.WARNING_AMBER),
                is_warning=True,
            )
            return

        for package in selected_packages:
            packed_info_column.controls.remove(package)
        UpdatePackButtons()

        registration_queue = []
        registration_queue_index = 0
        registration_auto_register = configs.is_auto_register_enabled()
        registration_active = True
        register_column.controls = [infosearch.loading_control()]
        navbar.selected_index = 1
        LoadGUI()
        page.update()

        if registration_auto_register:
            status = "As informações estão sendo pesquisadas e sendo cadastradas"
        else:
            status = (
                "As informações estão sendo pesquisadas e esperando para serem aceitas"
            )
        gui.fSnackBar(page, status, ft.Icon(ft.Icons.INFO_OUTLINE), is_warning=False)

        lookups = await asyncio.gather(
            *(
                infosearch.search_package(package.isbn, package.image_path)
                for package in selected_packages
            ),
            return_exceptions=True,
        )
        failed_packages = []
        failure_messages = []
        for package, lookup in zip(selected_packages, lookups, strict=True):
            if isinstance(lookup, BaseException):
                if not isinstance(lookup, Exception):
                    raise lookup
                failed_packages.append(package)
                label = package.isbn or package.image_path or "Pacote"
                failure_messages.append(f"{label}: {lookup}")
            else:
                registration_queue.append(lookup)

        for package in failed_packages:
            package.selected = False
            package.selected_checkbox.value = False
            package.border = ft.Border.all(1, stl.text_color)
        packed_info_column.controls.extend(failed_packages)
        UpdatePackButtons()

        if failure_messages:
            gui.fSnackBar(
                page,
                "Não foi possível pesquisar: " + "; ".join(failure_messages),
                ft.Icon(ft.Icons.WARNING_AMBER),
                is_warning=True,
            )

        if registration_queue:
            await LoadNextRegistration()
        else:
            registration_active = False
            register_column.controls = [nothing_message, test_search_button]
            if navbar.selected_index == 1:
                page.update()

    def HandlePackInfo(_):
        isbn = (isbn_textfield.value or "").strip()

        if not image_paths and not isbn:
            gui.fSnackBar(
                page,
                "Coloque imagens ou ISBN antes de empacotar as informações",
                ft.Icon(ft.Icons.WARNING_AMBER),
                is_warning=True,
            )
            return

        def is_valid_isbn(value: str = isbn) -> bool:
            cleaned = value.replace("-", "").replace(" ", "").upper()

            if len(cleaned) == 10:
                if not cleaned[:9].isdigit():
                    return False
                if cleaned[9] not in "0123456789X":
                    return False

                total = sum((10 - i) * int(ch) for i, ch in enumerate(cleaned[:9]))
                check = 10 if cleaned[9] == "X" else int(cleaned[9])
                return (total + check) % 11 == 0

            if len(cleaned) == 13 and cleaned.isdigit():
                total = sum(
                    int(ch) * (1 if i % 2 == 0 else 3)
                    for i, ch in enumerate(cleaned[:12])
                )
                check = (10 - (total % 10)) % 10
                return check == int(cleaned[12])

            return False

        if not is_valid_isbn() and not isbn_textfield.disabled and isbn:
            gui.fSnackBar(
                page,
                "O ISBN não está correto. Verifique se digitou certo.",
                ft.Icon(ft.Icons.WARNING_AMBER),
                is_warning=True,
            )
            return
        if len(image_paths) > 1:
            packed_info_column.controls.extend(
                PackedInfo(image_path=image_path) for image_path in image_paths
            )
        else:
            packed_info_column.controls.append(
                PackedInfo(
                    isbn=isbn or None,
                    image_path=image_paths[0] if image_paths else None,
                )
            )

        isbn_textfield.value = ""
        image_paths.clear()
        image_col.controls.clear()
        isbn_textfield.disabled = False
        isbn_textfield.color = stl.text_color
        UpdatePackButtons()

    async def HandleRegistrationDecision(
        result: infosearch.SearchResult,
        rejected: bool,
        values: dict[str, str],
    ):
        nonlocal test_index
        LogRegistrationDecision(result, rejected, values)
        test_index += 1
        await LoadNextTest()

    async def LoadNextTest():
        nonlocal registration_active
        if test_index >= infosearch.TEMPORARY_TEST_COUNT:
            registration_active = False
            test_search_button.disabled = False
            register_column.controls = [nothing_message, test_search_button]
            if navbar.selected_index == 1:
                page.update()
            return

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
    send_selected_button.on_click = SendSelectedPackages
    send_selected_button_bottom.on_click = SendSelectedPackages
    test_search_button.on_click = RunTemporarySearchTest
    add_image_button.on_click = PickImage
    pack_info_button.on_click = HandlePackInfo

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
