#!/usr/bin/env python
from miasm.core.asmblock import AsmBlock
from miasm.expression.expression import ExprInt, ExprMem, ExprId

from miasm.expression.expression import ExprInt, ExprMem
import copy
from functools import lru_cache

@lru_cache()
def _cached_fromstring(vm, code):
    return vm.machine.mn.fromstring(code, vm.loc_db, 64)

def clone_instr(template):
    new_instr = copy.copy(template)
    new_instr.args = list(template.args)
    return new_instr

def cached_fromstring(vm, code):
    instr = _cached_fromstring(vm, code)
    return clone_instr(instr)

def create_block(vm, code, label=None, location_offset=None):
    loc = vm.loc_db.get_or_create_name_location(label) if label else vm.loc_db.add_location()
    if location_offset is not None:
        vm.loc_db.set_location_offset(loc, location_offset)
    lines = [vm.machine.mn.fromstring(line.strip(), vm.loc_db, 64) for line in code.split("\n")]
    block = AsmBlock(vm.loc_db, loc)
    block.lines = lines
    return block

def _clone_and_set(template, patches):
    new_instr = clone_instr(template)
    for index, new_expr in patches.items():
        new_instr.args[index] = new_expr
    return new_instr

def create_mov_label_imm(vm, label, value, mem_size=64, imm_size=32):
    size_kw = {8: "BYTE", 16: "WORD", 32: "DWORD", 64: "QWORD"}[mem_size]
    template = cached_fromstring(vm, f"MOV {size_kw} PTR [{label}], 0")
    imm_expr = ExprInt(value, imm_size)
    return _clone_and_set(template, {1: imm_expr})

def create_mov_label_reg(vm, label, reg, mem_size=64, reg_size=64):
    size_kw = {8: "BYTE", 16: "WORD", 32: "DWORD", 64: "QWORD"}[mem_size]
    template = cached_fromstring(vm, f"MOV {size_kw} PTR [{label}], RAX")
    reg_expr = ExprId(reg, reg_size)
    return _clone_and_set(template, {1: reg_expr})

def create_mov_reg_imm(vm, reg, value, reg_size=64, imm_size=64):
    template = cached_fromstring(vm, f"MOV RAX, 0")
    imm_expr = ExprInt(value, imm_size)
    reg_expr = ExprId(reg, reg_size)
    return _clone_and_set(template, {0: reg_expr, 1: imm_expr})

def create_cmov(vm, mnemo, dst_reg, src_reg, reg_size=64):
    template = cached_fromstring(vm, f"CMOV{mnemo} RAX, RBX")
    dst_expr = ExprId(dst_reg, reg_size)
    src_expr = ExprId(src_reg, reg_size)
    return _clone_and_set(template, {0: dst_expr, 1: src_expr})

def create_push_reg(vm, reg, reg_size=64):
    template = cached_fromstring(vm, "PUSH RAX")
    reg_expr = ExprId(reg, reg_size)
    return _clone_and_set(template, {0: reg_expr})

def create_pop_reg(vm, reg, reg_size=64):
    template = cached_fromstring(vm, "POP RAX")
    reg_expr = ExprId(reg, reg_size)
    return _clone_and_set(template, {0: reg_expr})
