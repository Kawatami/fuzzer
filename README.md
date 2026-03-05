# Overview

This repository implements a grammar-based fuzzer for data generation. Simply define a grammar in a structured format,
and the engine will generate data accordingly. Custom code integration is supported to control the generation behavior
in a simple and flexible way.

## Installation

The project is based on the `uv` package manager. To build your environment, run:

```shell
uv sync
```

## Usage

### Defining Your Grammar

To generate data from a grammar, a grammar file must be defined in your favorite structured format (JSON, XML, or YAML).

```json
{
  "global": {
    "start_symbol": "<start>",
    "code_root": "path/to/module/simple_grammar",
    "start_context": "STARTING_POINT: "
  },
  "terminal_symbols": {
    "<number>": {
      "class": "Number"
    }
  },
  "grammar": {
    "<start>": [
      {
        "expand": "<expr>"
      }
    ],
    "<expr>": [
      [
        {
          "expand": "<number>",
          "params": {
            "positive_only": true
          }
        },
        "+",
        {
          "expand": "<expr>"
        }
      ],
      [
        {
          "expand": "<number>",
          "params": {
            "positive_only": true
          }
        },
        "x",
        {
          "expand": "<expr>"
        }
      ],
      [
        {
          "expand": "<number>"
        }
      ]
    ]
  }
}
```

Several keys are mandatory for the grammar to work:

- `global`: Defines the engine's global parameters.
- `grammar`: Defines the expansion rules. Each key represents a symbol, and the value follows an `Expression` format.
  Expressions are composed of lists (or lists of lists) of `Word` elements. Each `Word` may refer to:
    - Another expression
    - A `terminal_symbol` (see below)
    - A string literal
- `terminal_symbols`: Custom code used to produce the final string values.

### Custom Code

Several classes are available for inheritance to define custom behavior integrated during generation. Classes may be
defined in a single `.py` file or an entire module.

Given the previous grammar example:

`path/to/module/simple_grammar/class_example.py`

```python
import random
from fuzzer.expression import BaseTerminal


class Number(BaseTerminal):
    """
    Generate a random number.
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)  # Pass base parameters and define your own

    def expand(self, context: str, positive_only: bool = True, **kwargs) -> str:
        """
        Generate a random number.

        :param context: Default parameter holding the already generated data
        :param positive_only: User-defined parameter to generate positive-only values
        :return: Random number as a string
        """
        number = random.random() * 10 ** random.randint(-5, 5)

        if not positive_only:
            number *= -1 if random.randint(0, 1) else 1

        return str(number)
```

`path/to/module/simple_grammar/__init__.py`

```python
from .class_example import Number

__all__ = ["Number"]
```

### Generating Data

To generate data, create an engine:

```python
import pathlib
from fuzzer.engine import GrammarEngine
from fuzzer.file_checker import FileChecker

grammar = pathlib.Path("/path/to/grammar.json")

# Check grammar format and load custom code
input_data, custom_classes = FileChecker.open_grammar(grammar)

# Create engine
global_params = input_data.get("global", {})
engine = GrammarEngine(
    input_data["grammar"],
    input_data["terminal_symbols"],
    custom_classes=custom_classes,
    **global_params
)

# Generate data
res = engine.run_grammar()
```

A CLI command is also available:

```shell
fuzzer -g /path/to/grammar.json
```

### Example Output

The previous grammar could produce:

```text
STARTING_POINT: 9650.395396812894 x 0.8228281316836833 x 7.344821469002394e-05 x 4.634752172876049e-05 + 0.0071817844448257085 x 44.85912779546464
STARTING_POINT: -57041.259335799274 x 8943.179697592803
STARTING_POINT: 8.830907287700452 + -5.8431886299046324e-05 x -4.596853538009227e-06 + 10.662457956276572 x 5028.756652194914 + -0.0013559382114512652 x -7.384108415790691
```