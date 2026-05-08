import hashlib
import os

from loguru import logger

from src.old.preempt.encryptor import Encryptor
from src.old.preempt.mask_options import MaskParams

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def get_hash(s: str, trunc: int = 8) -> str:
    h = hashlib.sha256(s.encode()).hexdigest()
    return h[:trunc]


class HashEncryptor(Encryptor):
    def __init__(self, params: MaskParams):
        logger.info("*" * 10 + "USING HASH ENCRYPTION" + "*" * 10)
        self.mapping = dict()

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

    def encrypt_table(self, table: str) -> str:
        return self.encrypt_str(table)

    def decrypt_table(self, table: str) -> str:
        return self.decrypt_str(table)

    def encrypt_column(self, column: str) -> str:
        return self.encrypt_str(column)

    def decrypt_column(self, column: str) -> str:
        return self.decrypt_str(column)

    def encrypt_literal(self, literal: str) -> str:
        return self.encrypt_str(literal)

    def decrypt_literal(self, literal: str) -> str:
        return self.decrypt_str(literal)
