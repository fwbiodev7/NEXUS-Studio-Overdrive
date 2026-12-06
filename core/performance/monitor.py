"""NEXUS Performance — Read-only hardware monitoring (psutil + NVML)."""
from dataclasses import dataclass
from typing import Optional
import psutil

try:
    import pynvml
    _NVML_AVAILABLE = True
except Exception:
    pynvml = None
    _NVML_AVAILABLE = False


@dataclass
class SystemSnapshot:
    cpu_percent: float
    cpu_freq_mhz: Optional[float]
    cpu_cores: int
    ram_percent: float
    ram_used_gb: float
    ram_total_gb: float
    disk_percent: float
    disk_free_gb: float
    gpu_name: Optional[str] = None
    gpu_util_percent: Optional[float] = None
    gpu_temp_c: Optional[float] = None
    gpu_vram_used_mb: Optional[float] = None
    gpu_vram_total_mb: Optional[float] = None
    gpu_power_w: Optional[float] = None
    source_notes: str = "psutil (CPU/RAM/Disco) + NVML (NVIDIA GPU)"


class HardwareMonitor:
    def __init__(self):
        self._nvml_ok = False
        if _NVML_AVAILABLE:
            try:
                pynvml.nvmlInit()
                self._nvml_ok = pynvml.nvmlDeviceGetCount() > 0
            except Exception:
                self._nvml_ok = False

    def sample(self) -> SystemSnapshot:
        cpu_pct = psutil.cpu_percent(interval=None)
        freq = psutil.cpu_freq()
        vm = psutil.virtual_memory()
        disk = psutil.disk_usage("C:\\")

        snap = SystemSnapshot(
            cpu_percent=cpu_pct,
            cpu_freq_mhz=round(freq.current, 0) if freq else None,
            cpu_cores=psutil.cpu_count(logical=True) or 0,
            ram_percent=vm.percent,
            ram_used_gb=round(vm.used / (1024 ** 3), 2),
            ram_total_gb=round(vm.total / (1024 ** 3), 2),
            disk_percent=disk.percent,
            disk_free_gb=round(disk.free / (1024 ** 3), 1),
        )

        if self._nvml_ok:
            try:
                h = pynvml.nvmlDeviceGetHandleByIndex(0)
                name = pynvml.nvmlDeviceGetName(h)
                if isinstance(name, bytes):
                    name = name.decode("utf-8", errors="replace")
                util = pynvml.nvmlDeviceGetUtilizationRates(h)
                temp = pynvml.nvmlDeviceGetTemperature(h, pynvml.NVML_TEMPERATURE_GPU)
                mem = pynvml.nvmlDeviceGetMemoryInfo(h)
                snap.gpu_name = name
                snap.gpu_util_percent = float(util.gpu)
                snap.gpu_temp_c = float(temp)
                snap.gpu_vram_used_mb = round(mem.used / (1024 ** 2), 0)
                snap.gpu_vram_total_mb = round(mem.total / (1024 ** 2), 0)
                try:
                    snap.gpu_power_w = round(pynvml.nvmlDeviceGetPowerUsage(h) / 1000.0, 1)
                except Exception:
                    snap.gpu_power_w = None
            except Exception:
                pass
        return snap

    def shutdown(self) -> None:
        if self._nvml_ok and _NVML_AVAILABLE:
            try:
                pynvml.nvmlShutdown()
            except Exception:
                pass
            self._nvml_ok = False
