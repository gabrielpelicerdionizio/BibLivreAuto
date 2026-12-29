import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal, TypedDict

import flet as ft

from fletutility import gui, user_settings
from fletutility import style_colors as stl
from fletutility.language import translate

from . import biblivreregister, infosearch
from . import configuration as configs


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
            ft.NavigationBarDestination(
                icon=ft.Icons.MENU_BOOK, label=translate("Package")
            ),
            ft.NavigationBarDestination(
                icon=ft.Icons.SEND, label=translate("Register")
            ),
            ft.NavigationBarDestination(icon=ft.Icons.LIST, label=translate("Logs")),
        ],
    )

    show_more_button = ft.TextButton(
        ft.Text(translate("Show more"), size=14, color=stl.lead_color)
    )
    show_less_button = ft.TextButton(
        ft.Text(translate("Show less"), size=14, color=stl.lead_color),
        visible=False,
    )
    additional_info = ft.Column(
        [
            ft.Text(
                translate(
                    "ISBN lookup is faster but less accurate. The photo uses AI to "
                    "extract the information, which may use tokens depending on your "
                    "Gemini API plan."
                ),
                color=stl.secondary_text_color,
                size=14,
            ),
            ft.Text(
                translate(
                    "You can send several photos at once (without an ISBN). If the "
                    "catalog card has no ISBN, add a photo and the ISBN; AI will "
                    "read the photo and ISBN search will add more data."
                ),
                color=stl.secondary_text_color,
                size=14,
            ),
            ft.Text(
                translate(
                    "When finished, package the information to register later. "
                    "Repeat as many times as needed."
                ),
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
                translate("Book information"),
                color=stl.lead_color,
                weight=ft.FontWeight.BOLD,
                size=30,
            ),
            ft.Row(
                [
                    ft.Text(
                        translate(
                            "Enter the book ISBN or add a photo of its cataloging card."
                        ),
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

    add_X_button = gui.fButton("Add X")
    isbn_textfield = gui.fTextField("ISBN", keyboardtype=ft.KeyboardType.NUMBER)
    holding_count_textfield = gui.fTextField(
        "Number of copies",
        keyboardtype=ft.KeyboardType.NUMBER,
    )
    holding_count_textfield.value = "1"
    holding_count_textfield.width = 190

    isbnandaddxbutton = ft.Row(
        [isbn_textfield, add_X_button],
        wrap=True,
    )

    image_col = ft.Column()  # type: ignore
    image_paths: list[str] = []

    add_image_button = gui.fButton("Add image", icon=ft.Icons.IMAGE)

    pack_info_button = gui.fButton(
        "Package information", icon=ft.Icons.SEND_OUTLINED
    )
    pack_info_button.align = ft.Alignment.BOTTOM_RIGHT
    pack_info_button.bgcolor = "green"

    book_info_column = ft.Column(
        [
            header,
            isbnandaddxbutton,
            holding_count_textfield,
            image_col,
            add_image_button,
            pack_info_button,
        ]
    )
    pack = gui.fField(content=book_info_column)

    class PackedInfo(gui.fField):
        def __init__(
            self,
            isbn: str | None = None,
            image_path: str | None = None,
            holding_count: int = 1,
        ):
            self.isbn = isbn
            self.image_path = image_path
            self.holding_count = holding_count
            self.selected = False
            self.selected_checkbox = gui.fCheckBox()
            self.remove_button = gui.fButton("Remove package")
            self.remove_button.bgcolor = stl.attention_color
            self.edit_button = gui.fButton("Edit package")

            final_isbn_edit_checkbox_row = ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            )
            infos_column = ft.Column([final_isbn_edit_checkbox_row])

            if self.isbn:
                final_isbn_edit_checkbox_row.controls.append(
                    ft.Text(
                        translate("ISBN: {isbn}", isbn=self.isbn),
                        color=stl.text_color,
                        size=15,
                        weight=ft.FontWeight.BOLD,
                    )
                )
            final_isbn_edit_checkbox_row.controls.append(
                ft.Text(
                    translate(
                        "Number of copies: {count}",
                        count=self.holding_count,
                    ),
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
    select_all_button = gui.fButton("Select all")
    send_selected_button = gui.fButton("Send selected")
    send_selected_button.bgcolor = "green"
    select_all_button_bottom = gui.fButton("Select all")
    send_selected_button_bottom = gui.fButton("Send selected")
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
        translate("Nothing to register."),
        size=30,
        color=stl.lead_color,
        weight=ft.FontWeight.BOLD,
    )
    nothing_description_text = ft.Text(
        translate(
            "Package book information in the Package section to register books."
        ),
        size=14,
        color=stl.secondary_text_color,
    )
    nothing_message = ft.Column(
        [
            nothing_title_text,
            nothing_description_text,
        ]
    )

    test_search_button = gui.fButton("Click to start the test")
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
    registration_reviewed: list[
        tuple[infosearch.SearchResult, dict[str, str]]
    ] = []

    # Functions
    def require_gemini_for_images() -> bool:
        if not configs.get_configurations()["gemini_api"].strip():
            message = translate(
                "A Gemini API key is a credential that lets this app use Gemini AI "
                "to read bibliographic details from catalog-card photos. It is needed "
                "to add photos. Get a key at "
                "Google AI Studio: https://aistudio.google.com/app/apikey, then enter it "
                "in Settings under Gemini API key."
            )
            api_key_url = "https://aistudio.google.com/app/apikey"
            before, link, after = message.partition(api_key_url)
            if not link:
                raise ValueError("The Gemini API-key message must contain its link.")
            gui.fAlertDialog(
                page,
                "Gemini API key required",
                [
                    ft.Text(
                        spans=[
                            ft.TextSpan(text=before),
                            ft.TextSpan(
                                text=api_key_url,
                                url=api_key_url,
                                style=ft.TextStyle(
                                    color=stl.lead_color,
                                    decoration=ft.TextDecoration.UNDERLINE,
                                ),
                            ),
                            ft.TextSpan(text=after),
                        ],
                        color=stl.text_color,
                    )
                ],
            )
            return False
        return True

    async def PickImage(_):
        if not require_gemini_for_images():
            return

        accepted_types = ["jpg", "jpeg", "png", "HEIC", "HEIF"]
        file_picker = ft.FilePicker()

        files = await file_picker.pick_files(
            translate("Select cataloging card images"),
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
            holding_count_textfield.disabled = muliple_images
            holding_count_textfield.color = (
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
            "title": translate(title),
            "text": translate(str(text)),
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
                            translate("Could not save log: {error}", error=error),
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

        log_dispense = gui.fButton("Dismiss")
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
                                translate(
                                    "Could not update logs: {error}",
                                    error=error,
                                ),
                                color=stl.button_text_color,
                            ),
                            bgcolor=stl.attention_color,
                        )
                    )
                    return
            col.controls.remove(log_field)

        log_dispense.on_click = _dispense
        col.controls.insert(0, log_field)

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
            nothing_title_text.value = translate("Automatic registration is enabled")
            nothing_description_text.value = (
                translate(
                    "Analyzed books will be registered without asking.\n"
                    "Disable this in settings to turn it off."
                )
            )
        else:
            nothing_title_text.value = translate("Nothing to register.")
            nothing_description_text.value = translate(
                "Package book information in the Package section to register books."
            )

    def LoadGUI(_=None):
        page.appbar = appbar
        page.vertical_alignment = ft.MainAxisAlignment.START
        page.clean()
        if not biblivreregister.has_complete_setup():
            navbar.selected_index = 0
            page.navigation_bar = None
            page.add(
                ft.Column(
                    [
                        ft.Text(
                            translate("BibLivre setup required"),
                            size=24,
                            weight=ft.FontWeight.BOLD,
                            color=stl.lead_color,
                        ),
                        ft.Text(
                            translate(
                                "Navigation is unavailable until you configure a "
                                "valid BibLivre URL, username, password, and save a "
                                "mapping decision for every form field. Open Settings "
                                "with the gear icon, enter your BibLivre credentials, "
                                "inspect the registration form, review every field "
                                "(including fields you choose not to map), save the "
                                "field mappings, then save the settings."
                            ),
                            color=stl.secondary_text_color,
                            size=16,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=16,
                    width=700,
                )
            )
            return

        page.navigation_bar = navbar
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
                "Cancellation",
                translate("Package {pack} was rejected", pack=result["pack"]),
                is_warning=True,
            )
            return

        registration_log = "\n".join(
            [
                translate("Book registered:"),
                translate("Copies: {count}", count=result["holding_count"]),
            ]
            + [
                f"{translate(label)}: {value}"
                for label, value in values.items()
                if value.strip()
            ]
        )
        Log("Registration", registration_log)

    async def HandleQueuedRegistrationDecision(
        result: infosearch.SearchResult,
        rejected: bool,
        values: dict[str, str],
    ) -> bool:
        nonlocal registration_queue_index
        if rejected:
            LogRegistrationDecision(result, rejected, values)
        else:
            registration_reviewed.append((result, values))
        registration_queue_index += 1
        await LoadNextRegistration()
        return True

    async def RegisterReviewedBooks():
        nonlocal registration_active, registration_auto_register
        nonlocal registration_queue, registration_queue_index, registration_reviewed

        if not registration_reviewed:
            registration_active = False
            register_column.controls = [nothing_message, test_search_button]
            if navbar.selected_index == 1:
                page.update()
            return

        reviewed_books = registration_reviewed.copy()
        registration_reviewed.clear()
        settings = configs.get_configurations()
        browser_count = min(settings["concurrent_browsers"], len(reviewed_books))
        chunks = [
            list(range(worker_index, len(reviewed_books), browser_count))
            for worker_index in range(browser_count)
        ]

        def register_chunk(indices: list[int]) -> list[Exception | None]:
            return biblivreregister.register_books(
                [
                    (
                        reviewed_books[index][1],
                        reviewed_books[index][0]["holding_count"],
                    )
                    for index in indices
                ],
                headless=settings["headless"],
            )

        loading_state = gui.show_loading_screen(
            page,
            "Registering reviewed books...",
        )
        failed_books: list[infosearch.SearchResult] = []
        try:
            loop = asyncio.get_running_loop()
            outcomes: list[Exception | None] = [None] * len(reviewed_books)
            with ThreadPoolExecutor(max_workers=browser_count) as executor:
                worker_results = await asyncio.gather(
                    *(
                        loop.run_in_executor(executor, register_chunk, chunk)
                        for chunk in chunks
                    ),
                    return_exceptions=True,
                )

            for chunk, worker_result in zip(chunks, worker_results, strict=True):
                if isinstance(worker_result, BaseException):
                    if not isinstance(worker_result, Exception):
                        raise worker_result
                    for index in chunk:
                        outcomes[index] = worker_result
                    continue
                for index, error in zip(chunk, worker_result, strict=True):
                    outcomes[index] = error

            for (result, values), error in zip(
                reviewed_books,
                outcomes,
                strict=True,
            ):
                if error is not None:
                    Log(
                        "Registration failed",
                        translate(
                            "Could not register {pack}: {error}",
                            pack=result["pack"],
                            error=error,
                        ),
                        is_warning=True,
                    )
                    failed_books.append(result)
                else:
                    LogRegistrationDecision(result, rejected=False, values=values)
        finally:
            gui.restore_loading_screen(page, loading_state)

        registration_queue = failed_books + registration_queue
        registration_queue_index = 0
        registration_auto_register = False
        if registration_queue:
            register_column.controls = [
                infosearch.registration_view(
                    registration_queue[0],
                    HandleQueuedRegistrationDecision,
                )
            ]
            if navbar.selected_index == 1:
                page.update()
            if failed_books:
                gui.fSnackBar(
                    page,
                    "Some books could not be registered; review them and try again.",
                    ft.Icon(ft.Icons.WARNING_AMBER),
                    is_warning=True,
                )
            return

        registration_active = False
        register_column.controls = [nothing_message, test_search_button]
        if navbar.selected_index == 1:
            page.update()

    async def LoadNextRegistration():
        nonlocal registration_auto_register, registration_queue
        nonlocal registration_queue_index, registration_reviewed

        if registration_auto_register:
            results = registration_queue
            registration_queue = []
            registration_auto_register = False
            for result in results:
                try:
                    values = infosearch.preferred_isbn_fields(result)
                except Exception as error:
                    Log(
                        "Registration failed",
                        translate(
                            "Could not register {pack}: {error}",
                            pack=result["pack"],
                            error=error,
                        ),
                        is_warning=True,
                    )
                    registration_queue.append(result)
                else:
                    registration_reviewed.append((result, values))
            registration_queue_index = 0
            if registration_reviewed:
                await RegisterReviewedBooks()
            elif registration_queue:
                await LoadNextRegistration()
            else:
                registration_active = False
                register_column.controls = [nothing_message, test_search_button]
                if navbar.selected_index == 1:
                    page.update()
            return

        if registration_queue_index < len(registration_queue):
            result = registration_queue[registration_queue_index]
            register_column.controls = [
                infosearch.registration_view(result, HandleQueuedRegistrationDecision)
            ]
            if navbar.selected_index == 1:
                page.update()
            return

        registration_queue = []
        registration_queue_index = 0
        await RegisterReviewedBooks()

    async def SendSelectedPackages(_):
        nonlocal registration_active, registration_auto_register
        nonlocal registration_queue, registration_queue_index, registration_reviewed

        selected_packages = [
            control
            for control in packed_info_column.controls
            if isinstance(control, PackedInfo) and control.selected
        ]
        if not selected_packages:
            gui.fSnackBar(
                page,
                "Select at least one package to send.",
                ft.Icon(ft.Icons.WARNING_AMBER),
                is_warning=True,
            )
            return

        if any(package.image_path for package in selected_packages):
            if not require_gemini_for_images():
                return

        for package in selected_packages:
            packed_info_column.controls.remove(package)
        UpdatePackButtons()

        registration_queue = []
        registration_queue_index = 0
        registration_reviewed = []
        registration_auto_register = configs.is_auto_register_enabled()
        registration_active = True
        register_column.controls = [infosearch.loading_control()]
        navbar.selected_index = 1
        LoadGUI()
        page.update()

        if registration_auto_register:
            status = "Information is being researched and registered"
        else:
            status = "Information is being researched and waiting for your approval"
        gui.fSnackBar(page, status, ft.Icon(ft.Icons.INFO_OUTLINE), is_warning=False)

        lookups = await asyncio.gather(
            *(
                infosearch.search_package(
                    package.isbn,
                    package.image_path,
                    package.holding_count,
                )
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
                label = package.isbn or package.image_path or "Package"
                error_message = f"{label}: {type(lookup).__name__}: {lookup}"
                failure_messages.append(error_message)
                Log("Search error", error_message, is_error=True)
            else:
                label = package.isbn or package.image_path or "Package"
                for lookup_error in lookup["lookup_errors"]:
                    Log(
                        "Partial search failure",
                        f"{label}: {lookup_error}",
                        is_warning=True,
                    )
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
                translate(
                    "Search failed: {errors}",
                    errors="; ".join(failure_messages),
                ),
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
        holding_count_text = (holding_count_textfield.value or "1").strip()

        if image_paths and not require_gemini_for_images():
            return

        if not image_paths and not isbn:
            gui.fSnackBar(
                page,
                "Could not find any image or ISBN to package.",
                ft.Icon(ft.Icons.WARNING_AMBER),
                is_warning=True,
            )
            return

        if holding_count_textfield.disabled:
            holding_count = 1
        else:
            try:
                holding_count = int(holding_count_text)
            except ValueError:
                holding_count = 0
            if holding_count < 1:
                gui.fSnackBar(
                    page,
                    "The number of copies must be a positive integer.",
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
                "The ISBN is invalid. Check that it was entered correctly.",
                ft.Icon(ft.Icons.WARNING_AMBER),
                is_warning=True,
            )
            return
        if len(image_paths) > 1:
            packed_info_column.controls.extend(
                PackedInfo(image_path=image_path, holding_count=1)
                for image_path in image_paths
            )
        else:
            packed_info_column.controls.append(
                PackedInfo(
                    isbn=isbn or None,
                    image_path=image_paths[0] if image_paths else None,
                    holding_count=holding_count,
                )
            )

        isbn_textfield.value = ""
        holding_count_textfield.value = "1"
        image_paths.clear()
        image_col.controls.clear()
        isbn_textfield.disabled = False
        isbn_textfield.color = stl.text_color
        holding_count_textfield.disabled = False
        holding_count_textfield.color = stl.text_color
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
    LoadGUI()
    UpdatePackButtons()


if __name__ == "__main__":
    ft.run(main)
