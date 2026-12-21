"""Names used in scenario files, and the classes they stand for."""


class Registry(dict):
    def __init__(self, what: str):
        super().__init__()
        self.what = what

    def add(self, name: str):
        """Class decorator: make a dataclass available to scenario files as `name`."""
        def register(cls):
            if self.get(name, cls) is not cls:
                raise ValueError(f"{self.what} already registered: {name}")
            self[name] = cls
            return cls
        return register

    def find(self, name):
        if name not in self:
            raise KeyError(f"unknown {self.what} {name!r}; known: {', '.join(sorted(self))}")
        return self[name]


RULES = Registry("rule")
NETWORKS = Registry("network")
