import argparse
from logger.logger import logger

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

def contains_rip(instr):
    def aux(arg):
        if arg.is_id("RIP"):
            return True
        if arg.is_loc() or arg.is_int() or arg.is_id():
            return False
        elif arg.is_mem():
            return aux(arg.ptr)
        elif arg.is_op():
            return any([aux(_arg) for _arg in arg.args])
        else:
            logger.error(f"{arg} {type(arg)} is unknown")
            return False
    return any([aux(arg) for arg in instr.args])
