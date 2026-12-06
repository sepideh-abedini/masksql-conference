import hashlib

from src.enc.encryptor import Encryptor


def get_hash(s: str, trunc: int = 8) -> str:
    h = hashlib.sha256(s.encode()).hexdigest()
    return h[:trunc]


class HashEncryptor(Encryptor):
    def encrypt_str(self, s: str) -> str:
        return get_hash(s)

    def _encrypt_table_internal(self, table: str) -> str:
        return self.encrypt_str(table)

    def _encrypt_column_internal(self, column: str) -> str:
        return self.encrypt_str(column)

    def _encrypt_literal_internal(self, literal: str) -> str:
        return self.encrypt_str(literal)
