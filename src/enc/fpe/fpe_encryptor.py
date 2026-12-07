import os

from loguru import logger
from src.enc.fpe.ff3 import FF3Cipher

from src.conf.expr_conf_tpl import ExperimentConfig
from src.enc.encryptor import Encryptor
from src.enc.string_repo import StringRepo


def pad_num(i: int, size: int) -> str:
    return str(i).zfill(size)


KEY = "EF4359D8D580AA4F7F036D6F04FC6A94"
TWEAK = "D8E7920AFA330A73"

script_dir = os.path.dirname(os.path.abspath(__file__))


class FpeEncryptor(Encryptor):
    table_domain: StringRepo
    column_domain: StringRepo
    literal_domain: StringRepo

    def __init__(self, conf: ExperimentConfig):
        super().__init__()
        logger.info("*" * 10 + "USING SEPARATE DOMAIN PREEMPT ENCRYPTION" + "*" * 10)
        self.table_domain = StringRepo.create(conf.tables_vocab_path)
        self.column_domain = StringRepo.create(conf.columns_vocab_path)
        self.literal_domain = StringRepo.create(conf.literals_vocab_path)
        self.cipher_fn = FF3Cipher(KEY, TWEAK, allow_small_domain=True, radix=10)

    def _encrypt_table_internal(self, table: str) -> str:
        return self.encrypt_str(table, self.table_domain)

    def _encrypt_column_internal(self, column: str) -> str:
        return self.encrypt_str(column, self.column_domain)

    def _encrypt_literal_internal(self, literal: str) -> str:
        return self.encrypt_str(literal, self.literal_domain)

    def encrypt_str(self, s: str, domain: StringRepo) -> str:
        idx = domain.get_idx(s)
        pad_idx = pad_num(idx, domain.pad_size)

        while True:
            idx_enc_str = self.cipher_fn.encrypt(pad_idx)
            idx_enc = int(idx_enc_str)
            if idx_enc < domain.size:
                return domain.get_str(idx_enc)
            pad_idx = idx_enc_str
