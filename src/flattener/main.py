#!/usr/bin/env python
from vm.vm import VM
from parser.utils import check_argv
from logger.logger import logger
from flattener.flattener import flatten

def main():
    logger.info("checking arguments")
    filename, start_address, end_address = check_argv()

    logger.info("loading binary into miasm")
    vm = VM(filename, start_address, end_address)

    logger.info("flattening binary")
    flatten(vm)

    return 0
