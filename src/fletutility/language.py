import json
from pathlib import Path

LANGUAGES_PATH = Path(__file__).with_name("languages.json")
LANGUAGE_SETTINGS_PATH = Path.home() / ".biblivreauto" / "language.json"
DEFAULT_LANGUAGE = "Português"


def _load_languages() -> dict[str, dict[str, str]]:
    with LANGUAGES_PATH.open(encoding="utf-8") as language_file:
        data = json.load(language_file)
    if not isinstance(data, dict):
        raise TypeError("The languages file must contain a JSON object.")

    languages: dict[str, dict[str, str]] = {}
    for language_name, translations in data.items():
        if not isinstance(language_name, str) or not isinstance(translations, dict):
            raise TypeError("Each language must map strings to translations.")
        if not all(
            isinstance(source, str) and isinstance(target, str)
            for source, target in translations.items()
        ):
            raise TypeError(f"Translations for {language_name!r} must be strings.")
        languages[language_name] = translations

    if "English" not in languages or DEFAULT_LANGUAGE not in languages:
        raise ValueError("The languages file must include English and Português.")
    return languages


LANGUAGES = _load_languages()
PORTUGUESE_TO_ENGLISH: dict[str, str] = {}
for source, translation in LANGUAGES[DEFAULT_LANGUAGE].items():
    PORTUGUESE_TO_ENGLISH.setdefault(translation, source)


def _read_language() -> str:
    try:
        with LANGUAGE_SETTINGS_PATH.open(encoding="utf-8") as settings_file:
            settings = json.load(settings_file)
    except FileNotFoundError:
        return DEFAULT_LANGUAGE
    if not isinstance(settings, dict) or not isinstance(
        settings.get("language"), str
    ):
        raise TypeError("The saved language setting must contain a language name.")
    language = settings["language"]
    if language not in LANGUAGES:
        raise ValueError(f"Unsupported saved language: {language}")
    return language


CURRENT_LANGUAGE = _read_language()


def get_language() -> str:
    return CURRENT_LANGUAGE


def set_language(language: str) -> None:
    if language not in LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")

    LANGUAGE_SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LANGUAGE_SETTINGS_PATH.open("w", encoding="utf-8") as settings_file:
        json.dump({"language": language}, settings_file, indent=2)
        settings_file.write("\n")

    global CURRENT_LANGUAGE
    CURRENT_LANGUAGE = language


def translate(text: str, **values: object) -> str:
    source = PORTUGUESE_TO_ENGLISH.get(text, text)
    translated = LANGUAGES[CURRENT_LANGUAGE].get(source, text)
    if values:
        return translated.format(**values)
    return translated
