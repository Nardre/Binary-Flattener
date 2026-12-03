#!/usr/bin/env python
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

def clone_and_set(template, patches):
    new_instr = clone_instr(template)
    for index, new_expr in patches.items():
        new_instr.args[index] = new_expr
    return new_instr

def va(vm, rva):
    return vm.pe.NThdr.ImageBase + rva

def _calc_mex(s):
    m = 0
    while m in s:
        m += 1
    return m

def mex_ind(bfs):
    is_leader = bfs["is_leader"]
    is_terminator = bfs["is_terminator"]

    loc_indices = bfs["loc_indices"]
    mex_indices = bfs["mex_indices"]
    loc_key = bfs["loc_key"]
    loc_next = bfs["block"].get_next()
    ind = bfs["ind"]
    mex = _calc_mex(mex_indices)

    if is_leader and is_terminator:
        act_ind = loc_indices[loc_key]
        next_ind = loc_indices[loc_next] if loc_next is not None else mex
    elif is_leader:
        act_ind = loc_indices[loc_key]
        next_ind = mex
    elif is_terminator and loc_next is not None:
        act_ind = ind
        next_ind = loc_indices[loc_next] if loc_next is not None else mex
    else:
        act_ind = ind
        next_ind = mex
        pass
    mex_indices.add(next_ind)
    bfs["ind"] = next_ind
    return act_ind, next_ind
