import json
import re
from pathlib import Path
from time import sleep
from typing import TypeAlias
from urllib.parse import urlsplit, urlunsplit

from playwright.sync_api import Locator, Page, sync_playwright

from fletutility.language import translate

from . import configuration

FieldTarget: TypeAlias = tuple[str, str]
FieldMapping: TypeAlias = dict[str, FieldTarget | None]
BookRegistration: TypeAlias = tuple[dict[str, str], int]
FIELD_MAPPING_PATH = Path.home() / ".biblivreauto" / "field_mapping.json"

MARC_SUBFIELDS: dict[str, tuple[str, str]] = {
    "ISBN": (r"ISBN\s*\(020\)", "a"),
    "Título": (r"Title principal\s*\(245\)", "a"),
    "Subtítulo": (r"Title principal\s*\(245\)", "b"),
    "Responsabilidade": (r"Title principal\s*\(245\)", "c"),
    "Autor": (r"Author - Personal name\s*\(100", "a"),
    "Código do autor": (r"Author - Personal name\s*\(100", "0"),
    "CDD": (r"Dewey Decimal Classification", "a"),
    "Edição": (r"Edition", "a"),
    "Local de publicação": (r"Publication, edition", "a"),
    "Editora": (r"Publication, edition", "b"),
    "Ano": (r"Publication, edition", "c"),
    "Descrição física": (r"Physical description\s*\(300\)", "a"),
    "Idioma": (r"Language code\s*\(041\)", "a"),
    "Resumo": (r"Summary notes\s*\(520\)", "a"),
    "Assuntos": (r"Subject - Topic\s*\(650\)", "a"),
}


def read_field_mapping() -> FieldMapping:
    try:
        with FIELD_MAPPING_PATH.open(encoding="utf-8") as mapping_file:
            data = json.load(mapping_file)
    except FileNotFoundError:
        return {}

    if not isinstance(data, dict):
        raise TypeError(translate("BibLivre field mapping must contain a JSON object."))

    mapping: FieldMapping = {}
    for label, target in data.items():
        if target is None:
            mapping[label] = None
        elif (
            isinstance(target, dict)
            and isinstance(target.get("group"), str)
            and isinstance(target.get("subfield"), str)
        ):
            mapping[label] = (target["group"], target["subfield"])
        else:
            raise TypeError(
                translate("Invalid BibLivre field mapping for {label}.", label=label)
            )
    return mapping


def write_field_mapping(mapping: FieldMapping) -> None:
    FIELD_MAPPING_PATH.parent.mkdir(parents=True, exist_ok=True)
    serialized = {
        label: (
            {"group": target[0], "subfield": target[1]} if target is not None else None
        )
        for label, target in mapping.items()
    }
    with FIELD_MAPPING_PATH.open("w", encoding="utf-8") as mapping_file:
        json.dump(serialized, mapping_file, indent=2, ensure_ascii=False)
        mapping_file.write("\n")


def _base_url(base_url: str) -> str:
    parts = urlsplit(base_url.strip())
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise ValueError(translate("Enter a valid BibLivre URL in settings."))
    return urlunsplit(
        (parts.scheme, parts.netloc, parts.path.rstrip("/") + "/", "", "")
    )


def has_complete_setup() -> bool:
    settings = configuration.get_configurations()
    if (
        not settings["biblivre_user"].strip()
        or not settings["biblivre_password"].strip()
    ):
        return False
    try:
        _base_url(settings["biblivre_url"])
        mapping = read_field_mapping()
    except (OSError, TypeError, ValueError):
        return False
    return all(label in mapping for label in MARC_SUBFIELDS)


def _cataloging_url(base_url: str) -> str:
    return f"{_base_url(base_url)}?action=cataloging_bibliographic"


def _field_target(label: str, mapping: FieldMapping) -> tuple[str, str] | None:
    if label in mapping:
        target = mapping[label]
        if target is None:
            return None
        return re.escape(target[0]), target[1]
    return MARC_SUBFIELDS.get(label)


def _fill_subfield(
    page: Page,
    group_pattern: str,
    subfield: str,
    value: str,
    *,
    optional: bool = False,
) -> None:
    group = page.get_by_role("group", name=re.compile(group_pattern, re.IGNORECASE))
    locator = group.locator(f'input[name="{subfield}"]')
    if not locator.count():
        if optional:
            return
        raise LookupError(
            translate(
                "BibLivre field {group} subfield ${subfield} was not found.",
                group=group_pattern,
                subfield=subfield,
            )
        )
    if optional and not locator.first.is_visible():
        return
    locator.first.fill(value)


def _fill_author(page: Page, author: str, target: tuple[str, str] | None) -> None:
    name_field = (
        page.get_by_role("group", name=re.compile(target[0], re.IGNORECASE)).locator(
            f'input[name="{target[1]}"]'
        )
        if target is not None
        else page.locator(".finput.autocomplete.autocomplete_authorities")
    )
    if not name_field.count():
        name_field = page.locator(".finput.autocomplete.autocomplete_authorities")
    if not name_field.count():
        raise LookupError(
            translate("BibLivre personal-author field 100$a was not found.")
        )

    name_field.first.fill(author)
    suggestions = page.locator(".ui-menu-item")
    for index in range(suggestions.count()):
        suggestion = suggestions.nth(index)
        if suggestion.inner_text().strip() == author:
            suggestion.click()
            return
    name_field.first.press("Tab")


def _fill_registration(
    page: Page,
    values: dict[str, str],
    holding_count: int = 1,
    mapping: FieldMapping | None = None,
) -> None:
    mapping = mapping if mapping is not None else read_field_mapping()
    page.get_by_text("New record", exact=True).click()

    author = values.get("Autor", "").strip()
    for label, value in values.items():
        value = value.strip()
        if not value or label == "Autor":
            continue
        target = _field_target(label, mapping)
        if target is None:
            continue
        _fill_subfield(
            page,
            target[0],
            target[1],
            value,
            optional=label == "Código do autor",
        )

    author_target = _field_target("Autor", mapping)
    if author and author_target is not None:
        _fill_author(page, author, author_target)

    sleep(1)
    page.evaluate("CatalogingInput.saveRecord()")
    sleep(1)
    page.get_by_text("Copies (Units)", exact=True).click()

    for _ in range(holding_count):
        page.get_by_text("New unit", exact=True).click()
        page.get_by_text("Save", exact=True).nth(5).click()
        sleep(1)


def _accessible_group_name(group: Locator) -> str | None:
    aria_label = group.get_attribute("aria-label")
    if aria_label:
        return aria_label

    snapshot = group.aria_snapshot()
    match = re.search(r'group\s+"([^"]+)"', snapshot)
    if match:
        return match.group(1)
    legend = group.locator("legend")
    if legend.count():
        return legend.first.inner_text().strip()
    return None


def inspect_registration_fields(
    url: str, username: str, password: str
) -> list[FieldTarget]:
    if not username.strip() or not password:
        raise ValueError(
            translate("Enter the BibLivre username and password in settings.")
        )

    base_url = _base_url(url)
    headless = configuration.get_configurations()["headless"]
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=headless)
        try:
            page = browser.new_page()
            page.goto(base_url, wait_until="domcontentloaded")
            page.get_by_role("textbox", name="User").fill(username.strip())
            page.get_by_role("textbox", name="Password").fill(password)
            page.get_by_role("button", name="Login").click()
            page.goto(_cataloging_url(base_url), wait_until="domcontentloaded")
            page.get_by_text("New record", exact=True).click()
            page.locator(".datafield").first.wait_for(state="visible")

            fields: set[FieldTarget] = set()
            for group in page.get_by_role("group").all():
                group_name = _accessible_group_name(group)
                if not group_name:
                    continue
                subfields = group.locator("input[name]")
                for index in range(subfields.count()):
                    subfield = subfields.nth(index)
                    name = subfield.get_attribute("name")
                    if name and subfield.is_visible() and not subfield.is_disabled():
                        fields.add((group_name, name))

            if not fields:
                raise LookupError(
                    translate("No labeled BibLivre form fields were detected.")
                )
            return sorted(fields)
        finally:
            browser.close()


def register_books(
    books: list[BookRegistration],
    *,
    headless: bool | None = None,
) -> list[Exception | None]:
    if not books:
        return []
    for _, holding_count in books:
        if type(holding_count) is not int or holding_count < 1:
            raise ValueError(translate("Number of copies must be a positive integer."))

    settings = configuration.read_configuration()
    username = settings["biblivre_user"].strip()
    password = settings["biblivre_password"]
    if not username or not password:
        raise ValueError(
            translate("Enter the BibLivre username and password in settings.")
        )

    base_url = _base_url(settings["biblivre_url"])
    if headless is None:
        headless = settings["headless"]

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=headless)
        try:
            page = browser.new_page()
            page.goto(base_url, wait_until="domcontentloaded")
            page.get_by_role("textbox", name="User").fill(username)
            page.get_by_role("textbox", name="Password").fill(password)
            page.get_by_role("button", name="Login").click()
            outcomes: list[Exception | None] = []
            for values, holding_count in books:
                try:
                    page.goto(_cataloging_url(base_url), wait_until="domcontentloaded")
                    _fill_registration(page, values, holding_count)
                except Exception as error:
                    outcomes.append(error)
                else:
                    outcomes.append(None)
            return outcomes
        finally:
            browser.close()


def register_book(values: dict[str, str], holding_count: int = 1) -> None:
    outcome = register_books([(values, holding_count)])[0]
    if outcome is not None:
        raise outcome
