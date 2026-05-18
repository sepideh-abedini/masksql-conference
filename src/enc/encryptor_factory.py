from src.conf.expr_conf_tpl import ExperimentConfig
from src.enc.encryptor import Encryptor
from src.enc.mask_encryptor import MaskEncryptor
from src.enc.merged_fpe_enc import MergedPreemptEncryptor


class EncryptorFactory:
    conf: ExperimentConfig

    def __init__(self, conf: ExperimentConfig):
        self.conf = conf

    def create(self) -> Encryptor:
        match self.conf.encryption:
            case "mask":
                return MaskEncryptor()
            case "fpe":
                return MergedPreemptEncryptor()
            case _:
                raise RuntimeError(f"Unknown encryption type {self.conf.encryption}")
