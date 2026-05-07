from typing import Dict, List, Tuple

from loguru import logger
from src.conf.expr_conf_tpl import ExperimentConfig
from src.old.det_mask import AddSymbolicQuestion
from src.utils.utils import replace_str_punc

# from src.pipe.processor.mask_options import MaskParams
# from src.preempt.dp_encryptor import DpEncryptor
# from src.preempt.hash_encryptor import HashEncryptor
# from src.preempt.preempt import PreemptEncryptor
# from src.preempt.preempt_merged_domain import MergedPreemptEncryptor
MaskParams = None # TODO: fix imports
DpEncryptor = None
HashEncryptor = None
PreemptEncryptor = None
MergedPreemptEncryptor = None


class AddSymbolicQuestionPreempt(AddSymbolicQuestion):
    params: MaskParams

    def __init__(self, conf: ExperimentConfig, encryption: str, params: MaskParams):
        super().__init__(conf)
        self.params = params
        if encryption == "fpe-sep":
            self.encryptor = PreemptEncryptor()
        elif encryption == "fpe-merged":
            self.encryptor = MergedPreemptEncryptor()
        elif encryption == "dp":
            self.encryptor = DpEncryptor(params)
        elif encryption == "hash":
            self.encryptor = HashEncryptor(params)
        else:
            # raise RuntimeError(f"Unknown encryption type {encryption}")
            self.encryptor = None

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
        if isinstance(self.encryptor, DpEncryptor):
            all_terms = set(updated_schema_links.keys()).union(set(filtered_value_links.keys()))
            self.encryptor.set_per_word_epsilon(self.params.epsilon, len(all_terms))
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
