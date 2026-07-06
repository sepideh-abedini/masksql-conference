import re
from typing import List

from src.pipeline.pipes.new.unmask import fix_sql_quotes
from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo import Datapoint
from src.utils.utils import replace_str_punc, find_str_punc


@requires({'tmp_llm_output'})
@provides({'unmasked_tmp_llm_output'})
class UnmaskTmpLlmOutput(PipelineStage):
    def get_value_variations(self, value_symbol) -> List[str]:
        return [
            value_symbol,
            f"\"{value_symbol[1:-1]}\"",
            f"\'{value_symbol[1:-1]}\'"
        ]

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        question = d.input.question
        symbol_to_actual = row.symbol_to_actual
        symbol_to_value = row.symbol_to_value
        masked_text = row.tmp_llm_output

        for symbol, name in symbol_to_actual.items():
            if "." in symbol:
                masked_text = replace_str_punc(masked_text, symbol, name)

        for symbol, name in symbol_to_actual.items():
            if "." not in symbol:
                if "[" not in symbol and "]" not in symbol:
                    masked_text = replace_str_punc(masked_text, f"[{symbol}]", name)
                masked_text = replace_str_punc(masked_text, symbol, name)

        for symbol, name in symbol_to_actual.items():
            masked_text = replace_str_punc(masked_text, symbol, name)

        for symbol, value in symbol_to_value.items():
            value = fix_sql_quotes(value)
            if find_str_punc(question, value):
                value = find_str_punc(question, value)
            for symbol_variation in self.get_value_variations(symbol):
                masked_text = replace_str_punc(masked_text, symbol_variation, value)

        for symbol, name in symbol_to_actual.items():
            if "." in symbol and "." in name:
                col_symbol = symbol.split(".")[1]
                col = name.split(".")[1]
                masked_text = re.sub(
                    r"(?<=\.){}(?!\w)".format(re.escape(col_symbol)),
                    col,
                    masked_text,
                    flags=re.IGNORECASE
                )
        updates = {
            'unmasked_tmp_llm_output': masked_text
        }
        return updates
