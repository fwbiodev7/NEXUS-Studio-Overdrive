"""NEXUS Performance — Read-only Hardware Monitoring Dashboard (psutil + NVML)."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QProgressBar, QVBoxLayout, QWidget
from core.performance.monitor import HardwareMonitor


class PerformancePage(QWidget):
    def __init__(self, monitor: HardwareMonitor, parent=None):
        super().__init__(parent)
        self.monitor = monitor

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(14)

        hdr = QLabel("NEXUS Performance — Monitoramento Local (Somente Leitura)")
        hdr.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        root.addWidget(hdr)

        grid = QGridLayout()
        grid.setSpacing(14)

        self.cpu_card, self.cpu_val, self.cpu_bar, self.cpu_sub = self._metric_card("Processador (CPU)")
        self.gpu_card, self.gpu_val, self.gpu_bar, self.gpu_sub = self._metric_card("Placa de Vídeo (GPU)")
        self.ram_card, self.ram_val, self.ram_bar, self.ram_sub = self._metric_card("Memória RAM")
        self.disk_card, self.disk_val, self.disk_bar, self.disk_sub = self._metric_card("Armazenamento (C:\\)")

        grid.addWidget(self.cpu_card, 0, 0)
        grid.addWidget(self.gpu_card, 0, 1)
        grid.addWidget(self.ram_card, 1, 0)
        grid.addWidget(self.disk_card, 1, 1)
        root.addLayout(grid)

        src = QLabel("Fontes reais: psutil (CPU/RAM/Disco) e NVIDIA NVML (GPU). Sensores indisponíveis não são simulados.")
        src.setStyleSheet("color: #92A59A; font-size: 11px;")
        root.addWidget(src)
        root.addStretch()

        self._timer = QTimer(self)
        self._timer.setInterval(1500)
        self._timer.timeout.connect(self.refresh_metrics)
        self._timer.start()
        self.refresh_metrics()

    def _metric_card(self, title: str):
        c = QFrame()
        c.setObjectName("Card")
        l = QVBoxLayout(c)
        l.setContentsMargins(16, 14, 16, 14)
        l.setSpacing(8)
        t = QLabel(title)
        t.setStyleSheet("color: #92A59A; font-weight: 600;")
        v = QLabel("0%")
        v.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        v.setStyleSheet("color: #00E878;")
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setTextVisible(False)
        bar.setFixedHeight(8)
        bar.setStyleSheet(
            "QProgressBar { background: #171E19; border-radius: 4px; }"
            "QProgressBar::chunk { background: #00E878; border-radius: 4px; }"
        )
        sub = QLabel("")
        sub.setWordWrap(True)
        sub.setStyleSheet("color: #92A59A;")
        l.addWidget(t)
        l.addWidget(v)
        l.addWidget(bar)
        l.addWidget(sub)
        return c, v, bar, sub

    def refresh_metrics(self) -> None:
        if not self.isVisible() and self.cpu_val.text() != "0%":
            return
        s = self.monitor.sample()
        self.cpu_val.setText(f"{s.cpu_percent:.0f}%")
        self.cpu_bar.setValue(int(s.cpu_percent))
        freq_txt = f"{s.cpu_freq_mhz:.0f} MHz" if s.cpu_freq_mhz else "N/D"
        self.cpu_sub.setText(f"Núcleos lógicos: {s.cpu_cores} • Frequência: {freq_txt}")

        if s.gpu_name:
            u = int(s.gpu_util_percent or 0)
            self.gpu_val.setText(f"{u}% • {s.gpu_temp_c:.0f}°C" if s.gpu_temp_c is not None else f"{u}%")
            self.gpu_bar.setValue(u)
            pwr = f" • {s.gpu_power_w:.1f}W" if s.gpu_power_w is not None else ""
            self.gpu_sub.setText(f"{s.gpu_name}\nVRAM: {s.gpu_vram_used_mb:.0f} / {s.gpu_vram_total_mb:.0f} MB{pwr}")
        else:
            self.gpu_val.setText("N/D")
            self.gpu_bar.setValue(0)
            self.gpu_sub.setText("NVML indisponível ou GPU sem telemetria.")

        self.ram_val.setText(f"{s.ram_percent:.0f}%")
        self.ram_bar.setValue(int(s.ram_percent))
        self.ram_sub.setText(f"Em uso: {s.ram_used_gb:.2f} GB / {s.ram_total_gb:.2f} GB")

        self.disk_val.setText(f"{s.disk_percent:.0f}%")
        self.disk_bar.setValue(int(s.disk_percent))
        self.disk_sub.setText(f"Espaço livre em C:\\: {s.disk_free_gb:.1f} GB")
