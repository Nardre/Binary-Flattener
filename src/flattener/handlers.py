#!/usr/bin/env p__jmp_handler_blockython
from miasm.core.asmblock import AsmBlock, AsmConstraint

from collections import deque
from logger.logger import logger
from miasm.expression.expression import ExprId, ExprInt, ExprMem, ExprLoc
from miasm.expression.simplifications import expr_simp
from flattener.create_instructions import *
from flattener.utils import clone_instr, mex_ind
from parser.utils import contains_rip

##########################################################
#                 breakflows fonctions                  #
##########################################################

def __jmp_handler_block(vm, bfs):
    instr = bfs["instr"]
    target_loc_key = instr.args[0].loc_key
    loc_indices = bfs["loc_indices"]
    act_ind, _ = mex_ind(bfs)
    target_ind = loc_indices[target_loc_key]

    loc = vm.loc_db.get_or_create_name_location(f"handler_{act_ind}")
    vm.loc_db.set_location_offset(loc, bfs["base_address"] + 0x30 * act_ind)

    mov  = create_mov_label_imm(vm, f"ind - _", target_ind)
    jmp  = cached_fromstring(vm, "JMP dispatcher")

    handler_block = AsmBlock(vm.loc_db, loc)
    handler_block.lines = [mov, jmp]
    return handler_block

def __jcc_handler_block(vm, bfs):
    instr = bfs["instr"]
    mnemo = instr.name[1:]
    act_ind, _ = mex_ind(bfs)
    block = bfs["block"]
    loc_indices = bfs["loc_indices"]

    next_ind = loc_indices[block.get_next()]
    jmp_ind = loc_indices[[c.loc_key for c in bfs["block"].bto if c.c_t == AsmConstraint.c_to][0]]

    loc = vm.loc_db.get_or_create_name_location(f"handler_{act_ind}")
    vm.loc_db.set_location_offset(loc, bfs["base_address"] + 0x30 * act_ind)

    push_rax = create_push_reg(vm, "RAX")
    push_rbx = create_push_reg(vm, "RBX")
    mov_rax = create_mov_reg_imm(vm, "RAX", next_ind)
    mov_rbx = create_mov_reg_imm(vm, "RBX", jmp_ind)
    cmov = create_cmov(vm, mnemo, "RAX", "RBX")
    pop_rbx = create_pop_reg(vm, "RBX")
    pop_rax = create_pop_reg(vm, "RAX")
    mov  = create_mov_label_reg(vm, f"ind - _", "RAX")
    jmp  = cached_fromstring(vm, "JMP dispatcher")

    handler_block = AsmBlock(vm.loc_db, loc)
    handler_block.lines = [push_rax, push_rbx, mov_rax, mov_rbx, cmov, pop_rbx, pop_rax, mov, jmp]
    return handler_block

def __ret_handler_block(vm, bfs):
    act_ind, _ = mex_ind(bfs)
    loc = vm.loc_db.get_or_create_name_location(f"handler_{act_ind}")
    vm.loc_db.set_location_offset(loc, bfs["base_address"] + 0x30 * act_ind)

    pop_r10 = create_pop_reg(vm, "R10")
    mov  = create_mov_label_reg(vm, f"ind - _", "R10")
    jmp  = cached_fromstring(vm, "JMP dispatcher")

    handler_block = AsmBlock(vm.loc_db, loc)
    handler_block.lines = [pop_r10, mov, jmp]
    return handler_block

##########################################################
#                   rip fonctions                       #
##########################################################

def __rip_mem_to_loc(vm, instr):
    RIP = ExprId("RIP", 64)
    under = ExprLoc(vm.loc_db.get_or_create_name_location("_"), 64)
    next_ip = ExprInt(instr.offset + instr.l, 64)
    address = [-1]
    def cb(e):
        if e.is_mem() and RIP in e.ptr.get_r():
            ptr = expr_simp(e.ptr.replace_expr({RIP: next_ip}))
            if ptr.is_int():
                address[0] = int(ptr)
                lk = vm.loc_db.get_or_create_offset_location(int(ptr))
                return ExprMem(RIP + ExprLoc(lk, 64) - under, e.size)
        return e
    instr.args = [a.visit(cb) for a in instr.args]
    return instr, address[0]

def __jmp_iat(vm, bfs): # FIXME: push don't work
    instr = bfs["instr"]
    act_ind1, next_ind1 = mex_ind(bfs)
    loc1 = vm.loc_db.get_or_create_name_location(f"handler_{act_ind1}")
    vm.loc_db.set_location_offset(loc1, bfs["base_address"] + 0x30 * act_ind1)

    act_ind2, _ = mex_ind(bfs)
    loc2 = vm.loc_db.get_or_create_name_location(f"handler_{act_ind2}")
    vm.loc_db.set_location_offset(loc2, bfs["base_address"] + 0x30 * act_ind2)

    push_rip = create_push_loc(vm, f"handler_{next_ind1}")
    handler_block1 = AsmBlock(vm.loc_db, loc1)
    handler_block1.lines = [push_rip, instr]

    pop_r10 = create_pop_reg(vm, "R10")
    mov  = create_mov_label_reg(vm, f"ind - _", "R10")
    jmp  = cached_fromstring(vm, "JMP dispatcher")

    handler_block2 = AsmBlock(vm.loc_db, loc2)
    handler_block2.lines = [pop_r10, mov, jmp]
    return [handler_block1, handler_block2]

##########################################################
#                   second fonctions                    #
##########################################################

def _breakflow_handler_block(vm, bfs):
    instr = bfs["instr"]
    name = instr.name

    if name == "RET":
        return __ret_handler_block(vm, bfs)

    elif name == "JMP":
        return __jmp_handler_block(vm, bfs)

    elif name in ['JZ', 'JE', 'JNZ', 'JNE', 'JS', 'JNS', 'JO', 'JNO', 'JP', 'JPE',
                        'JNP', 'JPO', 'JC', 'JB', 'JNAE', 'JNC', 'JAE', 'JNB', 'JA', 'JNBE',
                        'JBE', 'JNA', 'JL', 'JNGE', 'JGE', 'JNL', 'JLE', 'HNG', 'JG', 'JNLE']:
        return __jcc_handler_block(vm, bfs)

    elif name in ['JCXZ', 'JECXZ', 'JRCXZ']:
        logger.error(f"reg breakflow instruction: {instr}") # TODO
        return None

    elif name in ['LOOP', 'LOOPE', 'LOOPZ', 'LOOPNE', 'LOOPNZ']:
        logger.error(f"Loop breakflow instruction: {instr}") # TODO
        return None

    logger.error(f"unknown breakflow instruction: {instr}")
    return None

def _rip_handler_block(vm, bfs):
    instr = bfs["instr"]
    instr, rip_address = __rip_mem_to_loc(vm, instr)
    bfs["instr"] = instr
    bfs["rip_address"] = rip_address

    if instr.name == "JMP" and rip_address in vm.imports:
        handler_block = __jmp_iat(vm, bfs)
    else:
        handler_block = _classic_handler_block(vm, bfs)
    return handler_block

def _subcall_handler_block(vm, bfs):
    loc_indices = bfs["loc_indices"]
    block = bfs["block"]
    act_ind, _ = mex_ind(bfs)

    next_ind = loc_indices[block.get_next()]
    call_ind = loc_indices[[c.loc_key for c in bfs["block"].bto if c.c_t == AsmConstraint.c_to][0]]

    loc = vm.loc_db.get_or_create_name_location(f"handler_{act_ind}")
    vm.loc_db.set_location_offset(loc, bfs["base_address"] + 0x30 * act_ind)

    push_next = create_push_imm(vm, next_ind)
    mov  = create_mov_label_imm(vm, f"ind - _", call_ind)
    jmp  = cached_fromstring(vm, "JMP dispatcher")

    handler_block = AsmBlock(vm.loc_db, loc)
    handler_block.lines = [push_next, mov, jmp]
    return handler_block

def _classic_handler_block(vm, bfs):
    act_ind, next_ind = mex_ind(bfs)
    base_address = bfs["base_address"]

    loc = vm.loc_db.get_or_create_name_location(f"handler_{act_ind}")
    vm.loc_db.set_location_offset(loc, base_address + 0x30 * act_ind)

    orig = clone_instr(bfs["instr"])
    mov  = create_mov_label_imm(vm, f"ind - _", next_ind)
    jmp  = cached_fromstring(vm, "JMP dispatcher")

    handler_block = AsmBlock(vm.loc_db, loc)
    handler_block.lines = [orig, mov, jmp]
    return handler_block

##########################################################
#                     main fonctions                    #
##########################################################

def _get_loc_indices(vm):
    if vm.start_address not in vm.asmcfgs:
          vm.asmcfgs[vm.start_address] = vm.mdis.dis_multiblock(vm.start_address)
    asmcfg = vm.asmcfgs[vm.start_address]

    # init bfs
    loc_indices = {}
    mex_indices = set()
    q = deque()
    q.append(vm.loc_db.get_offset_location(vm.start_address))
    ind = 0

    while q:
        # check node
        loc_key = q.popleft()
        if loc_key is None or loc_key in loc_indices:
            continue
        loc_indices[loc_key] = ind
        mex_indices.add(ind)

        # add neighboors
        block = asmcfg.loc_key_to_block(loc_key)
        q.extendleft([c.loc_key for c in block.bto if c.c_t == AsmConstraint.c_to])
        q.appendleft(block.get_next())
        ind += len(block.lines)
    return loc_indices, mex_indices

def create_handlers(vm, flatten_s):
    handlers_address = flatten_s["handlers_address"]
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
    loc_indices, mex_indices = _get_loc_indices(vm)
    bfs["loc_indices"] = loc_indices
    bfs["mex_indices"] = mex_indices
    bfs["base_address"] = handlers_address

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
            # logger.debug(f"{hex(instr.offset)}: {instr}")
            bfs["instr"] = instr
            if contains_rip(instr):
                handler_block = _rip_handler_block(vm, bfs)
            elif instr.is_subcall():
                handler_block = _subcall_handler_block(vm, bfs)
            elif (instr.breakflow()):
                handler_block = _breakflow_handler_block(vm, bfs)
            else:
                handler_block = _classic_handler_block(vm, bfs)

            if handler_block is not None and type(handler_block) == type([]):
                handler_blocks.extend(handler_block)
            else:
                handler_blocks.append(handler_block)
            bfs["is_target"] = False
    return handler_blocks
