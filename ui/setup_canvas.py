"""NEXUS 2.0 Interactive Vector Setup Visualizer & Draggable Spatial Layout."""
from typing import Dict, List, Optional
from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget
from core.capability_manager.models import ApplyStatus, DeviceInfo, SpatialNode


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
        self._dragging_id: Optional[str] = None
        self._drag_offset = QPointF(0, 0)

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

    def _draw_component_vector(self, p: QPainter, category: str, area: QRectF, glow: QColor) -> None:
        p.save()
        cx, cy = area.center().x(), area.center().y()
        s = min(area.width() / 110.0, area.height() / 76.0, 1.0)
        p.translate(cx, cy)
        p.scale(s, s)
        cx, cy = 0.0, 0.0
        pen_dim = QPen(QColor("#2F3E35"), 1.6)
        pen_glow = QPen(glow, 2.2)

        if category == "motherboard":
            # ATX board outline + glowing ARGB header strips
            board = QRectF(cx - 34, cy - 34, 68, 68)
            p.setPen(pen_dim)
            p.setBrush(QBrush(QColor("#141C18")))
            p.drawRoundedRect(board, 6, 6)
            p.setPen(pen_glow)
            p.drawLine(QPointF(board.left() + 8, board.top() + 10), QPointF(board.left() + 8, board.bottom() - 10))
            p.drawRoundedRect(QRectF(cx - 10, cy - 12, 24, 24), 4, 4)
        elif category == "ram":
            # Dual DIMM modules with top LED lightbars
            for dx in (-16, 4):
                stick = QRectF(cx + dx, cy - 30, 12, 60)
                p.setPen(pen_dim)
                p.setBrush(QBrush(QColor("#141C18")))
                p.drawRoundedRect(stick, 3, 3)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QBrush(glow))
                p.drawRoundedRect(QRectF(stick.left() + 2, stick.top() + 2, 8, 52), 2, 2)
        elif category == "mouse":
            # Ergonomic mouse silhouette + glowing underglow & wheel
            body = QRectF(cx - 20, cy - 32, 40, 64)
            p.setPen(pen_glow)
            p.setBrush(QBrush(QColor("#141C18")))
            p.drawRoundedRect(body, 18, 20)
            p.setPen(pen_dim)
            p.drawLine(QPointF(body.left() + 2, cy - 6), QPointF(body.right() - 2, cy - 6))
            p.setBrush(QBrush(glow))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(QRectF(cx - 3, cy - 22, 6, 12), 3, 3)
        elif category == "gpu":
            # Triple-fan GPU shroud + side RGB logo bar
            shroud = QRectF(cx - 46, cy - 20, 92, 40)
            p.setPen(pen_dim)
            p.setBrush(QBrush(QColor("#141C18")))
            p.drawRoundedRect(shroud, 6, 6)
            for fx in (-26, 0, 26):
                p.drawEllipse(QPointF(cx + fx, cy + 2), 10, 10)
            p.setBrush(QBrush(glow))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(QRectF(shroud.left() + 10, shroud.top() + 3, 44, 4), 2, 2)
        elif category == "keyboard":
            # Compact keyboard frame + glowing key rows
            kb = QRectF(cx - 48, cy - 20, 96, 40)
            p.setPen(pen_dim)
            p.setBrush(QBrush(QColor("#141C18")))
            p.drawRoundedRect(kb, 6, 6)
            p.setBrush(QBrush(glow))
            p.setPen(Qt.PenStyle.NoPen)
            for ry in (-10, -2, 6):
                p.drawRoundedRect(QRectF(kb.left() + 8, cy + ry, kb.width() - 16, 4), 2, 2)
        else:
            p.setPen(pen_glow)
            p.drawEllipse(QPointF(cx, cy), 22, 22)
        p.restore()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#0A0E0C"))

        # Subtle dot grid
        p.setPen(QColor("#18211C"))
        for gx in range(20, self.width(), 28):
            for gy in range(20, self.height(), 28):
                p.drawPoint(gx, gy)

        self._rects.clear()
        if not self._devices:
            p.setPen(QColor("#95A59B"))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Nenhum dispositivo detectado no momento.")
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
                glow = QColor("#2B362F")
            elif dev.controllable:
                glow = QColor(hex_c)
                if st not in (ApplyStatus.SENT, ApplyStatus.ACKNOWLEDGED, ApplyStatus.VERIFIED):
                    glow.setAlpha(155)
            else:
                glow = QColor("#3E4C44")

            p.setBrush(QBrush(QColor("#101512")))
            p.setPen(QPen(QColor("#00E878") if is_sel else QColor("#26332B"), 2.0 if is_sel else 1.1))
            p.drawRoundedRect(rect, 12, 12)

            # Vector illustration in upper area
            vec_rect = QRectF(rect.left() + 10, rect.top() + 14, rect.width() - 20, max(70.0, rect.height() * 0.48))
            self._draw_component_vector(p, dev.category, vec_rect, glow)

            # Name & badge
            p.setPen(QColor("#F0F6F2"))
            p.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
            p.drawText(
                QRectF(rect.left() + 10, vec_rect.bottom() + 4, rect.width() - 20, 36),
                Qt.AlignmentFlag.AlignHCenter | Qt.TextFlag.TextWordWrap,
                dev.name,
            )

            badge_txt = "EXCLUÍDO" if is_excl else ("CONTROLÁVEL" if dev.controllable else "SOMENTE LEITURA")
            badge_col = "#95A59B" if (is_excl or not dev.controllable) else "#00E878"
            p.setPen(QColor(badge_col))
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            p.drawText(QRectF(rect.left() + 10, rect.bottom() - 24, rect.width() - 20, 18), Qt.AlignmentFlag.AlignHCenter, badge_txt)
