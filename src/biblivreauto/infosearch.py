import asyncio
import json
from collections.abc import Awaitable, Callable
from typing import Literal, TypedDict
from urllib.parse import quote
from urllib.request import Request, urlopen

import flet as ft

from fletutility import gui
from fletutility import style_colors as stl

from . import geminiapicall

SearchType = Literal["image", "isbn", "both"]


class SearchTest(TypedDict):
    pack: str
    isbn: str
    image_path: str | None
    image_fields: dict[str, str] | None
    isbn_results: dict[str, dict[str, str]] | None


class SearchResult(SearchTest):
    search_type: SearchType


DecisionHandler = Callable[[SearchResult, bool, dict[str, str]], Awaitable[None]]


_TEST_RESULTS: tuple[SearchTest, ...] = (
    {
        "pack": "A Hora da Estrela",
        "isbn": "9788535914061",
        "image_path": "/imagens/teste_01.jpg",
        "image_fields": {
            "Título": "A Hora da Estrela",
            "Autor": "Clarice Lispector",
            "CDD": "869.3",
            "Editora": "Rocco",
            "Ano": "1998",
            "ISBN": "9788535914061",
        },
        "isbn_results": None,
    },
    {
        "pack": "Capitães da Areia",
        "isbn": "9788535914061",
        "image_path": "/imagens/teste_03.jpg",
        "image_fields": {
            "Título": "Capitães da Areia",
            "Autor": "Jorge Amado",
            "CDD": "869.3",
            "Editora": "Companhia das Letras",
            "Ano": "2008",
            "ISBN": "9788535914061",
        },
        "isbn_results": {
            "Open Library": {
                "Título": "Capitães da Areia",
                "Autor": "Jorge Amado; posfácio Milton Hatoum",
                "Editora": "Companhia das Letras",
                "Ano": "2008",
                "ISBN": "9788535914061",
            },
            "BrasilAPI": {
                "Título": "Capitães da Areia",
                "Autor": "Jorge Leal Amado de Faria",
                "Editora": "Companhia das Letras",
                "Ano": "2008",
                "ISBN": "9788535914061",
            },
        },
    },
    {
        "pack": "O Alienista",
        "isbn": "9788525406958",
        "image_path": None,
        "image_fields": None,
        "isbn_results": {
            "Open Library": {
                "Título": "O Alienista",
                "Autor": "Machado de Assis",
                "Editora": "L&PM",
                "Ano": "2013",
                "ISBN": "9788525406958",
            },
            "BrasilAPI": {
                "Título": "O Alienista",
                "Autor": "Machado de Assis",
                "Editora": "L&PM",
                "Ano": "2013",
                "ISBN": "9788525406958",
            },
        },
    },
)
TEMPORARY_TEST_COUNT = len(_TEST_RESULTS)
REGISTER_FIELD_ORDER = ("Título", "Autor", "CDD", "Editora", "Ano", "ISBN")


def loading_control() -> ft.Container:
    return ft.Container(
        content=ft.Column(
            [
                ft.ProgressRing(color=stl.lead_color),
                ft.Text(
                    "Buscando informações do livro...",
                    color=stl.secondary_text_color,
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=16,
        ),
        alignment=ft.Alignment.CENTER,
        expand=True,
    )


def identify_search_type(test: SearchTest) -> SearchType:
    has_image_path = test["image_path"] is not None
    has_image_fields = test["image_fields"] is not None
    if has_image_path != has_image_fields:
        raise ValueError(
            "An image path and its search results must be provided together."
        )

    has_image = has_image_path and has_image_fields
    has_isbn = test["isbn_results"] is not None

    if has_image and has_isbn:
        return "both"
    if has_image:
        return "image"
    if has_isbn:
        return "isbn"
    raise ValueError("A test package must have image or ISBN search results.")


async def run_temporary_test(test_index: int) -> SearchResult:
    await asyncio.sleep(3)
    test = _TEST_RESULTS[test_index]
    return {**test, "search_type": identify_search_type(test)}


def _request_json(url: str) -> dict:
    request = Request(url, headers={"User-Agent": "BibLivreAuto/0.1"})
    with urlopen(request, timeout=15) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected a JSON object from {url}.")
    return payload


async def _fetch_json(url: str) -> tuple[dict | None, str | None]:
    try:
        return await asyncio.to_thread(_request_json, url), None
    except (
        OSError,
        TimeoutError,
        UnicodeDecodeError,
        json.JSONDecodeError,
        ValueError,
    ) as error:
        return None, str(error)


def _string_value(value: object) -> str | None:
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, int):
        return str(value)
    if isinstance(value, list):
        values = [text for item in value if (text := _string_value(item))]
        return ", ".join(values) or None
    return None


def _openlibrary_fields(payload: dict, isbn: str) -> dict[str, str]:
    authors = _string_value(payload.get("by_statement"))
    if not authors:
        authors = _string_value(payload.get("authors"))

    fields: dict[str, str] = {"ISBN": isbn}
    for label, value in (
        ("Título", payload.get("title") or payload.get("full_title")),
        ("Autor", authors),
        ("Editora", payload.get("publishers")),
        ("Ano", payload.get("publish_date")),
    ):
        text = _string_value(value)
        if text:
            fields[label] = text
    return fields


def _brasilapi_fields(payload: dict, isbn: str) -> dict[str, str]:
    fields: dict[str, str] = {"ISBN": _string_value(payload.get("isbn")) or isbn}
    for label, value in (
        ("Título", payload.get("title")),
        ("Autor", payload.get("authors")),
        ("Editora", payload.get("publisher")),
        ("Ano", payload.get("year")),
    ):
        text = _string_value(value)
        if text:
            fields[label] = text
    return fields


async def search_by_isbn(isbn: str) -> SearchResult:
    normalized_isbn = isbn.strip().replace("-", "").replace(" ", "").upper()
    if not normalized_isbn:
        raise ValueError("ISBN cannot be empty.")

    encoded_isbn = quote(normalized_isbn, safe="")
    urls = {
        "Open Library": f"https://openlibrary.org/isbn/{encoded_isbn}.json",
        "BrasilAPI": f"https://brasilapi.com.br/api/isbn/v1/{encoded_isbn}",
    }
    responses = await asyncio.gather(*(_fetch_json(url) for url in urls.values()))

    isbn_results: dict[str, dict[str, str]] = {}
    failures: list[str] = []
    for (provider, _), (payload, error) in zip(urls.items(), responses, strict=True):
        if payload is None:
            failures.append(f"{provider}: {error}")
        elif provider == "Open Library":
            isbn_results[provider] = _openlibrary_fields(payload, normalized_isbn)
        else:
            isbn_results[provider] = _brasilapi_fields(payload, normalized_isbn)

    if not isbn_results:
        details = "; ".join(failures)
        raise LookupError(f"Could not find ISBN information. {details}")

    title = next(
        (
            fields["Título"]
            for fields in isbn_results.values()
            if fields.get("Título")
        ),
        normalized_isbn,
    )
    return {
        "pack": title,
        "isbn": normalized_isbn,
        "image_path": None,
        "image_fields": None,
        "isbn_results": isbn_results,
        "search_type": "isbn",
    }


def preferred_isbn_fields(result: SearchResult) -> dict[str, str]:
    fields = (result["image_fields"] or {}).copy()
    provider_results = result["isbn_results"]
    if provider_results:
        _, provider_fields = max(
            provider_results.items(),
            key=lambda item: (len(item[1]), item[0] == "BrasilAPI"),
        )
        fields.update(provider_fields)
    if not fields:
        raise ValueError("Search results must include book information.")
    return fields


async def search_by_image(
    image_path: str,
    isbn: str | None = None,
) -> SearchResult:
    image_fields = await geminiapicall.extract_book_fields(image_path)
    normalized_isbn = (
        isbn.strip().replace("-", "").replace(" ", "").upper() if isbn else ""
    )

    isbn_results = None
    if normalized_isbn:
        image_fields["ISBN"] = normalized_isbn
        isbn_result = await search_by_isbn(normalized_isbn)
        isbn_results = isbn_result["isbn_results"]

    title = image_fields.get("Título") or normalized_isbn or image_path
    return {
        "pack": title,
        "isbn": normalized_isbn or image_fields.get("ISBN", ""),
        "image_path": image_path,
        "image_fields": image_fields,
        "isbn_results": isbn_results,
        "search_type": "both" if isbn_results else "image",
    }


async def search_package(isbn: str | None, image_path: str | None) -> SearchResult:
    if image_path:
        return await search_by_image(image_path, isbn)
    if isbn:
        return await search_by_isbn(isbn)
    raise ValueError("A package must include an image or ISBN.")


def registration_view(
    result: SearchResult,
    on_decision: DecisionHandler,
) -> ft.Control:
    fields = {label: gui.fTextField(label, True) for label in REGISTER_FIELD_ORDER}
    fields["Título"].margin = ft.Margin(top=5)
    for field in fields.values():
        field.expand = True

    def accept_field(label: str, values: dict[str, str]) -> None:
        fields[label].value = values[label]
        fields[label].update()

    def suggestion_panel(
        title: str,
        values: dict[str, str],
        retry_label: str | None = None,
        on_retry: Callable[[], None] | None = None,
    ) -> ft.Container:
        suggestion_rows = []
        for label in REGISTER_FIELD_ORDER:
            if label not in values:
                continue

            def accept_one(_, field: str = label) -> None:
                accept_field(field, values)

            suggestion_rows.append(
                ft.Container(
                    content=ft.Text(
                        f"{label}: {values[label]}",
                        color=stl.text_color,
                    ),
                    on_click=accept_one,
                )
            )

        accept_all_button = gui.fButton("Aceitar todos")

        def accept_all(_):
            for label in REGISTER_FIELD_ORDER:
                if label in values:
                    accept_field(label, values)

        accept_all_button.on_click = accept_all

        actions = [accept_all_button]
        if retry_label is not None and on_retry is not None:
            retry_button = gui.fButton(retry_label)
            retry_button.on_click = lambda _: on_retry()
            actions.append(retry_button)

        return ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        title,
                        color=stl.secondary_text_color,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Column(
                        suggestion_rows,
                        spacing=12,
                        scroll=ft.ScrollMode.AUTO,
                        expand=True,
                    ),
                    ft.Row(
                        actions,
                        wrap=True,
                    ),
                ],
                spacing=12,
                expand=True,
            ),
            border=ft.Border.all(1, stl.lead_color),
            border_radius=5,
            padding=10,
            expand=True,
        )

    showing_isbn_results = result["search_type"] == "isbn"
    left_content = ft.Column(height=390)
    acceptance_hint = ft.Text(
        "Clique nos valores para aceitar individualmente",
        color=stl.secondary_text_color,
    )
    left_panel_content = ft.Column(
        [left_content, acceptance_hint],
        spacing=0,
    )
    left_panel = gui.fField(left_panel_content, widt=650, heigt=450)
    left_panel.margin = 6

    def show_isbn_results() -> None:
        nonlocal showing_isbn_results
        showing_isbn_results = True
        render_left_panel()
        left_panel.update()

    def show_image_results(_) -> None:
        nonlocal showing_isbn_results
        showing_isbn_results = False
        render_left_panel()
        left_panel.update()

    def render_left_panel() -> None:
        if showing_isbn_results:
            isbn_results = result["isbn_results"]
            if isbn_results is None:
                raise ValueError("An ISBN search must include provider results.")
            provider_panels: list[ft.Control] = [
                suggestion_panel(
                    f"{provider} - ISBN: {result['isbn']}",
                    values,
                )
                for provider, values in isbn_results.items()
            ]
            left_content.controls = [ft.Row(provider_panels)]

            if result["search_type"] == "both":
                back_button = gui.fButton("Retornar resultados da imagem")
                back_button.on_click = show_image_results
                left_content.controls.append(back_button)
            return

        image_fields = result["image_fields"]
        if image_fields is None:
            raise ValueError("An image search must include image results.")
        left_content.controls = [
            suggestion_panel(
                f"Informações extraídas da imagem: {result['image_path']}",
                image_fields,
                "Tentar busca por ISBN" if result["search_type"] == "both" else None,
                show_isbn_results if result["search_type"] == "both" else None,
            )
        ]

    render_left_panel()

    register_fields = ft.Container(
        content=ft.Column(
            list(fields.values()),
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
        expand=True,
    )
    reject_button = gui.fButton("Recusar e ir para o próximo")
    reject_button.bgcolor = stl.attention_color
    register_button = gui.fButton("Cadastrar")
    submitted = False

    async def submit_registration(rejected: bool) -> None:
        nonlocal submitted
        if submitted:
            return
        submitted = True
        reject_button.disabled = True
        register_button.disabled = True
        values = {
            label: fields[label].value or ""
            for label in REGISTER_FIELD_ORDER
        }
        await on_decision(result, rejected, values)

    async def reject_package(_):
        await submit_registration(rejected=True)

    async def register_package(_):
        await submit_registration(rejected=False)

    reject_button.on_click = reject_package
    register_button.on_click = register_package

    register_actions = ft.Row(
        [reject_button, register_button],
        wrap=True,
    )
    right_heading = ft.Text(
        "Preencha os campos para cadastrar",
        color=stl.secondary_text_color,
        weight=ft.FontWeight.BOLD,
    )

    right_content = ft.Column(
        [right_heading, register_fields, register_actions],
        spacing=12,
        expand=True,
    )
    right_panel = gui.fField(right_content, widt=500, heigt=450)
    right_panel.margin = 6

    return ft.Row(
        [left_panel, right_panel],
        wrap=True,
        spacing=0,
    )
