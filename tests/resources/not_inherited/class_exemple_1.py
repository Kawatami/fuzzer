class NotInherited:
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def expand(self, context: str, **kwargs):
        pass
