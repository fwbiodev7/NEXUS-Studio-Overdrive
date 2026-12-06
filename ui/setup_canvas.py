"""Interactive vector setup visualizer for NEXUS RGB."""
from typing import Dict, List, Optional
from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget
from core.capability_manager.models import ApplyStatus, DeviceInfo


class SetupCanvas(QWidget):
    deviceSelected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(210)
        self._devices: List[DeviceInfo] = []
        self._statuses: Dict[str, ApplyStatus] = {}
        self._excluded: set[str] = set()
        self._selected_id: Optional[str] = None
        self._preview_hex: str = "#00FF66"
        self._rects: Dict[str, QRectF] = {}

    def set_state(
        self,
        devices: List[DeviceInfo],
        preview_hex: str,
        statuses: Dict[str, ApplyStatus],
        excluded: set[str],
        selected_id: Optional[str],
    ) -> None:
        self._devices = devices
        self._preview_hex = preview_hex
        self._statuses = statuses
        self._excluded = excluded
        self._selected_id = selected_id
        self.update()

    def mousePressEvent(self, event) -> None:
        pos = event.position()
        for did, rect in self._rects.items():
            if rect.contains(pos):
                self.deviceSelected.emit(did)
                return
        super().mousePressEvent(event)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#0B0F0E"))

        self._rects.clear()
        if not self._devices:
            p.setPen(QColor("#8B9E91"))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Nenhum dispositivo detectado.")
            return

        margin = 16
        gap = 14
        n = len(self._devices)
        w = max(140.0, (self.width() - margin * 2 - gap * (n - 1)) / max(1, n))
        h = self.height() - margin * 2

        for idx, dev in enumerate(self._devices):
            x = margin + idx * (w + gap)
            rect = QRectF(x, margin, w, h)
            self._rects[dev.device_id] = rect

            is_sel = dev.device_id == self._selected_id
            is_excl = dev.device_id in self._excluded
            st = self._statuses.get(dev.device_id, ApplyStatus.PREVIEW)

            # Determine glow/accent color
            if is_excl:
                glow = QColor("#29362F")
            elif dev.controllable and st in (ApplyStatus.SENT, ApplyStatus.CONFIRMED):
                glow = QColor(self._preview_hex)
            elif dev.controllable:
                glow = QColor(self._preview_hex)
                glow.setAlpha(110)
            else:
                glow = QColor("#3A4740")

            p.setBrush(QBrush(QColor("#111715")))
            border_pen = QPen(QColor("#35E884") if is_sel else QColor("#29362F"), 2.0 if is_sel else 1.2)
            p.setPen(border_pen)
            p.drawRoundedRect(rect, 10, 10)

            # Top LED strip indicator
            strip = QRectF(x + 12, margin + 10, w - 24, 5)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(glow))
            p.drawRoundedRect(strip, 2.5, 2.5)

            # Category badge
            p.setPen(QColor("#35E884" if dev.controllable else "#8B9E91"))
            p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            p.drawText(QRectF(x + 12, margin + 24, w - 24, 20), Qt.AlignmentFlag.AlignLeft, dev.category.upper())

            # Name
            p.setPen(QColor("#EDF5EF"))
            p.setFont(QFont("Segoe UI", 10, QFont.Weight.DemiBold))
            p.drawText(
                QRectF(x + 12, margin + 46, w - 24, 48),
                Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap,
                dev.name,
            )

            # Status line
            status_txt = "EXCLUÍDO" if is_excl else (f"{dev.backend} • {st.value.upper()}" if dev.controllable else "SOMENTE LEITURA")
            p.setPen(QColor("#E45D65") if st in (ApplyStatus.UNSUPPORTED, ApplyStatus.ERROR) else QColor("#8B9E91"))
            p.setFont(QFont("Segoe UI", 8))
            p.drawText(QRectF(x + 12, margin + h - 28, w - 24, 20), Qt.AlignmentFlag.AlignLeft, status_txt)
