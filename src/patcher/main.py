#!/usr/bin/env python
from vm.vm import VM
from parser.utils import check_argv
from logger.logger import logger
from flattener.flattener import flatten

def va(vm, rva):
    return vm.pe.NThdr.ImageBase + rva

def patching_binary(vm):
    original_oep = vm.pe.Opthdr.AddressOfEntryPoint
    print(hex(va(vm, original_oep)))
    FLAGS_CODE = 0x60000020
    FLAGS_DATA = 0xC0000040

    s_text2 = vm.pe.SHList.add_section(name=".text2", data=b"\0" * 0x2000, flags=FLAGS_CODE)
    s_data2 = vm.pe.SHList.add_section(name=".data2", data=b"\0" * 0x1000, flags=FLAGS_DATA)

    logger.info("flattening binary")
    patches = flatten(vm, 0x400000)

    for addr, raw in patches.items():
        vm.pe.virt.set(addr, raw)

    # TODO: jump table, ind, address
    # pe.virt.set(DATA_WORLD, b"World!\r\n")
    # pe.virt.set(DATA_WRIT + 8, original_oep_va.to_bytes(8, "little"))  # pointeur JMP

    new_entry_rva = loc_db.get_name_offset("main") - vm.pe.NThdr.ImageBase
    pe.Opthdr.AddressOfEntryPoint = new_entry_rva

    return

def main():
    logger.info("checking arguments")
    filename, start_address, end_address = check_argv()

    logger.info("loading binary into miasm")
    vm = VM(filename, start_address, end_address)

    logger.info("patching binary")
    patching_binary(vm)

    return 0
