from miasm.core.asmblock import AsmCFG, asm_resolve_final, AsmConstraint
from logger.logger import logger
from flattener.create_instructions import *
from flattener.label import set_data_label
from pwn import *
# from miasm.core.asmblock import AsmBlock

def patch_start_address(vm, flatten_s):
    asmcfg = vm.asmcfgs[vm.start_address]
    start_loc_key = vm.loc_db.get_offset_location(vm.start_address)
    start_block = asmcfg.loc_key_to_block(start_loc_key)
    flatten_entry_loc = vm.loc_db.get_or_create_name_location("flatten_entry")

    jmp = create_jmp_loc(vm, "flatten_entry")
    start_block.lines = [jmp]
    start_block.bto = {AsmConstraint(flatten_entry_loc, AsmConstraint.c_to)}

    for succ in list(asmcfg.successors(start_block.loc_key)):
        asmcfg.del_edge(start_block.loc_key, succ)
    asmcfg.add_edge(start_block.loc_key, flatten_entry_loc, AsmConstraint.c_to)
    return start_block

from itertools import groupby

def _covered(cfg, skip=None):
    return {
        a
        for block in cfg.blocks
        for instr in block.lines
        if instr.offset != skip
        for a in range(instr.offset, instr.offset + instr.l)
    }


def remove_instructions(vm, flatten_s, pattern=b"4441"):
    mdis, start = vm.mdis, vm.start_address
    entry = vm.cont.entry_point
    (asmcfg,) = vm.asmcfgs.values()

    mdis.dont_dis.append(start)
    P = _covered(mdis.dis_multiblock(entry))
    S = _covered(asmcfg, skip=start)

    safe = S - P

    for _, run in groupby(enumerate(sorted(safe)), key=lambda t: t[1] - t[0]):
        addrs = [a for _, a in run]
        data = bytes(pattern[a % len(pattern)] for a in addrs)
        vm.pe.virt.set(addrs[0], data)

    return safe

def patch_binary(vm, flatten_s):
    entry_point_block = flatten_s["entry_point_block"]
    get_pc_thunk_block = flatten_s["get_pc_thunk_block"]
    dispatcher_block = flatten_s["dispatcher_block"]
    handler_blocks = flatten_s["handler_blocks"]



    start_block = patch_start_address(vm, flatten_s)
    # logger.debug(vm.loc_db)
    asmcfg = AsmCFG(vm.loc_db)
    for block in [start_block, entry_point_block, get_pc_thunk_block, dispatcher_block] + handler_blocks:
        asmcfg.add_block(block)
        # logger.debug(block)

    patches = asm_resolve_final(vm.machine.mn, asmcfg)
    for addr, raw in patches.items():
        vm.pe.virt.set(addr, raw)

    set_data_label(vm, flatten_s)
    remove_instructions(vm, flatten_s, open("src/flattener/fuckllm.txt", "rb").read())

    # vm.pe.Opthdr.AddressOfEntryPoint = vm.loc_db.get_name_offset("flatten_entry") - vm.pe.NThdr.ImageBase
    open("out.exe", "wb").write(bytes(vm.pe))
