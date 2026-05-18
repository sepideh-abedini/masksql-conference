from abc import ABC, abstractmethod


class Encryptor(ABC):
    @abstractmethod
    def encrypt_table(self, table: str) -> str:
        pass

    @abstractmethod
    def decrypt_table(self, table: str) -> str:
        pass

    @abstractmethod
    def encrypt_column(self, column: str) -> str:
        pass

    @abstractmethod
    def decrypt_column(self, column: str) -> str:
        pass

    @abstractmethod
    def encrypt_literal(self, literal: str) -> str:
        pass

    @abstractmethod
    def decrypt_literal(self, literal: str) -> str:
        pass
