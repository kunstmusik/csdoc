import re
import os
from typing import List, Set
from .tsparse import UdoType, generate_tree, find_doc_entries, DocEntryType
from .docblock import parse_docblock
from ..models import DocEntry, UDOEntry, InstrumentEntry, StructEntry


class CsoundParser:
    def __init__(self):
        self.entries: List[DocEntry] = []
        self.visited_files: Set[str] = set()

    def parse_project(self, root_file: str) -> List[DocEntry]:
        """
        Parses a Csound project starting from a root file (e.g. .csd or .orc).
        """
        self.entries = []
        self.visited_files = set()

        abs_path = os.path.abspath(root_file)
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"File not found: {root_file}")

        self._parse_file(abs_path)
        return self.entries

    def _parse_file(self, file_path: str):
        file_path = os.path.realpath(file_path)
        if file_path in self.visited_files:
            return

        self.visited_files.add(file_path)

        tree = generate_tree(path_to_file=file_path)
        entries, included_iter = find_doc_entries(tree=tree)

        for inc_path in included_iter:
            current_dir = os.path.dirname(file_path)
            full_inc_path = os.path.join(current_dir, inc_path)
            self._parse_file(os.path.abspath(full_inc_path))

        for entry in entries:
            name = entry.get_entry_name()
            raw_block = entry.get_doc_block()
            doc_entry = None
            if name is not None and raw_block is not None:
                desc, params, returns = parse_docblock(raw_block)
                line_number = entry.get_position().row + 1
                match entry.entry_type:
                    case DocEntryType.INSTR:
                        doc_entry = InstrumentEntry(
                            name=name, # name field in DocEntry
                            id=name,
                            description=desc,
                            params=params,
                            returns=returns,
                            line_number=line_number,
                            file_path=file_path,
                            raw_docblock=raw_block
                        )
                    case DocEntryType.UDO:
                        uargs = entry.get_udo_args()
                        if uargs is not None:
                            ins_arg = uargs.get_inputs()
                            ins = ""
                            if ins_arg is not None:
                                ins = ins_arg
                                if uargs.udo_type == UdoType.NEW_STYLE:
                                    ins = "".join([arg[1] for arg in ins_arg])
                            outs = uargs.get_outputs()
                            outs = outs if outs is not None else ""
                            doc_entry = UDOEntry(
                                name=name,
                                description=desc,
                                params=params,
                                returns=returns,
                                inputs=ins,
                                outputs=outs,
                                line_number=line_number,
                                file_path=file_path,
                                raw_docblock=raw_block
                            )
                    case DocEntryType.STRUCT:
                        doc_entry = StructEntry(
                            name=name,
                            description=desc,
                            params=params,
                            returns=returns,
                            line_number=line_number,
                            file_path=file_path,
                            raw_docblock=raw_block
                        )

            if doc_entry is not None:
                self.entries.append(doc_entry)
