"""NEXUS STUDIO 4.0 — PROJECT OVERDRIVE Desktop Host (QWebEngineView + Local Python API)."""
import gc
import os
import sys
from pathlib import Path

os.environ.setdefault("QTWEBENGINE_DISABLE_SANDBOX", "1")
os.environ.setdefault(
    "QTWEBENGINE_CHROMIUM_FLAGS",
    "--no-sandbox --disable-extensions --disable-background-networking --js-flags=--max-old-space-size=128",
)

from PySide6.QtCore import QUrl
from PySide6.QtGui import QColor
from PySide6.QtWebEngineCore import QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication, QMainWindow, QMenu, QSystemTrayIcon

ROOT = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[1]
BUNDLE_ROOT = Path(getattr(sys, "_MEIPASS", ROOT))
if str(BUNDLE_ROOT) not in sys.path:
    sys.path.insert(0, str(BUNDLE_ROOT))

from app.api_server import NexusBackendRuntime, start_api_server
from ui.theme import create_nexus_icon


class OverdriveWindow(QMainWindow):
    def __init__(self, url: str, runtime: NexusBackendRuntime, srv):
        super().__init__()
        self._runtime = runtime
        self._srv = srv
        self.setWindowTitle("NEXUS STUDIO 4.0 — PROJECT OVERDRIVE | Your hardware. Your rules.")
        self.setWindowIcon(create_nexus_icon(64))
        self.setStyleSheet("background-color: #050807;")
        self.resize(1360, 840)
        self.setMinimumSize(1024, 680)

        self.web = QWebEngineView(self)
        self.web.page().setBackgroundColor(QColor("#050807"))
        self.web.setUrl(QUrl(url))
        self.setCentralWidget(self.web)

        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray = QSystemTrayIcon(create_nexus_icon(32), self)
            menu = QMenu()
            menu.addAction("Abrir NEXUS Studio 4.0", self.showNormal)
            menu.addAction("Encerrar", self.close)
            self.tray.setContextMenu(menu)
            self.tray.show()
        else:
            self.tray = None

    def closeEvent(self, event) -> None:
        self._srv.shutdown()
        self._runtime.shutdown()
        if self.tray:
            self.tray.hide()
        super().closeEvent(event)


def main() -> int:
    app = QApplication(sys.argv)
    profile = QWebEngineProfile.defaultProfile()
    profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache)
    profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies)
    profile.clearHttpCache()
    runtime = NexusBackendRuntime(ROOT)
    gc.collect()
    srv, port = start_api_server(runtime, BUNDLE_ROOT / "frontend" / "dist")
    win = OverdriveWindow(f"http://127.0.0.1:{port}/", runtime, srv)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
