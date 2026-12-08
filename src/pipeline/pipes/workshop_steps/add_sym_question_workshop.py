from typing import Dict, List, Union

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchema
from src.masksql_types import SchemaLinks
from src.pipeline.stage import PipelineStage, StateUpdate, provides, requires
from src.store.dp_repo_new import Datapoint
from src.utils.str_utils import extract_date_format
from src.utils.utils import replace_str, replace_str_punc


@requires({"schema_links", "value_links", "actual_to_symbol"})
@provides(
    {
        "masked_terms",
        "symbolic_question",
        "masked",
        "symbol_to_value",
        "masked_to_links",
        "symbol_to_actual_list",
    }
)
class AddSymbolicQuestionWorkshop(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    def get_symbol(
        self, schema_items: Union[List[str], str], symbol_table: Dict[str, str]
    ) -> str:
        if not isinstance(schema_items, list):
            schema_items = [schema_items]
        symbols: list[str | None] = []
        for schema_item in schema_items:
            schema_item_parts = schema_item.split(":")
            schema_item_name = schema_item_parts[1]
            symbol = symbol_table.get(schema_item_name)
            symbols.append(symbol)
        return ",".join(str(s) for s in symbols if s is not None)

    def symbolize_term(
        self,
        question: str,
        question_term: str,
        schema_items: str,
        symbol_table: Dict[str, str],
    ) -> tuple[str, str]:
        symbol = self.get_symbol(schema_items, symbol_table)
        return replace_str(question, question_term, symbol), symbol

    def symbolize_value(
        self,
        question: str,
        question_term: str,
        column_ref: str,
        updated_schema_links: Dict[str, str],
        filtered_value_links: Dict[str, str],
        symbol_table: Dict[str, str],
        schema: DatabaseSchema,
    ) -> tuple[str, str, str]:
        value_symbol = f"[V{self.vid}]"
        if (
            column_ref in filtered_value_links.values()
            or f"COLUMN:{column_ref}" in updated_schema_links.values()
        ):
            column_symbol = symbol_table[column_ref]
        else:
            column_symbol = column_ref

        self.vid += 1
        evidence = f"{value_symbol} is a value of the column {column_symbol}"

        table_name = column_ref.split(".", maxsplit=1)[0]
        col_name = column_ref.split(".")[1]
        col_data = schema.tables[table_name][col_name]
        if isinstance(col_data, str) and "date" in col_data:
            date_format = extract_date_format(question_term)
            evidence += f" and is in the format {date_format}"

        self.value_dict[value_symbol] = question_term
        symbolic_question = replace_str(question, question_term, value_symbol)
        return f"{symbolic_question}; {evidence}", value_symbol, column_symbol

    def add_tables_of_columns(
        self, schema_links: SchemaLinks, filtered_schema_links: SchemaLinks
    ) -> SchemaLinks:
        updated_schema_links = filtered_schema_links.copy()
        tables = set()
        for schema_items in filtered_schema_links.values():
            if schema_items is None:
                logger.warning(f"Invalid schema item: {schema_items}")
                continue
            items = (
                [schema_items] if not isinstance(schema_items, list) else schema_items
            )
            for schema_item in items:
                if schema_item.startswith("COLUMN"):
                    col_ref = schema_item.split(":")[1]
                    table_name = col_ref.split(".")[0]
                    tables.add(table_name)

        for question_term, schema_items in schema_links.items():
            items = (
                [schema_items] if not isinstance(schema_items, list) else schema_items
            )
            for schema_item in items:
                if schema_item.startswith("TABLE"):
                    assert len(items) == 1
                    table_name = schema_item.split(":")[1]
                    if table_name in tables:
                        updated_schema_links[question_term] = schema_item
        return updated_schema_links

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        db_schema = d.state.db_schema
        assert db_schema is not None
        schema = DatabaseSchema.from_yaml(db_schema)
        symbol_to_actual_list: dict[str, list[str]] = {}
        self.vid: int = 1
        self.value_dict: dict[str, str] = {}
        filtered_schema_links = d.state.schema_links
        assert filtered_schema_links is not None
        schema_links = d.state.schema_links
        assert schema_links is not None
        question = d.input.question
        symbol_table = d.state.actual_to_symbol
        assert symbol_table is not None
        db_id_refs = d.state.db_id_refs
        assert db_id_refs is not None
        updated_schema_links = self.add_tables_of_columns(
            schema_links, filtered_schema_links
        )
        masked_terms = []

        symbolic_question = question
        masked = 0

        value_links = d.state.value_links
        assert value_links is not None
        filtered_value_links = d.state.value_links
        assert filtered_value_links is not None

        if isinstance(value_links, (list, str)):
            logger.warning(f"Invalid value links: {value_links}")
            value_links = {}

        if isinstance(filtered_value_links, (list, str)):
            logger.warning(f"Invalid value links: {filtered_value_links}")
            filtered_value_links = {}

        sorted_value_terms = sorted(value_links.keys(), key=len, reverse=True)
        sorted_schema_terms = sorted(updated_schema_links.keys(), key=len, reverse=True)

        for question_term in sorted_value_terms:
            schema_item = value_links[question_term]
            try:
                prev_q = symbolic_question
                symbolic_question, value_symbol, col_symbol = self.symbolize_value(
                    symbolic_question,
                    question_term,
                    schema_item,
                    updated_schema_links,
                    filtered_value_links,
                    symbol_table,
                    schema,
                )
                if prev_q != symbolic_question:
                    symbol_to_actual_list.setdefault(value_symbol, []).append(
                        question_term
                    )
                    symbol_to_actual_list.setdefault(col_symbol, []).append(
                        question_term
                    )
                    masked_terms.append(question_term)
                    masked += 1
            except Exception as e:
                logger.error(f" Mask failed {question_term}: {e}")

        for question_term in sorted_schema_terms:
            schema_items = updated_schema_links[question_term]
            try:
                prev_q = symbolic_question
                symbolic_question, symbol = self.symbolize_term(
                    symbolic_question, question_term, schema_items, symbol_table
                )
                if prev_q != symbolic_question:
                    symbol_to_actual_list.setdefault(symbol, []).append(question_term)
                    masked_terms.append(question_term)
                    masked += 1
            except Exception as e:
                logger.error(f" Mask failed {question_term}: {e}")

        symbol = "[DB_NAME]"
        for question_term in db_id_refs:
            try:
                prev_q = symbolic_question
                symbolic_question = replace_str_punc(
                    symbolic_question, question_term, symbol
                )
                if prev_q != symbolic_question:
                    masked_terms.append(question_term)
                    symbol_to_actual_list.setdefault(symbol, []).append(question_term)
                    masked += 1
            except Exception as e:
                logger.error(f"Failed to mask {question_term}:{symbol}, error={e} ")

        return {
            "symbolic_question": symbolic_question,
            "symbol_to_value": self.value_dict,
            "masked": masked,
            "masked_terms": masked_terms,
            "masked_to_links": {},
            "symbol_to_actual_list": symbol_to_actual_list,
        }
