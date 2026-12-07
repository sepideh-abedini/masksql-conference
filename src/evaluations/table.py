import os
from abc import ABC
from typing import Any

import pandas as pd
from pandas import DataFrame

from src.scores.metric import Metric


def percent(value: float) -> str:
    return f"{value * 100:.1f}"


class Row:
    def __init__(self, label: str, **filters: Any):
        self.label = label
        self.filters = filters


class Column:
    def __init__(self, label: str, metric: Metric, **filters: Any):
        self.label = label
        self.metric = metric
        self.filters = filters


class Table(ABC):
    name: str
    config: str
    header: str
    rows: list[Row]
    columns: list[Column]
    where: dict[str, Any] = {}

    def select(self, runs: DataFrame, filters: dict[str, Any]) -> DataFrame:
        mask = pd.Series(True, index=runs.index)
        for column, value in filters.items():
            mask &= runs[column] == value
        rows = runs[mask]
        if rows.empty:
            raise KeyError(f"No rows in {self.name} runs for {filters}")
        return rows

    def score(self, runs: DataFrame, metric: Metric, filters: dict[str, Any]) -> str:
        rows = self.select(runs, filters)
        value = metric.aggregate(rows)
        return percent(value)

    def cell(self, runs: DataFrame, row: Row, column: Column) -> str:
        filters = {**self.where, **row.filters, **column.filters}
        return self.score(runs, column.metric, filters)

    def build(self, runs: DataFrame) -> DataFrame:
        lines = []
        for row in self.rows:
            line = {self.header: row.label}
            for column in self.columns:
                line[column.label] = self.cell(runs, row, column)
            lines.append(line)
        return DataFrame(lines)

    def save(self, runs: DataFrame, folder: str):
        output = self.build(runs)
        output.to_csv(os.path.join(folder, f"{self.name}.csv"), index=False)
        print(output.to_string(index=False))
