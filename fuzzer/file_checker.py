import importlib.util as importlib_util
import inspect
import json
import pathlib
import sys
from collections.abc import Callable
from typing import Any, ClassVar

import magic
import yaml

from fuzzer.exceptions import (
    MissingExpressionError,
    MissingInheritanceError,
    MissingRequiredKeysError,
    NoCustomClassesAvailableError,
    UnknownCustomClassError,
    UnknownFileTypeError,
    WrongWordTypeError,
)
from fuzzer.expression import BaseExpression
from fuzzer.reference import BaseReference


class FileChecker:
    """
    Class grouping methods for checking input grammar and loading user defined classes
    """

    _file_loaders: ClassVar[dict[str, Callable[[str], dict[str, Any]]]] = {
        "application/json": json.loads,
        "application/yaml": yaml.safe_load,
    }

    _file_required_keys: ClassVar[list[str]] = ["terminal_symbols", "grammar", "global"]

    @staticmethod
    def open_grammar(path_grammar: pathlib.Path) -> tuple[dict[str, Any], dict[str, Any] | None]:
        """
        Load grammar and user defined code

        :param path_grammar: path to grammar file
        :return: grammar under dict representation and user defined classes
        """
        data = FileChecker._open_check_file(path_grammar)

        FileChecker._check_data(data)

        if "code_root" in data["global"]:
            custom_classes = FileChecker.open_code_root(data["global"]["code_root"])
        else:
            custom_classes = None

        FileChecker._check_grammar(data["grammar"], data["terminal_symbols"], custom_classes=custom_classes)

        return data, custom_classes

    @staticmethod
    def _check_keys(params: dict[str, Any], required_keys: list[str]) -> None:
        """
        Check if the required are present in input parameters

        :param params: dictionary to check
        :param required_keys: required keys
        """
        for key in params:
            if key not in required_keys:
                raise ValueError(f"Missing required key : {key}. Required keys : {', '.join(required_keys)}")

    @staticmethod
    def _check_data(data: dict[str, Any]) -> None:
        """
        Check required key in  input grammar

        :param data: grammar
        """
        FileChecker._check_keys(data, FileChecker._file_required_keys)

    @staticmethod
    def open_code_root(path_code: str) -> dict[str, Any]:
        """
        Load user defined classes

        :param path_code: path to python file or module
        :return: mapping class name to class
        """
        path = pathlib.Path(path_code).resolve()

        if not path.exists():
            raise FileNotFoundError(f"{path_code} does not exist")

        if path.is_file() and path.suffix == ".py":
            # Single file
            module_name = path.stem
            spec = importlib_util.spec_from_file_location(module_name, str(path))
        elif path.is_dir() and (path / "__init__.py").exists():
            # Package folder
            module_name = path.name
            spec = importlib_util.spec_from_file_location(module_name, str(path / "__init__.py"))
        else:
            raise FileNotFoundError(f"Path {path} is neither a .py file nor a package with __init__.py")

        if (
            spec is not None
            and spec.loader is not None
            and (module := importlib_util.module_from_spec(spec)) is not None
        ):
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            return dict(inspect.getmembers(module, inspect.isclass))
        else:
            raise ImportError(f"Cannot create module object from spec for {path}")

    @staticmethod
    def _check_grammar(
        grammar: dict[str, Any], terminal_symbols: dict[str, Any], custom_classes: dict[str, Any] | None = None
    ) -> None:
        """
        Check grammar consistency

        :param grammar: grammar to check
        :param terminal_symbols: set of terminal symbols
        :param custom_classes: set of user defined classes
        """

        proto_words = list(grammar.keys())
        terminal_words = list(terminal_symbols.keys())
        all_nodes = proto_words + terminal_words

        for expr_name, expr in grammar.items():
            if isinstance(expr, dict):
                if "expressions" not in expr:
                    raise MissingRequiredKeysError(expr_name, None, "expressions")
                else:
                    expr_name = expr["expressions"]  # noqa: PLW2901

                if "class" in expr and custom_classes is not None:
                    if expr["class"] not in custom_classes:
                        raise UnknownCustomClassError(expr["class"], ", ".join(custom_classes.keys()))
                    if not issubclass(custom_classes[expr["class"]], BaseExpression):
                        raise MissingInheritanceError(expr["class"], "BaseExpression")

            for sub_expr_index, sub_expr in enumerate(expr):
                for word_index, word in enumerate(sub_expr):
                    if isinstance(word, dict):
                        if "expand" not in word:
                            raise MissingRequiredKeysError(expr_name, word_index, "expand")
                        elif (unknown_word := word["expand"]) not in all_nodes:
                            raise MissingExpressionError(
                                unknown_word, word_index, expr_name, sub_expr_index, ", ".join(all_nodes)
                            )
                        elif "class" in word and custom_classes is not None:
                            if word["class"] not in custom_classes:
                                raise UnknownCustomClassError(word["class"], ", ".join(custom_classes.keys()))
                            if not issubclass(custom_classes[word["class"]], BaseReference):
                                raise MissingInheritanceError(word["class"], "BaseReference")
                        elif "class" in word and custom_classes is None:
                            raise NoCustomClassesAvailableError(word["class"])
                    elif not isinstance(word, str):
                        raise WrongWordTypeError(expr_name, word_index, str(type(word)))

    @staticmethod
    def _open_check_file(path_grammar: pathlib.Path) -> dict[str, Any]:
        """
        Open file and detect the structured type

        :param path_grammar: path to grammar file
        :return: dict representation of grammar
        """
        file_type = magic.from_file(path_grammar, mime=True)

        if file_type not in FileChecker._file_loaders:
            raise UnknownFileTypeError(", ".join(FileChecker._file_loaders.keys()))

        return FileChecker._file_loaders[file_type](path_grammar.read_text())
