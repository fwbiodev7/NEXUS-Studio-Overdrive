"""Read-only Windows HID enumerator for ELG KAUS (VID 0x248A, PIDs 0x8208 / 0x8373)."""
import ctypes
from ctypes import wintypes
import re
import sys

TARGET_VID = 0x248A
TARGET_PIDS = {0x8208, 0x8373}

DIGCF_PRESENT = 0x00000002
DIGCF_DEVICEINTERFACE = 0x00000010
GENERIC_READ = 0x80000000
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


hid = ctypes.WinDLL("hid.dll")
setupapi = ctypes.WinDLL("setupapi.dll")
kernel32 = ctypes.WinDLL("kernel32.dll")

hid.HidD_GetHidGuid.argtypes = [ctypes.POINTER(GUID)]
hid.HidD_GetAttributes.argtypes = [wintypes.HANDLE, ctypes.POINTER(HIDD_ATTRIBUTES)]
hid.HidD_GetAttributes.restype = wintypes.BOOLEAN
hid.HidD_GetManufacturerString.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.ULONG]
hid.HidD_GetManufacturerString.restype = wintypes.BOOLEAN
hid.HidD_GetProductString.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.ULONG]
hid.HidD_GetProductString.restype = wintypes.BOOLEAN
hid.HidD_GetPreparsedData.argtypes = [wintypes.HANDLE, ctypes.POINTER(ctypes.c_void_p)]
hid.HidD_GetPreparsedData.restype = wintypes.BOOLEAN
hid.HidD_FreePreparsedData.argtypes = [ctypes.c_void_p]
hid.HidD_FreePreparsedData.restype = wintypes.BOOLEAN
hid.HidP_GetCaps.argtypes = [ctypes.c_void_p, ctypes.POINTER(HIDP_CAPS)]
hid.HidP_GetCaps.restype = ctypes.c_long

setupapi.SetupDiGetClassDevsW.argtypes = [ctypes.POINTER(GUID), wintypes.LPCWSTR, wintypes.HWND, wintypes.DWORD]
setupapi.SetupDiGetClassDevsW.restype = ctypes.c_void_p
setupapi.SetupDiEnumDeviceInterfaces.argtypes = [
    ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(GUID), wintypes.DWORD, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA)
]
setupapi.SetupDiEnumDeviceInterfaces.restype = wintypes.BOOLEAN
setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [
    ctypes.c_void_p, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA), ctypes.c_void_p, wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p
]
setupapi.SetupDiGetDeviceInterfaceDetailW.restype = wintypes.BOOLEAN
setupapi.SetupDiDestroyDeviceInfoList.argtypes = [ctypes.c_void_p]

kernel32.CreateFileW.argtypes = [
    wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE
]
kernel32.CreateFileW.restype = wintypes.HANDLE
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]


def parse_mi_col(path: str):
    mi = re.search(r"mi_([0-9a-fA-F]{2})", path)
    col = re.search(r"col([0-9a-fA-F]{2})", path)
    return (f"MI_{mi.group(1).upper()}" if mi else "N/A", f"COL{col.group(1).upper()}" if col else "N/A")


def enumerate_target_hid():
    guid = GUID()
    hid.HidD_GetHidGuid(ctypes.byref(guid))
    dev_info = setupapi.SetupDiGetClassDevsW(ctypes.byref(guid), None, None, DIGCF_PRESENT | DIGCF_DEVICEINTERFACE)
    if dev_info == INVALID_HANDLE_VALUE:
        raise OSError("SetupDiGetClassDevsW failed")

    found = []
    try:
        idx = 0
        while True:
            if_data = SP_DEVICE_INTERFACE_DATA()
            if_data.cbSize = ctypes.sizeof(SP_DEVICE_INTERFACE_DATA)
            if not setupapi.SetupDiEnumDeviceInterfaces(dev_info, None, ctypes.byref(guid), idx, ctypes.byref(if_data)):
                break
            idx += 1

            req_size = wintypes.DWORD(0)
            setupapi.SetupDiGetDeviceInterfaceDetailW(dev_info, ctypes.byref(if_data), None, 0, ctypes.byref(req_size), None)
            if req_size.value == 0:
                continue

            buf = ctypes.create_string_buffer(req_size.value)
            cb_size = 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6
            ctypes.memmove(buf, ctypes.byref(wintypes.DWORD(cb_size)), 4)
            if not setupapi.SetupDiGetDeviceInterfaceDetailW(dev_info, ctypes.byref(if_data), buf, req_size, None, None):
                continue

            path = ctypes.wstring_at(ctypes.addressof(buf) + 4)
            # Filter strictly by VID/PID in path before opening handle!
            if f"vid_{TARGET_VID:04x}" not in path.lower():
                continue

            # Open with 0 access (metadata query only) first, fallback to GENERIC_READ
            handle = kernel32.CreateFileW(path, 0, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None)
            access_mode = "QUERY_ONLY(0)"
            if handle == INVALID_HANDLE_VALUE:
                handle = kernel32.CreateFileW(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, 0, None)
                access_mode = "GENERIC_READ"
            if handle == INVALID_HANDLE_VALUE:
                found.append({"path": path, "error": f"CreateFileW failed: {ctypes.GetLastError()}"})
                continue

            try:
                attrs = HIDD_ATTRIBUTES()
                attrs.Size = ctypes.sizeof(HIDD_ATTRIBUTES)
                if not hid.HidD_GetAttributes(handle, ctypes.byref(attrs)):
                    continue
                if attrs.VendorID != TARGET_VID or attrs.ProductID not in TARGET_PIDS:
                    continue

                mfg_buf = ctypes.create_unicode_buffer(256)
                prod_buf = ctypes.create_unicode_buffer(256)
                mfg = mfg_buf.value if hid.HidD_GetManufacturerString(handle, mfg_buf, ctypes.sizeof(mfg_buf)) else ""
                prod = prod_buf.value if hid.HidD_GetProductString(handle, prod_buf, ctypes.sizeof(prod_buf)) else ""

                caps = HIDP_CAPS()
                ppd = ctypes.c_void_p()
                caps_ok = False
                if hid.HidD_GetPreparsedData(handle, ctypes.byref(ppd)):
                    try:
                        if hid.HidP_GetCaps(ppd, ctypes.byref(caps)) == 0x00110000:  # HIDP_STATUS_SUCCESS
                            caps_ok = True
                    finally:
                        hid.HidD_FreePreparsedData(ppd)

                mi, col = parse_mi_col(path)
                found.append({
                    "vid": f"0x{attrs.VendorID:04X}",
                    "pid": f"0x{attrs.ProductID:04X}",
                    "version": f"0x{attrs.VersionNumber:04X}",
                    "mi": mi,
                    "col": col,
                    "manufacturer": mfg,
                    "product": prod,
                    "usage_page": f"0x{caps.UsagePage:04X}" if caps_ok else "N/A",
                    "usage": f"0x{caps.Usage:04X}" if caps_ok else "N/A",
                    "input_len": caps.InputReportByteLength if caps_ok else -1,
                    "output_len": caps.OutputReportByteLength if caps_ok else -1,
                    "feature_len": caps.FeatureReportByteLength if caps_ok else -1,
                    "access": access_mode,
                    "path": path,
                })
            finally:
                kernel32.CloseHandle(handle)
    finally:
        setupapi.SetupDiDestroyDeviceInfoList(dev_info)
    return found


if __name__ == "__main__":
    devices = enumerate_target_hid()
    print(f"Found {len(devices)} matching HID interface(s) for VID 0x{TARGET_VID:04X}:")
    for i, d in enumerate(devices, 1):
        print(f"\n--- Interface #{i} ---")
        for k, v in d.items():
            print(f"  {k}: {v}")
