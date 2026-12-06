"""Disassemble target regions of MouseHub.exe using Capstone."""
import struct
import sys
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

def va_to_off(va: int) -> int:
    rva = va - image_base
    for _, vaddr, vsize, raddr, rsize in sections:
        if vaddr <= rva < vaddr + max(vsize, rsize):
            return raddr + (rva - vaddr)
    return -1

def read_str_at_va(va: int) -> str:
    off = va_to_off(va)
    if off < 0 or off >= len(data) - 4:
        return ""
    # Try UTF-16LE if 2nd byte is 0 and 1st is printable
    if 0x20 <= data[off] <= 0x7E and data[off + 1] == 0:
        end = off
        while end + 1 < len(data) and (data[end] != 0 or data[end + 1] != 0) and end - off < 160:
            end += 2
        try:
            s = data[off:end].decode("utf-16le")
            if len(s) >= 2 and all(32 <= ord(c) <= 126 for c in s):
                return f'L"{s}"'
        except Exception:
            pass
    # Try ASCII
    if 0x20 <= data[off] <= 0x7E:
        end = data.find(b"\x00", off, off + 100)
        if end > off + 2:
            try:
                s = data[off:end].decode("ascii")
                if all(32 <= ord(c) <= 126 for c in s):
                    return f'"{s}"'
            except Exception:
                pass
    return ""

md = Cs(CS_ARCH_X86, CS_MODE_32)
start_va = int(sys.argv[1], 16)
size = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x400
off = va_to_off(start_va)
code = data[off:off + size]

for insn in md.disasm(code, start_va):
    ann = ""
    if "0x" in insn.op_str:
        for tok in insn.op_str.replace(",", " ").replace("[", " ").replace("]", " ").split():
            if tok.startswith("0x4") or tok.startswith("0x5"):
                try:
                    val = int(tok, 16)
                    s = read_str_at_va(val)
                    if s:
                        ann = f" ; {s}"
                        break
                except ValueError:
                    pass
    print(f"0x{insn.address:06X}: {insn.mnemonic:<7} {insn.op_str}{ann}")
