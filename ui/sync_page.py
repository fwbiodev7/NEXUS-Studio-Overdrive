"""NEXUS Sync — Thermal Sync, Gaming Sync, Night Mode, and Audio/Screen Sync."""
from PySide6.QtCore import QTimer, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)
from core.lighting_engine.engine import LightingEngine
from core.performance.monitor import HardwareMonitor
from core.profiles.presets import ProfileManager
from core.sync.manager import GamingSyncWatcher, thermal_color


class SyncPage(QWidget):
    notify = Signal(str, str)

    def __init__(self, engine: LightingEngine, monitor: HardwareMonitor, profiles: ProfileManager, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.monitor = monitor
        self.profiles = profiles
        self.watcher = GamingSyncWatcher()

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(14)

        hdr = QLabel("NEXUS Sync — Sincronização Inteligente (Opcional)")
        hdr.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        root.addWidget(hdr)

        # Thermal Sync
        t_card, tl = self._card("Thermal Sync (Temperatura da GPU -> Cor)")
        self.chk_thermal = QCheckBox("Ativar Thermal Sync nos dispositivos Direct Mode")
        self.thermal_lbl = QLabel("Verde (<45°C) → Âmbar → Vermelho (>80°C). Desativado por padrão.")
        self.thermal_lbl.setStyleSheet("color: #92A59A;")
        tl.addWidget(self.chk_thermal)
        tl.addWidget(self.thermal_lbl)
        root.addWidget(t_card)

        # Gaming Sync
        g_card, gl = self._card("Gaming Sync (Perfil por Executável — Sem Injeção)")
        self.chk_gaming = QCheckBox("Monitorar processos em execução (somente leitura)")
        g_row = QHBoxLayout()
        self.game_exe_edit = QLineEdit()
        self.game_exe_edit.setPlaceholderText("Ex: valorant.exe ou cyber.exe")
        add_rule = QPushButton("Associar ao Perfil Atual")
        add_rule.clicked.connect(self._add_game_rule)
        g_row.addWidget(self.game_exe_edit, 1)
        g_row.addWidget(add_rule)
        self.game_rules_lbl = QLabel("Nenhuma regra configurada.")
        self.game_rules_lbl.setStyleSheet("color: #92A59A;")
        gl.addWidget(self.chk_gaming)
        gl.addLayout(g_row)
        gl.addWidget(self.game_rules_lbl)
        root.addWidget(g_card)

        # Night Mode
        n_card, nl = self._card("Night Mode (Redução de Brilho)")
        self.chk_night = QCheckBox("Ativar Modo Noturno (limitar brilho máximo para 30%)")
        nl.addWidget(self.chk_night)
        root.addWidget(n_card)

        # Audio & Screen Sync info
        as_card, asl = self._card("Audio Sync (WASAPI) & Screen Sync (DXGI)")
        as_lbl = QLabel(
            "Processamento 100% local e desativado por padrão. Sem captura de microfone ou envio de dados externos."
        )
        as_lbl.setWordWrap(True)
        as_lbl.setStyleSheet("color: #92A59A;")
        asl.addWidget(as_lbl)
        root.addWidget(as_card)
        root.addStretch()

        self._timer = QTimer(self)
        self._timer.setInterval(2500)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def _card(self, title: str):
        c = QFrame()
        c.setObjectName("Card")
        l = QVBoxLayout(c)
        l.setContentsMargins(16, 12, 16, 12)
        lbl = QLabel(title)
        lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        l.addWidget(lbl)
        return c, l

    def _add_game_rule(self) -> None:
        exe = self.game_exe_edit.text().strip().lower()
        if not exe:
            return
        self.watcher.rules[exe] = "deus_das_historias"
        self.game_exe_edit.clear()
        self.game_rules_lbl.setText("Regras ativas: " + ", ".join(self.watcher.rules.keys()))
        self.notify.emit(f"Regra Gaming Sync adicionada para {exe}.", "info")

    def _tick(self) -> None:
        if self.chk_thermal.isChecked():
            s = self.monitor.sample()
            if s.gpu_temp_c is not None:
                col = thermal_color(s.gpu_temp_c)
                bright = 30 if self.chk_night.isChecked() else 100
                self.engine.apply_global_color(col, bright)
                self.thermal_lbl.setText(f"GPU: {s.gpu_temp_c:.0f}°C → {col.to_hex()} (Brilho {bright}%)")
