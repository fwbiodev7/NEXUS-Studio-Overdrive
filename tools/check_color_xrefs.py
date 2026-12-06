"""Check all xrefs in MouseHub.exe to color_value, brightness, speed, and t_light_data."""
import struct
from pathlib import Path

EXE_PATH = Path(r"C:\Program Files (x86)\ELG KAUS\MouseHub.exe")
data = EXE_PATH.read_bytes()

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

text_sec = next(s for s in sections if s[0] == ".text")
text_bytes = data[text_sec[3]:text_sec[3] + text_sec[4]]
text_va = image_base + text_sec[1]

for s, enc in [
    ("color_value", "utf-16le"),
    ("brightness", "utf-16le"),
    ("speed", "utf-16le"),
    ("colorful", "utf-16le"),
    ("colorindex", "utf-16le"),
    ("dpi_group0_rgb", "utf-16le"),
    ("UPDATE t_light_data", "ascii"),
]:
    pat = s.encode(enc)
    pos = 0
    while True:
        idx = data.find(pat, pos)
        if idx == -1:
            break
        va = off_to_va(idx)
        va_b = struct.pack("<I", va)
        xrefs = []
        xp = 0
        while True:
            x = text_bytes.find(va_b, xp)
            if x == -1:
                break
            xrefs.append(hex(text_va + x))
            xp = x + 1
        print(f"{s!r} ({enc}) @ 0x{va:X} -> xrefs: {xrefs}")
        pos = idx + 1
