#!/usr/bin/env python
from miasm.expression.expression import ExprInt, ExprId
from miasm.expression.expression import ExprInt

from flattener.utils.utils import cached_fromstring, clone_and_set, clone_instr

def create_mov_label_imm(vm, label, value, mem_size=64, imm_size=32):
    size_kw = {8: "BYTE", 16: "WORD", 32: "DWORD", 64: "QWORD"}[mem_size]
    template = cached_fromstring(vm, f"MOV {size_kw} PTR [RIP + {label}], 0")
    # template = cached_fromstring(vm, f"MOV {size_kw} PTR [RIP + {label} - _], 0")
    imm_expr = ExprInt(value, imm_size)
    return clone_and_set(template, {1: imm_expr})

def create_mov_label_reg(vm, label, reg, mem_size=64, reg_size=64):
    size_kw = {8: "BYTE", 16: "WORD", 32: "DWORD", 64: "QWORD"}[mem_size]
    # template = cached_fromstring(vm, f"MOV {size_kw} PTR [{label}], RAX")
    template = cached_fromstring(vm, f"MOV {size_kw} PTR [RIP + {label}], RAX")
    reg_expr = ExprId(reg, reg_size)
    return clone_and_set(template, {1: reg_expr})

def create_mov_reg_imm(vm, reg, value, reg_size=64, imm_size=64):
    template = cached_fromstring(vm, f"MOV RAX, 0")
    imm_expr = ExprInt(value, imm_size)
    reg_expr = ExprId(reg, reg_size)
    return clone_and_set(template, {0: reg_expr, 1: imm_expr})

def create_cmov(vm, mnemo, dst_reg, src_reg, reg_size=64):
    template = cached_fromstring(vm, f"CMOV{mnemo} RAX, RBX")
    dst_expr = ExprId(dst_reg, reg_size)
    src_expr = ExprId(src_reg, reg_size)
    return clone_and_set(template, {0: dst_expr, 1: src_expr})

def create_push_reg(vm, reg, reg_size=64):
    template = cached_fromstring(vm, "PUSH RAX")
    reg_expr = ExprId(reg, reg_size)
    return clone_and_set(template, {0: reg_expr})

def create_jmp_loc(vm, loc):
    # template = cached_fromstring(vm, f"JMP QWORD PTR [RIP + {loc} - _]")
    template = cached_fromstring(vm, f"JMP {loc}")
    return clone_instr(template)

def create_push_loc(vm, loc):
    template = cached_fromstring(vm, f"PUSH QWORD PTR [RIP + {loc} - _]")
    return clone_instr(template)

def create_push_imm(vm, value, imm_size=64):
    template = cached_fromstring(vm, "PUSH 0")
    imm_expr = ExprInt(value, imm_size)
    return clone_and_set(template, {0: imm_expr})

def create_pop_reg(vm, reg, reg_size=64):
    template = cached_fromstring(vm, "POP RAX")
    reg_expr = ExprId(reg, reg_size)
    return clone_and_set(template, {0: reg_expr})

def create_lea_reg_loc(vm, reg, loc, reg_size=64):
    template = cached_fromstring(vm, f"LEA RAX, QWORD PTR [RIP + {loc} - _]")
    reg_expr = ExprId(reg, reg_size)
    return clone_and_set(template, {0: reg_expr})
