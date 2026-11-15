from miasm.core.asmblock import AsmCFG, asm_resolve_final
from logger.logger import logger
from flattener.create_instructions import *
from flattener.label import set_data_label

def patch_binary(vm, flatten_s):
    entry_point_block = flatten_s["entry_point_block"]
    dispatcher_block = flatten_s["dispatcher_block"]
    handler_blocks = flatten_s["handler_blocks"]

    logger.debug(vm.loc_db)

    asmcfg = AsmCFG(vm.loc_db)
    for block in [entry_point_block, dispatcher_block] + handler_blocks:
        asmcfg.add_block(block)
        logger.debug(block)

    patches = asm_resolve_final(vm.machine.mn, asmcfg)
    for addr, raw in patches.items():
        vm.pe.virt.set(addr, raw)

    set_data_label(vm, flatten_s)

    vm.pe.Opthdr.AddressOfEntryPoint = vm.loc_db.get_name_offset("flatten_entry") - vm.pe.NThdr.ImageBase
    open("out.exe", "wb").write(bytes(vm.pe))
