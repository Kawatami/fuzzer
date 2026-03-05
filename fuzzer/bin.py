import pathlib

import click

from fuzzer.engine import GrammarEngine
from fuzzer.file_checker import FileChecker


@click.command()
@click.option("-g", "--grammar", help="Path to Grammar file", type=pathlib.Path, required=True)
def main(grammar: pathlib.Path) -> int:

    input_data, custom_classes = FileChecker.open_grammar(grammar)

    global_params = input_data.get("global", {})

    engine = GrammarEngine(
        input_data["grammar"], input_data["terminal_symbols"], custom_classes=custom_classes, **global_params
    )

    res = engine.run_grammar()

    print(res)  # noqa: T201

    return 0


if __name__ == "__main__":
    main()
