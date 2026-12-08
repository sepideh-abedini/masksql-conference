from typing import Dict, List, Tuple, Union

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchema
from src.enc.encryptor import Encryptor
from src.enc.mask_encryptor import MaskEncryptor
from src.masksql_types import SchemaLinks
from src.pipeline.stage import PipelineStage, StateUpdate, provides, requires
from src.store.dp_repo_new import Datapoint
from src.utils.str_utils import extract_date_format
from src.utils.utils import replace_str_punc


@requires({"schema_links", "db_id_refs", "value_links", "actual_to_symbol"})
@provides(
    {
        "masked_terms",
        "masked_terms_dict",
        "symbolic_question",
        "masked",
        "symbol_to_value",
        "masked_to_links",
        "symbol_to_actual_list",
    }
)
class AddSymbolicQuestion(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    def get_symbol(
        self, schema_items: str | list[str], symbol_table: Dict[str, str]
    ) -> str:
        if not isinstance(schema_items, list):
            schema_items = [schema_items]
        symbols = []
        for schema_item_format in schema_items:
            schema_item_parts = schema_item_format.split(":")
            schema_item = schema_item_parts[1]
            symbol = symbol_table.get(schema_item)
            if symbol is not None:
                symbols.append(symbol)
        return ",".join(symbols)

    def symbolize_term(
        self,
        question: str,
        question_term: str,
        schema_items: str | list[str],
        symbol_table: Dict[str, str],
    ) -> Tuple[str, str]:
        symbol = self.get_symbol(schema_items, symbol_table)
        if symbol is None:
            logger.error(f"Symbol is none for {schema_items}")
        symbolic_question = replace_str_punc(question, question_term, symbol)
        return symbolic_question, symbol

    def symbolize_value(
        self,
        encryptor: Encryptor,
        question: str,
        question_term: str,
        col_refs: str | List[str],
        updated_schema_links: SchemaLinks,
        filtered_value_links: SchemaLinks,
        symbol_table: Dict[str, str],
        schema: DatabaseSchema,
    ) -> Tuple[str, str, str]:
        value_symbol = encryptor.encrypt_literal(question_term)
        if not isinstance(col_refs, list):
            col_refs = [col_refs]
        column_symbols = []
        for col_ref in col_refs:
            if (
                col_ref in filtered_value_links.values()
                or f"COLUMN:{col_ref}" in updated_schema_links.values()
            ):
                column_symbol = symbol_table.get(col_ref, col_ref)
            else:
                column_symbol = col_ref
            column_symbols.append(column_symbol)
        column_symbol = ",".join(column_symbols)
        col_ref = col_refs[0]
        table_name = col_ref.split(".")[0]
        col_name = col_ref.split(".")[1]
        evidence = f"{value_symbol} is a value of the column {column_symbol}"
        table_data = schema.tables.get(table_name)
        if table_data:
            col_data = table_data.get(col_name)
            if isinstance(col_data, str) and "date" in col_data:
                date_format = extract_date_format(question_term)
                evidence += f" and is in the format {date_format}"
        self.value_dict[value_symbol] = question_term
        symbolic_question = replace_str_punc(question, question_term, value_symbol)
        if question != symbolic_question:
            symbolic_question = f"{symbolic_question}; {evidence}"
        return symbolic_question, value_symbol, column_symbol

    def add_tables_of_columns(
        self,
        schema_links: SchemaLinks,
        filtered_schema_links: SchemaLinks,
    ) -> SchemaLinks:
        updated_schema_links = filtered_schema_links.copy()
        tables = set()
        for schema_items in filtered_schema_links.values():
            if schema_items is None:
                logger.warning(f"Invalid schema item: {schema_items}")
                continue
            if isinstance(schema_items, list):
                schema_items_list = schema_items
            else:
                schema_items_list = [schema_items]
            for schema_item in schema_items_list:
                if schema_item.startswith("COLUMN"):
                    col_ref = schema_item.split(":")[1]
                    table_name = col_ref.split(".")[0]
                    tables.add(table_name)

        for question_term, schema_items in schema_links.items():
            if isinstance(schema_items, list):
                schema_items_list = schema_items
            else:
                schema_items_list = [schema_items]

            for schema_item in schema_items_list:
                if schema_item.startswith("TABLE"):
                    assert len(schema_items_list) == 1
                    table_name = schema_item.split(":")[1]
                    if table_name in tables:
                        updated_schema_links[question_term] = schema_item
        return updated_schema_links

    def _get_encryptor(self, d: Datapoint) -> Encryptor:
        return MaskEncryptor()

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        encryptor = self._get_encryptor(d)
        self.value_dict: Dict[str, str] = {}
        if row.db_schema is None:
            return {}
        schema = DatabaseSchema.from_yaml(row.db_schema)
        schema_links = row.schema_links or {}
        filtered_schema_links = row.schema_links or {}
        db_id_refs = row.db_id_refs or []
        question = d.input.question
        symbol_table = row.actual_to_symbol or {}
        updated_schema_links = self.add_tables_of_columns(
            schema_links, filtered_schema_links
        )
        masked_terms: Dict[str, str] = {}
        masked_to_link: Dict[str, Union[str, List[str]]] = {}
        symbol_to_actual: Dict[str, List[str]] = {}

        symbolic_question = question
        masked = 0

        filtered_value_links = row.value_links or {}

        value_links = row.value_links
        if isinstance(value_links, (list, str)):
            logger.warning(f"Invalid value links: {value_links}")

        if isinstance(filtered_value_links, (list, str)):
            logger.warning(f"Invalid value links: {filtered_value_links}")
            filtered_value_links = {}

        sorted_value_terms = sorted(filtered_value_links.keys(), key=len, reverse=True)
        sorted_schema_terms = sorted(updated_schema_links.keys(), key=len, reverse=True)

        for question_term in sorted_value_terms:
            schema_items = filtered_value_links[question_term]
            try:
                prev_q = symbolic_question
                symbolic_question, value_symbol, col_symbol = self.symbolize_value(
                    encryptor,
                    symbolic_question,
                    question_term,
                    schema_items,
                    updated_schema_links,
                    filtered_value_links,
                    symbol_table,
                    schema,
                )
                if prev_q != symbolic_question:
                    masked_to_link[question_term] = schema_items
                    symbol_to_actual.setdefault(value_symbol, []).append(question_term)
                    symbol_to_actual.setdefault(col_symbol, []).append(question_term)
                    masked += 1
            except Exception as e:
                logger.error(
                    f"Failed to mask VALUE {question_term}:{schema_items}, error={e} "
                )

        for question_term in sorted_schema_terms:
            schema_items = updated_schema_links[question_term]
            try:
                prev_q = symbolic_question
                symbolic_question, symbol = self.symbolize_term(
                    symbolic_question, question_term, schema_items, symbol_table
                )
                if prev_q != symbolic_question:
                    masked_terms[question_term] = symbol
                    symbol_to_actual.setdefault(symbol, []).append(question_term)
                    if isinstance(schema_items, list):
                        schema_items_list = schema_items
                    else:
                        schema_items_list = [schema_items]
                    schema_refs = [v.split(":")[1] for v in schema_items_list]
                    masked_to_link[question_term] = (
                        schema_refs if len(schema_refs) > 1 else schema_refs[0]
                    )
                    masked += 1
            except Exception as e:
                logger.error(
                    f"Failed to mask {question_term}:{schema_items}, error={e} "
                )

        symbol = "[DB_NAME]"
        for question_term in db_id_refs:
            try:
                prev_q = symbolic_question
                symbolic_question = replace_str_punc(
                    symbolic_question, question_term, symbol
                )
                if prev_q != symbolic_question:
                    masked_terms[question_term] = symbol
                    symbol_to_actual.setdefault(symbol, []).append(question_term)
                    masked += 1
            except Exception as e:
                logger.error(f"Failed to mask {question_term}:{symbol}, error={e} ")

        return {
            "symbolic_question": symbolic_question,
            "symbol_to_value": self.value_dict,
            "symbol_to_actual_list": symbol_to_actual,
            "masked": masked,
            "masked_terms": list(masked_terms.keys()),
            "masked_terms_dict": masked_terms,
            "masked_to_links": masked_to_link,
        }
