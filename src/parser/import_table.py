#!/usr/bin/env python
from miasm.jitter.loader.pe import get_import_address_pe
from logger.logger import logger

def get_import_table(cont):
    logger.info("getting imports table")
    pe = cont.executable
    table = {}
    for (dll, api), slots in get_import_address_pe(pe).items():
        for slot in slots:
            table[slot] = f"{dll}!{api}"
    return table

def print_imports(imports):
    if not imports:
        return
    logger.debug(f"Found {len(imports)} imports from IAT")
    for va, name in imports.items():
        logger.debug(f"{hex(va)} -> {name}")
    logger.debug(f"")
