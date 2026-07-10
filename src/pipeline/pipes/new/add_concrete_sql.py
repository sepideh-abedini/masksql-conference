import re
from typing import List

from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo import Datapoint
from src.utils.utils import replace_str_punc, find_str_punc


def fix_sql_quotes(sql):
    pattern = r"'(.*?)'"
    return re.sub(pattern, lambda m: "'" + m.group(1).replace("'", "''") + "'", sql)


def fix_sql_brackets(sql: str) -> str:
    return re.sub(r"\[\[([^\[\]]+)\]\]", r"[\1]", sql)


@requires({'symbol_to_actual', 'symbol_to_value', 'symbolic_sql'})
@provides({'concrete_sql'})
class AddConcreteSql(PipelineStage):
    def get_value_variations(self, value_symbol) -> List[str]:
        return [
            value_symbol,
            f"\"{value_symbol[1:-1]}\"",
            f"\'{value_symbol[1:-1]}\'"
        ]

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        symbol_to_actual = row.symbol_to_actual
        symbol_to_value = row.symbol_to_value

        reverse_dict = symbol_to_actual
        value_table = symbol_to_value

        symbolic_sql = row.symbolic_sql

        for symbol, name in reverse_dict.items():
            if "." in symbol:
                symbolic_sql = replace_str_punc(symbolic_sql, symbol, name)

        for symbol, name in reverse_dict.items():
            symbolic_sql = replace_str_punc(symbolic_sql, symbol, name)

        for symbol, value in value_table.items():
            for symbol_variation in self.get_value_variations(symbol):
                symbolic_sql = replace_str_punc(symbolic_sql, symbol_variation, value)

        for symbol, name in reverse_dict.items():
            if "." in symbol:
                assert "." in name
                col_symbol = symbol.split(".")[1]
                col = name.split(".")[1]
                symbolic_sql = re.sub(
                    r"(?<=\.){}(?!\w)".format(re.escape(col_symbol)),
                    col,
                    symbolic_sql,
                    flags=re.IGNORECASE,
                )

        concrete_sql = symbolic_sql

        updates = {
            "concrete_sql": concrete_sql
        }
        return updates
