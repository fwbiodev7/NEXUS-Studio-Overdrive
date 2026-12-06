"""Inspect RTTI, string xrefs, and local config/DB files for MouseHub.exe."""
import os
import re
import struct
from pathlib import Path

EXE_PATH = Path(r"C:\Program Files (x86)\ELG KAUS\MouseHub.exe")
data = EXE_PATH.read_bytes()

# Parse sections
e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
num_sec = struct.unpack_from("<H", data, e_lfanew + 6)[0]
opt_size = struct.unpack_from("<H", data, e_lfanew + 20)[0]
image_base = struct.unpack_from("<I", data, e_lfanew + 24 + 28)[0]
sec_off = e_lfanew + 24 + opt_size

sections = []
for i in range(num_sec):
    s = sec_off + i * 40
    name = data[s:s+8].rstrip(b"\x00").decode("ascii", errors="replace")
    vsize, vaddr, rsize, raddr = struct.unpack_from("<IIII", data, s + 8)
    sections.append((name, vaddr, vsize, raddr, rsize))

def off_to_va(off: int) -> int:
    for _, vaddr, vsize, raddr, rsize in sections:
        if raddr <= off < raddr + rsize:
            return image_base + vaddr + (off - raddr)
    return 0

def va_to_off(va: int) -> int:
    rva = va - image_base
    for _, vaddr, vsize, raddr, rsize in sections:
        if vaddr <= rva < vaddr + max(vsize, rsize):
            return raddr + (rva - vaddr)
    return -1

print("=== RTTI CLASSES ===")
rtti = sorted(set(m.group().decode("ascii", errors="replace") for m in re.finditer(rb"\.\?AV[A-Za-z0-9_@$<>?,*]+@@", data)))
for r in rtti:
    if any(k in r.lower() for k in ("light", "hid", "usb", "dev", "mouse", "dpi", "macro", "key", "led", "color", "comm", "prot", "cmd", "main", "dlg", "page")):
        print(" ", r)

print("\n=== KEY STRING XREFS IN .text ===")
text_sec = next(s for s in sections if s[0] == ".text")
text_bytes = data[text_sec[3]:text_sec[3] + text_sec[4]]

targets = [
    ("VID_%04X&PID_%0X&MI_02", "utf-16le"),
    ("device_type", "utf-16le"),
    ("light_mode", "utf-16le"),
    ("HidD_SetFeature", "ascii"),
    ("HidD_GetFeature", "ascii"),
    ("EnumerateDevice: VID:", "ascii"),
    ("t_light_data", "ascii"),
    ("311", "utf-16le"),
    ("281", "utf-16le"),
]

for s, enc in targets:
    pat = s.encode(enc)
    pos = 0
    while True:
        idx = data.find(pat, pos)
        if idx == -1:
            break
        va = off_to_va(idx)
        va_bytes = struct.pack("<I", va)
        xrefs = []
        xpos = 0
        while True:
            x = text_bytes.find(va_bytes, xpos)
            if x == -1:
                break
            xrefs.append(hex(image_base + text_sec[1] + x))
            xpos = x + 1
        print(f"  {s!r} ({enc}) @ file 0x{idx:X} (VA 0x{va:X}) -> xrefs: {xrefs[:10]}")
        pos = idx + 1
