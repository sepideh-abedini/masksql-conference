from typing import Dict, List, Tuple

from loguru import logger

from src.pipe.det_mask import AddSymbolicQuestion
from src.pipe.processor.mask_options import MaskParams
from src.pipe.utils import replace_str_punc
from src.preempt.dp_tem_encryptor import DpTemEncryptor
from src.preempt.hash_encryptor import HashEncryptor
from src.preempt.madlib_encryptor import MadlibEncryptor
from src.preempt.preempt import PreemptEncryptor
from src.preempt.preempt_merged_domain import MergedPreemptEncryptor


class AddSymbolicQuestionPreempt(AddSymbolicQuestion):
    params: MaskParams

    def __init__(self, encryption: str, params: MaskParams):
        super().__init__(False)
        self.total_values = 0
        self.params = params
        if encryption == "fpe-sep":
            self.encryptor = PreemptEncryptor()
        elif encryption == "fpe-merged":
            self.encryptor = MergedPreemptEncryptor()
        elif encryption == "dp":
            self.encryptor = DpTemEncryptor(params)
        elif encryption == "madlib":
            self.encryptor = MadlibEncryptor(params)
        elif encryption == "hash":
            self.encryptor = HashEncryptor(params)
        else:
            raise RuntimeError(f"Unknown encryption type {encryption}")

    def get_per_word_epsilon(self, row):
        filtered_schema_links = row['filtered_schema_links']
        schema_links = row['schema_links']
        updated_schema_links = self.add_tables_of_columns(schema_links, filtered_schema_links)
        filtered_value_links = row['filtered_value_links']
        all_terms = set(updated_schema_links.keys()).union(set(filtered_value_links.keys()))
        num_words = len(all_terms)
        total_epsilon = self.params.epsilon
        per_word_epsilon = total_epsilon / num_words
        return per_word_epsilon

    def _post_run(self):
        print(f"Total Values: {self.total_values}")

    def get_value_symbol(self, value):
        try:
            symb = self.encryptor.encrypt_literal(value)
            symb = f"{symb}"
        except Exception as e:
            logger.error(f"Failed to encrypt value {value}")
            raise e
        return symb

    def symbolize_value(self, question: str, question_term: str, col_refs: str | List[str],
                        updated_schema_links: Dict[str, str],
                        filtered_value_links: Dict[str, str],
                        symbol_table: Dict[str, str], lemma: bool) -> Tuple[str, str]:
        self.total_values += 1
        value_symbol = self.get_value_symbol(question_term)
        if not isinstance(col_refs, list):
            col_refs = [col_refs]
        column_symbols = []
        for col_ref in col_refs:
            if col_ref in filtered_value_links.values() or f"COLUMN:{col_ref}" in updated_schema_links.values():
                column_symbol = symbol_table[col_ref]
            else:
                column_symbol = col_ref
            column_symbols.append(column_symbol)
        column_symbol = ",".join(column_symbols)
        self.vid += 1
        evidence = f"{value_symbol} is a value of the column {column_symbol}"
        self.value_dict[value_symbol] = question_term
        if lemma:
            symbolic_question = self.su.replace_str_lemma(question, question_term, value_symbol)
        else:
            symbolic_question = replace_str_punc(question, question_term, value_symbol)
        if question != symbolic_question:
            symbolic_question = f"{symbolic_question}; {evidence}"
        return symbolic_question, value_symbol
