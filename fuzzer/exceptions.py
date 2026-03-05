class MissingExpressionError(Exception):
    def __init__(self, unknown_word: str, word_index: int, expr_name: str, sub_expr_index: int, all_nodes: str):
        self.unknown_word = unknown_word
        super().__init__(
            f"Unknow expansion node {unknown_word} at position {word_index} for "
            f"expression {expr_name}"
            f" (sub expression {sub_expr_index}). Available nodes : {all_nodes}"
        )


class UnknownCustomClassError(Exception):
    def __init__(self, unknown_class: str, all_classes: str):
        super().__init__(f'Unknown custom class "{unknown_class}". Detected : {all_classes}')


class MissingInheritanceError(Exception):
    def __init__(self, unknown_class: str, expected_inheritance: str):
        super().__init__(f"Custom Node class {unknown_class} not inherited from {expected_inheritance}")


class WrongWordTypeError(Exception):
    def __init__(self, expr_name: str | None = None, word_index: int | None = None, found_type: str | None = None):
        if expr_name is not None:
            msg = (
                f"Wrong usage of word in expression {expr_name} at position {word_index},"
                f" type should be str got {found_type}"
            )
        else:
            msg = f"Word wrong type detected, expected str got {found_type}"
        super().__init__(msg)


class MissingRequiredKeysError(Exception):
    def __init__(self, expr_name: str, word_index: int | None, missing_keys: str):

        word_index_msg = f" at position {word_index}" if missing_keys is not None else ""

        super().__init__(f'Wrong usage of word in expression {expr_name}{word_index_msg}. Missing "{missing_keys}" key')


class UnknownFileTypeError(Exception):
    def __init__(self, file_types: str):
        super().__init__(f"Could not resolve input file type. Avalable type : {file_types}")


class NoCustomClassesAvailableError(Exception):
    def __init__(self, class_name: str):
        super().__init__(f'Expected class "{class_name}" but no custom classes were found')
