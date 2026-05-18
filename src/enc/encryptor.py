from abc import ABC, abstractmethod


class Encryptor(ABC):
    def normalize_str(self, s: str) -> str:
        return s.strip().strip("[]").strip("'").strip("\"").strip("%").lower()

    def encrypt_table(self, table: str) -> str:
        table_normalized = self.normalize_str(table)
        return self._encrypt_table_internal(table_normalized)

    def encrypt_column(self, column: str) -> str:
        column_normalized = self.normalize_str(column)
        return self._encrypt_column_internal(column_normalized)

    def encrypt_literal(self, literal: str) -> str:
        literal_normalized = self.normalize_str(literal)
        return self._encrypt_literal_internal(literal_normalized)

    def _encrypt_table_internal(self, table: str) -> str:
        pass

    @abstractmethod
    def _encrypt_column_internal(self, column: str) -> str:
        pass

    @abstractmethod
    def _encrypt_literal_internal(self, literal: str) -> str:
        pass
