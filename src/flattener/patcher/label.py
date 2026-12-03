#!/usr/bin/env python
from logger.logger import logger
from flattener.utils.create_instructions import *
from pwn import p64

def create_data_label(vm, flatten_s):
    base_jump_address = flatten_s["base_jump_address"]
    ind_address = flatten_s["ind_address"]
    address_address = flatten_s["address_address"]
    jump_table_address = flatten_s["jump_table_address"]

    labels = [("base_jump", base_jump_address), ("ind", ind_address),
              ("address", address_address), ("jump_table", jump_table_address)]
    for name, address in labels:
        loc_key = vm.loc_db.add_location(name)
        vm.loc_db.set_location_offset(loc_key, address)
        logger.debug(f"Setted {name} at {hex(address)}")

def set_data_label(vm, flatten_s):
    base_jump_address = flatten_s["base_jump_address"]
    ind_address = flatten_s["ind_address"]
    address_address = flatten_s["address_address"]
    jump_table_address = flatten_s["jump_table_address"]

    jump_table = []
    pc_thunk_address = vm.loc_db.get_location_offset(vm.loc_db.get_or_create_name_location("get_pc_thunk"))
    for loc_key in vm.loc_db.loc_keys:
        names = list(vm.loc_db.get_location_names(loc_key))
        if len(names) != 1 or not names[0].startswith("handler_"):
            continue
        _, ind = names[0].split("_")
        offset = vm.loc_db.get_location_offset(loc_key) - pc_thunk_address
        jump_table.append((int(ind), offset))

    vm.pe.virt.set(base_jump_address, p64(0))
    vm.pe.virt.set(ind_address, p64(0))
    vm.pe.virt.set(address_address, p64(0))
    for ind, address in jump_table:
        vm.pe.virt.set(jump_table_address + ind*8, p64(address))
