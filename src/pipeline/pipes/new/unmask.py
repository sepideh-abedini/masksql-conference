import re
from typing import List

from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo_new import Datapoint
from src.utils.utils import replace_str_punc, find_str_punc


def fix_sql_quotes(sql):
    pattern = r"'(.*?)'"
    return re.sub(pattern, lambda m: "'" + m.group(1).replace("'", "''") + "'", sql)


def fix_sql_brackets(sql: str) -> str:
    return re.sub(r"\[\[([^\[\]]+)\]\]", r"[\1]", sql)


@requires({'symbol_to_actual', 'symbol_to_value', 'symbolic_sql_instructions'})
@provides({'sql_instructions'})
class UnmaskInstructions(PipelineStage):
    def get_value_variations(self, value_symbol) -> List[str]:
        return [
            value_symbol,
            f"\"{value_symbol[1:-1]}\"",
            f"\'{value_symbol[1:-1]}\'"
        ]

    def fix_invalid_col_refs(self, sql_instructions: str) -> str:
        # Replacing [t1].[t2].[c] -> [t2].[c]
        updated_text = sql_instructions

        pattern = r"(.*)(\[\w+\])\.(\[\w+\])\.(\[\w+\])(.*)"
        while re.search(pattern, updated_text, re.IGNORECASE | re.DOTALL):
            m = re.match(pattern, updated_text, re.IGNORECASE | re.DOTALL)
            if len(m.groups()) == 5:
                updated_text = re.sub(pattern, r'\1\3.\4\5', updated_text)
        return updated_text

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        question = d.input.question
        symbol_to_actual = row.symbol_to_actual
        symbol_to_value = row.symbol_to_value
        sql_instructions = row.symbolic_sql_instructions

        for symbol, name in symbol_to_actual.items():
            if "." in symbol:
                sql_instructions = replace_str_punc(sql_instructions, symbol, name)

        for symbol, name in symbol_to_actual.items():
            if "." not in symbol:
                if "[" not in symbol and "]" not in symbol:
                    sql_instructions = replace_str_punc(sql_instructions, f"[{symbol}]", name)
                sql_instructions = replace_str_punc(sql_instructions, symbol, name)

        for symbol, name in symbol_to_actual.items():
            sql_instructions = replace_str_punc(sql_instructions, symbol, name)

        for symbol, value in symbol_to_value.items():
            value = fix_sql_quotes(value)
            if find_str_punc(question, value):
                value = find_str_punc(question, value)
            for symbol_variation in self.get_value_variations(symbol):
                sql_instructions = replace_str_punc(sql_instructions, symbol_variation, value)

        for symbol, name in symbol_to_actual.items():
            if "." in symbol and "." in name:
                col_symbol = symbol.split(".")[1]
                col = name.split(".")[1]
                sql_instructions = re.sub(
                    r"(?<=\.){}(?!\w)".format(re.escape(col_symbol)),
                    col,
                    sql_instructions,
                    flags=re.IGNORECASE
                )

        sql_instructions = self.fix_invalid_col_refs(sql_instructions)
        updates = {
            'sql_instructions': sql_instructions
        }
        return updates
