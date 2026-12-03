#!/usr/bin/env python
from miasm.core.parse_asm import parse_txt
from flattener.utils.create_instructions import *

def create_entry_dispatcher(vm, flatten_s):
    flatten_entry_address = flatten_s["flatten_entry_address"]
    get_pc_thunk_address = flatten_s["get_pc_thunk_address"]
    dispatcher_address = flatten_s["dispatcher_address"]

    entry_point_code = """flatten_entry:
                              MOV QWORD PTR [RIP + ind - _], 0
                              MOV QWORD PTR [RIP + address - _], 0
                              CALL get_pc_thunk

                          get_pc_thunk:
                              POP R10
                              MOV QWORD PTR [RIP + base_jump - _], R10
                              JMP dispatcher

                          dispatcher:
                              PUSH RAX
                              PUSH RCX
                              PUSH RSI
                              PUSHFQ
                              LEA RAX, QWORD PTR [RIP + jump_table - _]
                              MOV RCX, QWORD PTR [RIP + ind - _]
                              MOV RSI, QWORD PTR [RAX + RCX * 8]
                              MOV RAX, QWORD PTR [RIP + base_jump - _]
                              ADD RSI, RAX
                              MOV QWORD PTR [RIP + address - _], RSI
                              POPFQ
                              POP RSI
                              POP RCX
                              POP RAX
                              JMP QWORD PTR [RIP + address - _]"""

    loc_flatten_entry = vm.loc_db.get_or_create_name_location("flatten_entry")
    vm.loc_db.set_location_offset(loc_flatten_entry, flatten_entry_address)
    loc_get_pc_thunk = vm.loc_db.get_or_create_name_location("get_pc_thunk")
    vm.loc_db.set_location_offset(loc_get_pc_thunk, get_pc_thunk_address)
    loc_dispatcher = vm.loc_db.get_or_create_name_location("dispatcher")
    vm.loc_db.set_location_offset(loc_dispatcher, dispatcher_address)

    asmcfg = parse_txt(vm.machine.mn, 64, entry_point_code, vm.loc_db)
    list(asmcfg.blocks)[0].bto = {}
    return list(asmcfg.blocks)
