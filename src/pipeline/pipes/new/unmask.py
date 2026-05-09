import re
from typing import List

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo import Datapoint, State
from src.utils.utils import replace_str_punc, find_str_punc


def fix_sql_quotes(sql):
    pattern = r"'(.*?)'"
    return re.sub(pattern, lambda m: "'" + m.group(1).replace("'", "''") + "'", sql)


def fix_sql_brackets(sql: str) -> str:
    return re.sub(r"\[\[([^\[\]]+)\]\]", r"[\1]", sql)


@requires({'symbol_to_actual', 'symbol_to_value', 'symbolic_sql_repaired'})
@provides({'concrete_sql'})
class AddConcreteSql(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    def get_value_variations(self, value_symbol) -> List[str]:
        return [
            value_symbol,
            f"\"{value_symbol[1:-1]}\"",
            f"\'{value_symbol[1:-1]}\'"
        ]

    async def _process_internal(self, d: Datapoint) -> StateUpdate:
        row = d.state
        symbol_to_actual = row.symbol_to_actual
        symbol_to_value = row.symbol_to_value
        question = d.input.question

        symbolic_sql = row.symbolic_sql_repaired

        for symbol, name in symbol_to_actual.items():
            if "." not in symbol:
                symbolic_sql = replace_str_punc(symbolic_sql, symbol, name)

        for symbol, name in symbol_to_actual.items():
            symbolic_sql = replace_str_punc(symbolic_sql, symbol, name)

        for symbol, value in symbol_to_value.items():
            value = fix_sql_quotes(value)
            if find_str_punc(question, value):
                value = find_str_punc(question, value)
            for symbol_variation in self.get_value_variations(symbol):
                symbolic_sql = replace_str_punc(symbolic_sql, symbol_variation, value)

        for symbol, name in symbol_to_actual.items():
            if "." in symbol and "." in name:
                col_symbol = symbol.split(".")[1]
                col = name.split(".")[1]
                symbolic_sql = re.sub(
                    r"(?<=\.){}(?!\w)".format(re.escape(col_symbol)),
                    col,
                    symbolic_sql,
                    flags=re.IGNORECASE
                )
        if "[[" in symbolic_sql or "]]" in symbolic_sql:
            symbolic_sql = fix_sql_brackets(symbolic_sql)
        logger.debug(f"SYMBOLIC SQL [{d.idx}]: {symbolic_sql}")
        updates = {
            'concrete_sql': symbolic_sql
        }
        return updates
