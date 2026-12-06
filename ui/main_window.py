"""NEXUS RGB 2.0 — Main Application Window."""
import json
from pathlib import Path
from typing import Dict, Optional
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QSystemTrayIcon,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from core.capability_manager.models import ApplyStatus, CapabilityState, RgbColor
from core.device_manager.manager import DeviceManager
from core.i18n.pt_br import PT_BR, translate_cap, translate_status
from core.integrations.managers import OpenRgbManager, SignalRgbConflictManager
from core.library.manager import migrate_v2_profiles
from core.lighting_engine.engine import EFFECT_NAMES, LightingEngine
from core.performance.monitor import HardwareMonitor
from core.plugins.base import NexusPlugin, PluginMetadata, PluginRegistry
from core.profiles.presets import LightingPreset, ProfileManager
from devices.elg_kaus.protocol import KAUS_LIGHTING_MODES
from ui.color_picker import ProColorEditor
from core.effects.library import EFFECT_LIBRARY
from ui.devicelab_page import DeviceLabPage
from ui.effects_page import EffectsLibraryPage
from ui.performance_page import PerformancePage
from ui.peripherals_page import PeripheralsPage
from ui.pixel_dashboard import PixelDashboardPage
from ui.pixel_sprites import paint_dither_banner, render_pixel_sprite
from ui.pixel_themes import PIXEL_THEMES, build_theme_qss
from ui.setup_canvas import SetupCanvas
from ui.studio_page import NexusStudioPage
from ui.sync_page import SyncPage
from ui.theme import NexusLogo, ToastBanner, create_nexus_icon


class PixelHeroBanner(QFrame):
    """Dithered Pixel Core hero banner for the active lighting effect."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        self.setFixedHeight(78)
        self._hex = "#00FF66"
        self._title = "Deus das Histórias — Energia Arcana"
        self._sub = "NEXUS STUDIO 3.0 • PIXEL CORE"

    def set_effect(self, title: str, hex_color: str) -> None:
        self._title = title
        self._hex = hex_color
        self.update()

    def paintEvent(self, event) -> None:
        from PySide6.QtGui import QColor, QPainter, QPen
        p = QPainter(self)
        paint_dither_banner(p, self.width(), self.height(), self._hex, "#0E1512")
        p.setPen(QPen(QColor("#263D30"), 2))
        p.drawRect(1, 1, self.width() - 2, self.height() - 2)
        p.setPen(QColor("#B8FFD5"))
        p.setFont(QFont("Consolas", 13, QFont.Weight.Bold))
        p.drawText(18, 34, self._title)
        p.setPen(QColor("#91A89A"))
        p.setFont(QFont("Consolas", 9))
        p.drawText(18, 56, self._sub)


class NexusMainWindow(QMainWindow):
    def __init__(
        self,
        dm: DeviceManager,
        engine: LightingEngine,
        profiles: ProfileManager,
        root_dir: Path,
        openrgb_mgr: Optional[OpenRgbManager] = None,
        signal_mgr: Optional[SignalRgbConflictManager] = None,
    ):
        super().__init__()
        self.dm = dm
        self.engine = engine
        self.profiles = profiles
        self.root_dir = root_dir
        self.openrgb_mgr = openrgb_mgr or OpenRgbManager()
        self.signal_mgr = signal_mgr or SignalRgbConflictManager(root_dir / "research" / "signalrgb_state.txt")
        self.monitor = HardwareMonitor()
        self.plugins = self._init_plugins()
        migrate_v2_profiles(root_dir / "profiles")

        self._preview_color = RgbColor(0, 255, 102)
        self._brightness = 100
        self._speed = 50
        self._selected_id: Optional[str] = None
        self._active_preset_name = "Deus das Histórias"
        self._sidebar_collapsed = False
        self._realtime_apply = False
        self._force_quit = False
        self._current_theme = "pixel_core"
        self._mascot_enabled = True
        self._cat_frame = 0
        self._spatial_nodes = self.profiles.load_spatial_layout()
        self.engine.set_spatial_nodes(self._spatial_nodes)

        self.setWindowTitle("NEXUS Studio 3.0 — Pixel Core | Your hardware. Your rules.")
        self.setWindowIcon(create_nexus_icon(64))
        self.resize(1280, 800)
        self.setMinimumSize(1020, 660)
        self.setStyleSheet(build_theme_qss(self._current_theme))

        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Sidebar
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(226)
        sb = QVBoxLayout(self.sidebar)
        sb.setContentsMargins(0, 14, 0, 14)

        brand_row = QHBoxLayout()
        brand_row.setContentsMargins(16, 0, 12, 8)
        self.logo = NexusLogo(28)
        self.brand_lbl = QLabel("NEXUS STUDIO 3.0")
        self.brand_lbl.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.brand_lbl.setStyleSheet("color: #00E878;")
        self.collapse_btn = QPushButton("«")
        self.collapse_btn.setFixedSize(28, 28)
        self.collapse_btn.setToolTip("Recolher barra lateral")
        self.collapse_btn.clicked.connect(self._toggle_sidebar)
        brand_row.addWidget(self.logo)
        brand_row.addWidget(self.brand_lbl)
        brand_row.addStretch()
        brand_row.addWidget(self.collapse_btn)
        sb.addLayout(brand_row)

        self.nav = QListWidget()
        self.nav.setObjectName("NavList")
        self._nav_items = [
            ("[01]", PT_BR["nav_home"]),
            ("[02]", PT_BR["nav_setup"]),
            ("[03]", PT_BR["nav_lighting"]),
            ("[04]", "Control Center"),
            ("[05]", "Biblioteca (62)"),
            ("[06]", "Lighting Studio"),
            ("[07]", "NEXUS Sync"),
            ("[08]", "Performance"),
            ("[09]", "Device Lab"),
            ("[10]", PT_BR["nav_profiles"]),
            ("[11]", PT_BR["nav_integrations"]),
            ("[12]", PT_BR["nav_diagnostics"]),
            ("[13]", PT_BR["nav_settings"]),
        ]
        for icon, label in self._nav_items:
            self.nav.addItem(QListWidgetItem(f"{icon}  {label}"))
        self.nav.setCurrentRow(0)
        self.nav.currentRowChanged.connect(self._on_nav)
        sb.addWidget(self.nav)

        self.refresh_btn = QPushButton("Atualizar Hardware")
        self.refresh_btn.clicked.connect(self.refresh_devices)
        sb.addWidget(self.refresh_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.mascot_lbl = QLabel()
        self.mascot_lbl.setToolTip("Mascote NEXUS (opcional em Configurações)")
        self.mascot_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sb.addWidget(self.mascot_lbl)
        self._cat_timer = QTimer(self)
        self._cat_timer.setInterval(650)
        self._cat_timer.timeout.connect(self._tick_mascot)
        self._cat_timer.start()
        self._tick_mascot()
        root.addWidget(self.sidebar)

        # Right pane
        right = QWidget()
        r_lay = QVBoxLayout(right)
        r_lay.setContentsMargins(0, 0, 0, 0)
        r_lay.setSpacing(0)

        header = QFrame()
        header.setObjectName("Header")
        header.setFixedHeight(58)
        h_lay = QHBoxLayout(header)
        h_lay.setContentsMargins(20, 0, 20, 0)
        self.hdr_status = QLabel("Carregando...")
        self.hdr_status.setStyleSheet("font-weight: 600;")
        self.hdr_profile = QLabel(f"Perfil: {self._active_preset_name}")
        self.hdr_profile.setStyleSheet("color: #95A59B;")
        quick_green = QPushButton("Aplicar #00FF66")
        quick_green.setObjectName("PrimaryBtn")
        quick_green.clicked.connect(self._quick_emerald)
        quick_off = QPushButton("Desligar Tudo")
        quick_off.clicked.connect(self._turn_off_all)
        h_lay.addWidget(self.hdr_status)
        h_lay.addSpacing(16)
        h_lay.addWidget(self.hdr_profile)
        h_lay.addStretch()
        h_lay.addWidget(quick_green)
        h_lay.addWidget(quick_off)
        r_lay.addWidget(header)

        self.toast = ToastBanner()
        r_lay.addWidget(self.toast)

        self.pages = QStackedWidget()
        r_lay.addWidget(self.pages, 1)
        root.addWidget(right, 1)

        self._build_home_page()
        self._build_setup_page()
        self._build_lighting_page()
        self.peripherals_page = PeripheralsPage(self.dm, self.root_dir)
        self.peripherals_page.notify.connect(self.toast.show_message)
        self.pages.addWidget(self.peripherals_page)

        self.effects_page = EffectsLibraryPage()
        self.effects_page.effectSelected.connect(self._apply_library_effect)
        self.pages.addWidget(self.effects_page)

        self.studio_page = NexusStudioPage(self.engine, self.root_dir)
        self.studio_page.notify.connect(self.toast.show_message)
        self.pages.addWidget(self.studio_page)

        self.sync_page = SyncPage(self.engine, self.monitor, self.profiles)
        self.sync_page.notify.connect(self.toast.show_message)
        self.pages.addWidget(self.sync_page)

        self.perf_page = PerformancePage(self.monitor)
        self.pages.addWidget(self.perf_page)

        self.lab_page = DeviceLabPage(self.dm, self.plugins, self.root_dir)
        self.pages.addWidget(self.lab_page)

        self._build_profiles_page()
        self._build_integrations_page()
        self._build_diag_page()
        self._build_settings_page()

        self._setup_tray()
        self.refresh_devices()

    def _card(self, title: str) -> tuple[QFrame, QVBoxLayout]:
        c = QFrame()
        c.setObjectName("Card")
        l = QVBoxLayout(c)
        l.setContentsMargins(16, 14, 16, 14)
        l.setSpacing(10)
        lbl = QLabel(title)
        lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        l.addWidget(lbl)
        return c, l

    def _toggle_sidebar(self) -> None:
        self._sidebar_collapsed = not self._sidebar_collapsed
        if self._sidebar_collapsed:
            self.sidebar.setFixedWidth(68)
            self.brand_lbl.hide()
            self.refresh_btn.setText("↻")
            self.collapse_btn.setText("»")
            for i, (icon, _) in enumerate(self._nav_items):
                self.nav.item(i).setText(icon)
        else:
            self.sidebar.setFixedWidth(226)
            self.brand_lbl.show()
            self.refresh_btn.setText("↻  Atualizar Hardware")
            self.collapse_btn.setText("«")
            for i, (icon, label) in enumerate(self._nav_items):
                self.nav.item(i).setText(f"{icon}  {label}")

    def _on_nav(self, idx: int) -> None:
        self.pages.setCurrentIndex(idx)

    def _build_home_page(self) -> None:
        self.dashboard_page = PixelDashboardPage()
        self.dashboard_page.navigateTo.connect(self.nav.setCurrentRow)
        self.dashboard_page.applyLibraryEffectId.connect(self._apply_effect_by_id)
        self.pages.addWidget(self.dashboard_page)

        self._dash_timer = QTimer(self)
        self._dash_timer.setInterval(2000)
        self._dash_timer.timeout.connect(self._update_dashboard_metrics)
        self._dash_timer.start()

    def _update_dashboard_metrics(self) -> None:
        if hasattr(self, "dashboard_page"):
            snap = self.monitor.sample()
            self.dashboard_page.update_state(
                self.dm.all_devices,
                self._active_preset_name,
                self._preview_color.to_hex(),
                snap,
            )

    def _apply_effect_by_id(self, effect_id: str) -> None:
        eff = next((e for e in EFFECT_LIBRARY if e.effect_id == effect_id), None)
        if eff:
            self._apply_library_effect(eff)

    def _kpi_tile(self, title: str, val: str) -> QFrame:
        f = QFrame()
        f.setObjectName("CardElevated")
        l = QVBoxLayout(f)
        l.setContentsMargins(14, 12, 14, 12)
        t = QLabel(title)
        t.setStyleSheet("color: #95A59B; font-size: 11px;")
        v = QLabel(val)
        v.setObjectName("KpiValue")
        v.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        l.addWidget(t)
        l.addWidget(v)
        return f

    def _set_kpi(self, tile: QFrame, val: str) -> None:
        lbl = tile.findChild(QLabel, "KpiValue")
        if lbl:
            lbl.setText(val)

    # ---------------- Page 1: Meu Setup (Spatial + Contextual) ----------------
    def _build_setup_page(self) -> None:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(22, 18, 22, 18)
        lay.setSpacing(12)

        top_bar = QHBoxLayout()
        self.room_btn = QPushButton("Pixel Room (Isométrico)")
        self.room_btn.setObjectName("PrimaryBtn")
        self.room_btn.clicked.connect(lambda: self._set_setup_mode("pixel_room"))
        self.spatial_btn = QPushButton("Spatial Editor (2D)")
        self.spatial_btn.clicked.connect(lambda: self._set_setup_mode("spatial"))
        self.org_chk = QCheckBox("Modo Organizar Setup (arrastar componentes)")
        self.org_chk.toggled.connect(self._toggle_organize_mode)
        top_bar.addWidget(self.room_btn)
        top_bar.addWidget(self.spatial_btn)
        top_bar.addSpacing(12)
        top_bar.addWidget(self.org_chk)
        top_bar.addStretch()
        lay.addLayout(top_bar)

        body = QHBoxLayout()
        body.setSpacing(14)
        self.setup_canvas = SetupCanvas()
        self.setup_canvas.deviceSelected.connect(self._on_setup_selected)
        self.setup_canvas.layoutChanged.connect(self._on_layout_saved)
        body.addWidget(self.setup_canvas, 2)

        ctx_card, ctx_lay = self._card("Painel Contextual do Dispositivo")
        self.ctx_title = QLabel("Selecione um componente no mapa.")
        self.ctx_title.setWordWrap(True)
        self.ctx_title.setStyleSheet("color: #00E878; font-weight: 600;")
        self.ctx_meta = QLabel("")
        self.ctx_meta.setWordWrap(True)
        self.ctx_meta.setStyleSheet("color: #95A59B;")
        self.ctx_zone_combo = QComboBox()
        self.ctx_excl_chk = QCheckBox("Excluir da sincronização global")
        self.ctx_excl_chk.toggled.connect(self._on_ctx_exclude)
        ctx_apply_btn = QPushButton("Aplicar Cor Atual ao Componente / Zona")
        ctx_apply_btn.setObjectName("PrimaryBtn")
        ctx_apply_btn.clicked.connect(self._apply_ctx_device)

        ctx_lay.addWidget(self.ctx_title)
        ctx_lay.addWidget(self.ctx_meta)
        ctx_lay.addWidget(QLabel("Alvo (Global ou Zona):"))
        ctx_lay.addWidget(self.ctx_zone_combo)
        ctx_lay.addWidget(self.ctx_excl_chk)
        ctx_lay.addWidget(ctx_apply_btn)
        ctx_lay.addStretch()
        body.addWidget(ctx_card, 1)

        lay.addLayout(body, 1)
        self.pages.addWidget(page)

    # ---------------- Page 2: Iluminação ----------------
    def _build_lighting_page(self) -> None:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(22, 18, 22, 18)
        lay.setSpacing(14)

        ed_card, ed_lay = self._card("Editor Profissional de Iluminação")
        self.color_editor = ProColorEditor()
        self.color_editor.colorSelected.connect(self._on_editor_color)
        ed_lay.addWidget(self.color_editor)

        mode_row = QHBoxLayout()
        self.rt_chk = QCheckBox("Aplicar em tempo real ao arrastar (com debounce)")
        self.rt_chk.toggled.connect(lambda v: setattr(self, "_realtime_apply", v))
        apply_btn = QPushButton("Aplicar Globalmente")
        apply_btn.setObjectName("PrimaryBtn")
        apply_btn.clicked.connect(self._apply_global_color)
        off_btn = QPushButton("Desligar Iluminação")
        off_btn.clicked.connect(self._turn_off_all)
        mode_row.addWidget(self.rt_chk)
        mode_row.addStretch()
        mode_row.addWidget(apply_btn)
        mode_row.addWidget(off_btn)
        ed_lay.addLayout(mode_row)
        lay.addWidget(ed_card)

        st_card, st_lay = self._card("Confirmação Real por Dispositivo")
        self.lighting_status_box = QTextEdit()
        self.lighting_status_box.setReadOnly(True)
        st_lay.addWidget(self.lighting_status_box)
        lay.addWidget(st_card, 1)
        self.pages.addWidget(page)

    # ---------------- Page 3: Dispositivos (Incl. ELG KAUS dedicado) ----------------
    def _build_devices_page(self) -> None:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        container = QWidget()
        self.dev_page_layout = QVBoxLayout(container)
        self.dev_page_layout.setContentsMargins(22, 18, 22, 18)
        self.dev_page_layout.setSpacing(12)

        # Dedicated ELG KAUS Card
        kaus_card, k_lay = self._card("ELG KAUS Wireless (MGKS) — Controle Nativo HID (MI_02&COL02)")
        k_desc = QLabel(
            "Comunicação HID verificada (0x248A:0x8373 / 0x8208). "
            "RGB estático personalizado não é serializado pelo firmware/software oficial; "
            "os modos oficiais, DPI e configurações de sensor estão disponíveis abaixo."
        )
        k_desc.setWordWrap(True)
        k_desc.setStyleSheet("color: #95A59B;")
        k_lay.addWidget(k_desc)

        m_row = QHBoxLayout()
        self.kaus_mode_combo = QComboBox()
        for mid, name in KAUS_LIGHTING_MODES.items():
            self.kaus_mode_combo.addItem(f"{mid}: {name}", mid)
        k_mode_btn = QPushButton("Aplicar Modo")
        k_mode_btn.setObjectName("PrimaryBtn")
        k_mode_btn.clicked.connect(self._apply_kaus_mode)
        m_row.addWidget(QLabel("Efeito Oficial:"))
        m_row.addWidget(self.kaus_mode_combo, 1)
        m_row.addWidget(k_mode_btn)
        k_lay.addLayout(m_row)

        dpi_row = QHBoxLayout()
        self.kaus_dpi_spin = QSpinBox()
        self.kaus_dpi_spin.setRange(200, 12000)
        self.kaus_dpi_spin.setSingleStep(100)
        self.kaus_dpi_spin.setValue(1600)
        self.kaus_lod_combo = QComboBox()
        self.kaus_lod_combo.addItems(["LOD 1 mm", "LOD 2 mm", "LOD 3 mm"])
        k_dpi_btn = QPushButton("Aplicar DPI & LOD")
        k_dpi_btn.clicked.connect(self._apply_kaus_perf)
        dpi_row.addWidget(QLabel("DPI Ativo:"))
        dpi_row.addWidget(self.kaus_dpi_spin)
        dpi_row.addWidget(self.kaus_lod_combo)
        dpi_row.addWidget(k_dpi_btn)
        k_lay.addLayout(dpi_row)

        self.dev_page_layout.addWidget(kaus_card)

        self.dev_list_holder = QVBoxLayout()
        self.dev_page_layout.addLayout(self.dev_list_holder)
        self.dev_page_layout.addStretch()
        scroll.setWidget(container)
        self.pages.addWidget(scroll)

    # ---------------- Page 4: Efeitos ----------------
    def _build_effects_page(self) -> None:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(22, 18, 22, 18)
        lay.setSpacing(14)

        card, c_lay = self._card("Motor de Efeitos Sincronizados (Tempo Real)")
        info = QLabel(
            "Efeitos animados executam em thread assíncrona (~20 FPS) apenas em dispositivos com suporte a Direct Mode "
            "(ASUS Aura e Kingston Fury via OpenRGB). Dispositivos somente-efeito mantêm sua configuração atual."
        )
        info.setWordWrap(True)
        info.setStyleSheet("color: #95A59B;")
        c_lay.addWidget(info)

        grid = QGridLayout()
        for idx, (eid, ename) in enumerate(EFFECT_NAMES):
            btn = QPushButton(ename)
            btn.clicked.connect(lambda _=False, eff=eid, lbl=ename: self._start_effect(eff, lbl))
            grid.addWidget(btn, idx // 4, idx % 4)
        c_lay.addLayout(grid)

        stop_btn = QPushButton("Parar Efeito Animado")
        stop_btn.clicked.connect(self._stop_effect)
        c_lay.addWidget(stop_btn, alignment=Qt.AlignmentFlag.AlignRight)
        lay.addWidget(card)
        lay.addStretch()
        self.pages.addWidget(page)

    # ---------------- Page 5: Perfis ----------------
    def _build_profiles_page(self) -> None:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(22, 18, 22, 18)
        lay.setSpacing(14)

        card, c_lay = self._card("Presets Cinematográficos & Perfis Locais")
        self.profiles_grid = QGridLayout()
        c_lay.addLayout(self.profiles_grid)

        save_row = QHBoxLayout()
        self.new_prof_name = QLineEdit()
        self.new_prof_name.setPlaceholderText("Nome do novo perfil personalizado...")
        save_btn = QPushButton("Salvar Cor Atual como Perfil")
        save_btn.setObjectName("PrimaryBtn")
        save_btn.clicked.connect(self._save_custom_profile)
        save_row.addWidget(self.new_prof_name, 1)
        save_row.addWidget(save_btn)
        c_lay.addLayout(save_row)

        lay.addWidget(card)
        lay.addStretch()
        self._reload_profiles_grid()
        self.pages.addWidget(page)

    # ---------------- Page 6: Integrações ----------------
    def _build_integrations_page(self) -> None:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(22, 18, 22, 18)
        lay.setSpacing(14)

        o_card, o_lay = self._card("OpenRGB SDK (127.0.0.1:6742)")
        self.int_openrgb_lbl = QLabel("Verificando...")
        self.int_openrgb_lbl.setWordWrap(True)
        o_btns = QHBoxLayout()
        start_o = QPushButton("Iniciar OpenRGB SDK Server")
        start_o.setObjectName("PrimaryBtn")
        start_o.clicked.connect(self._start_openrgb)
        stop_o = QPushButton("Encerrar Servidor Gerenciado")
        stop_o.clicked.connect(self._stop_openrgb)
        o_btns.addWidget(start_o)
        o_btns.addWidget(stop_o)
        o_lay.addWidget(self.int_openrgb_lbl)
        o_lay.addLayout(o_btns)
        lay.addWidget(o_card)

        s_card, s_lay = self._card("Gerenciamento de Concorrência — SignalRGB")
        self.int_signal_lbl = QLabel("Verificando...")
        self.int_signal_lbl.setWordWrap(True)
        s_btns = QHBoxLayout()
        stop_s = QPushButton("Parar SignalRGB Temporariamente")
        stop_s.clicked.connect(self._stop_signalrgb)
        rest_s = QPushButton("Restaurar SignalRGB")
        rest_s.clicked.connect(self._restore_signalrgb)
        s_btns.addWidget(stop_s)
        s_btns.addWidget(rest_s)
        s_lay.addWidget(self.int_signal_lbl)
        s_lay.addLayout(s_btns)
        lay.addWidget(s_card)

        w_card, w_lay = self._card("Windows Dynamic Lighting (LampArray)")
        self.int_wdl_lbl = QLabel("Status somente leitura.")
        self.int_wdl_lbl.setWordWrap(True)
        w_lay.addWidget(self.int_wdl_lbl)
        lay.addWidget(w_card)
        lay.addStretch()
        self.pages.addWidget(page)

    # ---------------- Page 7: Diagnóstico ----------------
    def _build_diag_page(self) -> None:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(22, 18, 22, 18)
        lay.setSpacing(12)

        card, c_lay = self._card("Diagnóstico Técnico Completo (Somente Leitura)")
        self.diag_text = QTextEdit()
        self.diag_text.setReadOnly(True)
        c_lay.addWidget(self.diag_text)
        exp = QPushButton("Exportar Relatório JSON")
        exp.clicked.connect(self._export_diag)
        c_lay.addWidget(exp, alignment=Qt.AlignmentFlag.AlignRight)
        lay.addWidget(card)
        self.pages.addWidget(page)

    # ---------------- Page 8: Configurações ----------------
    def _build_settings_page(self) -> None:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(22, 18, 22, 18)
        card, c_lay = self._card("Preferências do NEXUS Studio 3.0 — Pixel Core")
        t_row = QHBoxLayout()
        self.theme_combo = QComboBox()
        for tid, th in PIXEL_THEMES.items():
            self.theme_combo.addItem(th.name, tid)
        self.theme_combo.currentIndexChanged.connect(self._on_theme_changed)
        t_row.addWidget(QLabel("Tema Visual (não altera iluminação física):"))
        t_row.addWidget(self.theme_combo)
        c_lay.addLayout(t_row)

        self.chk_mascot = QCheckBox("Exibir mascote gato preto na barra lateral")
        self.chk_mascot.setChecked(True)
        self.chk_mascot.toggled.connect(self._on_mascot_toggled)
        c_lay.addWidget(self.chk_mascot)
        c_lay.addWidget(QLabel("• Idioma padrão: Português (Brasil) — PT-BR"))
        c_lay.addWidget(QLabel("• Política de segurança: Nenhuma escrita experimental ou alteração de firmware/BIOS."))
        lay.addWidget(card)
        lay.addStretch()
        self.pages.addWidget(page)

    def _on_theme_changed(self) -> None:
        tid = self.theme_combo.currentData()
        self._current_theme = tid
        self.setStyleSheet(build_theme_qss(tid))

    def _on_mascot_toggled(self, checked: bool) -> None:
        self._mascot_enabled = checked
        self.mascot_lbl.setVisible(checked and not self._sidebar_collapsed)

    def _tick_mascot(self) -> None:
        if self._mascot_enabled and not self._sidebar_collapsed:
            self._cat_frame = 1 - self._cat_frame
            kind = f"cat_idle_{self._cat_frame}"
            self.mascot_lbl.setPixmap(render_pixel_sprite(kind, "#00FF66", scale=3))

    def _set_setup_mode(self, mode: str) -> None:
        self.setup_canvas.set_view_mode(mode)
        self.room_btn.setObjectName("PrimaryBtn" if mode == "pixel_room" else "")
        self.spatial_btn.setObjectName("PrimaryBtn" if mode == "spatial" else "")
        self.setStyleSheet(build_theme_qss(self._current_theme))

    # ---------------- Logic & Refresh ----------------
    def refresh_devices(self) -> None:
        devs = self.dm.refresh()
        ctrl_cnt = sum(1 for d in devs if d.controllable)
        self.hdr_status.setText(f"Conectado • {len(devs)} dispositivos ({ctrl_cnt} controláveis)")
        self._update_dashboard_metrics()

        # Update Integrations labels
        exe = self.openrgb_mgr.find_executable()
        reach = self.openrgb_mgr.is_server_reachable()
        self.int_openrgb_lbl.setText(
            f"Executável: {exe or 'Não encontrado'}\n"
            f"SDK Server (127.0.0.1:6742): {'ATIVO' if reach else 'INATIVO'}"
        )
        sig_st = self.signal_mgr.query_service_status()
        self.int_signal_lbl.setText(
            f"Serviço SignalRgb.Service: {sig_st}\n"
            f"Dispositivos potencialmente disputados: {', '.join(self.signal_mgr.affected_devices())}"
        )
        wdl = next((b for b in self.dm.backends if b.name == "windows_dynamic_lighting"), None)
        self.int_wdl_lbl.setText(wdl.status if wdl else "Indisponível")

        # Update Diagnostics JSON
        diag_payload = {
            "backends": {b.name: b.status for b in self.dm.backends},
            "warnings": self.dm.warnings,
            "devices": [
                {
                    "device_id": d.device_id, "name": d.name, "category": d.category,
                    "backend": d.backend, "connection": d.connection, "controllable": d.controllable,
                    "zones": d.zones, "capabilities": d.capabilities.to_dict(), "notes": d.notes,
                }
                for d in devs
            ],
        }
        self.diag_text.setPlainText(json.dumps(diag_payload, indent=2, ensure_ascii=False))
        if hasattr(self, "lab_page"):
            self.lab_page.refresh_lab()
        self._refresh_canvases()

    def _refresh_canvases(self) -> None:
        devs = self.dm.all_devices
        excl = {d.device_id for d in devs if self.engine.is_excluded(d.device_id)}
        res_map = {k: v.status for k, v in self.engine.last_results.items()}
        hx = self._preview_color.to_hex()
        if hasattr(self, "setup_canvas"):
            self.setup_canvas.set_state(devs, hx, res_map, excl, self._selected_id, spatial_nodes=self._spatial_nodes)
        if hasattr(self, "dashboard_page"):
            self.dashboard_page.room.set_glow(hx)

    def _select_device_and_open_setup(self, device_id: str) -> None:
        self._on_setup_selected(device_id)
        self.nav.setCurrentRow(1)

    def _on_setup_selected(self, device_id: str) -> None:
        self._selected_id = device_id
        dev = next((d for d in self.dm.all_devices if d.device_id == device_id), None)
        if dev:
            self.ctx_title.setText(dev.name)
            self.ctx_meta.setText(f"Backend: {dev.backend}\nConexão: {dev.connection}\n{dev.notes}")
            self.ctx_zone_combo.clear()
            self.ctx_zone_combo.addItem("Dispositivo Completo", -1)
            for z in dev.zone_details:
                self.ctx_zone_combo.addItem(f"Zona {z.zone_id}: {z.name} ({z.leds_count} LEDs)", z.zone_id)
            self.ctx_excl_chk.setChecked(self.engine.is_excluded(device_id))
        self._refresh_canvases()

    def _on_ctx_exclude(self, checked: bool) -> None:
        if self._selected_id:
            self.engine.set_excluded(self._selected_id, checked)
            self._refresh_canvases()

    def _toggle_organize_mode(self, enabled: bool) -> None:
        self.setup_canvas.set_organize_mode(enabled)

    def _on_layout_saved(self, nodes: dict) -> None:
        self._spatial_nodes = nodes
        self.engine.set_spatial_nodes(nodes)
        self.profiles.save_spatial_layout(nodes)
        self.toast.show_message("Layout espacial salvo localmente.", "info", 2500)

    def _apply_ctx_device(self) -> None:
        if not self._selected_id:
            return
        zid = self.ctx_zone_combo.currentData()
        if zid is not None and zid >= 0:
            res = self.engine.apply_zone_color(self._selected_id, zid, self._preview_color, self._brightness)
        else:
            res = self.engine.apply_device_color(self._selected_id, self._preview_color, self._brightness)
        lvl = "info" if res.status == ApplyStatus.SENT else "warn"
        self.toast.show_message(f"[{translate_status(res.status.value)}] {res.message}", lvl)
        self._refresh_canvases()

    def _on_editor_color(self, c: RgbColor, bright: int, spd: int) -> None:
        self._preview_color = c
        self._brightness = bright
        self._speed = spd
        self._update_dashboard_metrics()
        self._refresh_canvases()
        if self._realtime_apply:
            self._apply_global_color()

    def _quick_emerald(self) -> None:
        self._preview_color = RgbColor(0, 255, 102)
        self.color_editor.set_color(self._preview_color)
        self._apply_global_color()

    def _apply_global_color(self) -> None:
        results = self.engine.apply_global_color(self._preview_color, self._brightness)
        lines = [f"[{translate_status(r.status.value)}] {r.device_id}: {r.message}" for r in results]
        self.lighting_status_box.setPlainText("\n".join(lines))
        sent = sum(1 for r in results if r.status == ApplyStatus.SENT)
        self.toast.show_message(f"Cor {self._preview_color.to_hex()} enviada para {sent} dispositivo(s) compatível(is).", "info")
        self._refresh_canvases()

    def _apply_preset(self, preset: LightingPreset) -> None:
        self._active_preset_name = preset.name
        self._preview_color = preset.primary_color
        self._brightness = preset.brightness
        self._speed = preset.speed
        self.hdr_profile.setText(f"Perfil: {preset.name}")
        if hasattr(self, "dashboard_page"):
            self.dashboard_page.hero.set_effect(preset.name, preset.mode.upper(), preset.primary_hex)
            self._update_dashboard_metrics()
        self.color_editor.set_color(preset.primary_color)
        results = self.engine.apply_preset(preset)
        self.lighting_status_box.setPlainText(
            "\n".join(f"[{translate_status(r.status.value)}] {r.device_id}: {r.message}" for r in results)
        )
        self.toast.show_message(f"Preset '{preset.name}' aplicado aos dispositivos compatíveis.", "info")
        self._refresh_canvases()

    def _apply_library_effect(self, eff) -> None:
        pal = [RgbColor.from_hex(h) for h in eff.palette]
        p = pal[0] if pal else self._preview_color
        s = pal[1] if len(pal) > 1 else RgbColor(0, 0, 0)
        res = self.engine.start_effect(eff.effect_id, p, s, self._brightness, eff.default_speed or self._speed)
        sent = sum(1 for r in res if r.status == ApplyStatus.SENT)
        if hasattr(self, "dashboard_page"):
            self.dashboard_page.hero.set_effect(eff.name, eff.category, eff.palette[0])
            self._update_dashboard_metrics()
        self.toast.show_message(f"Efeito '{eff.name}' aplicado em {sent} dispositivo(s) Direct Mode.", "info")
        self._refresh_canvases()

    def _start_effect(self, eid: str, label: str) -> None:
        results = self.engine.start_effect(
            eid, self._preview_color, RgbColor(124, 255, 178), self._brightness, self._speed
        )
        self.toast.show_message(f"Efeito '{label}' ativo nos dispositivos Direct Mode.", "info")
        self.lighting_status_box.setPlainText(
            "\n".join(f"[{translate_status(r.status.value)}] {r.device_id}: {r.message}" for r in results)
        )
        self._refresh_canvases()

    def _stop_effect(self) -> None:
        self.engine.stop_effect()
        self.toast.show_message("Efeito animado interrompido.", "info")

    def _turn_off_all(self) -> None:
        results = self.engine.turn_off_all()
        self.lighting_status_box.setPlainText(
            "\n".join(f"[{translate_status(r.status.value)}] {r.device_id}: {r.message}" for r in results)
        )
        self.toast.show_message("Comando de desligamento enviado aos dispositivos compatíveis.", "info")
        self._refresh_canvases()

    def _apply_kaus_mode(self) -> None:
        mid = self.kaus_mode_combo.currentData()
        ctrls = [c for c in self.dm.controllers.values() if c.info.device_id.startswith("elg_kaus")]
        if not ctrls:
            self.toast.show_message("ELG KAUS não conectado.", "error")
            return
        res = ctrls[0].apply_mode(mid)
        self.toast.show_message(f"KAUS: {res.message} ({res.raw_hex})", "info" if res.status == ApplyStatus.SENT else "error")

    def _apply_kaus_perf(self) -> None:
        ctrls = [c for c in self.dm.controllers.values() if c.info.device_id.startswith("elg_kaus")]
        if not ctrls:
            self.toast.show_message("ELG KAUS não conectado.", "error")
            return
        dpi = self.kaus_dpi_spin.value()
        lod = self.kaus_lod_combo.currentIndex() + 1
        r1 = ctrls[0].apply_dpi([800, dpi, 2400, 3200], 1)
        r2 = ctrls[0].apply_system_settings(lod=lod)
        self.toast.show_message(f"KAUS: {r1.message} | {r2.message}", "info")

    def _reload_profiles_grid(self) -> None:
        while self.profiles_grid.count():
            it = self.profiles_grid.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        for idx, p in enumerate(self.profiles.list_presets()):
            btn = QPushButton(f"{p.name}\n{p.primary_hex} • {p.mode}")
            btn.setToolTip(p.description)
            btn.setStyleSheet(f"border-left: 4px solid {p.primary_hex}; text-align: left; padding: 10px 14px;")
            btn.clicked.connect(lambda _=False, pr=p: self._apply_preset(pr))
            self.profiles_grid.addWidget(btn, idx // 3, idx % 3)

    def _save_custom_profile(self) -> None:
        name = self.new_prof_name.text().strip() or "Meu Perfil"
        self.profiles.save_custom(name, self._preview_color.to_hex(), brightness=self._brightness, speed=self._speed)
        self.new_prof_name.clear()
        self._reload_profiles_grid()
        self.toast.show_message(f"Perfil '{name}' salvo localmente.", "info")

    def _start_openrgb(self) -> None:
        res = self.openrgb_mgr.start_server()
        self.toast.show_message(str(res["message"]), "info" if res["ok"] else "error")
        if res["ok"]:
            QTimer.singleShot(2500, self.refresh_devices)

    def _stop_openrgb(self) -> None:
        res = self.openrgb_mgr.stop_managed_server()
        self.toast.show_message(str(res["message"]), "info" if res["ok"] else "warn")
        self.refresh_devices()

    def _stop_signalrgb(self) -> None:
        res = self.signal_mgr.stop_service_temporarily()
        self.toast.show_message(str(res["message"]), "info" if res["ok"] else "warn")
        self.refresh_devices()

    def _restore_signalrgb(self) -> None:
        res = self.signal_mgr.restore_service()
        self.toast.show_message(str(res["message"]), "info" if res["ok"] else "warn")
        self.refresh_devices()

    def _export_diag(self) -> None:
        out = self.root_dir / "logs" / "nexus_v2_diagnostic.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(self.diag_text.toPlainText(), encoding="utf-8")
        self.toast.show_message(f"Diagnóstico exportado em {out}", "info")

    def changeEvent(self, event) -> None:
        if event.type() == event.Type.WindowStateChange:
            self.engine.set_paused(bool(self.windowState() & Qt.WindowState.WindowMinimized))
        super().changeEvent(event)

    def _init_plugins(self) -> PluginRegistry:
        reg = PluginRegistry()
        for pid, name, ver, vendor, ids in [
            ("elg_kaus", "ELG KAUS Wireless Plugin", "3.0.0", "ELG / Telink", ["248A:8208", "248A:8373"]),
            ("openrgb_sdk", "OpenRGB SDK Client Plugin", "3.0.0", "OpenRGB (GPLv2 TCP)", ["127.0.0.1:6742"]),
            ("win_dyn_light", "Windows Dynamic Lighting Probe", "3.0.0", "Microsoft", ["HKCU\\Software\\Microsoft\\Lighting"]),
        ]:
            class _BuiltinPlugin(NexusPlugin):
                def __init__(self, m): self._m = m
                @property
                def metadata(self): return self._m
                def initialize(self): return True
                def read_state(self): return {"status": "ready"}
                def shutdown(self): pass
            reg.register(_BuiltinPlugin(PluginMetadata(pid, name, ver, vendor, ids)))
        return reg

    def _setup_tray(self) -> None:
        if not QSystemTrayIcon.isSystemTrayAvailable():
            self.tray = None
            return
        self.tray = QSystemTrayIcon(create_nexus_icon(32), self)
        menu = QMenu()
        menu.addAction("Abrir NEXUS Studio 3.0", self.showNormal)
        menu.addAction("Aplicar #00FF66", self._quick_emerald)
        menu.addAction("Desligar Iluminação", self._turn_off_all)
        menu.addSeparator()
        menu.addAction("Encerrar Completamente", self._quit_completely)
        self.tray.setContextMenu(menu)
        self.tray.setToolTip("NEXUS Studio 3.0 — Your hardware. Your rules.")
        self.tray.show()

    def _quit_completely(self) -> None:
        self._force_quit = True
        self.close()

    def closeEvent(self, event) -> None:
        self.engine.stop_effect()
        self.monitor.shutdown()
        self.plugins.shutdown_all()
        self.dm.shutdown()
        if getattr(self, "tray", None):
            self.tray.hide()
        super().closeEvent(event)
