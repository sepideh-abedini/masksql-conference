from typing import Any

from src.store.dp_repo_new import Datapoint


class DebugPrinter:
    dp: Datapoint
    items: list[tuple[str, Any]]

    def __init__(self, dp: Datapoint):
        self.dp = dp
        self.items = []

    def add(self, label: str, value: Any):
        self.items.append((label, value))

    @property
    def justify_length(self):
        max_len = max(len(label) for label, _ in self.items)
        return max_len

    def print(self):
        print("#" * 50 + " DEBUGGER " + "#" * 50)
        for label, value in self.items:
            print(f'{label:<{self.justify_length}}: {value}')
        print("#" * 50 + "##########" + "#" * 50 + "\n")
