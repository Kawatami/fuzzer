import random

from lorem_text import lorem

from fuzzer.expression import BaseTerminal


class Number(BaseTerminal):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def expand(self, context: str, positive_only: bool = False, **kwargs):
        number = random.random() * 10 ** random.randint(-5, 5)

        if not positive_only:
            number *= -1 if random.randint(0, 1) else 1

        return str(number)


class LoremIpsum(BaseTerminal):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def expand(self, context: str, single_word: bool = False, **kwargs):
        if single_word:
            return '"' + lorem.words(1) + '"'
        else:
            return '"' + lorem.sentence() + '"'
