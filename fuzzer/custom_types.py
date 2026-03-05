from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from fuzzer.expression import BaseExpression, BaseTerminal
    from fuzzer.reference import BaseReference


type RawWord = str | dict[str, Any]
type Word = str | BaseReference | BaseTerminal
type WordClass = type[BaseReference] | type[BaseTerminal]

type RawSubExpression = list[dict[str, Any]]
type SubExpression = list[Word]

type Expression = list[SubExpression]
type RawExpression = list[RawSubExpression]

type CustomClasses = dict[str, WordClass]
type Grammar = dict[str, BaseExpression]
type RawGrammar = dict[str, RawExpression]
