import os

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.enc.encryptor import Encryptor
from src.enc.tem_gamma import TemGamma


class TemEncryptor(Encryptor):
    def __init__(self, conf: ExperimentConfig):
        logger.info("*" * 10 + "USING DP ENCRYPTION" + "*" * 10)
        logger.info("*" * 10 + f"EPSILON = {conf.epsilon}" + "*" * 10)
        logger.info("*" * 10 + f"BETA = {conf.beta}" + "*" * 10)
        tables_vocab_path = os.path.join(conf.domain_dir, "tables.padded.json")
        columns_vocab_path = os.path.join(conf.domain_dir, "columns.padded.json")
        literal_vocab_path = os.path.join(conf.domain_dir, "literals.json")
        self.table_encryptor = TemGamma(vocab_path=tables_vocab_path, per_word_epsilon=conf.epsilon,
                                        gamma=conf.gamma)
        self.column_encryptor = TemGamma(vocab_path=columns_vocab_path, per_word_epsilon=conf.epsilon,
                                         gamma=conf.gamma)
        self.literal_encryptor = TemGamma(vocab_path=literal_vocab_path, per_word_epsilon=conf.epsilon,
                                          gamma=conf.gamma)
        self.table_decs = {}
        self.column_decs = {}
        self.literal_decs = {}

    def set_per_word_epsilon(self, epsilon: float, num_words: int):
        per_word_epsilon = epsilon / num_words
        logger.debug(f"Using PER WORD EPSILON {per_word_epsilon} = {epsilon}/{num_words}")
        for encryptor in [self.table_encryptor, self.column_encryptor, self.literal_encryptor]:
            encryptor.per_word_epsilon = per_word_epsilon

    def _encrypt_table_internal(self, table: str) -> str:
        table_enc = self.table_encryptor.enc(table)
        self.table_decs[table_enc] = table
        return table_enc

    def decrypt_table(self, table: str) -> str:
        if table not in self.table_decs:
            raise ValueError(f"'{table}' is not decryption.")
        return self.table_decs[table]

    def _encrypt_column_internal(self, column: str) -> str:
        column_enc = self.column_encryptor.enc(column)
        self.column_decs[column_enc] = column
        return column_enc

    def decrypt_column(self, column: str) -> str:
        if column not in self.column_decs:
            raise ValueError(f"'{column}' is not decryption.")
        return self.column_decs[column]

    def _encrypt_literal_internal(self, literal: str) -> str:
        literal_enc = self.literal_encryptor.enc(literal)
        self.literal_decs[literal_enc] = literal
        return literal_enc

    def decrypt_literal(self, literal: str) -> str:
        if literal not in self.literal_decs:
            raise ValueError(f"'{literal}' is not decryption.")
        return self.literal_decs[literal]
