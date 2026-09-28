
from src.pipeline.pipes.new.calc_exec_acc import normalize_res
from src.utils.sql_util import table_to_ddl
from src.utils.str_utils import extract_date_format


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

