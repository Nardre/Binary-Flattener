#!/usr/bin/env python
from logger.logger import logger
from flattener.utils.create_instructions import *

def align_up(x, align):
    return (x + align - 1) & ~(align - 1)

def _get_section_sizes(vm):
    if vm.start_address not in vm.asmcfgs:
        vm.asmcfgs[vm.start_address] = vm.mdis.dis_multiblock(vm.start_address)

    asmcfg = vm.asmcfgs[vm.start_address]
    n_instr = sum(len(block.lines) for block in asmcfg.blocks)
    n_padded = (n_instr * 11 + 9) // 10

    flatten_size = align_up(0x1000 + n_padded * 0x30, 0x1000)
    source_size = align_up(0x100 + n_padded * 0x8, 0x1000)
    return flatten_size, source_size

def create_section(vm):
    flatten_size, source_size = _get_section_sizes(vm)
    FLAGS_CODE = 0x60000020
    FLAGS_DATA = 0xC0000040
    flatten = vm.pe.SHList.add_section(name=".flatten", data=b"\0" * flatten_size, flags=FLAGS_CODE)
    source = vm.pe.SHList.add_section(name=".source", data=b"\0" * source_size, flags=FLAGS_DATA)
    logger.debug(f"Created .flatten size: {hex(flatten_size)} and .source size: {hex(source_size)}")
    return flatten, source
