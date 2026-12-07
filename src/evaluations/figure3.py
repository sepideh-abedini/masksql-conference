import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.figure import Figure as PlotFigure
from pandas import DataFrame

from src.evaluations.figure import Figure
from src.evaluations.table2 import Table2

CATEGORIES = "configs/eval/figures/f3-categories.yaml"
METHOD_RUNS = "configs/eval/tables/t2-ministral-gpt.yaml"
METHOD_ORDER = ["Direct LLM", "MaskSQL", "Direct SLM"]
CATS = ["c1", "c2", "c3", "c4", "c5", "c6"]
GROUPS = {"c1": "Cat$_1$-Cat$_3$", "c2": "Cat$_1$-Cat$_3$", "c3": "Cat$_1$-Cat$_3$",
          "c4": "Cat$_4$-Cat$_6$", "c5": "Cat$_4$-Cat$_6$", "c6": "Cat$_4$-Cat$_6$"}
BARS = [("Spider", "ds2"), ("Spider", "ds1"), ("Bird", "ds2"), ("Bird", "ds1")]


class Figure3(Figure):
    def benchmark(self, runs: DataFrame) -> DataFrame:
        runs = runs.copy()
        prefix = runs["question"].str.split("_").str[0]
        runs["bench"] = prefix.str.capitalize()
        runs["ds"] = runs["ds"].str.split("/").str[-1]
        return runs

    def categorized(self, rows: DataFrame) -> DataFrame:
        return rows[rows["QueryCategory"].isin(CATS)].copy()

    def scores(self, runs: DataFrame) -> DataFrame:
        rows = runs[runs["pipe"] != "questions"].copy()
        methods = Table2()
        for method in methods.rows:
            selected = methods.select(rows, method.filters)
            rows.loc[selected.index, "method"] = method.label
        rows["ea"] = rows["ExecAcc"] * 100
        return rows

    def style(self, ax, ylabel: str):
        ax.set_axisbelow(True)
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        ax.set_xlabel("")
        ax.set_ylabel(ylabel, fontsize=12, fontweight="bold")
        ax.tick_params(axis="x", labelsize=12)


class Figure3a(Figure3):
    name = "f3a"
    config = CATEGORIES

    def draw(self, runs: DataFrame) -> PlotFigure:
        rows = self.categorized(runs)
        rows = self.benchmark(rows)
        rows["group"] = rows["QueryCategory"].map(GROUPS)
        counts = rows.groupby(["bench", "ds", "group"]).size().unstack(fill_value=0)
        bars = [bar for bar in BARS if bar in counts.index]
        counts = counts.reindex(bars)
        sizes = counts.sum(axis=1)
        shares = counts.div(sizes, axis=0) * 100
        figure, ax = plt.subplots(figsize=(8, 4))
        shares.plot(kind="bar", stacked=True, ax=ax, color=["#C7D8EE", "#295486"])
        for index, container in enumerate(ax.containers):
            color = "white" if index == 1 else "black"
            labels = [f"{value:.1f}%" if value > 0 else "" for value in container.datavalues]
            ax.bar_label(container, labels=labels, label_type="center", fontsize=12, color=color)
        ticks = []
        for bench, ds in bars:
            ticks.append(f"{sizes[(bench, ds)]} {bench}\n({ds.upper()})")
        ax.set_xticklabels(ticks, rotation=0, fontweight="bold")
        ax.set_ylim(0, 135)
        ax.set_yticks([0, 20, 40, 60, 80, 100])
        ax.legend(title="Query Complexity", loc="upper right")
        self.style(ax, "Percentage (%)")
        figure.tight_layout()
        return figure


class Figure3b(Figure3):
    name = "f3b"
    config = METHOD_RUNS

    def draw(self, runs: DataFrame) -> PlotFigure:
        rows = self.scores(runs)
        rows = self.benchmark(rows)
        rows["x"] = rows["bench"] + " (" + rows["ds"].str.upper() + ")"
        present = set(rows["x"])
        order = []
        for bench, ds in BARS:
            label = f"{bench} ({ds.upper()})"
            if label in present:
                order.append(label)
        figure, ax = plt.subplots(figsize=(10, 5))
        sns.barplot(data=rows, x="x", y="ea", hue="method", hue_order=METHOD_ORDER, order=order,
                    errorbar=None, width=0.8, gap=0.1, ax=ax)
        for container in ax.containers:
            labels = [f"{value:.1f}%" if value > 3 else "" for value in container.datavalues]
            ax.bar_label(container, labels=labels, fontsize=12)
        ax.set_ylim(0, 115)
        ax.set_yticks([0, 20, 40, 60, 80, 100])
        ax.legend(loc="upper center", ncol=3, fontsize=12)
        self.style(ax, "Execution Accuracy (%)")
        figure.tight_layout()
        return figure


class Figure3c(Figure3):
    name = "f3c"
    config = METHOD_RUNS

    def draw(self, runs: DataFrame) -> PlotFigure:
        scores = self.scores(runs)
        rows = self.categorized(scores)
        rows["cat"] = "$Cat_" + rows["QueryCategory"].str[1:] + "$"
        figure, ax = plt.subplots(figsize=(10, 5))
        sns.barplot(data=rows, x="cat", y="ea", hue="method", hue_order=METHOD_ORDER,
                    order=sorted(rows["cat"].unique()), errorbar=None, ax=ax)
        ax.legend(fontsize=12)
        self.style(ax, "Execution Accuracy (%)")
        figure.tight_layout()
        return figure
