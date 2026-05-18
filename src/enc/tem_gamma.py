from src.enc.embedder.lm_embedder import LmEuclidianEmbedder
from src.enc.tem_beta import TemBeta


class TemGamma(TemBeta):
    def __init__(self, per_word_epsilon, gamma, vocab_path: str):
        super().__init__(per_word_epsilon, 0.01, vocab_path)
        self.embedder = LmEuclidianEmbedder(vocab_path)
        self.gamma = gamma
        self.beta = self.calculate_beta()
