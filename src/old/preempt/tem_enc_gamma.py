from loguru import logger

from src.old.preempt.lm_enc_new import LmEmbedderNew
from src.old.preempt.tem_encryptor import TemEncryptor


class TemEncryptorGamma(TemEncryptor):
    def __init__(self, per_word_epsilon, gamma, vocab_path: str):
        super().__init__(per_word_epsilon, 0.01, vocab_path)
        self.embedder = LmEmbedderNew(vocab_path)
        self.gamma = gamma
        self.beta = self.calculate_beta()
