"""Pixel Core Dashboard & Isometric Pixel Room matching the reference HUD."""
import math
from pathlib import Path
from typing import Callable, List, Optional
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QLinearGradient, QPainter, QPen, QPixmap, QPolygonF
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from core.capability_manager.models import DeviceInfo
from core.performance.monitor import SystemSnapshot
from ui.pixel_sprites import paint_dither_banner, render_pixel_sprite


class PixelHeroBanner(QFrame):
    """Cinematic pixel-art hero banner with cloaked silhouette, glowing moon, archway, and energy wave."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(112)
        self._hex = "#00FF66"
        self._title = "Deus das Histórias"
        self._sub = "Energia Arcana"
        self._phase = 0.0

    def set_effect(self, title: str, sub: str, hex_color: str) -> None:
        self._title = title
        self._sub = sub
        self._hex = hex_color
        self.update()

    def advance(self) -> None:
        self._phase = (self._phase + 0.12) % (2 * math.pi)
        if self.isVisible():
            self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        w, h = self.width(), self.height()
        prim = QColor(self._hex)
        asset = Path(__file__).resolve().parents[1] / "assets" / "hero_deus_das_historias.png"
        if asset.exists():
            pix = QPixmap(str(asset)).scaled(w, h, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.FastTransformation)
            p.drawPixmap(0, 0, pix)
        else:
            paint_dither_banner(p, w, h, self._hex, "#070B09")

        # Glowing pixel moon
        moon_cx, moon_cy = int(w * 0.30), int(h * 0.48)
        for rad, alpha in ((44, 45), (32, 95), (22, 190)):
            c = QColor(prim)
            c.setAlpha(alpha)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(c))
            p.drawEllipse(moon_cx - rad, moon_cy - rad, rad * 2, rad * 2)

        # Cloaked pixel figure silhouette + flowing cape
        fig_x = int(w * 0.23)
        p.setBrush(QBrush(QColor("#090F0C")))
        # Cape pixels
        for i in range(9):
            px = fig_x - i * 8
            py = h - 22 - int(math.sin(i * 0.5 + self._phase) * 4)
            p.fillRect(px, py, 10, 12, QColor("#0B1611"))
            p.fillRect(px, py, 10, 3, prim)
        # Hood & body
        p.fillRect(fig_x + 4, h - 68, 16, 16, QColor("#080C0A"))
        p.fillRect(fig_x, h - 52, 24, 42, QColor("#080C0A"))

        # Gothic pixel archway on right of moon
        arch_x = int(w * 0.40)
        p.fillRect(arch_x, h - 78, 8, 68, QColor("#0D1511"))
        p.fillRect(arch_x + 34, h - 78, 8, 68, QColor("#0D1511"))
        p.fillRect(arch_x - 4, h - 84, 50, 10, QColor("#0D1511"))

        # City skyline silhouette
        for bx in range(int(w * 0.32), int(w * 0.62), 14):
            bh = 18 + ((bx * 7) % 28)
            p.fillRect(bx, h - bh, 11, bh, QColor("#09100D"))

        # Animated energy waveform along bottom
        p.setPen(QPen(prim, 2))
        prev_pt = None
        for x in range(0, w, 6):
            y = h - 14 - int(abs(math.sin(x * 0.045 + self._phase)) * 12)
            pt = QPointF(x, y)
            if prev_pt:
                p.drawLine(prev_pt, pt)
            prev_pt = pt

        # Right-side title & badge
        badge_x = int(w * 0.58)
        p.setBrush(QBrush(QColor("#102218")))
        p.setPen(QPen(prim, 1))
        p.drawRect(badge_x, 16, 98, 20)
        p.setPen(QColor("#B8FFD5"))
        p.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
        p.drawText(QRectF(badge_x, 16, 98, 20), Qt.AlignmentFlag.AlignCenter, "PERFIL ATIVO")

        p.setPen(QColor("#EDF7F0"))
        p.setFont(QFont("Consolas", 20, QFont.Weight.Bold))
        p.drawText(badge_x, 66, self._title)

        p.setPen(prim)
        p.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
        p.drawText(badge_x, 88, self._sub)

        # Stepped pixel border
        p.setPen(QPen(QColor("#263D30"), 2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(1, 1, w - 2, h - 2)


class IsometricPixelRoomWidget(QWidget):
    """Rich isometric pixel-art setup scene with dynamic RGB lighting on monitor, PC tower, RAM, keyboard & mouse."""

    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(210)
        self._hex = "#00FF66"
        self._phase = 0.0

    def set_glow(self, hex_color: str) -> None:
        self._hex = hex_color
        self.update()

    def mousePressEvent(self, event) -> None:
        self.clicked.emit()
        super().mousePressEvent(event)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        w, h = self.width(), self.height()
        prim = QColor(self._hex)
        dim = QColor(prim)
        dim.setAlpha(70)
        asset = Path(__file__).resolve().parents[1] / "assets" / "pixel_room_base.png"
        if asset.exists():
            pix = QPixmap(str(asset)).scaled(w, h, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.FastTransformation)
            p.drawPixmap(0, 0, pix)
            tint = QColor(prim)
            tint.setAlpha(28)
            p.fillRect(0, 0, w, h, tint)
            return

        # Dark cyberpunk room background + window skyline
        p.fillRect(0, 0, w, h, QColor("#0A100D"))
        win_rect = QRectF(w * 0.14, 12, w * 0.42, h * 0.56)
        p.fillRect(win_rect, QColor("#0E1824"))
        p.setPen(QPen(QColor("#263D30"), 2))
        p.drawRect(win_rect)
        # City buildings in window
        bx = int(win_rect.left()) + 6
        while bx < int(win_rect.right()) - 14:
            bh = 22 + ((bx * 13) % 44)
            p.fillRect(bx, int(win_rect.bottom()) - bh, 14, bh, QColor("#152232"))
            p.fillRect(bx + 3, int(win_rect.bottom()) - bh + 5, 3, 3, QColor("#E6B450"))
            p.fillRect(bx + 8, int(win_rect.bottom()) - bh + 12, 3, 3, dim)
            bx += 18

        # Desk surface
        desk = QPolygonF([
            QPointF(w * 0.04, h * 0.78),
            QPointF(w * 0.22, h * 0.56),
            QPointF(w * 0.96, h * 0.56),
            QPointF(w * 0.84, h * 0.94),
        ])
        p.setBrush(QBrush(QColor("#1A231E")))
        p.setPen(QPen(QColor("#2D4236"), 2))
        p.drawPolygon(desk)

        # Monitor with glowing N emblem
        mon_x, mon_y, mon_w, mon_h = int(w * 0.22), int(h * 0.26), int(w * 0.26), int(h * 0.36)
        p.fillRect(mon_x, mon_y, mon_w, mon_h, QColor("#080C0A"))
        p.setPen(QPen(prim, 2))
        p.drawRect(mon_x, mon_y, mon_w, mon_h)
        p.fillRect(mon_x + 4, mon_y + 4, mon_w - 8, mon_h - 8, QColor("#0C1A13"))
        p.setPen(QPen(prim, 2))
        p.setFont(QFont("Consolas", 14, QFont.Weight.Bold))
        p.drawText(QRectF(mon_x, mon_y, mon_w, mon_h), Qt.AlignmentFlag.AlignCenter, "N")
        # Stand
        p.fillRect(mon_x + mon_w // 2 - 6, mon_y + mon_h, 12, 12, QColor("#263D30"))

        # Keyboard & Mouse on desk with dynamic glow
        kb_x, kb_y = int(w * 0.24), int(h * 0.70)
        p.fillRect(kb_x, kb_y, 92, 18, QColor("#0E1411"))
        p.setPen(QPen(prim, 1))
        p.drawRect(kb_x, kb_y, 92, 18)
        for kx in range(kb_x + 4, kb_x + 86, 8):
            p.fillRect(kx, kb_y + 4, 5, 4, prim)
            p.fillRect(kx, kb_y + 10, 5, 4, dim)

        ms_x, ms_y = kb_x + 106, kb_y + 2
        p.fillRect(ms_x, ms_y, 18, 14, QColor("#0E1411"))
        p.setPen(QPen(prim, 2))
        p.drawRect(ms_x, ms_y, 18, 14)
        p.fillRect(ms_x + 6, ms_y + 3, 6, 4, prim)

        # PC Tower on right with 2 RGB fans + RAM sticks
        pc_x, pc_y, pc_w, pc_h = int(w * 0.64), int(h * 0.16), int(w * 0.24), int(h * 0.60)
        p.fillRect(pc_x, pc_y, pc_w, pc_h, QColor("#0E1411"))
        p.setPen(QPen(QColor("#2D4236"), 2))
        p.drawRect(pc_x, pc_y, pc_w, pc_h)
        # Glass panel
        p.fillRect(pc_x + 6, pc_y + 8, pc_w - 12, pc_h - 16, QColor("#09100C"))
        # 2 RGB fans
        for fy in (pc_y + 18, pc_y + pc_h // 2 + 4):
            p.setPen(QPen(prim, 2))
            p.drawEllipse(pc_x + 14, fy, 26, 26)
            p.fillRect(pc_x + 24, fy + 10, 6, 6, prim)
        # RAM sticks
        for rx in (pc_x + pc_w - 28, pc_x + pc_w - 20):
            p.fillRect(rx, pc_y + 18, 5, 28, prim)
        # Mini pixel cat sitting on top of PC!
        cat_pix = render_pixel_sprite("cat_idle_0", self._hex, scale=2)
        p.drawPixmap(pc_x + pc_w // 2 - cat_pix.width() // 2, pc_y - cat_pix.height() + 2, cat_pix)


class SegmentedCircularGauge(QWidget):
    """Pixel-styled segmented ring gauge for CPU, GPU, and RAM."""

    def __init__(self, label: str, parent=None):
        super().__init__(parent)
        self.setFixedSize(96, 108)
        self._label = label
        self._pct = 0
        self._center_text = "0%"

    def set_value(self, pct: int, center_text: str) -> None:
        self._pct = max(0, min(100, pct))
        self._center_text = center_text
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() / 2.0, 44.0
        r = 32.0
        rect = QRectF(cx - r, cy - r, r * 2, r * 2)

        p.setPen(QPen(QColor("#1C2B22"), 7))
        p.drawArc(rect, 0, 360 * 16)

        span = int(-(self._pct / 100.0) * 360 * 16)
        p.setPen(QPen(QColor("#00FF66"), 7))
        p.drawArc(rect, 90 * 16, span)

        p.setPen(QColor("#EDF7F0"))
        p.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        p.drawText(QRectF(0, 26, self.width(), 36), Qt.AlignmentFlag.AlignCenter, self._center_text)

        p.setPen(QColor("#91A89A"))
        p.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        p.drawText(QRectF(0, 84, self.width(), 20), Qt.AlignmentFlag.AlignCenter, self._label)


class PixelDashboardPage(QWidget):
    """Main Pixel Core Dashboard matching the reference layout."""

    navigateTo = Signal(int)
    applyPresetId = Signal(str)
    applyLibraryEffectId = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(10)

        # 1. Hero Banner
        self.hero = PixelHeroBanner()
        root.addWidget(self.hero)

        # 2. 4 KPI Tiles
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(10)
        self.kpi_dev = self._kpi("Dispositivos", "0", "motherboard")
        self.kpi_ctrl = self._kpi("Controláveis", "0", "mouse")
        self.kpi_prof = self._kpi("Perfil Ativo", "Deus das Histórias", "ram")
        self.kpi_col = self._kpi("Cor Global (Prévia)", "#00FF66", "gpu")
        for k in (self.kpi_dev, self.kpi_ctrl, self.kpi_prof, self.kpi_col):
            kpi_row.addWidget(k)
        root.addLayout(kpi_row)

        # 3. Middle Grid: Left (Meu Setup + Efeitos Favoritos) | Right (Monitoramento + Dispositivos Detectados)
        mid = QHBoxLayout()
        mid.setSpacing(12)

        left_col = QVBoxLayout()
        left_col.setSpacing(10)

        setup_card, sl = self._card("Meu Setup")
        self.room = IsometricPixelRoomWidget()
        self.room.clicked.connect(lambda: self.navigateTo.emit(1))
        sl.addWidget(self.room)
        left_col.addWidget(setup_card, 3)

        fav_card, fl = self._card("Efeitos Favoritos")
        fav_row = QHBoxLayout()
        fav_row.setSpacing(8)
        for eid, title, col_hex in [
            ("dl_deus_das_historias", "Deus das\nHistórias", "#00FF66"),
            ("dl_ultimate_loki", "Ultimate\nLoki", "#D4AF37"),
            ("dl_gothic_eclipse", "Gothic\nEclipse", "#FF1744"),
            ("arc_reactor", "Arc\nReactor", "#00D4FF"),
            ("event_horizon", "Event\nHorizon", "#B026FF"),
        ]:
            btn = QPushButton(f"▶  {title}")
            btn.setMinimumHeight(54)
            btn.setStyleSheet(f"border: 2px solid {col_hex}; background: #0C1410; font-family: Consolas; font-size: 10px;")
            btn.clicked.connect(lambda _=False, eff_id=eid: self.applyLibraryEffectId.emit(eff_id))
            fav_row.addWidget(btn)
        fl.addLayout(fav_row)
        left_col.addWidget(fav_card, 1)
        mid.addLayout(left_col, 3)

        right_col = QVBoxLayout()
        right_col.setSpacing(10)

        mon_card, ml = self._card("Monitoramento (Tempo Real)")
        g_row = QHBoxLayout()
        self.g_cpu = SegmentedCircularGauge("CPU")
        self.g_gpu = SegmentedCircularGauge("GPU")
        self.g_ram = SegmentedCircularGauge("RAM")
        g_row.addWidget(self.g_cpu)
        g_row.addWidget(self.g_gpu)
        g_row.addWidget(self.g_ram)
        ml.addLayout(g_row)
        right_col.addWidget(mon_card, 1)

        dev_card, dl = self._card("Dispositivos Detectados")
        self.dev_list_lay = QVBoxLayout()
        self.dev_list_lay.setSpacing(5)
        dl.addLayout(self.dev_list_lay)
        dl.addStretch()
        right_col.addWidget(dev_card, 2)
        mid.addLayout(right_col, 2)

        root.addLayout(mid, 1)

        # 4. Bottom Quick Dock (5 cards)
        dock = QHBoxLayout()
        dock.setSpacing(10)
        for idx, title, sub in [
            (5, "Lighting Studio", "Criar e editar efeitos"),
            (3, "Control Center", "Configurar periféricos"),
            (4, "Biblioteca", "Efeitos e coleções"),
            (6, "NEXUS Sync", "Sincronização inteligente"),
            (7, "Performance", "Monitorar hardware"),
        ]:
            b = QPushButton(f"{title}\n{sub}")
            b.setMinimumHeight(46)
            b.setStyleSheet("text-align: left; padding: 6px 12px; font-family: Consolas;")
            b.clicked.connect(lambda _=False, page_idx=idx: self.navigateTo.emit(page_idx))
            dock.addWidget(b)
        root.addLayout(dock)

        self._timer = QTimer(self)
        self._timer.setInterval(120)
        self._timer.timeout.connect(self.hero.advance)
        self._timer.start()

    def _card(self, title: str):
        c = QFrame()
        c.setObjectName("Card")
        l = QVBoxLayout(c)
        l.setContentsMargins(12, 10, 12, 10)
        l.setSpacing(6)
        lbl = QLabel(title)
        lbl.setObjectName("PixelHeading")
        lbl.setStyleSheet("color: #B8FFD5; font-size: 12px;")
        l.addWidget(lbl)
        return c, l

    def _kpi(self, title: str, val: str, icon_kind: str) -> QFrame:
        f = QFrame()
        f.setObjectName("CardElevated")
        l = QHBoxLayout(f)
        l.setContentsMargins(10, 8, 10, 8)
        ic = QLabel()
        ic.setPixmap(render_pixel_sprite(icon_kind, "#00FF66", scale=2))
        l.addWidget(ic)
        txt = QVBoxLayout()
        t = QLabel(title)
        t.setStyleSheet("color: #91A89A; font-size: 10px;")
        v = QLabel(val)
        v.setObjectName("Val")
        v.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
        txt.addWidget(t)
        txt.addWidget(v)
        l.addLayout(txt, 1)
        return f

    def update_state(
        self,
        devices: List[DeviceInfo],
        active_profile: str,
        preview_hex: str,
        snap: Optional[SystemSnapshot],
    ) -> None:
        ctrl = sum(1 for d in devices if d.controllable)
        self.kpi_dev.findChild(QLabel, "Val").setText(str(len(devices)))
        self.kpi_ctrl.findChild(QLabel, "Val").setText(str(ctrl))
        self.kpi_prof.findChild(QLabel, "Val").setText(active_profile)
        self.kpi_col.findChild(QLabel, "Val").setText(preview_hex)
        self.room.set_glow(preview_hex)

        if snap:
            self.g_cpu.set_value(int(snap.cpu_percent), f"{snap.cpu_percent:.0f}%")
            if snap.gpu_temp_c is not None:
                self.g_gpu.set_value(int(snap.gpu_util_percent or 0), f"{snap.gpu_temp_c:.0f}°C")
            else:
                self.g_gpu.set_value(0, "N/D")
            self.g_ram.set_value(int(snap.ram_percent), f"{snap.ram_percent:.0f}%")

        while self.dev_list_lay.count():
            it = self.dev_list_lay.takeAt(0)
            if it.widget():
                it.widget().deleteLater()

        for d in devices[:6]:
            row = QHBoxLayout()
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {'#00FF66' if d.controllable else '#91A89A'};")
            name = QLabel(d.name)
            name.setStyleSheet("font-size: 11px;")
            badge = QLabel("Controlável" if d.controllable else "Somente leitura")
            badge.setStyleSheet(
                f"padding: 2px 6px; font-size: 10px; border: 1px solid {'#007A42' if d.controllable else '#263D30'}; "
                f"color: {'#00FF66' if d.controllable else '#91A89A'}; background: #0C130F;"
            )
            row.addWidget(dot)
            row.addWidget(name, 1)
            row.addWidget(badge)
            w = QWidget()
            w.setLayout(row)
            self.dev_list_lay.addWidget(w)
