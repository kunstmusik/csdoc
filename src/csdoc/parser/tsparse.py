from tree_sitter import Language, Node, Parser, Point, Tree
import tree_sitter_csound
import pathlib
from enum import Enum

PARSER = Parser(Language(tree_sitter_csound.language()))
KIND_TO_FIND = ["struct_definition", "instrument_definition", "udo_definition"]

class StructMember():
    def __init__(self, name: str, type_id: str) -> None:
        self.name = name
        self.type_id = type_id

    def __repr__(self) -> str:
        return f"[MEMBER]: {self.name}\n[TYPE]: {self.type_id}"

class UdoType(Enum):
    OLD_STYLE = 0
    NEW_STYLE = 1

class UdoParams():
    def __init__(self, udo_type: UdoType, udo_node: Node) -> None:
        self.udo_type = udo_type
        self.udo_node = udo_node

    def __repr__(self) -> str:
        return f"[UDO TYPE]: {self.udo_type.name}\n[INPUTS]: {self.get_inputs()}\n[OUTPUTS]: {self.get_outputs()}"

    def get_udo_type(self) -> UdoType:
        return self.udo_type

    def get_inputs(self) -> str | list[tuple[str, str]] | None:
        child = self.udo_node.child_by_field_name("inputs")
        inps = None
        if child is not None:
            match self.udo_type:
                case UdoType.OLD_STYLE:
                    inps = get_content(child)
                case UdoType.NEW_STYLE:
                    inps = []
                    for i in range(child.child_count):
                        c = child.child(i)
                        if c is not None:
                            child_name = c.child_by_field_name("name")
                            child_type = c.child_by_field_name("type")
                            n, t = "", ""
                            if child_name is not None and child_type is not None:
                                n = get_content(child_name)
                                t = get_content(child_type)
                            inps.append((n, t))
        return inps

    def get_outputs(self) -> str | None:
        child = self.udo_node.child_by_field_name("outputs")
        if child is not None:
            outs = get_content(child)
            return outs
        return None


class DocEntryType(Enum):
    INSTR = 0
    UDO = 1
    STRUCT = 2
    UNKNOWN = 3

class ParsedEntry:
    def __init__(self, entry_node: Node, doc_node: Node) -> None:
        self.entry_node = entry_node
        self.doc_node = doc_node
        self.entry_type = self.__get_entry_type()
        self.__udo_mode = None
        self.__udo_node = None

    def __get_entry_type(self):
        match self.entry_node.type:
            case "instrument_definition":
                return DocEntryType.INSTR
            case "struct_definition":
                return DocEntryType.STRUCT
            case "udo_definition":
                return DocEntryType.UDO
            case _:
                return DocEntryType.UNKNOWN

    def get_entry_name(self) -> str | None:
        child = None
        match self.entry_type:
            case DocEntryType.STRUCT:
                child = self.entry_node.child_by_field_name("struct_name")
            case DocEntryType.INSTR:
                child = self.entry_node.child_by_field_name("name")
            case DocEntryType.UDO:
                pchild = self.entry_node.child(0)
                if pchild is not None and pchild.type == "udo_definition_modern":
                    self.__udo_mode = UdoType.NEW_STYLE
                elif pchild is not None and pchild.type == "udo_definition_legacy":
                    self.__udo_mode = UdoType.OLD_STYLE

                if pchild is not None:
                    self.__udo_node = pchild
                    child = pchild.child_by_field_name("name")
            case _:
                return None

        if child is not None:
            return get_content(node=child)
        else:
            return None

    def get_doc_block(self) -> str | None:
        return get_content(node=self.doc_node)

    def get_position(self) -> Point:
        return self.entry_node.start_point

    def get_udo_args(self) -> UdoParams | None:
        if self.__udo_mode is not None and self.__udo_node is not None:
            return UdoParams(udo_type=self.__udo_mode, udo_node=self.__udo_node)
        return None

    def get_struct_members(self) -> list[StructMember]:
        members = []
        for child in self.entry_node.named_children:
            if child.type == "typed_identifier":
                n = child.child_by_field_name("name")
                t = child.child_by_field_name("type")
                if n is not None and t is not None:
                    name = get_content(n)
                    type_id = get_content(t)
                    if name is not None and type_id is not None:
                        members.append(StructMember(name, type_id))
        return members

def generate_tree(path_to_file: str) -> Tree:
    f = pathlib.Path(path_to_file)
    text = f.read_text()
    tree = PARSER.parse(text.encode("utf-8"))
    return tree

def get_content(node: Node) -> str | None:
    cont = node.text
    if cont is not None:
        return cont.decode()
    return cont

def find_doc_entries(tree: Tree) -> tuple[list[ParsedEntry], list[str]]:
    root = tree.root_node
    stack = [root]
    parsed_entries: list[ParsedEntry] = []
    included_files: list[str] = []

    while stack:
        node = stack.pop()

        match node.type:
            case "block_comment":
                next_sibling = node.next_sibling

                if (
                    next_sibling is not None and
                    (next_sibling.type == "orchestra_statement" or next_sibling.type == "cs_legacy_file")
                ):
                    first_child = None
                    match next_sibling.type:
                        case "orchestra_statement":
                            first_child = next_sibling.named_children[0] if next_sibling.named_children else None
                        case "cs_legacy_file":
                            next_child = next_sibling.child(0)
                            if next_child is not None and next_child.type == "orchestra_statement":
                                first_child = next_child.named_children[0] if next_sibling.named_children else None

                        case _:
                            ...

                    if first_child is not None and first_child.type in KIND_TO_FIND:
                        p = ParsedEntry(entry_node=first_child, doc_node=node)
                        parsed_entries.append(p)


            case "include_directive":
                child = node.child_by_field_name("included_file")
                if child is not None:
                    included_file = get_content(child)
                    if included_file is not None:
                        included_file = included_file.strip()
                        included_file = included_file.replace("\"", "")
                        included_file = included_file.replace("<", "")
                        included_file = included_file.replace(">", "")
                        included_files.append(included_file)

            case _:
                ...

        for i in range(node.child_count):
            child = node.child(i)
            if child is not None:
                stack.append(child)

    return parsed_entries, included_files

def main():
    PATH_TO_TEXT = "/Users/pm/AcaHub/Coding/tree-sitter-csound/csdoc/tests/fixtures/sample2.csd"
    tree = generate_tree(path_to_file=PATH_TO_TEXT)
    entries, included = find_doc_entries(tree)
    for entry in entries:
        print(entry.entry_type)
        print(entry.get_entry_name())
        print(entry.get_udo_args())
        print(entry.get_struct_members())
        print(entry.get_doc_block())

    print(included)

if __name__ == "__main__":
    main()
