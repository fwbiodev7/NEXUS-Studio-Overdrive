"""Find callers of hid_write (0x43BEB0), hid_read (0x43BF90), and trace protocol builders."""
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

def find_callers(target_va: int):
    callers = []
    for i in range(len(text_bytes) - 5):
        if text_bytes[i] == 0xE8:
            rel = struct.unpack_from("<i", text_bytes, i + 1)[0]
            dest = (text_va + i + 5) + rel
            if dest == target_va:
                callers.append(text_va + i)
    return callers

for name, va in [("hid_write (0x43BEB0)", 0x43BEB0), ("hid_read (0x43BF90)", 0x43BF90)]:
    c = find_callers(va)
    print(f"{name}: {[hex(x) for x in c]}")
    for caller in c:
        c2 = find_callers(caller & ~0xF) # approximate
        # Find function start by scanning backwards for int3 (0xCC)
        off = caller - text_va
        fstart = off
        while fstart > 0 and text_bytes[fstart-1] != 0xCC:
            fstart -= 1
        fstart_va = text_va + fstart
        print(f"  -> inside func 0x{fstart_va:06X}, callers of 0x{fstart_va:06X}: {[hex(x) for x in find_callers(fstart_va)]}")
