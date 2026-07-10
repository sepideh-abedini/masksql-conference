import os

from loguru import logger

from src.pipe.processor.mask_options import MaskParams
from src.preempt.tem_encryptor import FixedTemEncryptor

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


class DpTemEncryptor:
    def __init__(self, params: MaskParams):
        logger.info("*" * 10 + "USING DP ENCRYPTION" + "*" * 10)
        logger.info("*" * 10 + f"EPSILON = {params.epsilon}" + "*" * 10)
        logger.info("*" * 10 + f"BETA = {params.beta}" + "*" * 10)
        # tables_vocab_path = os.path.join(SCRIPT_DIR, "domain/tables.padded.json")
        # columns_vocab_path = os.path.join(SCRIPT_DIR, "domain/columns.padded.json")
        # literal_vocab_path = os.path.join(SCRIPT_DIR, "domain/literals.json")
        tables_vocab_path = os.path.join(SCRIPT_DIR, "domain/tables.padded.extra.json")
        columns_vocab_path = os.path.join(SCRIPT_DIR, "domain/columns.padded.extra.json")
        literal_vocab_path = os.path.join(SCRIPT_DIR, "domain/literals.json")
        self.table_encryptor = FixedTemEncryptor(vocab_path=tables_vocab_path, gamma=params.gamma)
        self.column_encryptor = FixedTemEncryptor(vocab_path=columns_vocab_path, gamma=params.gamma)
        self.literal_encryptor = FixedTemEncryptor(vocab_path=literal_vocab_path, gamma=params.gamma)
        logger.info(f"DP encryptor initialized.")
        self.table_decs = {}
        self.column_decs = {}
        self.literal_decs = {}

    def set_per_word_epsilon(self, epsilon: float, num_words: int):
        per_word_epsilon = epsilon / num_words
        logger.info(f"Using PER WORD EPSILON {per_word_epsilon} = {epsilon}/{num_words}")
        for encryptor in [self.table_encryptor, self.column_encryptor, self.literal_encryptor]:
            encryptor.per_word_epsilon = per_word_epsilon

    def encrypt_table(self, per_word_epsilon, table: str) -> str:
        table_enc = self.table_encryptor.enc(per_word_epsilon, table)
        self.table_decs[table_enc] = table
        return table_enc

    def decrypt_table(self, table: str) -> str:
        if table not in self.table_decs:
            raise ValueError(f"'{table}' is not decryption.")
        return self.table_decs[table]

    def encrypt_column(self, per_word_epsilon, column: str) -> str:
        column_enc = self.column_encryptor.enc(per_word_epsilon, column)
        self.column_decs[column_enc] = column
        return column_enc

    def decrypt_column(self, column: str) -> str:
        if column not in self.column_decs:
            raise ValueError(f"'{column}' is not decryption.")
        return self.column_decs[column]

    def encrypt_literal(self, per_word_epsilon, literal: str) -> str:
        literal_enc = self.literal_encryptor.enc(per_word_epsilon, literal)
        self.literal_decs[literal_enc] = literal
        return literal_enc

    def decrypt_literal(self, literal: str) -> str:
        if literal not in self.literal_decs:
            raise ValueError(f"'{literal}' is not decryption.")
        return self.literal_decs[literal]
