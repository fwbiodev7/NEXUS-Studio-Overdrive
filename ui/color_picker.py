"""Integrated custom HSV Color Wheel + Saturation/Value picker for NEXUS RGB 2.0."""
import colorsys
import math
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QConicalGradient, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)
from core.capability_manager.models import RgbColor


class HueWheelWidget(QWidget):
    """Custom QPainter Hue Ring + inner Saturation/Value square."""

    colorChanged = Signal(object)  # RgbColor

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(210, 210)
        self._h = 0.40  # ~144 deg emerald
        self._s = 1.0
        self._v = 1.0
        self._drag_mode = None  # "ring" or "box"

    def set_rgb(self, c: RgbColor) -> None:
        h, s, v = colorsys.rgb_to_hsv(c.r / 255.0, c.g / 255.0, c.b / 255.0)
        self._h, self._s, self._v = h, s, v
        self.update()

    def current_rgb(self) -> RgbColor:
        r, g, b = colorsys.hsv_to_rgb(self._h, self._s, self._v)
        return RgbColor(int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))

    def _box_rect(self) -> QRectF:
        cx, cy = self.width() / 2.0, self.height() / 2.0
        half = min(self.width(), self.height()) * 0.25
        return QRectF(cx - half, cy - half, half * 2, half * 2)

    def _update_from_pos(self, pos: QPointF, start: bool = False) -> None:
        cx, cy = self.width() / 2.0, self.height() / 2.0
        dx, dy = pos.x() - cx, pos.y() - cy
        dist = math.hypot(dx, dy)
        outer_r = min(self.width(), self.height()) * 0.46
        inner_r = outer_r * 0.76
        box = self._box_rect()

        if start:
            if inner_r <= dist <= outer_r + 6:
                self._drag_mode = "ring"
            elif box.contains(pos):
                self._drag_mode = "box"
            else:
                self._drag_mode = None

        if self._drag_mode == "ring":
            angle = math.degrees(math.atan2(-dy, dx)) % 360.0
            self._h = angle / 360.0
            self.update()
            self.colorChanged.emit(self.current_rgb())
        elif self._drag_mode == "box":
            self._s = max(0.0, min(1.0, (pos.x() - box.left()) / box.width()))
            self._v = max(0.0, min(1.0, 1.0 - (pos.y() - box.top()) / box.height()))
            self.update()
            self.colorChanged.emit(self.current_rgb())

    def mousePressEvent(self, event) -> None:
        self._update_from_pos(event.position(), start=True)

    def mouseMoveEvent(self, event) -> None:
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._update_from_pos(event.position(), start=False)

    def mouseReleaseEvent(self, event) -> None:
        self._drag_mode = None

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() / 2.0, self.height() / 2.0
        outer_r = min(self.width(), self.height()) * 0.46
        inner_r = outer_r * 0.76

        # Hue ring
        grad = QConicalGradient(cx, cy, 0)
        for i in range(7):
            hue = i / 6.0
            r, g, b = colorsys.hsv_to_rgb(hue % 1.0, 1.0, 1.0)
            grad.setColorAt(hue, QColor(int(r * 255), int(g * 255), int(b * 255)))
        ring_rect = QRectF(cx - outer_r, cy - outer_r, outer_r * 2, outer_r * 2)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(grad))
        p.drawEllipse(ring_rect)

        p.setBrush(QBrush(QColor("#101512")))
        p.drawEllipse(QRectF(cx - inner_r, cy - inner_r, inner_r * 2, inner_r * 2))

        # Hue indicator
        ang = math.radians(self._h * 360.0)
        mid_r = (outer_r + inner_r) / 2.0
        hx, hy = cx + mid_r * math.cos(ang), cy - mid_r * math.sin(ang)
        p.setPen(QPen(QColor("#FFFFFF"), 2.0))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(hx, hy), 5.5, 5.5)

        # SV box
        box = self._box_rect()
        hr, hg, hb = colorsys.hsv_to_rgb(self._h, 1.0, 1.0)
        h_grad = QLinearGradient(box.left(), box.top(), box.right(), box.top())
        h_grad.setColorAt(0.0, QColor(255, 255, 255))
        h_grad.setColorAt(1.0, QColor(int(hr * 255), int(hg * 255), int(hb * 255)))
        p.fillRect(box, h_grad)

        v_grad = QLinearGradient(box.left(), box.top(), box.left(), box.bottom())
        v_grad.setColorAt(0.0, QColor(0, 0, 0, 0))
        v_grad.setColorAt(1.0, QColor(0, 0, 0, 255))
        p.fillRect(box, v_grad)

        p.setPen(QPen(QColor("#26332B"), 1.2))
        p.drawRect(box)

        sx = box.left() + self._s * box.width()
        sy = box.top() + (1.0 - self._v) * box.height()
        p.setPen(QPen(QColor("#FFFFFF"), 2.0))
        p.drawEllipse(QPointF(sx, sy), 5.0, 5.0)


class ProColorEditor(QWidget):
    """Integrated Color Editor with Wheel, HEX, RGB, Brightness, Speed, Favorites, and History."""

    colorSelected = Signal(object, int, int)  # RgbColor, brightness, speed
    applyRequested = Signal(object, int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._color = RgbColor(0, 255, 102)
        self._brightness = 100
        self._speed = 50
        self._favorites = ["#00FF66", "#7CFFB2", "#B80024", "#00CFFF", "#B026FF", "#FFFFFF", "#FFAE00"]
        self._updating = False

        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(45)
        self._debounce.timeout.connect(lambda: self.colorSelected.emit(self._color, self._brightness, self._speed))

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(18)

        self.wheel = HueWheelWidget()
        self.wheel.colorChanged.connect(self._on_wheel)
        root.addWidget(self.wheel)

        right = QVBoxLayout()
        right.setSpacing(10)

        # Swatch + HEX + RGB
        top_row = QHBoxLayout()
        self.swatch = QWidget()
        self.swatch.setFixedSize(40, 40)
        self.hex_edit = QLineEdit("#00FF66")
        self.hex_edit.setFixedWidth(96)
        self.hex_edit.textChanged.connect(self._on_hex)

        self.r_edit = QLineEdit("0")
        self.g_edit = QLineEdit("255")
        self.b_edit = QLineEdit("102")
        for ed in (self.r_edit, self.g_edit, self.b_edit):
            ed.setFixedWidth(48)
            ed.editingFinished.connect(self._on_rgb_edit)

        top_row.addWidget(self.swatch)
        top_row.addWidget(QLabel("HEX"))
        top_row.addWidget(self.hex_edit)
        top_row.addWidget(QLabel("R"))
        top_row.addWidget(self.r_edit)
        top_row.addWidget(QLabel("G"))
        top_row.addWidget(self.g_edit)
        top_row.addWidget(QLabel("B"))
        top_row.addWidget(self.b_edit)
        top_row.addStretch()
        right.addLayout(top_row)

        # Brightness
        b_row = QHBoxLayout()
        self.bright_lbl = QLabel("Brilho: 100%")
        self.bright_lbl.setFixedWidth(95)
        self.bright_slider = QSlider(Qt.Orientation.Horizontal)
        self.bright_slider.setRange(0, 100)
        self.bright_slider.setValue(100)
        self.bright_slider.valueChanged.connect(self._on_sliders)
        b_row.addWidget(self.bright_lbl)
        b_row.addWidget(self.bright_slider)
        right.addLayout(b_row)

        # Speed
        s_row = QHBoxLayout()
        self.speed_lbl = QLabel("Velocidade: 50%")
        self.speed_lbl.setFixedWidth(95)
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(1, 100)
        self.speed_slider.setValue(50)
        self.speed_slider.valueChanged.connect(self._on_sliders)
        s_row.addWidget(self.speed_lbl)
        s_row.addWidget(self.speed_slider)
        right.addLayout(s_row)

        # Favorites
        fav_row = QHBoxLayout()
        fav_row.addWidget(QLabel("Favoritas:"))
        for hx in self._favorites:
            btn = QPushButton()
            btn.setFixedSize(24, 24)
            btn.setToolTip(hx)
            btn.setStyleSheet(f"background-color: {hx}; border-radius: 6px; border: 1px solid #26332B; padding: 0;")
            btn.clicked.connect(lambda _=False, h=hx: self.set_color(RgbColor.from_hex(h)))
            fav_row.addWidget(btn)
        fav_row.addStretch()
        right.addLayout(fav_row)

        root.addLayout(right, 1)
        self._sync_ui()

    def set_color(self, c: RgbColor) -> None:
        self._color = c
        self._sync_ui()
        self._debounce.start()

    def _on_wheel(self, c: RgbColor) -> None:
        self._color = c
        self._sync_ui(from_wheel=True)
        self._debounce.start()

    def _on_hex(self, txt: str) -> None:
        if self._updating:
            return
        try:
            self._color = RgbColor.from_hex(txt)
            self._sync_ui(from_hex=True)
            self._debounce.start()
        except ValueError:
            pass

    def _on_rgb_edit(self) -> None:
        if self._updating:
            return
        try:
            r = max(0, min(255, int(self.r_edit.text())))
            g = max(0, min(255, int(self.g_edit.text())))
            b = max(0, min(255, int(self.b_edit.text())))
            self._color = RgbColor(r, g, b)
            self._sync_ui()
            self._debounce.start()
        except ValueError:
            pass

    def _on_sliders(self) -> None:
        self._brightness = self.bright_slider.value()
        self._speed = self.speed_slider.value()
        self.bright_lbl.setText(f"Brilho: {self._brightness}%")
        self.speed_lbl.setText(f"Velocidade: {self._speed}%")
        self._debounce.start()

    def _sync_ui(self, from_wheel: bool = False, from_hex: bool = False) -> None:
        self._updating = True
        try:
            if not from_wheel:
                self.wheel.set_rgb(self._color)
            if not from_hex:
                self.hex_edit.setText(self._color.to_hex())
            self.r_edit.setText(str(self._color.r))
            self.g_edit.setText(str(self._color.g))
            self.b_edit.setText(str(self._color.b))
            self.swatch.setStyleSheet(
                f"background-color: {self._color.to_hex()}; border-radius: 8px; border: 1px solid #26332B;"
            )
        finally:
            self._updating = False
