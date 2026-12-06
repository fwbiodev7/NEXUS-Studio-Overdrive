"""Expanded Effect Library & DARKLIGHT Exclusive Collection Page."""
from typing import List
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)
from core.effects.library import EFFECT_LIBRARY, EffectDefinition


class EffectThumbnailBar(QWidget):
    """Animated gradient preview bar for each effect card."""

    def __init__(self, palette_hex: List[str], parent=None):
        super().__init__(parent)
        self.setFixedHeight(10)
        self._colors = [QColor(h) for h in palette_hex] or [QColor("#00FF66")]
        self._phase = 0.0

    def advance(self) -> None:
        self._phase = (self._phase + 0.04) % 1.0
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        grad = QLinearGradient(0, 0, self.width(), 0)
        n = len(self._colors)
        if n == 1:
            grad.setColorAt(0.0, self._colors[0])
            grad.setColorAt(1.0, self._colors[0])
        else:
            for i, c in enumerate(self._colors):
                pos = (i / (n - 1) + self._phase) % 1.0
                grad.setColorAt(pos, c)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(grad))
        p.drawRoundedRect(self.rect(), 5, 5)


class EffectsLibraryPage(QWidget):
    effectSelected = Signal(object)  # EffectDefinition

    def __init__(self, parent=None):
        super().__init__(parent)
        self._thumbs: List[EffectThumbnailBar] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(12)

        top = QHBoxLayout()
        title = QLabel("NEXUS Library — Biblioteca Procedural (62 Efeitos & Coleção DARKLIGHT)")
        title.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self.cat_combo = QComboBox()
        self.cat_combo.addItems(["Todos", "DARKLIGHT", "Clássicos", "Natureza", "Cosmos", "Tecnologia", "Cinematográficos", "Minimalistas"])
        self.cat_combo.currentTextChanged.connect(self._rebuild_grid)
        top.addWidget(title)
        top.addStretch()
        top.addWidget(QLabel("Categoria:"))
        top.addWidget(self.cat_combo)
        root.addLayout(top)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setSpacing(12)
        scroll.setWidget(self.grid_host)
        root.addWidget(scroll, 1)

        self._anim_timer = QTimer(self)
        self._anim_timer.setInterval(90)
        self._anim_timer.timeout.connect(self._tick_thumbs)
        self._anim_timer.start()

        self._rebuild_grid("Todos")

    def _tick_thumbs(self) -> None:
        if self.isVisible():
            for th in self._thumbs:
                th.advance()

    def _rebuild_grid(self, category: str) -> None:
        self._thumbs.clear()
        while self.grid.count():
            it = self.grid.takeAt(0)
            if it.widget():
                it.widget().deleteLater()

        items = [e for e in EFFECT_LIBRARY if category == "Todos" or e.category == category]
        for idx, eff in enumerate(items):
            card = QFrame()
            card.setObjectName("Card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(14, 12, 14, 12)
            cl.setSpacing(8)

            thumb = EffectThumbnailBar(eff.palette)
            self._thumbs.append(thumb)
            cl.addWidget(thumb)

            hdr = QHBoxLayout()
            name_lbl = QLabel(eff.name)
            name_lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            cat_lbl = QLabel(eff.category)
            cat_lbl.setStyleSheet("color: #00E878; font-size: 10px;")
            hdr.addWidget(name_lbl)
            hdr.addStretch()
            hdr.addWidget(cat_lbl)
            cl.addLayout(hdr)

            desc = QLabel(eff.description)
            desc.setWordWrap(True)
            desc.setStyleSheet("color: #95A59B; font-size: 11px;")
            cl.addWidget(desc)

            btn = QPushButton("Aplicar Efeito")
            btn.setObjectName("PrimaryBtn")
            btn.clicked.connect(lambda _=False, e=eff: self.effectSelected.emit(e))
            cl.addWidget(btn)

            self.grid.addWidget(card, idx // 3, idx % 3)
