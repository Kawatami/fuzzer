import os
import pathlib

import pytest

from fuzzer.exceptions import (
    MissingExpressionError,
    MissingInheritanceError,
    NoCustomClassesAvailableError,
    UnknownCustomClassError,
    UnknownFileTypeError,
)
from fuzzer.file_checker import FileChecker


@pytest.fixture
def grammar_path():
    return pathlib.Path(os.getenv("RESOURCE_ROOT"))


class TestFileChecker:
    def test_missing_terminal(self, grammar_path: pathlib.Path):
        grammar_file = grammar_path / "missing_terminal.json"
        with pytest.raises(MissingExpressionError):
            FileChecker.open_grammar(grammar_file)

    def test_missing_custom_class(self, grammar_path: pathlib.Path):
        grammar_file = grammar_path / "missing_custom_class.json"
        with pytest.raises(NoCustomClassesAvailableError):
            FileChecker.open_grammar(grammar_file)

    def test_undefined_custom_class(self, grammar_path: pathlib.Path):
        grammar_file = grammar_path / "undefined_custom_class.json"
        with pytest.raises(UnknownCustomClassError):
            FileChecker.open_grammar(grammar_file)

    def test_file_type_class(self, grammar_path: pathlib.Path):
        grammar_file = grammar_path / "unknown_file_type.unknown"
        with pytest.raises(UnknownFileTypeError):
            FileChecker.open_grammar(grammar_file)

    def test_not_inherited_word(self, grammar_path: pathlib.Path):
        grammar_file = grammar_path / "not_inherited_word.json"
        with pytest.raises(MissingInheritanceError):
            FileChecker.open_grammar(grammar_file)

    def test_not_inherited_expression(self, grammar_path: pathlib.Path):
        grammar_file = grammar_path / "not_inherited_expression.json"
        with pytest.raises(MissingInheritanceError):
            FileChecker.open_grammar(grammar_file)
