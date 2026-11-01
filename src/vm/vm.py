from miasm.core.locationdb import LocationDB
from miasm.analysis.machine import Machine

from parser.file import load_binary
from parser.parser import print_asmcfgs
from parser.import_table import get_import_table, print_imports

class VM:
    def __init__(self, filename, start_address, end_address):
        self.loc_db = LocationDB()
        self.cont = load_binary(filename, self.loc_db)
        self.pe = self.cont.executable
        self.imports = get_import_table(self.cont)
        self.machine = Machine(self.cont.arch)
        self.mdis = self.machine.dis_engine(self.cont.bin_stream, loc_db=self.loc_db) # type: ignore
        self.mdis.follow_call = True
        self.asmcfgs = {}

        self.filename = filename
        self.start_address = start_address if start_address != -1 else self.cont.entry_point
        self.end_address = end_address

    def print_vm(self):
        print_imports(self.imports)
        print_asmcfgs(self, self.start_address)
        return
