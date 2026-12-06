"""Static PE analyzer for MouseHub.exe (read-only)."""
import re
import struct
import sys
from pathlib import Path

EXE_PATH = Path(r"C:\Program Files (x86)\ELG KAUS\MouseHub.exe")


def parse_pe_imports(data: bytes):
    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    if data[e_lfanew:e_lfanew + 4] != b"PE\x00\x00":
        raise ValueError("Not a PE file")
    coff_off = e_lfanew + 4
    machine, num_sections, _, _, _, opt_size, chars = struct.unpack_from("<HHIIIHH", data, coff_off)
    opt_off = coff_off + 20
    magic = struct.unpack_from("<H", data, opt_off)[0]
    is_pe32_plus = magic == 0x20B
    image_base = struct.unpack_from("<Q" if is_pe32_plus else "<I", data, opt_off + (24 if is_pe32_plus else 28))[0]
    dd_off = opt_off + (112 if is_pe32_plus else 96)
    import_rva, import_size = struct.unpack_from("<II", data, dd_off + 8)

    sec_off = opt_off + opt_size
    sections = []
    for i in range(num_sections):
        s_off = sec_off + i * 40
        name = data[s_off:s_off + 8].rstrip(b"\x00").decode("ascii", errors="replace")
        vsize, vaddr, rsize, raddr = struct.unpack_from("<IIII", data, s_off + 8)
        sections.append((name, vaddr, vsize, raddr, rsize))

    def rva_to_off(rva: int) -> int:
        for _, vaddr, vsize, raddr, rsize in sections:
            span = max(vsize, rsize)
            if vaddr <= rva < vaddr + span:
                return raddr + (rva - vaddr)
        return -1

    def read_cstr(off: int) -> str:
        end = data.find(b"\x00", off)
        return data[off:end].decode("ascii", errors="replace") if off >= 0 and end > off else ""

    imports = {}
    if import_rva:
        off = rva_to_off(import_rva)
        while off >= 0:
            ilt_rva, _, _, name_rva, iat_rva = struct.unpack_from("<IIIII", data, off)
            if ilt_rva == 0 and name_rva == 0:
                break
            dll_name = read_cstr(rva_to_off(name_rva))
            thunk_rva = ilt_rva or iat_rva
            t_off = rva_to_off(thunk_rva)
            funcs = []
            step = 8 if is_pe32_plus else 4
            fmt = "<Q" if is_pe32_plus else "<I"
            ord_flag = 1 << 63 if is_pe32_plus else 1 << 31
            while t_off >= 0:
                val = struct.unpack_from(fmt, data, t_off)[0]
                if val == 0:
                    break
                if val & ord_flag:
                    funcs.append(f"Ordinal#{val & 0xFFFF}")
                else:
                    hint_off = rva_to_off(val & 0x7FFFFFFF)
                    funcs.append(read_cstr(hint_off + 2))
                t_off += step
            imports[dll_name] = funcs
            off += 20

    return {
        "machine": hex(machine),
        "pe32_plus": is_pe32_plus,
        "image_base": hex(image_base),
        "sections": [(n, hex(va), hex(vs), hex(ra), hex(rs)) for n, va, vs, ra, rs in sections],
        "imports": imports,
    }


def extract_strings(data: bytes, min_len: int = 4):
    ascii_re = re.compile(rb"[\x20-\x7e]{%d,}" % min_len)
    utf16_re = re.compile(rb"(?:[\x20-\x7e]\x00){%d,}" % min_len)
    results = []
    for m in ascii_re.finditer(data):
        results.append(("ASCII", m.start(), m.group().decode("ascii")))
    for m in utf16_re.finditer(data):
        results.append(("UTF16", m.start(), m.group().decode("utf-16le")))
    return results


def main():
    data = EXE_PATH.read_bytes()
    pe = parse_pe_imports(data)
    print("=== PE INFO ===")
    print(f"Machine: {pe['machine']}, PE32+: {pe['pe32_plus']}, ImageBase: {pe['image_base']}")
    print("Sections:", pe["sections"])
    print("\n=== HID / USB / SETUPAPI IMPORTS ===")
    for dll, funcs in pe["imports"].items():
        if any(k in dll.lower() for k in ("hid", "setup", "usb", "winusb", "kernel")):
            interesting = [f for f in funcs if any(k in f.lower() for k in ("hid", "device", "feature", "report", "file", "ioctl", "debug", "setup"))]
            if interesting or "hid" in dll.lower() or "setup" in dll.lower():
                print(f"  {dll}: {interesting if interesting else funcs}")

    strings = extract_strings(data, 5)
    print(f"\nTotal extracted strings (>=5): {len(strings)}")

    keywords = [
        "enumeratedevice", "hid", "feature", "report", "usage", "vid", "pid",
        "light", "led", "rgb", "color", "bright", "speed", "neon", "breath",
        "static", "flow", "cloud", "dpi", "poll", "lod", "ripple", "angle",
        "motion", "glass", "battery", "sleep", "debounce", "macro", "device_type",
        "mouse-m", "248a", "8208", "8373", "cmd", "checksum", "crc", "send", "recv",
        "read", "write", "wireless", "receiver", "maple"
    ]
    print("\n=== FILTERED STRINGS ===")
    seen = set()
    for enc, off, s in strings:
        sl = s.lower()
        if any(k in sl for k in keywords):
            if s not in seen:
                seen.add(s)
                print(f"[{enc} 0x{off:06X}] {s}")


if __name__ == "__main__":
    main()
