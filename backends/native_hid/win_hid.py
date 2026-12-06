"""Windows native HID discovery and rate-limited transport using hid.dll & setupapi.dll."""
import ctypes
from ctypes import wintypes
import re
import threading
import time
from dataclasses import dataclass
from typing import Callable, List, Optional, Set, Tuple

DIGCF_PRESENT = 0x00000002
DIGCF_DEVICEINTERFACE = 0x00000010
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
OPEN_EXISTING = 3
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value


class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


class SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("InterfaceClassGuid", GUID),
        ("Flags", wintypes.DWORD),
        ("Reserved", ctypes.POINTER(ctypes.c_ulong)),
    ]


class HIDD_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Size", wintypes.ULONG),
        ("VendorID", wintypes.USHORT),
        ("ProductID", wintypes.USHORT),
        ("VersionNumber", wintypes.USHORT),
    ]


class HIDP_CAPS(ctypes.Structure):
    _fields_ = [
        ("Usage", wintypes.USHORT),
        ("UsagePage", wintypes.USHORT),
        ("InputReportByteLength", wintypes.USHORT),
        ("OutputReportByteLength", wintypes.USHORT),
        ("FeatureReportByteLength", wintypes.USHORT),
        ("Reserved", wintypes.USHORT * 17),
        ("NumberLinkCollectionNodes", wintypes.USHORT),
        ("NumberInputButtonCaps", wintypes.USHORT),
        ("NumberInputValueCaps", wintypes.USHORT),
        ("NumberInputDataIndices", wintypes.USHORT),
        ("NumberOutputButtonCaps", wintypes.USHORT),
        ("NumberOutputValueCaps", wintypes.USHORT),
        ("NumberOutputDataIndices", wintypes.USHORT),
        ("NumberFeatureButtonCaps", wintypes.USHORT),
        ("NumberFeatureValueCaps", wintypes.USHORT),
        ("NumberFeatureDataIndices", wintypes.USHORT),
    ]


@dataclass(frozen=True)
class HidInterfaceInfo:
    vid: int
    pid: int
    version: int
    mi: str
    col: str
    usage_page: int
    usage: int
    input_len: int
    output_len: int
    feature_len: int
    manufacturer: str
    product: str
    path: str


class _WinApi:
    def __init__(self):
        self.hid = ctypes.WinDLL("hid.dll")
        self.setupapi = ctypes.WinDLL("setupapi.dll")
        self.kernel32 = ctypes.WinDLL("kernel32.dll")

        self.hid.HidD_GetHidGuid.argtypes = [ctypes.POINTER(GUID)]
        self.hid.HidD_GetAttributes.argtypes = [wintypes.HANDLE, ctypes.POINTER(HIDD_ATTRIBUTES)]
        self.hid.HidD_GetAttributes.restype = wintypes.BOOLEAN
        self.hid.HidD_GetManufacturerString.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.ULONG]
        self.hid.HidD_GetManufacturerString.restype = wintypes.BOOLEAN
        self.hid.HidD_GetProductString.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.ULONG]
        self.hid.HidD_GetProductString.restype = wintypes.BOOLEAN
        self.hid.HidD_GetPreparsedData.argtypes = [wintypes.HANDLE, ctypes.POINTER(ctypes.c_void_p)]
        self.hid.HidD_GetPreparsedData.restype = wintypes.BOOLEAN
        self.hid.HidD_FreePreparsedData.argtypes = [ctypes.c_void_p]
        self.hid.HidD_FreePreparsedData.restype = wintypes.BOOLEAN
        self.hid.HidP_GetCaps.argtypes = [ctypes.c_void_p, ctypes.POINTER(HIDP_CAPS)]
        self.hid.HidP_GetCaps.restype = ctypes.c_long

        self.setupapi.SetupDiGetClassDevsW.argtypes = [ctypes.POINTER(GUID), wintypes.LPCWSTR, wintypes.HWND, wintypes.DWORD]
        self.setupapi.SetupDiGetClassDevsW.restype = ctypes.c_void_p
        self.setupapi.SetupDiEnumDeviceInterfaces.argtypes = [
            ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(GUID), wintypes.DWORD, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA)
        ]
        self.setupapi.SetupDiEnumDeviceInterfaces.restype = wintypes.BOOLEAN
        self.setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [
            ctypes.c_void_p, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA), ctypes.c_void_p, wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p
        ]
        self.setupapi.SetupDiGetDeviceInterfaceDetailW.restype = wintypes.BOOLEAN
        self.setupapi.SetupDiDestroyDeviceInfoList.argtypes = [ctypes.c_void_p]

        self.kernel32.CreateFileW.argtypes = [
            wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE
        ]
        self.kernel32.CreateFileW.restype = wintypes.HANDLE
        self.kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        self.kernel32.WriteFile.argtypes = [
            wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p
        ]
        self.kernel32.WriteFile.restype = wintypes.BOOLEAN
        self.kernel32.ReadFile.argtypes = [
            wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p
        ]
        self.kernel32.ReadFile.restype = wintypes.BOOLEAN


_API: Optional[_WinApi] = None


def _get_api() -> _WinApi:
    global _API
    if _API is None:
        _API = _WinApi()
    return _API


def _parse_mi_col(path: str) -> Tuple[str, str]:
    mi = re.search(r"mi_([0-9a-fA-F]{2})", path)
    col = re.search(r"col([0-9a-fA-F]{2})", path)
    return (f"MI_{mi.group(1).upper()}" if mi else "N/A", f"COL{col.group(1).upper()}" if col else "N/A")


def enumerate_hid_interfaces(target_vid: int, target_pids: Optional[Set[int]] = None) -> List[HidInterfaceInfo]:
    """Read-only enumeration restricted strictly to target_vid (and optional target_pids)."""
    api = _get_api()
    guid = GUID()
    api.hid.HidD_GetHidGuid(ctypes.byref(guid))
    dev_info = api.setupapi.SetupDiGetClassDevsW(ctypes.byref(guid), None, None, DIGCF_PRESENT | DIGCF_DEVICEINTERFACE)
    if dev_info == INVALID_HANDLE_VALUE:
        return []

    results: List[HidInterfaceInfo] = []
    vid_token = f"vid_{target_vid:04x}"
    try:
        idx = 0
        while True:
            if_data = SP_DEVICE_INTERFACE_DATA()
            if_data.cbSize = ctypes.sizeof(SP_DEVICE_INTERFACE_DATA)
            if not api.setupapi.SetupDiEnumDeviceInterfaces(dev_info, None, ctypes.byref(guid), idx, ctypes.byref(if_data)):
                break
            idx += 1

            req_size = wintypes.DWORD(0)
            api.setupapi.SetupDiGetDeviceInterfaceDetailW(dev_info, ctypes.byref(if_data), None, 0, ctypes.byref(req_size), None)
            if req_size.value == 0:
                continue

            buf = ctypes.create_string_buffer(req_size.value)
            cb_size = 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6
            ctypes.memmove(buf, ctypes.byref(wintypes.DWORD(cb_size)), 4)
            if not api.setupapi.SetupDiGetDeviceInterfaceDetailW(dev_info, ctypes.byref(if_data), buf, req_size, None, None):
                continue

            path = ctypes.wstring_at(ctypes.addressof(buf) + 4)
            if vid_token not in path.lower():
                continue

            handle = api.kernel32.CreateFileW(path, 0, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None)
            if handle == INVALID_HANDLE_VALUE:
                continue

            try:
                attrs = HIDD_ATTRIBUTES()
                attrs.Size = ctypes.sizeof(HIDD_ATTRIBUTES)
                if not api.hid.HidD_GetAttributes(handle, ctypes.byref(attrs)):
                    continue
                if attrs.VendorID != target_vid:
                    continue
                if target_pids is not None and attrs.ProductID not in target_pids:
                    continue

                mfg_buf = ctypes.create_unicode_buffer(256)
                prod_buf = ctypes.create_unicode_buffer(256)
                mfg = mfg_buf.value if api.hid.HidD_GetManufacturerString(handle, mfg_buf, ctypes.sizeof(mfg_buf)) else ""
                prod = prod_buf.value if api.hid.HidD_GetProductString(handle, prod_buf, ctypes.sizeof(prod_buf)) else ""

                caps = HIDP_CAPS()
                ppd = ctypes.c_void_p()
                if not api.hid.HidD_GetPreparsedData(handle, ctypes.byref(ppd)):
                    continue
                try:
                    if api.hid.HidP_GetCaps(ppd, ctypes.byref(caps)) != 0x00110000:
                        continue
                finally:
                    api.hid.HidD_FreePreparsedData(ppd)

                mi, col = _parse_mi_col(path)
                results.append(HidInterfaceInfo(
                    vid=attrs.VendorID,
                    pid=attrs.ProductID,
                    version=attrs.VersionNumber,
                    mi=mi,
                    col=col,
                    usage_page=caps.UsagePage,
                    usage=caps.Usage,
                    input_len=caps.InputReportByteLength,
                    output_len=caps.OutputReportByteLength,
                    feature_len=caps.FeatureReportByteLength,
                    manufacturer=mfg,
                    product=prod,
                    path=path,
                ))
            finally:
                api.kernel32.CloseHandle(handle)
    finally:
        api.setupapi.SetupDiDestroyDeviceInfoList(dev_info)
    return results


class HidTransport:
    """Thread-safe, rate-limited HID transport bound to a single validated interface."""

    def __init__(
        self,
        interface: HidInterfaceInfo,
        validator: Optional[Callable[[HidInterfaceInfo], bool]] = None,
        min_interval_sec: float = 0.025,
    ):
        if validator and not validator(interface):
            raise ValueError(f"Interface rejected by safety validator: {interface.path}")
        self.interface = interface
        self._min_interval = min_interval_sec
        self._lock = threading.Lock()
        self._handle: Optional[int] = None
        self._last_tx = 0.0

    @property
    def is_open(self) -> bool:
        return self._handle is not None

    def open(self) -> bool:
        with self._lock:
            if self._handle is not None:
                return True
            api = _get_api()
            h = api.kernel32.CreateFileW(
                self.interface.path,
                GENERIC_READ | GENERIC_WRITE,
                FILE_SHARE_READ | FILE_SHARE_WRITE,
                None,
                OPEN_EXISTING,
                0,
                None,
            )
            if h == INVALID_HANDLE_VALUE:
                return False
            self._handle = h
            return True

    def close(self) -> None:
        with self._lock:
            if self._handle is not None:
                _get_api().kernel32.CloseHandle(self._handle)
                self._handle = None

    def write_output_report(self, payload: bytes) -> int:
        with self._lock:
            if self._handle is None:
                raise RuntimeError("HID transport is not open")
            out_len = self.interface.output_len
            if out_len <= 0:
                raise RuntimeError("Interface does not support output reports")
            elapsed = time.monotonic() - self._last_tx
            if elapsed < self._min_interval:
                time.sleep(self._min_interval - elapsed)

            padded = payload[:out_len].ljust(out_len, b"\x00")
            buf = ctypes.create_string_buffer(padded, out_len)
            written = wintypes.DWORD(0)
            ok = _get_api().kernel32.WriteFile(self._handle, buf, out_len, ctypes.byref(written), None)
            self._last_tx = time.monotonic()
            if not ok:
                raise OSError(f"WriteFile failed (err={ctypes.GetLastError()})")
            return written.value
