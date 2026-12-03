#!/usr/bin/env python
from logger.logger import logger
from flattener.patcher.section import create_section
from flattener.patcher.label import create_data_label
from flattener.cpu.entry_dispatcher import create_entry_dispatcher
from flattener.handlers.handlers import create_handlers
from flattener.patcher.patcher import patch_binary
from flattener.utils.utils import va

############################################################################
# fixed .bss   size=0x1e0  rawsize=0x0; use rawsize instead of size.
from miasm.loader.pe import Shdr
def get_data_fixed(self):
    parent = self.parent_head
    data = parent.img_rva[self.addr:self.addr + self.rawsize]
    return data
Shdr.data = property(get_data_fixed, Shdr.data.fset)
############################################################################

def flatten(vm):
    flatten_s = {"flatten_size": 0x10000,
                 "source_size": 0x4000}

    logger.info("Creating sections")
    flatten_section, source_section = create_section(vm, flatten_s)
    flatten_s["flatten_section"] = flatten_section
    flatten_s["flatten_source"] = source_section

    logger.info("Creating data labels")
    flatten_s["base_jump_address"] = va(vm, source_section.addr) + 0x0
    flatten_s["ind_address"] = va(vm, source_section.addr) + 0x8
    flatten_s["address_address"] = va(vm, source_section.addr) + 0x10
    flatten_s["jump_table_address"] = va(vm, source_section.addr) + 0x18
    create_data_label(vm, flatten_s)

    logger.info("Creating entry point block")
    flatten_s["flatten_entry_address"] = va(vm, flatten_section.addr) + 0x0
    flatten_s["get_pc_thunk_address"] = va(vm, flatten_section.addr) + 0x1b
    flatten_s["dispatcher_address"] = va(vm, flatten_section.addr) + 0x26
    flatten_s["handlers_address"] = va(vm, flatten_section.addr) + 0x1000
    entry_point_block, get_pc_thunk_block, dispatcher_block = create_entry_dispatcher(vm, flatten_s)
    flatten_s["entry_point_block"] = entry_point_block
    flatten_s["get_pc_thunk_block"] = get_pc_thunk_block
    flatten_s["dispatcher_block"] = dispatcher_block

    logger.info("Creating handlers blocks")
    handler_blocks = create_handlers(vm, flatten_s)
    flatten_s["handler_blocks"] = handler_blocks

    logger.info("Patching binary")
    patch_binary(vm, flatten_s)
