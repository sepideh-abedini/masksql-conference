import os
from abc import ABC, abstractmethod

import matplotlib.pyplot as plt
from matplotlib.figure import Figure as PlotFigure
from pandas import DataFrame


class Figure(ABC):
    name: str
    config: str

    @abstractmethod
    def draw(self, runs: DataFrame) -> PlotFigure:
        pass

    def save(self, runs: DataFrame, folder: str):
        figure = self.draw(runs)
        path = os.path.join(folder, f"{self.name}.png")
        figure.savefig(path, dpi=300)
        plt.close(figure)
        print(path)
