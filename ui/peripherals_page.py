"""Peripherals Hub & Dedicated ELG KAUS Wireless (MGKS) Configuration Page."""
import json
from pathlib import Path
from typing import Callable, Dict, List, Optional
from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from core.capability_manager.models import ApplyStatus
from core.device_manager.manager import DeviceManager
from devices.elg_kaus.protocol import KAUS_BUTTON_NAMES, KAUS_LIGHTING_MODES, KAUS_POLLING_RATES


class InteractiveMouseWidget(QWidget):
    """Interactive vector mouse diagram with clickable buttons."""

    buttonClicked = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(220, 320)
        self._selected_btn = 0
        self._btn_rects: Dict[int, QRectF] = {}
        self._glow_hex = "#00E878"

    def set_glow(self, hex_color: str) -> None:
        self._glow_hex = hex_color
        self.update()

    def set_selected_button(self, idx: int) -> None:
        self._selected_btn = idx
        self.update()

    def mousePressEvent(self, event) -> None:
        pos = event.position()
        for bid, r in self._btn_rects.items():
            if r.contains(pos):
                self._selected_btn = bid
                self.buttonClicked.emit(bid)
                self.update()
                return
        super().mousePressEvent(event)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() / 2.0, self.height() / 2.0

        # Mouse shell
        shell = QRectF(cx - 72, 24, 144, 268)
        p.setBrush(QBrush(QColor("#111714")))
        p.setPen(QPen(QColor(self._glow_hex), 2.0))
        p.drawRoundedRect(shell, 62, 68)

        # Button hitboxes
        self._btn_rects = {
            0: QRectF(cx - 64, 34, 58, 100),   # Left
            1: QRectF(cx + 6, 34, 58, 100),    # Right
            2: QRectF(cx - 12, 58, 24, 46),    # Scroll
            4: QRectF(cx - 78, 138, 16, 36),   # Forward
            3: QRectF(cx - 78, 182, 16, 36),   # Back
        }

        for bid, r in self._btn_rects.items():
            sel = bid == self._selected_btn
            p.setBrush(QBrush(QColor("#1D3326" if sel else "#171F1A")))
            p.setPen(QPen(QColor("#00E878" if sel else "#2B3B31"), 1.6 if sel else 1.0))
            p.drawRoundedRect(r, 8, 8)
            p.setPen(QColor("#F0F6F2"))
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            label = {0: "ESQ", 1: "DIR", 2: "MID", 3: "VOL", 4: "AVA"}[bid]
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, label)

        # Logo emblem
        p.setPen(QPen(QColor(self._glow_hex), 2.0))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(cx, 224), 14, 14)


class PeripheralsPage(QWidget):
    """Central de Periféricos com página completa dedicada ao ELG KAUS Wireless (MGKS)."""

    notify = Signal(str, str)  # message, level

    def __init__(self, dm: DeviceManager, root_dir: Path, parent=None):
        super().__init__(parent)
        self.dm = dm
        self.root_dir = root_dir
        self._button_slots = [0x00011000, 0x00021000, 0x00041000, 0x00101000, 0x00081000]
        self._selected_btn = 0
        self._macros: List[dict] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(12)

        # Category & Device Header
        top = QHBoxLayout()
        self.cat_combo = QComboBox()
        self.cat_combo.addItems(["Mouses — ELG KAUS Wireless (MGKS)", "Teclados — Semico USB (1A2C:96F5)", "Outros Periféricos"])
        self.cat_combo.currentIndexChanged.connect(self._on_cat_changed)
        top.addWidget(QLabel("Categoria / Dispositivo:"))
        top.addWidget(self.cat_combo, 1)
        root.addLayout(top)

        self.stack = QTabWidget()
        self.stack.setStyleSheet(
            "QTabBar::tab { background: #101512; color: #95A59B; padding: 8px 16px; border: 1px solid #26332B; border-radius: 6px; margin-right: 4px; }"
            "QTabBar::tab:selected { background: #171F1A; color: #00E878; border-color: #00E878; font-weight: 600; }"
        )
        root.addWidget(self.stack, 1)

        self._build_kaus_overview_tab()
        self._build_kaus_dpi_tab()
        self._build_kaus_sensor_tab()
        self._build_kaus_buttons_macros_tab()
        self._build_other_peripherals_tab()

    def _card(self, title: str) -> tuple[QFrame, QVBoxLayout]:
        c = QFrame()
        c.setObjectName("Card")
        l = QVBoxLayout(c)
        l.setContentsMargins(14, 12, 14, 12)
        lbl = QLabel(title)
        lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        l.addWidget(lbl)
        return c, l

    def _kaus_ctrl(self):
        return next((c for c in self.dm.controllers.values() if c.info.device_id.startswith("elg_kaus")), None)

    def _build_kaus_overview_tab(self) -> None:
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setSpacing(16)

        left_card, ll = self._card("ELG KAUS Wireless (MGKS)")
        self.mouse_vis = InteractiveMouseWidget()
        self.mouse_vis.buttonClicked.connect(self._on_mouse_btn_clicked)
        ll.addWidget(self.mouse_vis, alignment=Qt.AlignmentFlag.AlignCenter)
        self.kaus_conn_lbl = QLabel("Conexão: 2.4GHz / USB (VID 248A)")
        self.kaus_conn_lbl.setStyleSheet("color: #95A59B;")
        ll.addWidget(self.kaus_conn_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(left_card)

        right_card, rl = self._card("Iluminação Nativa do KAUS (Modos Oficiais)")
        note = QLabel(
            "O firmware oficial do ELG KAUS utiliza o comando 0C 21 0B 00 00 <modo> e não aceita "
            "cores RGB personalizadas arbitrárias. Selecione abaixo um dos efeitos nativos suportados:"
        )
        note.setWordWrap(True)
        note.setStyleSheet("color: #95A59B;")
        rl.addWidget(note)

        grid = QGridLayout()
        colors = ["#26332B", "#00E878", "#55FFA3", "#00CFFF", "#B026FF", "#FFAE00", "#FF1744"]
        for idx, (mid, mname) in enumerate(KAUS_LIGHTING_MODES.items()):
            btn = QPushButton(f"{mid}. {mname}")
            btn.setStyleSheet(f"border-left: 4px solid {colors[idx % len(colors)]}; text-align: left; padding: 10px;")
            btn.clicked.connect(lambda _=False, m=mid, c=colors[idx % len(colors)]: self._apply_kaus_mode(m, c))
            grid.addWidget(btn, idx // 2, idx % 2)
        rl.addLayout(grid)

        # Peripheral Presets
        p_lbl = QLabel("Perfis Rápidos de Periférico:")
        p_lbl.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        rl.addWidget(p_lbl)
        p_row = QHBoxLayout()
        for pname, dpi, rr, lod, mode in [
            ("Gaming", 1600, 4, 1, 6),
            ("Produtividade", 1200, 3, 2, 1),
            ("Economia de Energia", 800, 1, 2, 0),
        ]:
            pb = QPushButton(pname)
            pb.setToolTip(f"DPI {dpi} • Polling {KAUS_POLLING_RATES[rr]} • LOD {lod}mm • Luz modo {mode}")
            pb.clicked.connect(lambda _=False, n=pname, d=dpi, r=rr, l=lod, m=mode: self._apply_perf_preset(n, d, r, l, m))
            p_row.addWidget(pb)
        rl.addLayout(p_row)
        rl.addStretch()
        lay.addWidget(right_card, 1)
        self.stack.addTab(w, "Visão & Iluminação")

    def _build_kaus_dpi_tab(self) -> None:
        w = QWidget()
        lay = QVBoxLayout(w)
        card, cl = self._card("Estágios de DPI & Polling Rate")
        self.dpi_spins: List[QSpinBox] = []
        self.dpi_active_combo = QComboBox()
        defaults = [400, 800, 1600, 2400, 3200, 4800, 6400]
        for i, val in enumerate(defaults):
            row = QHBoxLayout()
            lbl = QLabel(f"Estágio {i + 1}:")
            lbl.setFixedWidth(80)
            sl = QSlider(Qt.Orientation.Horizontal)
            sl.setRange(200, 12000)
            sl.setSingleStep(100)
            sl.setValue(val)
            sp = QSpinBox()
            sp.setRange(200, 12000)
            sp.setSingleStep(100)
            sp.setValue(val)
            sl.valueChanged.connect(sp.setValue)
            sp.valueChanged.connect(sl.setValue)
            self.dpi_spins.append(sp)
            self.dpi_active_combo.addItem(f"Estágio {i + 1}", i)
            row.addWidget(lbl)
            row.addWidget(sl, 1)
            row.addWidget(sp)
            cl.addLayout(row)
        self.dpi_active_combo.setCurrentIndex(1)

        r_row = QHBoxLayout()
        self.rr_combo = QComboBox()
        for k, v in KAUS_POLLING_RATES.items():
            self.rr_combo.addItem(v, k)
        self.rr_combo.setCurrentIndex(3)
        self.rr_combo.setToolTip("Frequências maiores reduzem latência, mas aumentam consumo de bateria em 2.4 GHz.")
        r_row.addWidget(QLabel("Estágio Ativo:"))
        r_row.addWidget(self.dpi_active_combo)
        r_row.addWidget(QLabel("Polling Rate:"))
        r_row.addWidget(self.rr_combo, 1)
        cl.addLayout(r_row)

        btns = QHBoxLayout()
        apply_btn = QPushButton("Aplicar DPI & Polling Rate")
        apply_btn.setObjectName("PrimaryBtn")
        apply_btn.clicked.connect(self._apply_dpi_and_rr)
        reset_btn = QPushButton("Restaurar Padrão (800/1600/2400/3200)")
        reset_btn.clicked.connect(self._reset_dpi_defaults)
        btns.addWidget(apply_btn)
        btns.addWidget(reset_btn)
        cl.addLayout(btns)
        lay.addWidget(card)
        lay.addStretch()
        self.stack.addTab(w, "DPI & Polling Rate")

    def _build_kaus_sensor_tab(self) -> None:
        w = QWidget()
        lay = QVBoxLayout(w)
        card, cl = self._card("Configurações Avançadas do Sensor & Energia")

        self.lod_combo = QComboBox()
        self.lod_combo.addItems(["1 mm (Baixa altura de corte)", "2 mm (Padrão)", "3 mm (Superfícies irregulares)"])
        self.lod_combo.setToolTip("Distância em que o sensor para de rastrear ao levantar o mouse.")

        self.debounce_spin = QSpinBox()
        self.debounce_spin.setRange(0, 30)
        self.debounce_spin.setValue(8)
        self.debounce_spin.setToolTip("Tempo mínimo (ms) para evitar cliques duplos acidentais.")

        self.sleep_combo = QComboBox()
        for mins in (1, 3, 5, 10, 15):
            self.sleep_combo.addItem(f"{mins} minutos", mins)
        self.sleep_combo.setCurrentIndex(1)
        self.sleep_combo.setToolTip("Tempo de inatividade até o mouse entrar em suspensão para economizar bateria.")

        self.perf_mode_combo = QComboBox()
        self.perf_mode_combo.addItems(["Escritório (Economia)", "Alta Performance", "Jogo / Esports (Máxima resposta)"])
        self.perf_mode_combo.setCurrentIndex(2)

        self.chk_esports = QCheckBox("Modo Esports / Alta Responsividade")
        self.chk_esports.setChecked(True)
        self.chk_scroll_rev = QCheckBox("Inverter Direção do Scroll")

        grid = QGridLayout()
        grid.addWidget(QLabel("Lift-Off Distance (LOD):"), 0, 0)
        grid.addWidget(self.lod_combo, 0, 1)
        grid.addWidget(QLabel("Debounce dos Botões (ms):"), 1, 0)
        grid.addWidget(self.debounce_spin, 1, 1)
        grid.addWidget(QLabel("Tempo para Suspensão:"), 2, 0)
        grid.addWidget(self.sleep_combo, 2, 1)
        grid.addWidget(QLabel("Perfil do Sensor:"), 3, 0)
        grid.addWidget(self.perf_mode_combo, 3, 1)
        cl.addLayout(grid)
        cl.addWidget(self.chk_esports)
        cl.addWidget(self.chk_scroll_rev)

        note = QLabel("Nota sobre bateria: O protocolo HID identificado não expõe leitura percentual confiável de bateria; não exibimos estimativas fictícias.")
        note.setWordWrap(True)
        note.setStyleSheet("color: #95A59B; font-size: 11px;")
        cl.addWidget(note)

        apply_btn = QPushButton("Aplicar Configurações do Sensor")
        apply_btn.setObjectName("PrimaryBtn")
        apply_btn.clicked.connect(self._apply_sensor)
        cl.addWidget(apply_btn, alignment=Qt.AlignmentFlag.AlignRight)
        lay.addWidget(card)
        lay.addStretch()
        self.stack.addTab(w, "Sensor & Energia")

    def _build_kaus_buttons_macros_tab(self) -> None:
        w = QWidget()
        lay = QHBoxLayout(w)

        b_card, bl = self._card("Mapeamento de Botões")
        self.btn_target_lbl = QLabel(f"Botão selecionado: {KAUS_BUTTON_NAMES[0]}")
        self.btn_target_lbl.setStyleSheet("color: #00E878; font-weight: 600;")
        self.btn_func_combo = QComboBox()
        self.btn_func_combo.addItem("Clique Esquerdo", 0x00011000)
        self.btn_func_combo.addItem("Clique Direito", 0x00021000)
        self.btn_func_combo.addItem("Botão do Meio (Scroll)", 0x00041000)
        self.btn_func_combo.addItem("Voltar (Navegação)", 0x00081000)
        self.btn_func_combo.addItem("Avançar (Navegação)", 0x00101000)
        self.btn_func_combo.addItem("Desativar Botão", 0x00000013)

        assign_btn = QPushButton("Aplicar Mapeamento")
        assign_btn.setObjectName("PrimaryBtn")
        assign_btn.clicked.connect(self._apply_button_map)
        reset_btn = QPushButton("Restaurar Botões Padrão")
        reset_btn.clicked.connect(self._reset_buttons)

        bl.addWidget(self.btn_target_lbl)
        bl.addWidget(QLabel("Clique no mouse na aba 'Visão & Iluminação' ou escolha abaixo:"))
        self.btn_select_combo = QComboBox()
        for k, v in KAUS_BUTTON_NAMES.items():
            self.btn_select_combo.addItem(v, k)
        self.btn_select_combo.currentIndexChanged.connect(lambda i: self._on_mouse_btn_clicked(self.btn_select_combo.itemData(i)))
        bl.addWidget(self.btn_select_combo)
        bl.addWidget(QLabel("Nova Função:"))
        bl.addWidget(self.btn_func_combo)
        bl.addWidget(assign_btn)
        bl.addWidget(reset_btn)
        bl.addStretch()
        lay.addWidget(b_card, 1)

        m_card, ml = self._card("Editor Local de Macros (Software)")
        self.macro_list = QListWidget()
        ml.addWidget(self.macro_list)
        m_row = QHBoxLayout()
        add_evt = QPushButton("+ Tecla / Atraso (50ms)")
        add_evt.clicked.connect(self._add_macro_step)
        clr_evt = QPushButton("Limpar")
        clr_evt.clicked.connect(self.macro_list.clear)
        m_row.addWidget(add_evt)
        m_row.addWidget(clr_evt)
        ml.addLayout(m_row)
        lay.addWidget(m_card, 1)
        self.stack.addTab(w, "Botões & Macros")

    def _build_other_peripherals_tab(self) -> None:
        w = QWidget()
        lay = QVBoxLayout(w)
        card, cl = self._card("Teclado Semico USB (1A2C:96F5) & Outros Dispositivos")
        lbl = QLabel(
            "• Teclado Semico (VID 1A2C, PID 96F5): Controlador OEM China Resource Semico detectado "
            "(MI_01&COL07, UsagePage 0xFF01, 8 bytes). Sem protocolo RGB documentado publicamente; mantido em modo somente leitura.\n"
            "  Dica: Caso o teclado utilize atalhos físicos internos (ex.: Fn + Ins/Home/Setas), eles funcionam diretamente no hardware.\n\n"
            "• Gigabyte GeForce RTX 3050 Gaming OC 8G (10DE:2584 / 1458:4134): RGB físico no logo lateral (RGB Fusion 2.0). "
            "Controle via OpenRGB exige execução elevada com PawnIO I2C ou Gigabyte Control Center."
        )
        lbl.setWordWrap(True)
        lbl.setStyleSheet("color: #95A59B;")
        cl.addWidget(lbl)
        lay.addWidget(card)
        lay.addStretch()
        self.stack.addTab(w, "Teclado & Outros")

    def _on_cat_changed(self, idx: int) -> None:
        if idx >= 1:
            self.stack.setCurrentIndex(4)
        else:
            self.stack.setCurrentIndex(0)

    def _on_mouse_btn_clicked(self, bid: int) -> None:
        self._selected_btn = bid
        self.mouse_vis.set_selected_button(bid)
        self.btn_target_lbl.setText(f"Botão selecionado: {KAUS_BUTTON_NAMES.get(bid, str(bid))}")
        self.btn_select_combo.setCurrentIndex(bid)

    def _apply_kaus_mode(self, mode_id: int, glow_hex: str) -> None:
        self.mouse_vis.set_glow(glow_hex)
        ctrl = self._kaus_ctrl()
        if not ctrl:
            self.notify.emit("ELG KAUS não detectado no momento.", "warn")
            return
        res = ctrl.apply_mode(mode_id)
        self.notify.emit(res.message, "info" if res.status == ApplyStatus.SENT else "error")

    def _apply_dpi_and_rr(self) -> None:
        ctrl = self._kaus_ctrl()
        if not ctrl:
            self.notify.emit("ELG KAUS não detectado no momento.", "warn")
            return
        stages = [sp.value() for sp in self.dpi_spins]
        idx = self.dpi_active_combo.currentData()
        rr = self.rr_combo.currentData()
        r1 = ctrl.apply_dpi(stages, idx)
        r2 = ctrl.apply_system_settings(report_rate=rr)
        self.notify.emit(f"{r1.message} | Polling atualizado.", "info" if r1.status == ApplyStatus.SENT else "error")

    def _reset_dpi_defaults(self) -> None:
        for sp, val in zip(self.dpi_spins, [400, 800, 1600, 2400, 3200, 4800, 6400]):
            sp.setValue(val)
        self.dpi_active_combo.setCurrentIndex(2)
        self.notify.emit("7 estágios padrão de DPI restaurados na prévia.", "info")

    def _apply_sensor(self) -> None:
        ctrl = self._kaus_ctrl()
        if not ctrl:
            self.notify.emit("ELG KAUS não detectado no momento.", "warn")
            return
        res = ctrl.apply_system_settings(
            report_rate=self.rr_combo.currentData(),
            debounce=self.debounce_spin.value(),
            sleep_light=self.sleep_combo.currentData(),
            esports=1 if self.chk_esports.isChecked() else 0,
            lod=self.lod_combo.currentIndex() + 1,
            scroll=0 if self.chk_scroll_rev.isChecked() else 1,
        )
        self.notify.emit(res.message, "info" if res.status == ApplyStatus.SENT else "error")

    def _apply_perf_preset(self, name: str, dpi: int, rr: int, lod: int, mode: int) -> None:
        self.dpi_spins[1].setValue(dpi)
        self.dpi_active_combo.setCurrentIndex(1)
        self.rr_combo.setCurrentIndex(max(0, rr - 1))
        self.lod_combo.setCurrentIndex(max(0, lod - 1))
        ctrl = self._kaus_ctrl()
        if not ctrl:
            self.notify.emit(f"Perfil '{name}' carregado na prévia (mouse desconectado).", "warn")
            return
        ctrl.apply_dpi([sp.value() for sp in self.dpi_spins], 1)
        ctrl.apply_system_settings(report_rate=rr, lod=lod)
        ctrl.apply_mode(mode)
        self.notify.emit(f"Perfil '{name}' aplicado no ELG KAUS.", "info")

    def _apply_button_map(self) -> None:
        val = self.btn_func_combo.currentData()
        new_slots = list(self._button_slots)
        new_slots[self._selected_btn] = val
        # Safety check: never allow removing all Left Click buttons!
        if 0x00011000 not in new_slots:
            self.notify.emit("Proteção ativa: mantenha pelo menos um botão como Clique Esquerdo.", "warn")
            return
        self._button_slots = new_slots
        ctrl = self._kaus_ctrl()
        if not ctrl:
            self.notify.emit("Mouse desconectado.", "warn")
            return
        res = ctrl.apply_buttons(self._button_slots)
        self.notify.emit(res.message, "info" if res.status == ApplyStatus.SENT else "error")

    def _reset_buttons(self) -> None:
        self._button_slots = [0x00011000, 0x00021000, 0x00041000, 0x00101000, 0x00081000]
        ctrl = self._kaus_ctrl()
        if ctrl:
            ctrl.apply_buttons(self._button_slots)
        self.notify.emit("Botões padrão do mouse restaurados.", "info")

    def _add_macro_step(self) -> None:
        n = self.macro_list.count() + 1
        self.macro_list.addItem(f"#{n}: Pressionar Tecla • Atraso 50ms • Soltar Tecla")
