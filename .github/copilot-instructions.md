# Repository Instructions

## Project and runtime

- This is a Python 3.13 Flet desktop application packaged with `uv`; the lockfile is `uv.lock`.
- The package uses a `src/` layout:
  - `src/biblivreauto/app.py` is the application entry point and owns the root `ft.Page` setup.
  - `src/fletutility/` contains reusable UI helpers and application settings/style code.
- `pyproject.toml` defines the console script `biblivreauto = "biblivreauto:main"`.

## Build and run

```bash
uv sync
uv run biblivreauto
```

Build the distributable package with:

```bash
uv build
```

There is currently no test suite, pytest configuration, or lint configuration in the repository. A single-test command is therefore not applicable.

## Architecture and state flow

- `biblivreauto.app.main(page)` creates the app bar, navigation rail, page background, scroll behavior, theme, and settings callback.
- Screen changes are implemented directly through the Flet `Page`: settings replaces the current controls with `page.clean()` followed by `page.add(...)`, and returning restores the main app bar and cleans the page.
- `fletutility.gui` provides shared `fAppBar` and `fNavRail` controls.
- `fletutility.user_settings.SettingsView(page, on_back=..., on_save=...)` constructs the settings UI, live color preview, color picker dialog, save/reset actions, and HEX validation.
- Settings are not stored in a database or environment file. The active palette is shared as module globals in `fletutility.style_colors`.
- `src/fletutility/style_simple.json` is the persisted palette and is loaded at import time. `style_colors.update_colors(...)` updates both the in-memory globals and the settings preview. Saving or resetting writes the JSON file from the settings UI.

## Code conventions

- Import Flet through `import flet as ft` and use `ft.Page`, `ft.Control`, and Flet 1.1 control APIs consistently.
- Shared style values come from `fletutility.style_colors` (usually imported as `stl`). Do not duplicate palette literals in controls when an existing `stl.*` value represents the same role.
- Palette keys must stay aligned across `style_colors.py`, `style_simple.json`, `SettingsView.colors`, and settings color specs. Valid keys include `lead_color`, `background_color`, `text_color`, `field_color`, `attention_color`, `app_bar_color`, `overlay_color`, `button_text_color`, and `secondary_text_color`.
- The settings module expects `#RRGGBB` values. Validation is case-insensitive on entry and normalized to uppercase before save.
- Persisted style changes affect the JSON file and in-memory state, but existing Flet controls may not refresh automatically. New controls should read the current `stl.*` globals; the settings screen itself uses registered preview callbacks.
- `biblivreauto.app.main` is also the executable module entry point under `if __name__ == "__main__": ft.run(main)`.
