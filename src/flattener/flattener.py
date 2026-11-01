#!/usr/bin/env python
from miasm.core.asmblock import AsmBlock, AsmConstraint
from miasm.expression.expression import ExprInt
import copy
from collections import deque
from logger.logger import logger

def create_block(vm, code, label=None, location_offset=None):
    loc = vm.loc_db.get_or_create_name_location(label) if label else vm.loc_db.add_location()
    if location_offset is not None:
        vm.loc_db.set_location_offset(loc, location_offset)
    lines = [vm.machine.mn.fromstring(line.strip(), vm.loc_db, 64) for line in code.split("\n")]
    block = AsmBlock(vm.loc_db, loc)
    block.lines = lines
    return block

def _create_entry_point(vm, address):
    entry_point_code = """MOV QWORD PTR [ind], 0
                          MOV QWORD PTR [address], 0"""
    main_block = create_block(vm, entry_point_code, label="entry_point", location_offset=address)
    return main_block

def _create_dispatcher(vm, address):
    dispatcher_code = """PUSH RAX
                         PUSH RCX
                         PUSH RSI
                         LEA RAX, QWORD PTR [jump_table]
                         MOV RCX, QWORD PTR [ind]
                         MOV RSI, QWORD PTR [RAX + RCX * 8]
                         MOV QWORD PTR [address], RSI
                         POP RSI
                         POP RCX
                         POP RAX
                         JMP QWORD PTR [address]"""
    dispatcher_block = create_block(vm, dispatcher_code, label="dispatcher", location_offset=address)
    return dispatcher_block

def _clone_instr(template):
    new_instr = copy.copy(template)
    new_instr.args = list(template.args)
    return new_instr

def _clone_mov_imm(template, new_val):
    new_instr = _clone_instr(template)
    imm_size = template.args[1].size
    new_instr.args[1] = ExprInt(new_val, imm_size)
    return new_instr

def _create_handlers(vm, address):
    if vm.start_address not in vm.asmcfgs:
          vm.asmcfgs[vm.start_address] = vm.mdis.dis_multiblock(vm.start_address)
    asmcfg = vm.asmcfgs[vm.start_address]
    handler_blocks = []

    q = deque()
    q.append(vm.loc_db.get_offset_location(vm.start_address))
    visited = set()
    ind = 0

    mov_template = vm.machine.mn.fromstring(f"MOV QWORD PTR [ind], 0", vm.loc_db, 64)
    jmp_template = vm.machine.mn.fromstring("JMP dispatcher", vm.loc_db, 64)

    while q:
        loc_key = q.popleft()
        if loc_key is None or loc_key in visited:
            continue
        visited.add(loc_key)
        block = asmcfg.loc_key_to_block(loc_key)
        q.extendleft([c.loc_key for c in block.bto if c.c_t == AsmConstraint.c_to])
        q.appendleft(block.get_next())

        for instr in block.lines:
            """
            if (instr.breakflow()):
                print(f"breakflow {instr}")
            if instr.is_subcall():
                print(f"subcall {instr}")
            """
            orig = _clone_instr(instr)
            mov  = _clone_mov_imm(mov_template, ind + 1)
            jmp  = _clone_instr(jmp_template)

            loc = vm.loc_db.get_or_create_name_location(f"handler_{ind}")
            vm.loc_db.set_location_offset(loc, address + 0x10 * ind)

            handler_block = AsmBlock(vm.loc_db, loc)
            handler_block.lines = [orig, mov, jmp]
            handler_blocks.append(handler_block)

            ind += 1
            handler_blocks.append(handler_block)

    return handler_blocks

def flatten(vm, address):
    logger.info("Creating entry point block")
    entry_point_block = _create_entry_point(vm, address)

    logger.info("Creating dispatch block")
    dispatcher_block = _create_dispatcher(vm, address+0x20)

    logger.info("Creating handlers blocks")
    handler_blocks = _create_handlers(vm, address+0x1000)

    print(entry_point_block)
    print(dispatcher_block)

    for handler_block in handler_blocks:
        print(handler_block)

    patches = {}

    """
    asmcfg = AsmCFG(vm.loc_db)
    for block in [entry_point_block, dispatcher_block] + handler_blocks:
        asmcfg.add_block(block)
    patches = asm_resolve_final(vm.machine.mn, asmcfg)

    # flattener_1_addr = vm.loc_db.get_location_offset(flattener_1_loc)
    # jump_table_addr  = vm.loc_db.get_location_offset(jump_table_loc)
    # patches[jump_table_addr] = struct.pack("<Q", flattener_1_addr)
    """

    return patches
