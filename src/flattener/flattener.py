#!/usr/bin/env python
from miasm.core.asmblock import AsmBlock, AsmConstraint
from miasm.core.locationdb import ExprLoc
from miasm.expression.expression import ExprInt, ExprMem, ExprId

from collections import deque
from logger.logger import logger
from flattener.utils import *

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

def __classic_handler_block(vm, bfs):
    ind = bfs["ind"]
    loc_indices = bfs["loc_indices"]
    loc_key = bfs["loc_key"]
    base_address = bfs["base_address"]
    is_target = bfs["is_target"]

    orig = clone_instr(bfs["instr"])
    mov  = create_mov_label_imm(vm, "ind", ind+1)
    jmp  = cached_fromstring(vm, "JMP dispatcher")

    if is_target and loc_key in loc_indices:
        ind = loc_indices[loc_key]
    bfs["ind"] += 1

    loc = vm.loc_db.get_or_create_name_location(f"handler_{ind}")
    vm.loc_db.set_location_offset(loc, base_address + 0x10 * ind)

    handler_block = AsmBlock(vm.loc_db, loc)
    handler_block.lines = [orig, mov, jmp]
    return handler_block

def ___jmp_handler_block(vm, bfs):
    target_loc_key = bfs["instr"].args[0].loc_key
    loc_indices = bfs["loc_indices"]
    ind = bfs["ind"]

    if target_loc_key not in loc_indices:
        logger.error(f"Unknown target_loc_key: {target_loc_key}")
    target_ind = loc_indices[target_loc_key]

    mov  = create_mov_label_imm(vm, "ind", target_ind)
    jmp  = cached_fromstring(vm, "JMP dispatcher")

    loc = vm.loc_db.get_or_create_name_location(f"handler_{ind}")
    vm.loc_db.set_location_offset(loc, bfs["base_address"] + 0x10 * ind)
    bfs["ind"] += 1

    handler_block = AsmBlock(vm.loc_db, loc)
    handler_block.lines = [mov, jmp]
    return handler_block

def ___jcc_handler_block(vm, bfs):
    instr = bfs["instr"]
    mnemo = instr.name[1:]
    ind = bfs["ind"]
    block = bfs["block"]
    loc_indices = bfs["loc_indices"]

    next_ind = loc_indices[block.get_next()]
    jmp_ind = loc_indices[[c.loc_key for c in bfs["block"].bto if c.c_t == AsmConstraint.c_to][0]]

    push_rax = create_push_reg(vm, "RAX")
    push_rbx = create_push_reg(vm, "RBX")
    mov_rax = create_mov_reg_imm(vm, "RAX", next_ind)
    mov_rbx = create_mov_reg_imm(vm, "RBX", jmp_ind)
    cmov = create_cmov(vm, mnemo, "RAX", "RBX")
    pop_rbx = create_pop_reg(vm, "RBX")
    pop_rax = create_pop_reg(vm, "RAX")
    mov  = create_mov_label_reg(vm, "ind", "RAX")
    jmp  = cached_fromstring(vm, "JMP dispatcher")

    loc = vm.loc_db.get_or_create_name_location(f"handler_{ind}")
    vm.loc_db.set_location_offset(loc, bfs["base_address"] + 0x10 * ind)
    bfs["ind"] += 1

    handler_block = AsmBlock(vm.loc_db, loc)
    handler_block.lines = [push_rax, push_rbx, mov_rax, mov_rbx, cmov, pop_rbx, pop_rax, mov, jmp]
    print(handler_block)
    input()
    return handler_block

def __breakflow_handler_block(vm, bfs):
    instr = bfs["instr"]
    name = instr.name

    if name == "RET":
        print("RET") # TODO

    elif name == "JMP":
        return ___jmp_handler_block(vm, bfs)

    elif name in ['JZ', 'JE', 'JNZ', 'JNE', 'JS', 'JNS', 'JO', 'JNO', 'JP', 'JPE',
                        'JNP', 'JPO', 'JC', 'JB', 'JNAE', 'JNC', 'JAE', 'JNB', 'JA', 'JNBE',
                        'JBE', 'JNA', 'JL', 'JNGE', 'JGE', 'JNL', 'JLE', 'HNG', 'JG', 'JNLE']:
        return ___jcc_handler_block(vm, bfs)

    elif name in ['JCXZ', 'JECXZ', 'JRCXZ']:
        logger.error(f"reg breakflow instruction: {instr}") # TODO

    elif name in ['LOOP', 'LOOPE', 'LOOPZ', 'LOOPNE', 'LOOPNZ']:
        logger.error(f"Loop breakflow instruction: {instr}") # TODO

    else:
        logger.error(f"unknown breakflow instruction: {instr}")
    input()
    return None

def __get_loc_indices(vm):
    if vm.start_address not in vm.asmcfgs:
          vm.asmcfgs[vm.start_address] = vm.mdis.dis_multiblock(vm.start_address)
    asmcfg = vm.asmcfgs[vm.start_address]

    # init bfs
    loc_indices = {}
    q = deque()
    q.append(vm.loc_db.get_offset_location(vm.start_address))
    ind = 0

    while q:
        # check node
        loc_key = q.popleft()
        if loc_key is None or loc_key in loc_indices:
            continue
        loc_indices[loc_key] = ind

        # add neighboors
        block = asmcfg.loc_key_to_block(loc_key)
        q.extendleft([c.loc_key for c in block.bto if c.c_t == AsmConstraint.c_to])
        q.appendleft(block.get_next())
        ind += len(block.lines)

    return loc_indices

def __contains_rip(instr):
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

def _create_handlers(vm, base_address):
    if vm.start_address not in vm.asmcfgs:
          vm.asmcfgs[vm.start_address] = vm.mdis.dis_multiblock(vm.start_address)
    asmcfg = vm.asmcfgs[vm.start_address]

    # init bfs
    handler_blocks = []
    q = deque()
    q.append(vm.loc_db.get_offset_location(vm.start_address))
    visited = set()

    bfs = {}
    bfs["ind"] = 0
    bfs["loc_indices"] = __get_loc_indices(vm)
    bfs["base_address"] = base_address

    while q:
        # check node
        node = q.popleft()
        if node is None or node in visited:
            continue
        visited.add(node)

        bfs["loc_key"] = node
        bfs["block"] = asmcfg.loc_key_to_block(bfs["loc_key"])

        # add neighboors
        q.extendleft([c.loc_key for c in bfs["block"].bto if c.c_t == AsmConstraint.c_to])
        q.appendleft(bfs["block"].get_next())

        # treat node
        bfs["is_target"] = True
        for instr in bfs["block"].lines:
            logger.debug(f"0x{hex(instr.offset)}: {instr}")
            bfs["instr"] = instr
            if __contains_rip(instr):
                print(f"rip found {instr}")
                handler_block = None
            elif instr.is_subcall():
                print(f"subcall {instr}")
                handler_block = None
            elif (instr.breakflow()):
                print(f"breakflow {instr}")
                handler_block = __breakflow_handler_block(vm, bfs)
            else:
                handler_block = __classic_handler_block(vm, bfs)
            handler_blocks.append(handler_block)
            bfs["is_target"] = False
    return handler_blocks

def flatten(vm, address):
    """
    _MOV_IND_TPL    = vm.machine.mn.fromstring(vm, f"MOV QWORD PTR [ind], 0")
    _JMP_DISP_TPL   = vm.machine.mn.fromstring(vm, "JMP dispatcher")
    _MOV_RAX_TPL    = vm.machine.mn.fromstring(vm, "MOV RAX, 0")
    _MOV_RBX_TPL    = vm.machine.mn.fromstring(vm, "MOV RBX, 0")
    _CMOVZ_TPL      = vm.machine.mn.fromstring(vm, "CMOVZ RAX, RBX")
    """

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
