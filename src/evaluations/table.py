import os
from abc import ABC
from typing import Any, Callable

import pandas as pd
from pandas import DataFrame

from src.scores.metric import Metric

type Formatter = Callable[[float], str]


def percent(value: float) -> str:
    return f"{value * 100:.1f}"


def thousands(value: float) -> str:
    if value == 0:
        return "–"
    return f"{value / 1000:.1f}"


def decimal(value: float) -> str:
    return f"{value:.3f}"


class Row:
    def __init__(self, label: str, metric: type[Metric] | None = None, formatter: Formatter | None = None,
                 text: dict[str, str] | None = None, **filters: Any):
        self.label = label
        self.metric = metric
        self.formatter = formatter
        self.text = text or {}
        self.filters = filters


class Column:
    def __init__(self, label: str, metric: type[Metric] | None = None, formatter: Formatter | None = None, **filters: Any):
        self.label = label
        self.metric = metric
        self.formatter = formatter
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

    def cell(self, runs: DataFrame, row: Row, column: Column) -> str:
        filters = {**self.where, **row.filters, **column.filters}
        metric_class = column.metric or row.metric
        metric = metric_class()
        formatter = column.formatter or row.formatter or percent
        rows = self.select(runs, filters)
        value = metric.aggregate(rows)
        return formatter(value)

    def build(self, runs: DataFrame) -> DataFrame:
        lines = []
        for row in self.rows:
            line = {self.header: row.label, **row.text}
            for column in self.columns:
                text = row.text.get(column.label)
                line.pop(column.label, None)
                line[column.label] = text or self.cell(runs, row, column)
            lines.append(line)
        return DataFrame(lines)

    def save(self, runs: DataFrame, folder: str):
        output = self.build(runs)
        output.to_csv(os.path.join(folder, f"{self.name}.csv"), index=False)
        print(output.to_string(index=False))
