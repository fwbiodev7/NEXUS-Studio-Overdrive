"""NEXUS RGB 2.0 Design System — Palette, QSS, Logo, Badges, and Toast Notifications."""
from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QFont, QIcon, QPainter, QPen, QPixmap, QPolygonF
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QWidget

PALETTE = {
    "bg": "#080A09",
    "surface": "#101512",
    "elevated": "#171E19",
    "border": "#27352C",
    "primary": "#00E878",
    "primary_hover": "#85FFB6",
    "secondary": "#8B9F91",
    "text": "#F2F7F4",
    "text_muted": "#92A59A",
    "warning": "#E6B450",
    "error": "#EF626B",
}


def create_nexus_icon(size: int = 64) -> QIcon:
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    cx, cy = size / 2.0, size / 2.0
    r = size * 0.44
    pts = [
        QPointF(cx, cy - r),
        QPointF(cx + r * 0.866, cy - r * 0.5),
        QPointF(cx + r * 0.866, cy + r * 0.5),
        QPointF(cx, cy + r),
        QPointF(cx - r * 0.866, cy + r * 0.5),
        QPointF(cx - r * 0.866, cy - r * 0.5),
    ]
    p.setBrush(QBrush(QColor("#101512")))
    p.setPen(QPen(QColor("#00E878"), max(1.8, size * 0.05)))
    p.drawPolygon(QPolygonF(pts))
    p.setPen(QPen(QColor("#85FFB6"), max(2.0, size * 0.06), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawLine(QPointF(cx - r * 0.35, cy + r * 0.35), QPointF(cx - r * 0.35, cy - r * 0.35))
    p.drawLine(QPointF(cx - r * 0.35, cy - r * 0.35), QPointF(cx + r * 0.35, cy + r * 0.35))
    p.drawLine(QPointF(cx + r * 0.35, cy + r * 0.35), QPointF(cx + r * 0.35, cy - r * 0.35))
    p.end()
    return QIcon(pix)

NEXUS_V2_QSS = """
QMainWindow, QWidget {
    background-color: #080B0A;
    color: #F0F6F2;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}
QFrame#Sidebar {
    background-color: #0B0F0D;
    border-right: 1px solid #1C2620;
}
QFrame#Header {
    background-color: #0D1210;
    border-bottom: 1px solid #1C2620;
}
QFrame#Card {
    background-color: #101512;
    border: 1px solid #26332B;
    border-radius: 12px;
}
QFrame#CardElevated {
    background-color: #171F1A;
    border: 1px solid #2B3B31;
    border-radius: 12px;
}
QListWidget#NavList {
    background-color: transparent;
    border: none;
    outline: none;
}
QListWidget#NavList::item {
    padding: 10px 14px;
    border-radius: 8px;
    margin: 2px 10px;
    color: #95A59B;
    font-weight: 500;
}
QListWidget#NavList::item:selected {
    background-color: #171F1A;
    color: #00E878;
    border-left: 3px solid #00E878;
    font-weight: 600;
}
QListWidget#NavList::item:hover:!selected {
    background-color: #121915;
    color: #F0F6F2;
}
QPushButton {
    background-color: #171F1A;
    color: #F0F6F2;
    border: 1px solid #26332B;
    border-radius: 8px;
    padding: 8px 14px;
    font-weight: 500;
}
QPushButton:hover {
    border-color: #00E878;
    color: #55FFA3;
    background-color: #1C2620;
}
QPushButton#PrimaryBtn {
    background-color: #00E878;
    color: #080B0A;
    border: none;
    font-weight: 700;
}
QPushButton#PrimaryBtn:hover {
    background-color: #55FFA3;
}
QPushButton#DangerBtn {
    background-color: #2A1417;
    color: #EF626B;
    border: 1px solid #59252B;
}
QLineEdit, QComboBox, QSpinBox, QTextEdit {
    background-color: #141B17;
    border: 1px solid #26332B;
    border-radius: 8px;
    padding: 6px 10px;
    color: #F0F6F2;
}
QLineEdit:focus, QComboBox:focus {
    border-color: #00E878;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #35473C;
    background-color: #141B17;
}
QCheckBox::indicator:checked {
    background-color: #00E878;
    border-color: #00E878;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #1B241F;
    border-radius: 3px;
}
QSlider::sub-page:horizontal {
    background: #00E878;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #F0F6F2;
    border: 2px solid #00E878;
    width: 15px;
    height: 15px;
    margin: -5px 0;
    border-radius: 8px;
}
QScrollBar:vertical {
    background: #080B0A;
    width: 8px;
}
QScrollBar::handle:vertical {
    background: #26332B;
    border-radius: 4px;
    min-height: 24px;
}
"""


class NexusLogo(QWidget):
    """Original geometric hexagon + N vector emblem for NEXUS RGB."""

    def __init__(self, size: int = 28, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy = w / 2.0, h / 2.0
        r = min(w, h) * 0.44
        pts = [
            QPointF(cx, cy - r),
            QPointF(cx + r * 0.866, cy - r * 0.5),
            QPointF(cx + r * 0.866, cy + r * 0.5),
            QPointF(cx, cy + r),
            QPointF(cx - r * 0.866, cy + r * 0.5),
            QPointF(cx - r * 0.866, cy - r * 0.5),
        ]
        p.setBrush(QBrush(QColor("#101512")))
        p.setPen(QPen(QColor("#00E878"), 1.8))
        p.drawPolygon(QPolygonF(pts))

        p.setPen(QPen(QColor("#55FFA3"), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.drawLine(QPointF(cx - r * 0.35, cy + r * 0.35), QPointF(cx - r * 0.35, cy - r * 0.35))
        p.drawLine(QPointF(cx - r * 0.35, cy - r * 0.35), QPointF(cx + r * 0.35, cy + r * 0.35))
        p.drawLine(QPointF(cx + r * 0.35, cy + r * 0.35), QPointF(cx + r * 0.35, cy - r * 0.35))


class ToastBanner(QFrame):
    """Non-intrusive notification pill replacing raw log dumps on main pages."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("CardElevated")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 8, 14, 8)
        self._dot = QLabel("●")
        self._msg = QLabel("Pronto.")
        self._msg.setWordWrap(True)
        lay.addWidget(self._dot)
        lay.addWidget(self._msg, 1)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)
        self.hide()

    def show_message(self, text: str, level: str = "info", duration_ms: int = 4500) -> None:
        colors = {"info": "#00E878", "warn": "#E6B450", "error": "#EF626B"}
        col = colors.get(level, "#00E878")
        self._dot.setStyleSheet(f"color: {col}; font-size: 14px;")
        self._msg.setText(text)
        self.show()
        if duration_ms > 0:
            self._timer.start(duration_ms)
