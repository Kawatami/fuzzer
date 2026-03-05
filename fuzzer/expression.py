from __future__ import annotations

from abc import ABC, abstractmethod
from random import choice
from typing import Any

from more_itertools import mark_ends

from fuzzer.custom_types import (
    CustomClasses,
    Expression,
    Grammar,
    RawExpression,
    RawSubExpression,
    RawWord,
    SubExpression,
    Word,
    WordClass,
)
from fuzzer.exceptions import WrongWordTypeError
from fuzzer.reference import SimpleReference


class BaseExpression(ABC):
    """
    Object holding expression logic: sub expression selection and expansion

    :param name: Name of the expression
    :param expressions: List of list or list of words to expand
    :param custom_classes: Custom classes loaded from user defined custom classes
    :param fill_value: value placed between each word
    :param max_depth: maximum depth of expressions
    """

    def __init__(
        self,
        name: str,
        expressions: RawSubExpression | RawExpression,
        custom_classes: CustomClasses | None = None,
        fill_value: str = " ",
        max_depth: int = 1000,
    ) -> None:

        self.fill_value = fill_value
        self.name = name
        if max_depth <= 0:
            raise ValueError(f"max_depth must be > 0 got {max_depth}")
        self.max_depth = max_depth

        self.custom_classes = custom_classes
        self.expressions: RawExpression = (
            [expressions] if expressions != [] and not isinstance(expressions[0], list) else expressions  # type: ignore[list-item,assignment]
        )
        self.built_expressions: Expression = []

    def __repr__(self) -> str:
        return f"{self.name} -> {self.expressions}"

    def _build_word(
        self,
        word: RawWord,
        reference_expressions: Grammar,
    ) -> Word:
        """
        Create reference for current word

        :param word: dict representation of word
        :param reference_expressions: partially build grammar
        :return: solved word with correct expansion class
        """
        if isinstance(word, dict):
            class_reference: WordClass = (
                self.custom_classes[word["class"]] if "class" in word and self.custom_classes else SimpleReference
            )
            return class_reference(
                name=word["expand"],
                expression=reference_expressions[word["expand"]],
                call_params=word.get("call_params", {}),
            )
        elif isinstance(word, str):
            return word
        else:
            raise WrongWordTypeError(found_type=type(word))

    def _build_sub_expression(self, sub_expression: RawSubExpression, reference_expressions: Grammar) -> SubExpression:
        """
        Build words within each expression

        :param sub_expression: sub expression holding word to solve
        :param reference_expressions: partially build grammar
        :return: sub expression with correct expansion class
        """
        return [self._build_word(word, reference_expressions) for word in sub_expression]

    def build_expressions(self, reference_expressions: Grammar) -> None:
        """
        Build expressions

        :param reference_expressions:  partially build grammar
        :return: expressions with correct expansion class
        """
        if self.expressions:
            self.built_expressions = [
                self._build_sub_expression(sub_expression, reference_expressions) for sub_expression in self.expressions
            ]

    @abstractmethod
    def select_sub_expression(self, context: str, **kwarg: Any) -> SubExpression:
        """
        Abstract method used to select sub expression at generation time

        :param context: current state of generation
        :param kwarg: user defined parameters
        :return: selected sub expression
        """
        raise NotImplementedError()

    def expand(self, context: str, **kwargs: Any) -> str:
        """
        Generate data

        :param context: current state of generation
        :param kwargs: user defined parameters
        :return: generated data
        """
        selected_expression = self.select_sub_expression(context)

        sub_context = ""
        for is_first, _, word in mark_ends(selected_expression):
            fill_value = self.fill_value if not is_first else ""
            current_context = (context + fill_value + sub_context) if not isinstance(word, str) else word
            sub_context += fill_value + (word.expand(context=current_context) if not isinstance(word, str) else word)

        return sub_context


class BaseTerminal(BaseExpression):
    """
    Base class for terminal symbol

    :param name: name of the terminal symbol
    :param kwargs: user defined parameters
    """

    def __init__(self, name: str, **kwargs: Any) -> None:
        super().__init__(name=name, expressions=[])

    def select_sub_expression(self, context: str, **kwargs: Any) -> SubExpression:
        raise RuntimeError("Cannot select a sub-expression for a terminal symbol")

    @abstractmethod
    def expand(self, context: str, **kwargs: Any) -> str:
        """
        Generate data

        :param context: current state of generation
        :param kwargs: user defined parameters
        :return: generated data
        """
        raise NotImplementedError()


class SimpleExpression(BaseExpression):
    """
    Provided class for expression not defining the "class" key
    """

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

    def select_sub_expression(self, context: str, **kwargs: Any) -> SubExpression:
        """
        Select a random sub expression
        :param context: current state of generation
        :param kwargs: user defined parameters
        :return: ramdomly selected sub expression
        """
        return choice(self.built_expressions) if self.built_expressions else []
