from loguru import logger

from src.enc.encryptor import Encryptor


class MaskEncryptor(Encryptor):
    tid: int
    cid: int
    vid: int

    def __init__(self) -> None:
        super().__init__()
        self.tid = 1
        self.cid = 1
        self.vid = 1
        logger.debug("Mask Encryptor initialized")

    def _encrypt_table_internal(self, table: str) -> str:
        symbol = f"[T{self.tid}]"
        self.tid += 1
        return symbol

    def _encrypt_column_internal(self, column: str) -> str:
        symbol = f"[C{self.cid}]"
        self.cid += 1
        return symbol

    def _encrypt_literal_internal(self, literal: str) -> str:
        symbol = f"[V{self.vid}]"
        self.vid += 1
        return symbol
