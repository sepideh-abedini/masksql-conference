import os

from loguru import logger
from pyfpe_ff3 import FF3Cipher

from src.conf.expr_conf_tpl import ExperimentConfig
from src.enc.encryptor import Encryptor
from src.enc.string_repo import StringRepo, merge_domains


def pad_num(i: int, size: int) -> str:
    return str(i).zfill(size)


def unpad(s: str) -> int:
    assert s[0] == "9"
    s = s[1:]
    return int(s)


KEY = "EF4359D8D580AA4F7F036D6F04FC6A94"
TWEAK = "D8E7920AFA330A73"


class MergedPreemptEncryptor(Encryptor):
    domain: StringRepo

    def __init__(self, conf: ExperimentConfig):
        logger.info("*" * 10 + "USING MERGED DOMAIN PREEMPT ENCRYPTION" + "*" * 10)
        table_domain = StringRepo.create(os.path.join(conf.domain_dir, "tables.json"), pad_prefix="pad_table",
                                         pad_count=75)
        column_domain = StringRepo.create(os.path.join(conf.domain_dir, "columns.json"), pad_prefix="pad_col",
                                          pad_count=100)
        literal_domain = StringRepo.create(os.path.join(conf.domain_dir, "literals.json"))
        domain = merge_domains(table_domain, column_domain)
        domain = merge_domains(domain, literal_domain)
        self.domain = domain
        self.cipher_fn = FF3Cipher(KEY, TWEAK, allow_small_domain=True, radix=10)

    def encrypt_str(self, s: str, domain: StringRepo) -> str:
        idx = domain.get_idx(s)
        pad_idx = pad_num(idx, domain.pad_size)

        while True:
            idx_enc_str = self.cipher_fn.encrypt(pad_idx)
            idx_enc = int(idx_enc_str)
            if idx_enc < domain.size:
                return domain.get_str(idx_enc)
            pad_idx = idx_enc_str

    def decrypt_str(self, s: str, domain: StringRepo) -> str:
        idx = domain.get_idx(s)
        pad_idx = pad_num(idx, domain.pad_size)
        while True:
            idx_dec_str = self.cipher_fn.decrypt(pad_idx)
            idx_dec = int(idx_dec_str)
            if idx_dec < domain.size:
                return domain.get_str(idx_dec)
            pad_idx = idx_dec_str

    def _encrypt_table_internal(self, table_name: str) -> str:
        return self.encrypt_str(table_name, self.domain)

    def decrypt_table(self, table: str) -> str:
        return self.decrypt_str(table, self.domain)

    def _encrypt_column_internal(self, column_name: str) -> str:
        return self.encrypt_str(column_name, self.domain)

    def decrypt_column(self, column_name: str) -> str:
        return self.decrypt_str(column_name, self.domain)

    def _encrypt_literal_internal(self, literal: str) -> str:
        return self.encrypt_str(literal, self.domain)

    def decrypt_literal(self, literal: str) -> str:
        return self.decrypt_str(literal, self.domain)
