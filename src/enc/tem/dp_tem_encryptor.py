from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.enc.encryptor import Encryptor
from src.enc.tem.tem_encryptor import FixedTemEncryptor


class DpTemEncryptor(Encryptor):
    def __init__(self, conf: ExperimentConfig, per_word_epsilon: float):
        super().__init__()
        if conf.gamma is None:
            raise ValueError("Gamma must be specified for DP encryption.")
        logger.debug("*" * 10 + f"EPSILON = {per_word_epsilon}" + "*" * 10)
        self.per_word_epsilon = per_word_epsilon
        self.table_encryptor = FixedTemEncryptor(
            vocab_path=conf.tables_vocab_path, gamma=conf.gamma
        )
        self.column_encryptor = FixedTemEncryptor(
            vocab_path=conf.columns_vocab_path, gamma=conf.gamma
        )
        self.literal_encryptor = FixedTemEncryptor(
            vocab_path=conf.literals_vocab_path, gamma=conf.gamma
        )

    def _encrypt_table_internal(self, table: str) -> str:
        return self.table_encryptor.enc(table, self.per_word_epsilon)

    def _encrypt_column_internal(self, column: str) -> str:
        return self.column_encryptor.enc(column, self.per_word_epsilon)

    def _encrypt_literal_internal(self, literal: str) -> str:
        return self.literal_encryptor.enc(literal, self.per_word_epsilon)
