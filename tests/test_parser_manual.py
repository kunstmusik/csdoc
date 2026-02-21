import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../src')))

from csdoc.parser.csound import CsoundParser
from csdoc.models import UDOEntry, InstrumentEntry, StructEntry

def test_parser():
    parser = CsoundParser()
    fixture_path = os.path.join(os.path.dirname(__file__), 'fixtures/sample.csd')
    entries = parser.parse_project(fixture_path)
    
    print(f"Found {len(entries)} entries.")
    
    for entry in entries:
        print(f"Entry: {entry.name} ({type(entry).__name__})")
        print(f"  Description: {entry.description}")
        for param in entry.params:
            print(f"  Param: {param.name} - {param.description}")
        for ret in entry.returns:
            print(f"  Return: {ret.description}")
        print("-" * 20)

    # Assertions
    assert len(entries) == 4
    
    # 0: IncOp, 1: MyOsc, 2: Reverb, 3: MyStruct
    assert entries[0].name == "IncOp"
    assert entries[1].name == "MyOsc"
    
    udo = entries[1]
    assert len(udo.params) == 2
    assert udo.params[0].name == "kamp"
    
    instr = entries[2]
    assert isinstance(instr, InstrumentEntry)
    assert instr.name == "Reverb"
    
    struct = entries[3]
    assert isinstance(struct, StructEntry)
    assert struct.name == "MyStruct"

if __name__ == "__main__":
    test_parser()

def test_melodic_parsing():
    parser = CsoundParser()
    fixture_path = os.path.join(os.path.dirname(__file__), 'fixtures/melodic.csd')
    entries = parser.parse_project(fixture_path)
    
    assert len(entries) == 1
    udo = entries[0]
    assert udo.name == "melodic"
    assert udo.outputs == "iii"

def test_edge_cases():
    parser = CsoundParser()
    fixture_path = os.path.join(os.path.dirname(__file__), 'fixtures/edge_cases.csd')
    entries = parser.parse_project(fixture_path)
    
    assert len(entries) == 2
    udo = entries[0]
    assert udo.name == "TypelessOp"
    assert udo.arg_names == ["karg", "aarg"]
    assert udo.inputs == "ka" # Heuristic extracted first letter
    
    udo2 = entries[1]
    assert udo2.name == "TypedOp"
    assert udo2.arg_names == ["karg", "aarg"]
    assert udo2.inputs == "ka"

def test_file_not_found():
    parser = CsoundParser()
    try:
        parser.parse_project("non_existent_file.csd")
        assert False, "Should raise FileNotFoundError"
    except FileNotFoundError:
        pass

def test_unreadable_file(monkeypatch):
    parser = CsoundParser()
    fixture_path = os.path.join(os.path.dirname(__file__), 'fixtures/sample.csd')
    
    def mock_open(*args, **kwargs):
        raise PermissionError("Unreadable file")
        
    monkeypatch.setattr("builtins.open", mock_open)
    # The _parse_file handles the exception and returns safely
    parser._parse_file(os.path.abspath(fixture_path))
    assert len(parser.entries) == 0

def test_already_visited():
    parser = CsoundParser()
    fixture_path = os.path.join(os.path.dirname(__file__), 'fixtures/sample.csd')
    # Pre-populate visited
    parser.visited_files.add(os.path.abspath(fixture_path))
    entries = parser.parse_project(fixture_path)
    # The project root parser shouldn't stop at parse_project root file.
    # Actually `parse_project` clears visited_files. 
    # Let's call _parse_file directly
    parser._parse_file(os.path.abspath(fixture_path))
    parser._parse_file(os.path.abspath(fixture_path))
    assert len(parser.entries) == 4

from csdoc.parser.csound import ValidationError

def test_validation_errors():
    parser = CsoundParser()
    fixture_path = os.path.join(os.path.dirname(__file__), 'fixtures/validation.csd')
    import pytest
    with pytest.raises(ValidationError) as excinfo:
        parser.parse_project(fixture_path)
    # The first error should be caught and raised
    assert "Mismatch in parameter count" in str(excinfo.value) or "Mismatch in return count" in str(excinfo.value)
