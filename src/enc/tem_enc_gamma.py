from src.preempt.mync import TemEncryptor


class TemEncryptorGamma(TemEncryptor):
    def __init__(self, per_word_epsilon, gamma, vocab_path: str):
        super().__init__(per_word_epsilon, 0.01, vocab_path)
        self.embedder = MpnetEmbedder(vocab_path)
        self.gamma = gamma
        self.beta = self.calculate_beta()
