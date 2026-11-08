#!/usr/bin/env python
from vm.vm import VM
from parser.utils import check_argv, print_sections
from logger.logger import logger

def main():
    logger.info("checking arguments")
    filename, start_address, end_address = check_argv()

    logger.info("loading binary into miasm")
    vm = VM(filename, start_address, end_address)

    vm.print_vm()

    print_sections(vm.cont)
    return 0
