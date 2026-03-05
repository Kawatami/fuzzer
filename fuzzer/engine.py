from typing import Any

from fuzzer.custom_types import CustomClasses, Grammar, RawGrammar
from fuzzer.exceptions import (
    MissingInheritanceError,
    MissingRequiredKeysError,
    NoCustomClassesAvailableError,
    UnknownCustomClassError,
)
from fuzzer.expression import BaseTerminal, SimpleExpression


class GrammarEngine:
    """
    Object running a built grammar for generation

    :param grammar: dict representation of grammar
    :param terminal_symbols: set of terminal symbols
    :param start_symbol: start symbol to begin the generation
    :param custom_classes: user defined classes
    :param start_context: prefix string to append before generation
    :param kwargs: user defined parameters
    """

    def __init__(
        self,
        grammar: RawGrammar,
        terminal_symbols: dict[str, BaseTerminal],
        start_symbol: str,
        custom_classes: CustomClasses | None = None,
        start_context: str = "",
        fill_value: str = " ",
        **kwargs: Any,
    ) -> None:
        self.grammar = grammar
        self.start_symbol = start_symbol
        self.custom_classes = custom_classes
        self.start_context = start_context
        self.terminal_symbols = terminal_symbols
        self.fill_value = fill_value

        self.built_grammar: Grammar = {}
        self._build_grammar()

    def _build_grammar(self) -> None:
        """
        Parse the input grammar file and create a runnable grammar
        """

        # init expression
        for expr_name, expr in self.grammar.items():
            if isinstance(expr, list):
                self.built_grammar[expr_name] = SimpleExpression(
                    name=expr_name, expressions=expr, custom_classes=self.custom_classes
                )
            elif isinstance(expr, dict):
                if self.custom_classes is not None and "class" in expr:
                    if (custom_class := expr["class"]) not in self.custom_classes:
                        raise UnknownCustomClassError(custom_class, ", ".join(self.custom_classes.keys()))
                    expression_class = self.custom_classes[custom_class]
                elif "class" not in expr:
                    expression_class = SimpleExpression
                else:
                    raise NoCustomClassesAvailableError(expr_name)

                init_params = expr.get("init_params", {})
                self.built_grammar[expr_name] = expression_class(
                    name=expr_name,
                    expressions=expr,
                    custom_classes=self.custom_classes,
                    fill_value=self.fill_value,
                    **init_params,
                )

            else:
                raise TypeError(f"Unknown grammar type {type(expr)}")

        # built terminals
        for terminal_name, terminal in self.terminal_symbols.items():
            if isinstance(terminal, dict):
                if "class" not in terminal:
                    raise MissingRequiredKeysError(terminal_name, None, "class")
                if self.custom_classes is None:
                    raise NoCustomClassesAvailableError(terminal_name)
                else:
                    terminal_class_name = terminal["class"]
                    if terminal_class_name not in self.custom_classes:
                        raise UnknownCustomClassError(terminal_class_name, ", ".join(self.custom_classes.keys()))

                    if not issubclass((terminal_class := self.custom_classes[terminal_class_name]), BaseTerminal):
                        raise MissingInheritanceError(terminal_class_name, "BaseTerminal")

                    else:
                        self.built_grammar[terminal_name] = terminal_class(
                            name=terminal_name,
                            call_params=terminal.get("call_params", {}),
                        )

        # built expression
        for expression in self.built_grammar.values():
            if not isinstance(expression, str):
                expression.build_expressions(self.built_grammar)

    def run_grammar(self) -> str:
        """
        Generate string from build grammar

        :return: generated output
        """
        return self.start_context + self.built_grammar[self.start_symbol].expand(context=" ")
