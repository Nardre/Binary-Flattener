import argparse

def _parse_hex(s):
    return int(s, 0)

def check_argv():
    parser = argparse.ArgumentParser(description="Analyse d'un exécutable")
    parser.add_argument("exe", help="filename")
    parser.add_argument("--start", type=_parse_hex, default=-1 , help="start address")
    parser.add_argument("--end", type=_parse_hex, default=-1, help="end address")
    args = parser.parse_args()
    return (args.exe, args.start, args.end)

def print_sections(cont):
    pe = cont.executable
    for sh in pe.SHList:
        name = sh.name.strip("\x00") if isinstance(sh.name, str) else sh.name.strip(b"\x00").decode()
        print(f"{name:8} RVA={sh.addr:#08x} VSize={sh.size:#x} "
              f"RawOff={sh.offset:#x} RawSize={sh.rawsize:#x}")


