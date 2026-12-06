"""Automated OpenRGB lifecycle and SignalRGB conflict management."""
import socket
import subprocess
from pathlib import Path
from typing import Dict, List, Optional


OPENRGB_CANDIDATE_PATHS = [
    Path(r"C:\Program Files\OpenRGB\OpenRGB.exe"),
    Path(r"C:\Program Files (x86)\OpenRGB\OpenRGB.exe"),
]


class OpenRgbManager:
    def __init__(self, host: str = "127.0.0.1", port: int = 6742):
        self.host = host
        self.port = port
        self._started_proc: Optional[subprocess.Popen] = None

    def find_executable(self) -> Optional[Path]:
        for p in OPENRGB_CANDIDATE_PATHS:
            if p.exists():
                return p
        local_p = Path.home() / "AppData" / "Local" / "Programs" / "OpenRGB" / "OpenRGB.exe"
        return local_p if local_p.exists() else None

    def is_server_reachable(self, timeout: float = 0.35) -> bool:
        try:
            with socket.create_connection((self.host, self.port), timeout=timeout):
                return True
        except OSError:
            return False

    def start_server(self) -> Dict[str, object]:
        if self.is_server_reachable():
            return {"ok": True, "message": "OpenRGB SDK Server já está ativo em 127.0.0.1:6742."}
        exe = self.find_executable()
        if not exe:
            return {"ok": False, "message": "OpenRGB.exe não encontrado nas pastas padrão."}
        try:
            creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            self._started_proc = subprocess.Popen(
                [str(exe), "--server", "--server-host", self.host, "--server-port", str(self.port)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=creation_flags,
            )
            return {"ok": True, "message": f"OpenRGB SDK Server iniciado (PID {self._started_proc.pid})."}
        except Exception as exc:
            return {"ok": False, "message": f"Falha ao iniciar OpenRGB: {exc}"}

    def stop_managed_server(self) -> Dict[str, object]:
        if self._started_proc is None:
            return {"ok": False, "message": "Nenhum processo OpenRGB foi iniciado por esta sessão do NEXUS."}
        try:
            self._started_proc.terminate()
            self._started_proc.wait(timeout=3.0)
            self._started_proc = None
            return {"ok": True, "message": "Servidor OpenRGB iniciado pelo NEXUS foi encerrado."}
        except Exception as exc:
            return {"ok": False, "message": f"Erro ao encerrar OpenRGB gerenciado: {exc}"}


class SignalRgbConflictManager:
    def __init__(self, state_file: Optional[Path] = None):
        self._state_file = state_file

    def query_service_status(self) -> str:
        try:
            out = subprocess.check_output(
                ["sc", "query", "SignalRgb.Service"],
                stderr=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=1.5,
            )
            if "RUNNING" in out:
                return "RUNNING"
            if "STOPPED" in out:
                return "STOPPED"
            return "INSTALLED"
        except Exception:
            return "NOT_FOUND"

    def stop_service_temporarily(self) -> Dict[str, object]:
        prev = self.query_service_status()
        if self._state_file:
            self._state_file.parent.mkdir(parents=True, exist_ok=True)
            self._state_file.write_text(f"SignalRgb.Service previous state: {prev}\n", encoding="utf-8")
        if prev != "RUNNING":
            return {"ok": True, "message": f"SignalRgb.Service já está em estado {prev}."}
        try:
            subprocess.run(["sc", "stop", "SignalRgb.Service"], capture_output=True, timeout=5.0)
            return {"ok": True, "message": "SignalRgb.Service parado temporariamente (estado anterior salvo)."}
        except Exception as exc:
            return {"ok": False, "message": f"Não foi possível parar SignalRgb.Service: {exc}"}

    def restore_service(self) -> Dict[str, object]:
        try:
            subprocess.run(["sc", "start", "SignalRgb.Service"], capture_output=True, timeout=5.0)
            return {"ok": True, "message": "SignalRgb.Service restaurado."}
        except Exception as exc:
            return {"ok": False, "message": f"Não foi possível iniciar SignalRgb.Service: {exc}"}

    def affected_devices(self) -> List[str]:
        return [
            "ASUS TUF GAMING A520M-PLUS II (Aura USB 0B05:19AF)",
            "Kingston Fury DDR4 DRAM",
        ]
