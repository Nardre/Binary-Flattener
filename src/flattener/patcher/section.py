#!/usr/bin/env python
from logger.logger import logger
from flattener.utils.create_instructions import *

def create_section(vm, flatten_s):
    flatten_size = flatten_s["flatten_size"]
    source_size = flatten_s["source_size"]
    FLAGS_CODE = 0x60000020
    FLAGS_DATA = 0xC0000040
    flatten = vm.pe.SHList.add_section(name=".flatten", data=b"\0" * flatten_size, flags=FLAGS_CODE)
    source = vm.pe.SHList.add_section(name=".source", data=b"\0" * source_size, flags=FLAGS_DATA)
    logger.debug(f"Created .flatten size: {flatten_size} and .source size: {source_size}")
    return flatten, source
