"""NEXUS Device Lab — Hardware Registry, Plugin Architecture & Read-Only Discovery."""
import json
from pathlib import Path
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFileDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QTextEdit, QVBoxLayout, QWidget
from core.device_manager.manager import DeviceManager
from core.effects.library import EFFECT_LIBRARY
from core.library.manager import export_nexusfx, import_nexusfx
from core.plugins.base import PluginRegistry


class DeviceLabPage(QWidget):
    def __init__(self, dm: DeviceManager, plugins: PluginRegistry, root_dir: Path, parent=None):
        super().__init__(parent)
        self.dm = dm
        self.plugins = plugins
        self.root_dir = root_dir

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(12)

        hdr = QLabel("NEXUS Device Lab — Registro de Protocolos, Plugins & .nexusfx")
        hdr.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        root.addWidget(hdr)

        p_card = QFrame()
        p_card.setObjectName("Card")
        pl = QVBoxLayout(p_card)
        pl.addWidget(QLabel("Plugins Internos Registrados (API Versionada):"))
        self.plugin_lbl = QLabel()
        self.plugin_lbl.setWordWrap(True)
        self.plugin_lbl.setStyleSheet("color: #92A59A;")
        pl.addWidget(self.plugin_lbl)
        root.addWidget(p_card)

        r_card = QFrame()
        r_card.setObjectName("Card")
        rl = QVBoxLayout(r_card)
        rl.addWidget(QLabel("Registro Técnico de Dispositivos (Somente Leitura — Sem escrita HID arbitrária)"))
        self.reg_text = QTextEdit()
        self.reg_text.setReadOnly(True)
        rl.addWidget(self.reg_text)

        fx_row = QHBoxLayout()
        exp_fx = QPushButton("Exportar 'Deus das Histórias.nexusfx'")
        exp_fx.clicked.connect(self._export_sample_fx)
        fx_row.addWidget(exp_fx)
        fx_row.addStretch()
        rl.addLayout(fx_row)
        root.addWidget(r_card, 1)

        self.refresh_lab()

    def refresh_lab(self) -> None:
        metas = self.plugins.list_metadata()
        self.plugin_lbl.setText(
            "\n".join(f"• {m.name} v{m.version} ({m.vendor}) — IDs: {', '.join(m.supported_ids)}" for m in metas)
            or "Nenhum plugin registrado."
        )
        payload = [
            {
                "vendor_pid": d.hardware_key or "N/A",
                "name": d.name,
                "backend": d.backend,
                "connection": d.connection,
                "capabilities": d.capabilities.to_dict(),
            }
            for d in self.dm.all_devices
        ]
        self.reg_text.setPlainText(json.dumps(payload, indent=2, ensure_ascii=False))

    def _export_sample_fx(self) -> None:
        eff = next((e for e in EFFECT_LIBRARY if e.effect_id == "dl_deus_das_historias"), EFFECT_LIBRARY[0])
        out = self.root_dir / "profiles" / "Deus-das-Historias.nexusfx"
        export_nexusfx(eff, out)
        self.reg_text.setPlainText(f"Exportado com sucesso para:\n{out}\n\n" + out.read_text(encoding="utf-8"))
