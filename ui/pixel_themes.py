"""NEXUS Pixel Core Design System — 6 selectable themes & QSS builder."""
from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class PixelTheme:
    theme_id: str
    name: str
    bg: str
    surface: str
    elevated: str
    border: str
    primary: str
    highlight: str
    deep: str
    text: str
    text_muted: str
    pixel_borders: bool = True


PIXEL_THEMES: Dict[str, PixelTheme] = {
    "pixel_core": PixelTheme("pixel_core", "Pixel Core (Esmeralda)", "#080C0A", "#121A16", "#18231D", "#263D30", "#00FF66", "#B8FFD5", "#007A42", "#EDF7F0", "#91A89A", True),
    "gothic_eclipse": PixelTheme("gothic_eclipse", "Gothic Eclipse (Carmesim)", "#090708", "#161012", "#201619", "#431D24", "#FF1744", "#FFB3C1", "#7A0018", "#F7EDF0", "#A89196", True),
    "arc_reactor": PixelTheme("arc_reactor", "Arc Reactor (Azul Tech)", "#070B0E", "#10171D", "#16212A", "#233B4D", "#00D4FF", "#B8F2FF", "#006980", "#EDF5F7", "#91A3A8", True),
    "midnight": PixelTheme("midnight", "Midnight (Grafite)", "#08090A", "#121417", "#1A1D21", "#2D333B", "#C9D1D9", "#F0F6FC", "#484F58", "#F0F6FC", "#8B949E", True),
    "cyberpunk": PixelTheme("cyberpunk", "Cyberpunk (Roxo & Ciano)", "#0A0710", "#151021", "#1E1630", "#3D2659", "#00F5D4", "#E0AAFF", "#7B2CBF", "#F5EEFF", "#A891B8", True),
    "classic": PixelTheme("classic", "Classic (Sem Pixel Art)", "#080A09", "#101512", "#171E19", "#27352C", "#00E878", "#85FFB6", "#007A42", "#F2F7F4", "#92A59A", False),
}


def build_theme_qss(theme_id: str) -> str:
    t = PIXEL_THEMES.get(theme_id, PIXEL_THEMES["pixel_core"])
    radius = "2px" if t.pixel_borders else "10px"
    font_title = '"Consolas", "Cascadia Mono", monospace' if t.pixel_borders else '"Segoe UI", sans-serif'
    return f"""
QMainWindow, QWidget {{
    background-color: {t.bg};
    color: {t.text};
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}}
QFrame#Sidebar {{
    background-color: {t.bg};
    border-right: 2px solid {t.border};
}}
QFrame#Header {{
    background-color: {t.surface};
    border-bottom: 2px solid {t.border};
}}
QFrame#Card, QFrame#CardElevated {{
    background-color: {t.surface};
    border: 2px solid {t.border};
    border-radius: {radius};
}}
QFrame#CardElevated {{
    background-color: {t.elevated};
}}
QLabel#PixelHeading {{
    font-family: {font_title};
    font-weight: 700;
    letter-spacing: 1px;
}}
QListWidget#NavList {{
    background-color: transparent;
    border: none;
    outline: none;
}}
QListWidget#NavList::item {{
    padding: 9px 12px;
    border-radius: {radius};
    margin: 2px 8px;
    color: {t.text_muted};
    font-weight: 600;
}}
QListWidget#NavList::item:selected {{
    background-color: {t.elevated};
    color: {t.primary};
    border-left: 4px solid {t.primary};
}}
QListWidget#NavList::item:hover:!selected {{
    background-color: {t.surface};
    color: {t.text};
}}
QPushButton {{
    background-color: {t.elevated};
    color: {t.text};
    border: 2px solid {t.border};
    border-radius: {radius};
    padding: 7px 13px;
    font-weight: 600;
}}
QPushButton:hover {{
    border-color: {t.primary};
    color: {t.highlight};
}}
QPushButton#PrimaryBtn {{
    background-color: {t.primary};
    color: #080C0A;
    border: 2px solid {t.highlight};
    font-weight: 700;
}}
QPushButton#PrimaryBtn:hover {{
    background-color: {t.highlight};
}}
QLineEdit, QComboBox, QSpinBox, QTextEdit {{
    background-color: {t.surface};
    border: 2px solid {t.border};
    border-radius: {radius};
    padding: 6px 9px;
    color: {t.text};
}}
QLineEdit:focus, QComboBox:focus {{
    border-color: {t.primary};
}}
QCheckBox::indicator {{
    width: 15px;
    height: 15px;
    border-radius: {radius};
    border: 2px solid {t.border};
    background-color: {t.surface};
}}
QCheckBox::indicator:checked {{
    background-color: {t.primary};
    border-color: {t.highlight};
}}
QSlider::groove:horizontal {{
    height: 6px;
    background: {t.elevated};
    border: 1px solid {t.border};
}}
QSlider::sub-page:horizontal {{
    background: {t.primary};
}}
QSlider::handle:horizontal {{
    background: {t.highlight};
    border: 2px solid {t.deep};
    width: 14px;
    height: 14px;
    margin: -5px 0;
}}
"""
