"""Find HID read/write functions and light_mode handlers in MouseHub.exe."""
import struct
from pathlib import Path
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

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

text_sec = next(s for s in sections if s[0] == ".text")
text_bytes = data[text_sec[3]:text_sec[3] + text_sec[4]]
text_va = image_base + text_sec[1]

def va_to_off(va: int) -> int:
    rva = va - image_base
    for _, vaddr, vsize, raddr, rsize in sections:
        if vaddr <= rva < vaddr + max(vsize, rsize):
            return raddr + (rva - vaddr)
    return -1

# Find IAT addresses for WriteFile, ReadFile, CreateFileA, CreateFileW
# From earlier: imports are in .rdata. Let's scan .rdata for ASCII names? Easier: parse IAT!
dd_off = e_lfanew + 24 + 96
import_rva, _ = struct.unpack_from("<II", data, dd_off + 8)
off = va_to_off(image_base + import_rva)
iat_map = {}
while off >= 0:
    ilt_rva, _, _, name_rva, iat_rva = struct.unpack_from("<IIIII", data, off)
    if ilt_rva == 0 and name_rva == 0:
        break
    t_off = va_to_off(image_base + (ilt_rva or iat_rva))
    idx = 0
    while t_off >= 0:
        val = struct.unpack_from("<I", data, t_off)[0]
        if val == 0:
            break
        if not (val & 0x80000000):
            h_off = va_to_off(image_base + val)
            end = data.find(b"\x00", h_off + 2)
            fname = data[h_off + 2:end].decode("ascii", errors="replace")
            if fname in ("WriteFile", "ReadFile", "CreateFileA", "CreateFileW", "DeviceIoControl", "HidD_SetFeature", "HidD_GetFeature"):
                iat_map[image_base + iat_rva + idx * 4] = fname
        t_off += 4
        idx += 1
    off += 20

print("IAT targets:", {hex(k): v for k, v in iat_map.items()})

for addr, name in iat_map.items():
    pat = struct.pack("<I", addr)
    pos = 0
    hits = []
    while True:
        idx = text_bytes.find(pat, pos)
        if idx == -1:
            break
        hits.append(hex(text_va + idx))
        pos = idx + 1
    print(f"  {name} @ 0x{addr:X} -> calls at {hits}")
