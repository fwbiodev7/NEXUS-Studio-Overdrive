"""NEXUS 3.0 Pixel Room (Isometric) & Spatial Editor Canvas using pixel-art sprites."""
from typing import Dict, List, Optional
from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget
from core.capability_manager.models import ApplyStatus, DeviceInfo, SpatialNode
from ui.pixel_sprites import render_pixel_sprite


class SetupCanvas(QWidget):
    deviceSelected = Signal(str)
    layoutChanged = Signal(dict)  # Dict[str, SpatialNode]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(290)
        self._devices: List[DeviceInfo] = []
        self._statuses: Dict[str, ApplyStatus] = {}
        self._excluded: set[str] = set()
        self._selected_id: Optional[str] = None
        self._device_colors: Dict[str, str] = {}
        self._default_hex: str = "#00FF66"
        self._nodes: Dict[str, SpatialNode] = {}
        self._rects: Dict[str, QRectF] = {}
        self._organize_mode = False
        self._view_mode = "pixel_room"  # "pixel_room" or "spatial"
        self._dragging_id: Optional[str] = None
        self._drag_offset = QPointF(0, 0)

    def set_view_mode(self, mode: str) -> None:
        self._view_mode = mode
        self.update()

    def set_organize_mode(self, enabled: bool) -> None:
        self._organize_mode = enabled
        self.setCursor(Qt.CursorShape.OpenHandCursor if enabled else Qt.CursorShape.PointingHandCursor)
        self.update()

    def set_state(
        self,
        devices: List[DeviceInfo],
        default_hex: str,
        statuses: Dict[str, ApplyStatus],
        excluded: set[str],
        selected_id: Optional[str],
        device_colors: Optional[Dict[str, str]] = None,
        spatial_nodes: Optional[Dict[str, SpatialNode]] = None,
    ) -> None:
        self._devices = devices
        self._default_hex = default_hex
        self._statuses = statuses
        self._excluded = excluded
        self._selected_id = selected_id
        self._device_colors = device_colors or {}
        if spatial_nodes is not None:
            self._nodes = dict(spatial_nodes)
        self._ensure_default_nodes()
        self.update()

    def _ensure_default_nodes(self) -> None:
        for idx, d in enumerate(self._devices):
            if d.device_id not in self._nodes:
                col = idx % 3
                row = idx // 3
                self._nodes[d.device_id] = SpatialNode(
                    device_id=d.device_id,
                    x=0.03 + col * 0.32,
                    y=0.05 + row * 0.47,
                    w=0.30,
                    h=0.43,
                )

    def mousePressEvent(self, event) -> None:
        pos = event.position()
        for did, rect in reversed(list(self._rects.items())):
            if rect.contains(pos):
                self.deviceSelected.emit(did)
                if self._organize_mode:
                    self._dragging_id = did
                    self._drag_offset = pos - rect.topLeft()
                    self.setCursor(Qt.CursorShape.ClosedHandCursor)
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if self._organize_mode and self._dragging_id and (event.buttons() & Qt.MouseButton.LeftButton):
            pos = event.position() - self._drag_offset
            node = self._nodes[self._dragging_id]
            w = max(1.0, float(self.width()))
            h = max(1.0, float(self.height()))
            node.x = max(0.02, min(1.0 - node.w - 0.02, pos.x() / w))
            node.y = max(0.04, min(1.0 - node.h - 0.04, pos.y() / h))
            self.update()

    def mouseReleaseEvent(self, event) -> None:
        if self._dragging_id:
            self._dragging_id = None
            self.setCursor(Qt.CursorShape.OpenHandCursor if self._organize_mode else Qt.CursorShape.PointingHandCursor)
            self.layoutChanged.emit(dict(self._nodes))

    def _draw_isometric_room_backdrop(self, p: QPainter) -> None:
        w, h = float(self.width()), float(self.height())
        # Isometric desk surface polygon (purely decorative)
        desk = QPolygonF([
            QPointF(w * 0.06, h * 0.65),
            QPointF(w * 0.50, h * 0.45),
            QPointF(w * 0.94, h * 0.65),
            QPointF(w * 0.50, h * 0.92),
        ])
        p.setPen(QPen(QColor("#1E3026"), 2.0))
        p.setBrush(QBrush(QColor("#0C130F")))
        p.drawPolygon(desk)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        p.fillRect(self.rect(), QColor("#080C0A"))

        if self._view_mode == "pixel_room":
            self._draw_isometric_room_backdrop(p)
        else:
            p.setPen(QColor("#18251E"))
            for gx in range(16, self.width(), 24):
                for gy in range(16, self.height(), 24):
                    p.drawRect(gx, gy, 2, 2)

        self._rects.clear()
        if not self._devices:
            p.setPen(QColor("#91A89A"))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Nenhum dispositivo detectado.")
            return

        w, h = float(self.width()), float(self.height())
        for dev in self._devices:
            node = self._nodes[dev.device_id]
            rect = QRectF(node.x * w, node.y * h, node.w * w, node.h * h)
            self._rects[dev.device_id] = rect

            is_sel = dev.device_id == self._selected_id
            is_excl = dev.device_id in self._excluded
            st = self._statuses.get(dev.device_id, ApplyStatus.PREVIEW)
            hex_c = self._device_colors.get(dev.device_id, self._default_hex)

            if is_excl:
                glow = "#263D30"
            elif dev.controllable:
                glow = hex_c
            else:
                glow = "#3D4F45"

            # Pixel stepped card
            p.setBrush(QBrush(QColor("#121A16")))
            p.setPen(QPen(QColor("#00FF66") if is_sel else QColor("#263D30"), 2.0))
            p.drawRect(rect)

            # Nearest-neighbor pixel-art sprite
            pix = render_pixel_sprite(dev.category, glow, scale=3)
            sx = rect.center().x() - pix.width() / 2.0
            sy = rect.top() + 12
            p.drawPixmap(int(sx), int(sy), pix)

            # Name & Status badge
            p.setPen(QColor("#EDF7F0"))
            p.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
            p.drawText(
                QRectF(rect.left() + 8, sy + pix.height() + 6, rect.width() - 16, 32),
                Qt.AlignmentFlag.AlignHCenter | Qt.TextFlag.TextWordWrap,
                dev.name,
            )

            badge_txt = "EXCLUÍDO" if is_excl else ("CONTROLÁVEL" if dev.controllable else "SOMENTE LEITURA")
            badge_col = "#91A89A" if (is_excl or not dev.controllable) else "#00FF66"
            p.setPen(QColor(badge_col))
            p.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
            p.drawText(QRectF(rect.left() + 8, rect.bottom() - 22, rect.width() - 16, 16), Qt.AlignmentFlag.AlignHCenter, badge_txt)
