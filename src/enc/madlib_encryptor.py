import os

from loguru import logger

from src.pipe.processor.mask_options import MaskParams
from src.preempt.encryptor import Encryptor
from src.preempt.madlib import Madlib

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


class MadlibEncryptor(Encryptor):
    def __init__(self, params: MaskParams):
        logger.info("*" * 10 + "USING DP ENCRYPTION" + "*" * 10)
        logger.info("*" * 10 + f"EPSILON = {params.epsilon}" + "*" * 10)
        logger.info("*" * 10 + f"BETA = {params.beta}" + "*" * 10)
        tables_vocab_path = os.path.join(SCRIPT_DIR, "domain/tables.padded.json")
        columns_vocab_path = os.path.join(SCRIPT_DIR, "domain/columns.padded.json")
        literal_vocab_path = os.path.join(SCRIPT_DIR, "domain/literals.json")
        self.table_encryptor = Madlib(vocab_path=tables_vocab_path, per_word_epsilon=params.epsilon)
        self.column_encryptor = Madlib(vocab_path=columns_vocab_path, per_word_epsilon=params.epsilon)
        self.literal_encryptor = Madlib(vocab_path=literal_vocab_path, per_word_epsilon=params.epsilon)
        self.table_decs = {}
        self.column_decs = {}
        self.literal_decs = {}
        logger.info(f"MADLIB encryptor initialized.")


    def set_per_word_epsilon(self, epsilon: float, num_words: int):
        logger.info(f"Using PER WORD EPSILON MADLIB {self.table_encryptor.per_word_epsilon}")

    def encrypt_table(self, table: str) -> str:
        table_enc = self.table_encryptor.enc(table)
        self.table_decs[table_enc] = table
        return table_enc

    def decrypt_table(self, table: str) -> str:
        if table not in self.table_decs:
            raise ValueError(f"'{table}' is not decryption.")
        return self.table_decs[table]

    def encrypt_column(self, column: str) -> str:
        column_enc = self.column_encryptor.enc(column)
        self.column_decs[column_enc] = column
        return column_enc

    def decrypt_column(self, column: str) -> str:
        if column not in self.column_decs:
            raise ValueError(f"'{column}' is not decryption.")
        return self.column_decs[column]

    def encrypt_literal(self, literal: str) -> str:
        literal_enc = self.literal_encryptor.enc(literal)
        self.literal_decs[literal_enc] = literal
        return literal_enc

    def decrypt_literal(self, literal: str) -> str:
        if literal not in self.literal_decs:
            raise ValueError(f"'{literal}' is not decryption.")
        return self.literal_decs[literal]
