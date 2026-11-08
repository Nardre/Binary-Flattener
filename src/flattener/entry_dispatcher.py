#!/usr/bin/env python
from miasm.core.parse_asm import parse_txt
from flattener.create_instructions import *

def create_entry_dispatcher(vm, flatten_s):
    flatten_entry_address = flatten_s["flatten_entry_address"]
    dispatcher_address = flatten_s["dispatcher_address"]

    entry_point_code = """flatten_entry:
                              MOV QWORD PTR [RIP + ind - _], 0
                              MOV QWORD PTR [RIP + address - _], 0
                              JMP dispatcher

                          dispatcher:
                              PUSH RAX
                              PUSH RCX
                              PUSH RSI
                              LEA RAX, QWORD PTR [RIP + jump_table - _]
                              MOV RCX, QWORD PTR [RIP + ind - _]
                              MOV RSI, QWORD PTR [RAX + RCX * 8]
                              MOV QWORD PTR [RIP + address - _], RSI
                              POP RSI
                              POP RCX
                              POP RAX
                              JMP QWORD PTR [RIP + address - _]"""

    loc_flatten_entry = vm.loc_db.get_or_create_name_location("flatten_entry")
    vm.loc_db.set_location_offset(loc_flatten_entry, flatten_entry_address)
    loc_dispatcher = vm.loc_db.get_or_create_name_location("dispatcher")
    vm.loc_db.set_location_offset(loc_dispatcher, dispatcher_address)

    asmcfg = parse_txt(vm.machine.mn, 64, entry_point_code, vm.loc_db)
    return list(asmcfg.blocks)
