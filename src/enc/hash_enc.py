import hashlib

from src.enc.encryptor import Encryptor
from loguru import logger


def get_hash(s: str, trunc: int = 8) -> str:
    h = hashlib.sha256(s.encode()).hexdigest()
    return h[:trunc]


class HashEncryptor(Encryptor):
    def __init__(self):
        self.mapping = dict()
        logger.info("Hash Encryptor initialized")

    def encrypt_str(self, s: str):
        h = get_hash(s)
        if h in self.mapping:
            existing_val = self.mapping[h]
            if existing_val != s:
                raise RuntimeError(f"Hash collision! {s}, {h}->{self.mapping[h]}")
        self.mapping[h] = s
        return h

    def decrypt_str(self, h: str):
        return self.mapping[h]

    def _encrypt_table_internal(self, table: str) -> str:
        return self.encrypt_str(table)

    def _encrypt_column_internal(self, column: str) -> str:
        return self.encrypt_str(column)

    def _encrypt_literal_internal(self, literal: str) -> str:
        return self.encrypt_str(literal)
