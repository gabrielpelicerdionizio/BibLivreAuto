import asyncio
from collections.abc import Awaitable, Callable
from typing import Literal, TypedDict

import flet as ft

from fletutility import gui
from fletutility import style_colors as stl

SearchType = Literal["image", "isbn", "both"]


class SearchTest(TypedDict):
    pack: str
    isbn: str
    image_path: str | None
    image_fields: dict[str, str] | None
    isbn_results: dict[str, dict[str, str]] | None


class SearchResult(SearchTest):
    search_type: SearchType


DecisionHandler = Callable[[SearchResult, bool], Awaitable[None]]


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
        await on_decision(result, rejected)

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
