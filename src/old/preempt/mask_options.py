from dataclasses import dataclass


@dataclass
class MaskParams:
    epsilon: float = 4
    beta: float = 0.001
    gamma: float = 0.7

    def __str__(self):
        return str(self.__dict__)
