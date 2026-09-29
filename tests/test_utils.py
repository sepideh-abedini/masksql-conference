import os
os.environ.setdefault("MAX_COMPLETION_TOKENS", "5000")
from src.pipeline.pipes.new.calc_exec_acc import normalize_res
from src.utils.sql_util import table_to_ddl
from src.utils.str_utils import extract_date_format
from src.pipeline.pipes.experimental.llm_join_hints import (
    extract_code_block as extract_code_block_join_hint,
)
from src.pipeline.pipes.experimental.slm_table_filter import (
    extract_code_block as extract_code_block_table_filter,
)
from src.pipeline.pipes.experimental.tmp_llm_gen import (
    extract_code_block as extract_code_block_tmp,
)


def test_extract_code_block():
    text = """
The question involves [T3] who applied [V1] [T5] in [V2].
Output:
```json
[
  "[T3].[C9] = [T4].[C12]",
  "[T4].[C11] = [T1].[C1]",
  "[T5].[C15] = [T1].[C1]"
]
```
"""
    results = [
        extract_code_block_join_hint(text),
        extract_code_block_table_filter(text),
        extract_code_block_tmp(text),
    ]

    for result in results:
        assert result is not None
        assert "[T3].[C9] = [T4].[C12]" in result
        assert "[T4].[C11] = [T1].[C1]" in result
        assert "[T5].[C15] = [T1].[C1]" in result



def test_extract_date_format():
    assert extract_date_format("2010-01-05") == "YYYY-MM-DD"
    assert extract_date_format("36-38-11") == "Unknown Format"
    assert extract_date_format("31.08.2025") == "DD.MM.YYYY"


def test_table_to_ddl():
    columns = {
        "[id]": {"type": "integer", "primary_key": True},
        "[name]": "text",
    }

    ddl = table_to_ddl("[students]", columns)

    assert "CREATE TABLE [students]" in ddl
    assert "[id] INT PRIMARY KEY" in ddl
    assert "[name] TEXT" in ddl


def test_normalize_res():
    result = [(1.123456789, "HELLO")]

    normalized = normalize_res(result)

    assert normalized == [(1.123457, "hello")]

