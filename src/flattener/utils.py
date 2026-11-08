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

def mex_ind(bfs):
    is_target = bfs["is_target"]
    loc_indices = bfs["loc_indices"]
    mex_indices = bfs["mex_indices"]
    loc_key = bfs["loc_key"]
    ind = bfs["ind"]

    if is_target and loc_key in loc_indices:
        act_ind = loc_indices[loc_key]
        bfs["is_target"] = False
    else:
        act_ind = ind

    mex_indices.add(act_ind)
    while ind in mex_indices:
        ind += 1
    next_ind = ind
    bfs["ind"] = next_ind

    return act_ind, next_ind
