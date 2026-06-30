# tests/test_theme.py
from ui.theme import detect_system_theme, LIGHT_THEME, DARK_THEME


def test_detect_theme_returns_string():
    theme = detect_system_theme()
    assert theme in ("light", "dark")


def test_light_theme_has_required_keys():
    for key in ["bg", "text", "table_bg", "header_bg", "accent", "chart_style"]:
        assert key in LIGHT_THEME


def test_dark_theme_has_required_keys():
    for key in ["bg", "text", "table_bg", "header_bg", "accent", "chart_style"]:
        assert key in DARK_THEME
