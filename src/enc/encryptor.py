from abc import ABC, abstractmethod
from typing import Callable

from loguru import logger

from src.utils.str_utils import remove_bracket


class Encryptor(ABC):
    enc_to_actual: dict[str, list[str]]
    enc_to_actual_unique: dict[str, str]

    def __init__(self) -> None:
        self.enc_to_actual = {}
        self.enc_to_actual_unique = {}

    @staticmethod
    def normalize_str(s: str) -> str:
        s = s.strip().strip("'").strip('"').strip("%").lower()
        return remove_bracket(s)

    def enc_str(self, encrypt_method: Callable[[str], str], s: str) -> str:
        s = self.normalize_str(s)
        e = encrypt_method(s)
        if e in self.enc_to_actual:
            if s not in self.enc_to_actual[e]:
                unique_id = len(self.enc_to_actual[e])
                self.enc_to_actual[e].append(s)
                logger.warning(f"Collision! {s}, {self.enc_to_actual[e]} -> {e}")
                e = f"[{e}]_{unique_id}"
        else:
            self.enc_to_actual[e] = [s]

        self.enc_to_actual_unique[e] = s
        return e

    def encrypt_table(self, table: str) -> str:
        return self.enc_str(self._encrypt_table_internal, table)

    def encrypt_column(self, column: str) -> str:
        return self.enc_str(self._encrypt_column_internal, column)

    def encrypt_literal(self, literal: str) -> str:
        return self.enc_str(self._encrypt_literal_internal, literal)

    @abstractmethod
    def _encrypt_table_internal(self, table: str) -> str:
        pass

    @abstractmethod
    def _encrypt_column_internal(self, column: str) -> str:
        pass

    @abstractmethod
    def _encrypt_literal_internal(self, literal: str) -> str:
        pass
