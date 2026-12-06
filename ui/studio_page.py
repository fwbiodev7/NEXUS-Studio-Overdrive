"""NEXUS Studio — Multi-layer RGB Composition Laboratory."""
import time
from pathlib import Path
from typing import List
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)
from core.effects.library import EFFECT_LIBRARY
from core.effects.studio import StudioLayer, StudioPresetStore, StudioScene, evaluate_scene, sample_cpu_load_percent
from core.lighting_engine.engine import LightingEngine


class StudioPreviewBar(QWidget):
    """Real-time composited spatial preview strip for NEXUS Studio."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(44)
        self._scene: StudioScene = StudioScene("empty", "Vazio", [])
        self._t_sec = 0.0
        self._playing = True

    def set_scene(self, scene: StudioScene) -> None:
        self._scene = scene
        self.update()

    def set_time(self, t_sec: float) -> None:
        self._t_sec = t_sec
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        slices = 28
        sw = w / slices
        for i in range(slices):
            x = (i + 0.5) / slices
            col = evaluate_scene(self._scene, self._t_sec, x, 0.5)
            p.fillRect(int(i * sw), 0, int(sw) + 2, h, QColor(col.r, col.g, col.b))


class NexusStudioPage(QWidget):
    notify = Signal(str, str)

    def __init__(self, engine: LightingEngine, root_dir: Path, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.store = StudioPresetStore(root_dir / "profiles" / "studio")
        scenes = self.store.list_scenes()
        self._scene = scenes[0] if scenes else StudioScene("custom_studio", "Cena Personalizada", [])

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(12)

        # Header & Preview
        prev_card = QFrame()
        prev_card.setObjectName("Card")
        pl = QVBoxLayout(prev_card)
        pl.setContentsMargins(16, 12, 16, 12)
        hdr = QHBoxLayout()
        t_lbl = QLabel("NEXUS Studio — Laboratório de Composição em Camadas")
        t_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.scene_name = QLineEdit(self._scene.name)
        self.scene_name.setFixedWidth(240)
        apply_btn = QPushButton("Aplicar Cena no Setup")
        apply_btn.setObjectName("PrimaryBtn")
        apply_btn.clicked.connect(self._apply_scene)
        save_btn = QPushButton("Salvar Cena")
        save_btn.clicked.connect(self._save_scene)
        hdr.addWidget(t_lbl)
        hdr.addStretch()
        hdr.addWidget(self.scene_name)
        hdr.addWidget(save_btn)
        hdr.addWidget(apply_btn)
        pl.addLayout(hdr)

        self.preview_bar = StudioPreviewBar()
        self.preview_bar.set_scene(self._scene)
        pl.addWidget(self.preview_bar)
        root.addWidget(prev_card)

        # Body: Layer Stack + Layer Inspector
        body = QHBoxLayout()
        body.setSpacing(14)

        left = QFrame()
        left.setObjectName("Card")
        ll = QVBoxLayout(left)
        ll.addWidget(QLabel("Camadas de Iluminação (Ordem de Composição)"))
        self.layer_list = QListWidget()
        self.layer_list.currentRowChanged.connect(self._on_layer_selected)
        ll.addWidget(self.layer_list, 1)
        l_btns = QHBoxLayout()
        add_l = QPushButton("+ Nova Camada")
        add_l.clicked.connect(self._add_layer)
        del_l = QPushButton("Remover")
        del_l.clicked.connect(self._remove_layer)
        l_btns.addWidget(add_l)
        l_btns.addWidget(del_l)
        ll.addLayout(l_btns)
        body.addWidget(left, 1)

        right = QFrame()
        right.setObjectName("Card")
        rl = QVBoxLayout(right)
        rl.addWidget(QLabel("Propriedades da Camada"))

        self.chk_enabled = QCheckBox("Camada Ativa")
        self.chk_enabled.toggled.connect(self._update_layer)
        rl.addWidget(self.chk_enabled)

        self.eff_combo = QComboBox()
        for e in EFFECT_LIBRARY:
            self.eff_combo.addItem(f"{e.name} ({e.category})", e.effect_id)
        self.eff_combo.currentIndexChanged.connect(self._update_layer)
        rl.addWidget(QLabel("Efeito Base:"))
        rl.addWidget(self.eff_combo)

        self.blend_combo = QComboBox()
        self.blend_combo.addItems(["normal", "add", "screen", "multiply", "overlay", "max", "min"])
        self.blend_combo.currentTextChanged.connect(self._update_layer)
        rl.addWidget(QLabel("Modo de Mesclagem (Blend):"))
        rl.addWidget(self.blend_combo)

        self.op_lbl = QLabel("Opacidade: 100%")
        self.op_slider = QSlider(Qt.Orientation.Horizontal)
        self.op_slider.setRange(0, 100)
        self.op_slider.setValue(100)
        self.op_slider.valueChanged.connect(self._update_layer)
        rl.addWidget(self.op_lbl)
        rl.addWidget(self.op_slider)

        self.spd_lbl = QLabel("Velocidade: 50%")
        self.spd_slider = QSlider(Qt.Orientation.Horizontal)
        self.spd_slider.setRange(1, 100)
        self.spd_slider.setValue(50)
        self.spd_slider.valueChanged.connect(self._update_layer)
        rl.addWidget(self.spd_lbl)
        rl.addWidget(self.spd_slider)

        # Smart Vitals (Optional local CPU load)
        self.chk_cpu = QCheckBox("Efeito Inteligente: Reagir à carga local da CPU (opcional)")
        self.chk_cpu.setToolTip("Ajusta dinamicamente a velocidade/intensidade conforme uso da CPU local.")
        rl.addWidget(self.chk_cpu)
        rl.addStretch()
        body.addWidget(right, 1)

        root.addLayout(body, 1)

        # Bottom Timeline Bar
        tl_card = QFrame()
        tl_card.setObjectName("Card")
        tll = QHBoxLayout(tl_card)
        tll.setContentsMargins(14, 8, 14, 8)
        self.tl_play_btn = QPushButton("Pausar")
        self.tl_play_btn.clicked.connect(self._toggle_play)
        self.tl_reset_btn = QPushButton("Reinício")
        self.tl_reset_btn.clicked.connect(self._reset_timeline)
        self.tl_slider = QSlider(Qt.Orientation.Horizontal)
        self.tl_slider.setRange(0, 100)
        self.tl_slider.valueChanged.connect(self._on_scrub)
        self.tl_time_lbl = QLabel("0.0s / 10.0s")
        self.tl_time_lbl.setFixedWidth(90)
        tll.addWidget(QLabel("Timeline:"))
        tll.addWidget(self.tl_play_btn)
        tll.addWidget(self.tl_reset_btn)
        tll.addWidget(self.tl_slider, 1)
        tll.addWidget(self.tl_time_lbl)
        root.addWidget(tl_card)

        self._updating_ui = False
        self._playing = True
        self._t_sec = 0.0
        self._reload_layers()

        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._tick_preview)
        self._timer.start()

    def _tick_preview(self) -> None:
        if self.isVisible() and self._playing:
            self._t_sec = (self._t_sec + 0.05) % max(1.0, self._scene.duration_sec)
            self._updating_ui = True
            self.tl_slider.setValue(int((self._t_sec / max(1.0, self._scene.duration_sec)) * 100))
            self._updating_ui = False
            self.tl_time_lbl.setText(f"{self._t_sec:.1f}s / {self._scene.duration_sec:.1f}s")
            if self.chk_cpu.isChecked() and self._scene.layers:
                load = int(max(10, min(100, sample_cpu_load_percent())))
                self._scene.layers[0].speed = load
            self.preview_bar.set_time(self._t_sec)

    def _toggle_play(self) -> None:
        self._playing = not self._playing
        self.tl_play_btn.setText("Pausar" if self._playing else "Reproduzir")

    def _reset_timeline(self) -> None:
        self._t_sec = 0.0
        self.preview_bar.set_time(0.0)
        self.tl_time_lbl.setText(f"0.0s / {self._scene.duration_sec:.1f}s")

    def _on_scrub(self, val: int) -> None:
        if self._updating_ui:
            return
        self._t_sec = (val / 100.0) * max(1.0, self._scene.duration_sec)
        self.tl_time_lbl.setText(f"{self._t_sec:.1f}s / {self._scene.duration_sec:.1f}s")
        self.preview_bar.set_time(self._t_sec)

    def _reload_layers(self) -> None:
        self.layer_list.clear()
        for l in self._scene.layers:
            state = "✓" if l.enabled else "○"
            self.layer_list.addItem(f"{state}  {l.name}  [{l.effect_id} • {l.blend_mode}]")
        if self._scene.layers:
            self.layer_list.setCurrentRow(0)

    def _on_layer_selected(self, row: int) -> None:
        if not (0 <= row < len(self._scene.layers)):
            return
        self._updating_ui = True
        try:
            l = self._scene.layers[row]
            self.chk_enabled.setChecked(l.enabled)
            idx = self.eff_combo.findData(l.effect_id)
            if idx >= 0:
                self.eff_combo.setCurrentIndex(idx)
            self.blend_combo.setCurrentText(l.blend_mode)
            self.op_slider.setValue(int(l.opacity * 100))
            self.spd_slider.setValue(l.speed)
            self.op_lbl.setText(f"Opacidade: {int(l.opacity * 100)}%")
            self.spd_lbl.setText(f"Velocidade: {l.speed}%")
        finally:
            self._updating_ui = False

    def _update_layer(self) -> None:
        if self._updating_ui:
            return
        row = self.layer_list.currentRow()
        if not (0 <= row < len(self._scene.layers)):
            return
        l = self._scene.layers[row]
        l.enabled = self.chk_enabled.isChecked()
        l.effect_id = self.eff_combo.currentData()
        l.blend_mode = self.blend_combo.currentText()
        l.opacity = self.op_slider.value() / 100.0
        l.speed = self.spd_slider.value()
        self.op_lbl.setText(f"Opacidade: {self.op_slider.value()}%")
        self.spd_lbl.setText(f"Velocidade: {l.speed}%")
        self.layer_list.item(row).setText(f"{'✓' if l.enabled else '○'}  {l.name}  [{l.effect_id} • {l.blend_mode}]")
        self.preview_bar.set_scene(self._scene)

    def _add_layer(self) -> None:
        n = len(self._scene.layers) + 1
        self._scene.layers.append(StudioLayer(f"l{n}", f"Camada {n}", "wave", ["#00FF66", "#7CFFB2"], "add", 0.6, 50))
        self._reload_layers()
        self.preview_bar.set_scene(self._scene)

    def _remove_layer(self) -> None:
        row = self.layer_list.currentRow()
        if 0 <= row < len(self._scene.layers) and len(self._scene.layers) > 1:
            self._scene.layers.pop(row)
            self._reload_layers()
            self.preview_bar.set_scene(self._scene)

    def _save_scene(self) -> None:
        self._scene.name = self.scene_name.text().strip() or "Cena Studio"
        self.store.save_scene(self._scene)
        self.notify.emit(f"Cena '{self._scene.name}' salva no NEXUS Studio.", "info")

    def _apply_scene(self) -> None:
        res = self.engine.start_scene(self._scene)
        sent = sum(1 for r in res if r.status.value == "sent")
        self.notify.emit(f"Cena '{self._scene.name}' aplicada em {sent} dispositivo(s) compatível(is).", "info")
