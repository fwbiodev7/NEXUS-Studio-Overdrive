"""NEXUS RGB — Universal Control Hub (PySide6 Desktop UI)."""
import json
from pathlib import Path
from typing import Dict
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSlider,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from core.capability_manager.models import ApplyStatus, CapabilityState, RgbColor
from core.device_manager.manager import DeviceManager
from core.lighting_engine.engine import LightingEngine
from core.profiles.presets import ProfileManager
from devices.elg_kaus.protocol import KAUS_LIGHTING_MODES
from ui.setup_canvas import SetupCanvas

DARK_QSS = """
QMainWindow, QWidget {
    background-color: #090C0B;
    color: #EDF5EF;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}
QFrame#Sidebar {
    background-color: #0D1210;
    border-right: 1px solid #29362F;
}
QFrame#Header {
    background-color: #111715;
    border-bottom: 1px solid #29362F;
}
QFrame#Card {
    background-color: #111715;
    border: 1px solid #29362F;
    border-radius: 10px;
}
QFrame#CardElevated {
    background-color: #19211D;
    border: 1px solid #29362F;
    border-radius: 10px;
}
QListWidget#NavList {
    background-color: transparent;
    border: none;
    outline: none;
}
QListWidget#NavList::item {
    padding: 11px 14px;
    border-radius: 8px;
    margin: 2px 8px;
    color: #8B9E91;
}
QListWidget#NavList::item:selected {
    background-color: #19211D;
    color: #35E884;
    border-left: 3px solid #35E884;
    font-weight: 600;
}
QListWidget#NavList::item:hover:!selected {
    background-color: #131B17;
    color: #EDF5EF;
}
QPushButton {
    background-color: #19211D;
    color: #EDF5EF;
    border: 1px solid #29362F;
    border-radius: 8px;
    padding: 8px 14px;
    font-weight: 500;
}
QPushButton:hover {
    border-color: #35E884;
    color: #64FFA3;
}
QPushButton#PrimaryBtn {
    background-color: #35E884;
    color: #090C0B;
    border: none;
    font-weight: 700;
}
QPushButton#PrimaryBtn:hover {
    background-color: #64FFA3;
}
QLineEdit, QComboBox, QTextEdit {
    background-color: #19211D;
    border: 1px solid #29362F;
    border-radius: 6px;
    padding: 6px 10px;
    color: #EDF5EF;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #19211D;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #35E884;
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
}
"""


class NexusMainWindow(QMainWindow):
    def __init__(self, dm: DeviceManager, engine: LightingEngine, profiles: ProfileManager, root_dir: Path):
        super().__init__()
        self.dm = dm
        self.engine = engine
        self.profiles = profiles
        self.root_dir = root_dir
        self._preview_color = RgbColor(0, 255, 102)
        self._brightness = 100
        self._selected_device_id = None
        self._color_history = ["#00FF66", "#7CFFB2", "#B80024", "#00CFFF", "#FFFFFF"]

        self.setWindowTitle("NEXUS RGB — Universal Control Hub")
        self.resize(1160, 740)
        self.setStyleSheet(DARK_QSS)

        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(220)
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(0, 18, 0, 14)

        brand = QLabel("  NEXUS RGB")
        brand.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        brand.setStyleSheet("color: #35E884; padding-left: 12px;")
        sub = QLabel("  Universal Control Hub")
        sub.setStyleSheet("color: #8B9E91; font-size: 11px; padding-left: 12px; margin-bottom: 12px;")
        sb_layout.addWidget(brand)
        sb_layout.addWidget(sub)

        self.nav = QListWidget()
        self.nav.setObjectName("NavList")
        for item_text in ("Visão Geral", "Dispositivos", "Iluminação Global", "Periféricos (KAUS)", "Diagnóstico"):
            self.nav.addItem(QListWidgetItem(item_text))
        self.nav.setCurrentRow(0)
        self.nav.currentRowChanged.connect(self._on_nav)
        sb_layout.addWidget(self.nav)

        refresh_btn = QPushButton("Atualizar Hardware")
        refresh_btn.clicked.connect(self.refresh_devices)
        sb_layout.addWidget(refresh_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        root_layout.addWidget(sidebar)

        # Main area
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        header = QFrame()
        header.setObjectName("Header")
        header.setFixedHeight(58)
        hdr_layout = QHBoxLayout(header)
        hdr_layout.setContentsMargins(20, 0, 20, 0)
        self.hdr_status = QLabel("Inicializando...")
        self.hdr_status.setStyleSheet("font-weight: 600;")
        self.hdr_preview = QLabel("Prévia: #00FF66")
        self.hdr_preview.setStyleSheet("color: #35E884; font-weight: 600;")
        hdr_layout.addWidget(self.hdr_status)
        hdr_layout.addStretch()
        hdr_layout.addWidget(self.hdr_preview)
        right_layout.addWidget(header)

        self.pages = QStackedWidget()
        right_layout.addWidget(self.pages)
        root_layout.addWidget(right)

        self._build_overview_page()
        self._build_devices_page()
        self._build_lighting_page()
        self._build_kaus_page()
        self._build_diag_page()

        self.refresh_devices()

    def _on_nav(self, idx: int) -> None:
        self.pages.setCurrentIndex(idx)

    def _make_card(self, title: str) -> tuple[QFrame, QVBoxLayout]:
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 14, 16, 14)
        lbl = QLabel(title)
        lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        lay.addWidget(lbl)
        return card, lay

    def _build_overview_page(self) -> None:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(14)

        self.ov_summary_card, sum_lay = self._make_card("Resumo do Setup")
        self.ov_summary_lbl = QLabel()
        self.ov_summary_lbl.setWordWrap(True)
        sum_lay.addWidget(self.ov_summary_lbl)
        lay.addWidget(self.ov_summary_card)

        map_card, map_lay = self._make_card("Visualização Interativa do Setup (Clique para selecionar)")
        self.setup_canvas = SetupCanvas()
        self.setup_canvas.deviceSelected.connect(self._on_canvas_device_selected)
        map_lay.addWidget(self.setup_canvas)
        lay.addWidget(map_card)

        self.ov_backends_card, bk_lay = self._make_card("Status dos Backends")
        self.ov_backends_lbl = QLabel()
        self.ov_backends_lbl.setWordWrap(True)
        bk_lay.addWidget(self.ov_backends_lbl)
        lay.addWidget(self.ov_backends_card)

        self.ov_warn_card, w_lay = self._make_card("Alertas de Compatibilidade e Concorrência")
        self.ov_warn_lbl = QLabel()
        self.ov_warn_lbl.setWordWrap(True)
        self.ov_warn_lbl.setStyleSheet("color: #E45D65;")
        w_lay.addWidget(self.ov_warn_lbl)
        lay.addWidget(self.ov_warn_card)

        lay.addStretch()
        self.pages.addWidget(page)

    def _build_devices_page(self) -> None:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        container = QWidget()
        self.dev_layout = QVBoxLayout(container)
        self.dev_layout.setContentsMargins(24, 20, 24, 20)
        self.dev_layout.setSpacing(12)
        scroll.setWidget(container)
        self.pages.addWidget(scroll)

    def _build_lighting_page(self) -> None:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(14)

        ctrl_card, c_lay = self._make_card("Editor de Cor Global (Prévia vs Hardware Real)")
        row = QHBoxLayout()
        self.color_swatch = QFrame()
        self.color_swatch.setFixedSize(48, 48)
        self.color_swatch.setStyleSheet("background-color: #00FF66; border-radius: 8px; border: 1px solid #29362F;")
        row.addWidget(self.color_swatch)

        self.hex_input = QLineEdit("#00FF66")
        self.hex_input.setFixedWidth(110)
        self.hex_input.textChanged.connect(self._on_hex_edited)
        row.addWidget(QLabel("HEX:"))
        row.addWidget(self.hex_input)

        pick_btn = QPushButton("Seletor de Cor")
        pick_btn.clicked.connect(self._open_color_picker)
        row.addWidget(pick_btn)

        self.bright_slider = QSlider(Qt.Orientation.Horizontal)
        self.bright_slider.setRange(0, 100)
        self.bright_slider.setValue(100)
        self.bright_slider.valueChanged.connect(self._on_brightness_changed)
        self.bright_lbl = QLabel("Brilho: 100%")
        row.addWidget(self.bright_lbl)
        row.addWidget(self.bright_slider)

        apply_btn = QPushButton("Aplicar aos Compatíveis")
        apply_btn.setObjectName("PrimaryBtn")
        apply_btn.clicked.connect(self._apply_global_color)
        row.addWidget(apply_btn)

        off_btn = QPushButton("Desligar")
        off_btn.clicked.connect(self._turn_off_all)
        row.addWidget(off_btn)
        c_lay.addLayout(row)
        lay.addWidget(ctrl_card)

        preset_card, p_lay = self._make_card("Presets Exclusivos")
        p_row = QHBoxLayout()
        for preset in self.profiles.list_presets():
            btn = QPushButton(preset.name)
            btn.setToolTip(f"{preset.primary_hex} — {preset.description}")
            btn.clicked.connect(lambda _=False, pr=preset: self._apply_preset(pr))
            p_row.addWidget(btn)
        p_lay.addLayout(p_row)
        lay.addWidget(preset_card)

        fb_card, fb_lay = self._make_card("Resultado Real por Dispositivo")
        self.lighting_feedback = QTextEdit()
        self.lighting_feedback.setReadOnly(True)
        fb_lay.addWidget(self.lighting_feedback)
        lay.addWidget(fb_card)

        self.pages.addWidget(page)

    def _build_kaus_page(self) -> None:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(14)

        card, c_lay = self._make_card("Módulo Nativo — ELG KAUS Wireless (MGKS)")
        info = QLabel(
            "Protocolo verificado por engenharia reversa de MouseHub.exe:\n"
            "• Interface alvo: MI_02&COL02 (UsagePage 0xFF91, Usage 0x0000, 33 bytes)\n"
            "• Comando de iluminação observado (0x40F9F0): 0C 21 0B 00 00 <modo>\n"
            "• Cor estática RGB arbitrária (#00FF66) NÃO é serializada pelo software oficial."
        )
        info.setWordWrap(True)
        info.setStyleSheet("color: #8B9E91;")
        c_lay.addWidget(info)

        row = QHBoxLayout()
        self.kaus_mode_combo = QComboBox()
        for mid, name in KAUS_LIGHTING_MODES.items():
            self.kaus_mode_combo.addItem(f"{mid}: {name}", mid)
        row.addWidget(QLabel("Modo oficial:"))
        row.addWidget(self.kaus_mode_combo)

        send_mode_btn = QPushButton("Aplicar Modo Oficial")
        send_mode_btn.setObjectName("PrimaryBtn")
        send_mode_btn.clicked.connect(self._apply_kaus_mode)
        row.addWidget(send_mode_btn)
        c_lay.addLayout(row)

        self.kaus_result_lbl = QLabel("Nenhuma operação enviada ainda.")
        c_lay.addWidget(self.kaus_result_lbl)
        lay.addWidget(card)
        lay.addStretch()
        self.pages.addWidget(page)

    def _build_diag_page(self) -> None:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(12)

        card, c_lay = self._make_card("Diagnóstico Técnico Integrado (Somente Leitura)")
        self.diag_text = QTextEdit()
        self.diag_text.setReadOnly(True)
        c_lay.addWidget(self.diag_text)

        export_btn = QPushButton("Exportar Relatório JSON")
        export_btn.clicked.connect(self._export_diag)
        c_lay.addWidget(export_btn, alignment=Qt.AlignmentFlag.AlignRight)
        lay.addWidget(card)
        self.pages.addWidget(page)

    def refresh_devices(self) -> None:
        devs = self.dm.refresh()
        controllable = sum(1 for d in devs if d.controllable)
        self.hdr_status.setText(f"Dispositivos: {len(devs)} detectado(s) | {controllable} controlável(is)")

        self.ov_summary_lbl.setText(
            f"Total detectado: {len(devs)} componente(s)\n"
            f"Controláveis agora: {controllable}\n"
            f"Inventário sem controle ativo: {len(devs) - controllable}"
        )
        bk_lines = [f"• {b.name}: {b.status}" for b in self.dm.backends]
        self.ov_backends_lbl.setText("\n".join(bk_lines))
        self.ov_warn_lbl.setText("\n".join(self.dm.warnings) if self.dm.warnings else "Nenhum conflito detectado.")

        # Rebuild devices list
        while self.dev_layout.count():
            item = self.dev_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for d in devs:
            card, c_lay = self._make_card(f"{d.name}  [{d.category.upper()}]")
            meta = QLabel(
                f"Backend: {d.backend} | Conexão: {d.connection} | Controlável: {'Sim' if d.controllable else 'Não'}\n"
                f"Capacidades: static_color={d.capabilities.static_color.value}, "
                f"custom_rgb={d.capabilities.custom_rgb.value}, "
                f"preset_effects={d.capabilities.preset_effects.value}"
            )
            meta.setWordWrap(True)
            meta.setStyleSheet("color: #8B9E91;")
            c_lay.addWidget(meta)
            if d.notes:
                n_lbl = QLabel(d.notes)
                n_lbl.setWordWrap(True)
                c_lay.addWidget(n_lbl)
            excl = QCheckBox("Excluir da sincronização global")
            excl.setChecked(self.engine.is_excluded(d.device_id))
            excl.toggled.connect(lambda checked, did=d.device_id: self.engine.set_excluded(did, checked))
            c_lay.addWidget(excl)
            self.dev_layout.addWidget(card)
        self.dev_layout.addStretch()

        diag_payload = {
            "backends": {b.name: b.status for b in self.dm.backends},
            "warnings": self.dm.warnings,
            "devices": [
                {
                    "device_id": d.device_id,
                    "name": d.name,
                    "backend": d.backend,
                    "connection": d.connection,
                    "controllable": d.controllable,
                    "capabilities": d.capabilities.to_dict(),
                    "notes": d.notes,
                }
                for d in devs
            ],
        }
        self.diag_text.setPlainText(json.dumps(diag_payload, indent=2, ensure_ascii=False))
        self._update_canvas()

    def _update_canvas(self) -> None:
        if hasattr(self, "setup_canvas"):
            excluded = {d.device_id for d in self.dm.all_devices if self.engine.is_excluded(d.device_id)}
            self.setup_canvas.set_state(
                self.dm.all_devices,
                self._preview_color.to_hex(),
                self.engine.last_results,
                excluded,
                self._selected_device_id,
            )

    def _on_canvas_device_selected(self, device_id: str) -> None:
        self._selected_device_id = device_id
        self._update_canvas()
        self.hdr_status.setText(f"Selecionado: {device_id}")

    def _on_hex_edited(self, text: str) -> None:
        try:
            c = RgbColor.from_hex(text)
            self._preview_color = c
            self.color_swatch.setStyleSheet(
                f"background-color: {c.to_hex()}; border-radius: 8px; border: 1px solid #29362F;"
            )
            self.hdr_preview.setText(f"Prévia: {c.to_hex()} ({self._brightness}%)")
        except ValueError:
            pass

    def _on_brightness_changed(self, val: int) -> None:
        self._brightness = val
        self.bright_lbl.setText(f"Brilho: {val}%")
        self.hdr_preview.setText(f"Prévia: {self._preview_color.to_hex()} ({val}%)")

    def _open_color_picker(self) -> None:
        qc = QColorDialog.getColor(QColor(self._preview_color.to_hex()), self, "Selecionar Cor Global")
        if qc.isValid():
            self.hex_input.setText(qc.name().upper())

    def _apply_global_color(self) -> None:
        results = self.engine.apply_global_color(self._preview_color, self._brightness)
        self.lighting_feedback.setPlainText(
            "\n".join(f"[{r.status.value.upper()}] {r.device_id}: {r.message}" for r in results)
        )
        self._update_canvas()

    def _apply_preset(self, preset) -> None:
        self.hex_input.setText(preset.primary_hex)
        self.bright_slider.setValue(preset.brightness)
        results = self.engine.apply_preset(preset)
        self.lighting_feedback.setPlainText(
            f"Preset '{preset.name}':\n" +
            "\n".join(f"[{r.status.value.upper()}] {r.device_id}: {r.message}" for r in results)
        )
        self._update_canvas()

    def _turn_off_all(self) -> None:
        results = self.engine.turn_off_all()
        self.lighting_feedback.setPlainText(
            "\n".join(f"[{r.status.value.upper()}] {r.device_id}: {r.message}" for r in results)
        )
        self._update_canvas()

    def _apply_kaus_mode(self) -> None:
        mode_id = self.kaus_mode_combo.currentData()
        kaus_ctrls = [c for c in self.dm.controllers.values() if c.info.device_id.startswith("elg_kaus")]
        if not kaus_ctrls:
            self.kaus_result_lbl.setText("[ERROR] ELG KAUS não conectado.")
            return
        res = kaus_ctrls[0].apply_mode(mode_id)
        self.kaus_result_lbl.setText(f"[{res.status.value.upper()}] {res.message} ({res.raw_hex})")

    def _export_diag(self) -> None:
        out_path = self.root_dir / "logs" / "nexus_diagnostic_report.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(self.diag_text.toPlainText(), encoding="utf-8")
        self.hdr_status.setText(f"Relatório exportado: {out_path.name}")

    def closeEvent(self, event) -> None:
        self.dm.shutdown()
        super().closeEvent(event)
