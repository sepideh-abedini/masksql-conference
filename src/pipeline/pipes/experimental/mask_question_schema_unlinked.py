"""Module for masking question and schema without considering schema links"""
import re

from loguru import logger
import random
from typing import Any

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.stage import provides, requires, StateUpdate, PipelineStage
from src.store.dp_repo_new import Datapoint
from src.utils.utils import find_str_punc, replace_str_punc_once, replace_str_punc, fix_sql_brackets


class SequenceGen:
    def __init__(self, low: int, high: int, str_tpl: str) -> None:
        self.last_id = 0
        ids = list(range(low, high))
        random.shuffle(ids)
        self.ids = [str_tpl.format(i) for i in ids]

    def next(self):
        if self.last_id >= len(self.ids):
            raise RuntimeError("Sequence is exhausted")
        i = self.ids[self.last_id]
        self.last_id += 1
        return i


class Sequencer:
    def __init__(self):
        self.table_seq = SequenceGen(20, 200, "[T{}]")
        self.val_seq = SequenceGen(10, 999, "[V{}]")
        self.col_seq = SequenceGen(10, 999, "[C{}]")

    def next_table(self):
        return self.table_seq.next()

    def next_col(self):
        return self.col_seq.next()

    def next_val(self):
        return self.val_seq.next()


@requires({'db_schema', 'actual_to_symbol', 'schema_links', 'value_links'})
@provides({'symbolic_schema', 'symbol_to_actual', 'masked_terms', 'symbolic_question', 'masked', 'symbol_to_value',
           'masked_to_links'})
class AddSymbolicSchemaAndQuestion(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path, conf.database_dir)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        schema = DatabaseSchema.from_yaml(row.db_schema)

        schema_links = row.schema_links
        value_links = row.value_links

        question = d.input.question
        sequencer = Sequencer()
        symbolic_schema, reverse_dict = self.get_symb_schema(schema, sequencer)
        symbolic_question, to_value, question_reverse_dict, masked_terms = self.get_symbolic_question(question,
                                                                                                      schema_links,
                                                                                                      value_links,
                                                                                                      sequencer
                                                                                                      )
        for symbol, name in reverse_dict.items():
            assert symbol not in question_reverse_dict
        reverse_dict = reverse_dict | question_reverse_dict
        # print("Q:", question)
        # print("M:", symbolic_question)
        # print("U:", self.unmask_question(symbolic_question, reverse_dict, to_value))
        # print("V:", to_value)
        return {
            "symbolic_schema": symbolic_schema.to_yaml(),
            "symbol_to_actual": reverse_dict,
            "masked_terms": masked_terms,
            "symbolic_question": symbolic_question,
            "masked": len(masked_terms),
            "symbol_to_value": to_value,
            "masked_to_links": dict()
        }
        symbolic = SymbolicSchemaAndQuestion(
            **row.symbolic.dict(),
            db_schema=symbolic_schema.to_yaml(),
            reverse_dict=reverse_dict,
            question=symbolic_question,
            to_value=to_value,
            masked=len(masked_terms),
            masked_terms=masked_terms
        )
        return self.Model(**row.dict(exclude={"symbolic"}), symbolic=symbolic)

    def unmask_question(self, symbolic_question: str, reverse_dict: dict[str, str], to_value: dict[str, str]) -> str:
        for symbol, name in reverse_dict.items():
            if "." not in symbol:
                symbolic_question = replace_str_punc(symbolic_question, symbol, name)

        for symbol, name in reverse_dict.items():
            symbolic_question = replace_str_punc(symbolic_question, symbol, name)

        for symbol, value in to_value.items():
            if find_str_punc(symbolic_question, value):
                value = find_str_punc(symbolic_question, value)
            symbolic_question = replace_str_punc(symbolic_question, symbol, value)

        for symbol, name in reverse_dict.items():
            if "." in symbol and "." in name:
                col_symbol = symbol.split(".")[1]
                col = name.split(".")[1]
                symbolic_question = re.sub(
                    r"(?<=\.){}(?!\w)".format(re.escape(col_symbol)),
                    col,
                    symbolic_question,
                    flags=re.IGNORECASE
                )
        if "[[" in symbolic_question or "]]" in symbolic_question:
            symbolic_question = fix_sql_brackets(symbolic_question)
        return symbolic_question

    def symbolize_term(
            self,
            question: str,
            question_term: str,
            schema_items: str,
            reverse_dict: dict[str, str],
            sequencer: Sequencer
    ) -> str:
        symbols = []
        if not isinstance(schema_items, list):
            schema_items = [schema_items]
        for schema_item in schema_items:
            if "TABLE:" in schema_item:
                symbol = sequencer.next_table()
            else:
                symbol = sequencer.next_col()
            symbols.append(symbol)
        schema_symbol = ",".join(symbols)
        reverse_dict[schema_symbol] = question_term
        symbolic_question = replace_str_punc_once(question, question_term, schema_symbol)
        return symbolic_question

    def symbolize_value(
            self,
            question: str,
            question_term: str,
            to_value: dict[str, str],
            sequencer: Sequencer
    ) -> str:
        val_symbol = sequencer.next_val()
        col_symbol = sequencer.next_col()
        symbolic_question = replace_str_punc_once(question, question_term, val_symbol)
        if symbolic_question != question:
            to_value[val_symbol] = question_term
        evidence = f"{val_symbol} is a value of the column {col_symbol}"
        return f"{symbolic_question}; {evidence}"

    def get_symbolic_question(self, question, schema_links, value_links, sequencer: Sequencer) -> tuple[
        str, dict[str, str], dict[str, str], list[str]]:
        masked_terms = []
        symbolic_question = question
        masked = 0
        to_value = dict()
        reverse_dict = {}

        sorted_value_terms = list(sorted(value_links.keys(), key=len, reverse=True))
        sorted_schema_terms = list(sorted(schema_links.keys(), key=len, reverse=True))

        for question_term in sorted_value_terms:
            while find_str_punc(symbolic_question, question_term):
                try:
                    last_q = symbolic_question
                    symbolic_question = self.symbolize_value(symbolic_question, question_term, to_value, sequencer)
                    if symbolic_question == last_q:
                        raise RuntimeError("Question masking is stuck!")
                    masked_terms.append(question_term)
                    masked += 1
                except Exception as e:
                    logger.warning(
                        f"[yellow]⚠  Mask failed[/yellow] [dim]{question_term}[/dim] → {e}"
                    )

        for question_term in sorted_schema_terms:
            schema_items = schema_links[question_term]
            while find_str_punc(symbolic_question, question_term):
                try:
                    pre_q = symbolic_question
                    symbolic_question = self.symbolize_term(symbolic_question, question_term, schema_items,
                                                            reverse_dict,
                                                            sequencer)
                    if pre_q == symbolic_question:
                        raise RuntimeError("Question masking is stuck!")
                    masked_terms.append(question_term)
                    masked += 1
                except Exception as e:
                    logger.warning(
                        f"[yellow]⚠  Mask failed[/yellow] [dim]{question_term}[/dim] → {e}"
                    )

        return symbolic_question, to_value, reverse_dict, masked_terms

    def get_symbolic_col_data(self, col_data: str | dict[str, Any], symbolic_table: dict[str, str]) -> str | dict[
        str, Any]:
        symbolic_col_data: str | dict[str, Any]
        if isinstance(col_data, dict) and "foreign_key" in col_data:
            symbolic_col_data = col_data.copy()
            foreign_col_ref = symbolic_col_data["foreign_key"]
            symbolic_col_data["foreign_key"] = symbolic_table[foreign_col_ref]
        else:
            symbolic_col_data = col_data
        return symbolic_col_data

    def get_symb_schema(self, schema: DatabaseSchema, sequencer: Sequencer) -> tuple[DatabaseSchema, dict[str, str]]:
        symbolic_schema = DatabaseSchema()
        symbol_table = {}
        reverse_dict = {}
        for table_name, columns in list(schema.tables.items()):
            symbolic_columns = {}
            table_symbol = sequencer.next_table()
            symbol_table[table_name] = table_symbol
            reverse_dict[table_symbol] = table_name
            for col_name, col_data in columns.items():
                col_ref = f"{table_name}.{col_name}"
                col_symbol = sequencer.next_col()
                reverse_dict[f"{table_symbol}.{col_symbol}"] = col_ref
                reverse_dict[col_symbol] = col_ref
                symbolic_columns[col_symbol] = col_data
                symbol_table[f"{table_name}.{col_name}"] = col_symbol
            symbolic_schema.tables[table_symbol] = symbolic_columns
        for table_name, columns in symbolic_schema.tables.items():
            for col_name, col_data in columns.items():
                columns[col_name] = self.get_symbolic_col_data(col_data, symbol_table)
        return symbolic_schema, reverse_dict
