#!/usr/bin/env python
from miasm.analysis.binary import Container
from logger.logger import logger

def load_binary(filename, loc_db):
    with open(filename, "rb") as fdesc:
        cont = Container.from_stream(fdesc, loc_db=loc_db)
    if cont.arch != "x86_64":
        logger.error(f"{filename} is not a x86_64 executable")
        exit(1)
    return cont

def print_sections(cont):
    pe = cont.executable
    for sh in pe.SHList:
        name = sh.name.strip("\x00") if isinstance(sh.name, str) else sh.name.strip(b"\x00").decode()
        print(f"{name:8} RVA={sh.addr:#08x} VSize={sh.size:#x} "
              f"RawOff={sh.offset:#x} RawSize={sh.rawsize:#x}")
