"""Find all xrefs to HidD_SetFeature (0x57541c) and HidD_GetFeature (0x575418) and light_mode."""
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

for label, addr in [("HidD_SetFeature_ptr", 0x57541c), ("HidD_GetFeature_ptr", 0x575418)]:
    pat = struct.pack("<I", addr)
    pos = 0
    hits = []
    while True:
        idx = text_bytes.find(pat, pos)
        if idx == -1:
            break
        hits.append(hex(text_va + idx))
        pos = idx + 1
    print(f"{label} (0x{addr:X}): {hits}")

# Also find callers of 0x412680 (from 0x412418) and callers of the hidapi wrapper functions around 0x43b000-0x43b700
md = Cs(CS_ARCH_X86, CS_MODE_32)
print("\n=== Disassembly of 0x43B300..0x43B700 (hid_send_feature / hid_get_feature / hid_write?) ===")
off = text_sec[3] + (0x43B300 - text_va)
for insn in md.disasm(text_bytes[0x43B300 - text_va : 0x43B700 - text_va], 0x43B300):
    print(f"0x{insn.address:06X}: {insn.mnemonic:<7} {insn.op_str}")
