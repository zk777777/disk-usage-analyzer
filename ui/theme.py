# ui/theme.py
import sys

LIGHT_THEME = {
    "bg": "#FFFFFF",
    "text": "#1A1A1A",
    "table_bg": "#F8F8F8",
    "header_bg": "#E8E8E8",
    "accent": "#0078D4",
    "chart_style": "default",
}

DARK_THEME = {
    "bg": "#1E1E1E",
    "text": "#E0E0E0",
    "table_bg": "#2D2D2D",
    "header_bg": "#3A3A3A",
    "accent": "#0078D4",
    "chart_style": "dark_background",
}


def detect_system_theme() -> str:
    """Detect Windows system theme. Returns 'light' or 'dark'."""
    if sys.platform != "win32":
        return "light"

    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        )
        value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        winreg.CloseKey(key)
        return "light" if value == 1 else "dark"
    except (FileNotFoundError, OSError):
        return "light"


def get_theme_colors(theme: str) -> dict:
    """Return color dict for given theme name."""
    return LIGHT_THEME if theme == "light" else DARK_THEME
