from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from fuzzer.expression import BaseExpression


class BaseReference:
    """
    Object holding reference to expression for expansion

    :param expression: expression to expand
    :param call_params: parameters used when expanding expression
    :param kwargs: user defined parameters
    """

    def __init__(self, expression: BaseExpression, call_params: dict[str, Any], **kwargs: Any) -> None:
        self.expression = expression
        self.call_params = call_params

    def expand(self, context: str) -> str:
        """
        Call expansion from expression

        :param context: current state of generation
        :return: generated data
        """
        return (
            self.expression.expand(context, **self.call_params)
            if not isinstance(self.expression, str)
            else self.expression
        )


class SimpleReference(BaseReference):
    """
    Provided reference class used when no "class" key is provided

    :param expression: expression to expand
    :param call_params: parameters used when expanding expression
    :param kwargs: user defined parameters
    """

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
