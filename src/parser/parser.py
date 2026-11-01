#!/usr/bin/env python
from miasm.expression.expression import ExprId, ExprInt
from miasm.expression.simplifications import expr_simp

from logger.logger import logger

def resolve_rip_mem(instr, arg):
    if not arg.is_mem():
        return -1
    rip = ExprId("RIP", 64)
    ptr = expr_simp(arg.ptr.replace_expr({rip: ExprInt(instr.offset + instr.l, 64)}))
    if not ptr.is_int():
        return -1
    return int(ptr)

def str_arg(vm, instr, arg):
    if arg.is_loc():
        loc_address = vm.loc_db.get_location_offset(arg.loc_key)
        return f"{str(arg)} ({hex(loc_address)})"
    elif arg.is_mem():
        target_address = resolve_rip_mem(instr, arg)
        target_import = vm.imports.get(target_address)
        if target_address != -1 and target_import is not None:
            return f"@{arg.size}[{str_arg(vm, instr, arg.ptr)}] ({hex(target_address)} {target_import})"
        if target_address != -1:
            return f"@{arg.size}[{str_arg(vm, instr, arg.ptr)}] ({hex(target_address)})"
        return f"@{arg.size}[{str_arg(vm, instr, arg.ptr)}]"
    elif arg.is_int():
        return f"{hex(arg.arg).upper()}"
    elif arg.is_id():
        if (arg.is_id("RIP")):
            # logger.error("RIP")
            return f"RIP ({hex(instr.offset)})"
        return f"{arg.name}"
    elif arg.is_op():
        if len(arg.args) == 1:
            logger.error(f"arg_is_op: len != 2")
        return f" {arg.op} ".join(list(map(lambda arg: str_arg(vm, instr, arg), arg.args)))
    else:
        logger.error(f"{arg} {type(arg)} is unknown")
        return str(arg)

def print_asmcfgs(vm, address):
    if address not in vm.asmcfgs:
          vm.asmcfgs[address] = vm.mdis.dis_multiblock(address)
    asmcfg = vm.asmcfgs[address]

    for block in asmcfg.blocks:
        logger.debug(f"Block: {block.loc_key} ({hex(vm.loc_db.get_location_offset(block.loc_key))})")
        for instr in block.lines:
            arguments = ", ".join([str_arg(vm, instr, arg) for arg in instr.args])
            logger.debug(f"Instruction : {instr.name} {arguments}")

        for succ_loc in asmcfg.successors(block.loc_key):
            succ_address = hex(vm.loc_db.get_location_offset(succ_loc))
            logger.debug(f"  -> {succ_loc} ({succ_address})")

        logger.debug(f"")

def print_block(vm, block):
    logger.debug(f"Block: {block.loc_key} ({hex(vm.loc_db.get_location_offset(block.loc_key))})")
    for instr in block.lines:
        arguments = ", ".join([str_arg(vm, instr, arg) for arg in instr.args])
        logger.debug(f"Instruction : {instr.name} {arguments}")

    logger.debug(f"")


def dfs(vm, address):
    return

def show_graph(vm, address, output_filename="cfg.dot"):
    if address not in vm.asmcfgs:
        vm.asmcfgs[address] = vm.mdis.dis_multiblock(address)
    asmcfg = vm.asmcfgs[address]

    dot_data = asmcfg.dot()
    with open(output_filename, "w") as f:
        f.write(dot_data)

    print(f"Graphe sauvegardé dans {output_filename}")
    print(f"Pour générer l'image : dot -Tpng {output_filename} -o cfg.png")
